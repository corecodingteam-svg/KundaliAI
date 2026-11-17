"""Question answers: intake + timing engine → text in one language.

Every sentence comes from ``content/templates/<lang>/questions.yaml`` or the
i18n packs, filled with engine facts and chosen deterministically from
(subject, question, as-of date). Timings come only from
``horoscope.questions.timing``; nothing here (or in any LLM) invents them.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date
from typing import Any

from content import i18n
from content.i18n import format_date, t
from content.templates import TemplateStore, store
from engine.models import Chart
from horoscope.models import Versions
from horoscope.questions.config import TOPICS, KarakaMode, TimingConfig, load_timing, load_topics
from horoscope.questions.intake import Intake, clamp_range, intake_version, normalise
from horoscope.questions.models import (
    AfflictionOut,
    Answer,
    DashaUseOut,
    DelayOut,
    DoubleTransitOut,
    IntakeOut,
    LikelihoodOut,
    MonthOut,
    MonthWorking,
    QuestionVersions,
    ReasonOut,
    RoleOut,
    SignificatorOut,
    TopicChoice,
    WindowOut,
    WindowWorking,
    Working,
)
from horoscope.questions.timing import (
    Fact,
    TimingResult,
    first_month,
    month_add,
    month_last,
    time_question,
)
from rules.models import ChartFindings

# Stable namespaces (uuid5): same subject, question, as-of date and versions
# → same ids, so asking again is idempotent.
HEALTH = "health_wellbeing"
QUESTION_NS = uuid.UUID("2b8f7c64-1d0e-5a3b-8c5e-7f1a9d3e6b20")
PREDICTION_NS = uuid.UUID("9c1e5a2f-4b7d-5e8a-a3c6-0d2f8e7b1c54")


@dataclass
class Result:
    """The answer plus the raw timing result (stored predictions, backtests)."""

    answer: Answer
    timing: TimingResult | None
    intake: Intake


def question_versions(v: Versions, cfg: TimingConfig | None = None) -> QuestionVersions:
    cfg = cfg or load_timing()
    return QuestionVersions(
        engine_version=v.engine_version,
        ruleset_version=v.ruleset_version,
        template_version=v.template_version,
        model_version=v.model_version,
        timing_version=cfg.version,
        topics_version=load_topics().version,
        intake_version=intake_version(),
    )


def _vkey(v: QuestionVersions) -> list[str]:
    return [v.engine_version, v.ruleset_version, v.template_version, v.model_version,
            v.timing_version, v.topics_version, v.intake_version]  # fmt: skip


def question_id(
    subject: str, text: str | None, topic: str | None, qtype: str, as_of: date, months: int,
    v: QuestionVersions,
) -> uuid.UUID:  # fmt: skip
    name = "|".join([subject, normalise(text or ""), topic or "", qtype, as_of.isoformat(),
                     str(months), *_vkey(v)])  # fmt: skip
    return uuid.uuid5(QUESTION_NS, name)


def prediction_id(
    subject: str, topic: str, qtype: str, as_of: date, months: int, rank: int, start: date,
    end: date, v: QuestionVersions,
) -> uuid.UUID:  # fmt: skip
    name = "|".join([subject, topic, qtype, as_of.isoformat(), str(months), str(rank),
                     start.isoformat(), end.isoformat(), *_vkey(v)])  # fmt: skip
    return uuid.uuid5(PREDICTION_NS, name)


def month_text(d: date, lang: str) -> str:
    return format_date(d, lang, "MMMM y")


def period_text(start: date, end: date, lang: str) -> str:
    a, b = month_text(start, lang), month_text(end, lang)
    return a if a == b else t("question.month_range", lang, start=a, end=b)


class _Text:
    def __init__(self, lang: str, seed: tuple[object, ...], tpl: TemplateStore) -> None:
        self.lang, self.seed, self.tpl = lang, seed, tpl

    def q(self, key: str, part: str, **ctx: Any) -> str:
        return self.tpl.render(self.lang, "questions", key, part, ctx, self.seed) or ""


def _role_text(kind: str, house: int | None, via: str | None, lang: str) -> str:
    return t(
        f"question.role.{kind}",
        lang,
        house=i18n.house(house, lang) if house else "",
        planet=i18n.planet(via, lang) if via else "",
    )


def _fact_text(f: Fact, tx: _Text, topic: str) -> str:
    lang = tx.lang
    a = dict(f.args)
    ctx: dict[str, Any] = {"topic": t(f"question.topic_lower.{topic}", lang)}
    if "planet" in a:
        ctx["planet"] = i18n.planet(str(a["planet"]), lang)
    for k in ("maha", "antar"):
        if k in a:
            ctx[k] = i18n.planet(str(a[k]), lang)
    if a.get("house"):
        ctx["house"] = i18n.house(int(str(a["house"])), lang)
    if "role" in a:
        h = int(str(a.get("house") or 0)) or None
        ctx["role"] = _role_text(str(a["role"]), h, str(a.get("via") or "") or None, lang)
    if "ref" in a:
        ctx["ref"] = t(f"question.ref.{a['ref']}", lang)
    if "sign" in a:
        ctx["sign"] = i18n.sign(int(str(a["sign"])), lang)
    if "count" in a:
        ctx["count"] = i18n.format_number(int(str(a["count"])), lang)
    if "rule" in a:
        ctx["rule"] = t(str(a["rule"]), lang)
    if "start" in a and isinstance(a["start"], date):
        ctx["start"] = month_text(a["start"], lang)
    part = str(a["how"]) if "how" in a else "text"
    return tx.q(f.key, part, **ctx)


def _choices(lang: str) -> list[TopicChoice]:
    return [TopicChoice(topic=tp, name=t(f"question.topic.{tp}", lang)) for tp in TOPICS]


def answer(
    intake: Intake,
    *,
    chart: Chart,
    findings: ChartFindings,
    as_of: date,
    lang: str,
    subject: str,
    versions: Versions,
    text: str | None = None,
    gender: str | None = None,
    karaka_mode: KarakaMode | None = None,
    working: bool = False,
    family: bool = False,
    cfg: TimingConfig | None = None,
    tpl: TemplateStore | None = None,
) -> Result:
    """Answer a classified question for a chart. Deterministic for the same
    inputs and versions."""
    cfg = cfg or load_timing()
    qv = question_versions(versions, cfg)
    months = clamp_range(intake.time_range_months, intake.question_type)
    qid = question_id(subject, text, intake.topic, intake.question_type, as_of, months, qv)
    tx = _Text(lang, (subject, as_of.isoformat(), normalise(text or ""), intake.topic or ""),
               tpl or store())  # fmt: skip
    intake_out = IntakeOut(
        topic=intake.topic,
        topic_name=t(f"question.topic.{intake.topic}", lang) if intake.topic else None,
        question_type=intake.question_type,
        question_type_name=t(f"question.type.{intake.question_type}", lang),
        time_range_months=months,
        confidence=intake.confidence,
        source=intake.source,
        needs_topic=intake.needs_topic,
        matched=list(intake.matched),
        past=intake.past,
    )
    base: dict[str, Any] = {
        "question_id": qid,
        "text": text,
        "language": lang,
        "as_of": as_of,
        "intake": intake_out,
        "versions": qv,
        "disclaimer": t("disclaimer.guidance", lang),
        "about": "family" if family else "self",
    }
    empty: dict[str, Any] = {
        "range_start": None, "range_end": None, "likelihood": None, "windows": [],
        "delaying_factors": [], "monthly_scores": [], "prediction_ids": [],
    }  # fmt: skip
    if intake.refused:
        key = f"question.refusal.{intake.refusal}"
        a = Answer(**base, **empty, topic_choices=[], refused=True, refusal_key=key,
                   refusal=t(key, lang), summary=t(key, lang))  # fmt: skip
        return Result(a, None, intake)
    if intake.needs_topic or intake.topic is None:
        a = Answer(**base, **empty, topic_choices=_choices(lang), refused=False, refusal_key=None,
                   refusal=None, summary=t("question.needs_topic", lang))  # fmt: skip
        return Result(a, None, intake)

    topic = intake.topic
    res = time_question(chart, findings, topic, as_of, months, gender=gender,
                        karaka_mode=karaka_mode, cfg=cfg)  # fmt: skip
    in_window: dict[int, int] = {}
    windows = []
    for w in res.windows:
        for i in w.months:
            in_window[i] = w.rank
        pid = prediction_id(subject, topic, intake.question_type, as_of, months, w.rank, w.start,
                            w.end, qv)  # fmt: skip
        windows.append(
            WindowOut(
                rank=w.rank,
                start=w.start,
                end=w.end,
                start_month=w.start.strftime("%Y-%m"),
                end_month=w.end.strftime("%Y-%m"),
                period=period_text(w.start, w.end, lang),
                score=round(w.score),
                confidence=w.confidence,
                confidence_label=t(f"question.confidence.{w.confidence}", lang),
                close_to_best=w.close_to_best,
                reasons=[ReasonOut(key=f.key, text=_fact_text(f, tx, topic)) for f in w.reasons],
                prediction_id=pid,
            )
        )
    best = windows[0] if windows else None
    period = best.period if best else ""
    key = "summary.health" if topic == HEALTH else f"summary.{intake.question_type}"
    summary = tx.q(key, res.likelihood, topic=t(
        f"question.topic_lower.{topic}", lang), period=period, months=t("question.months", lang, n=months))  # fmt: skip
    close = [w for w in res.windows if w.close_to_best]
    if close:  # the order of near-equal windows is not meaningful
        summary = f"{summary} {t('question.close_windows', lang, n=close[-1].rank)}"
    cap = str(res.extra.get("time_cap", "strong"))
    if cap != "strong" and windows:
        summary = f"{summary} {t(f'question.time_capped.{cap}', lang)}"
    if topic == HEALTH:  # gentle, non-diagnostic; always point to a doctor
        summary = f"{summary} {t('question.health_note', lang)}"
    likelihood = LikelihoodOut(
        label=res.likelihood,
        text=t(f"question.likelihood.{res.likelihood}", lang),
    )
    delays = [DelayOut(key=f.key, text=_fact_text(f, tx, topic)) for f in res.delays]
    monthly = [
        MonthOut(month=m.month.strftime("%Y-%m"), score=round(m.score), window=in_window.get(i))
        for i, m in enumerate(res.months)
    ]
    work = _working(res, lang, cfg) if working else None
    start = first_month(as_of)
    a = Answer(
        **base,
        topic_choices=[],
        refused=False,
        refusal_key=None,
        refusal=None,
        range_start=start,
        range_end=month_last(month_add(start, months - 1)),
        summary=summary,
        likelihood=likelihood,
        windows=windows,
        delaying_factors=delays,
        monthly_scores=monthly,
        prediction_ids=[w.prediction_id for w in windows],
        working=work,
    )
    return Result(a, res, intake)


def _working(res: TimingResult, lang: str, cfg: TimingConfig) -> Working:
    return Working(
        karakas=res.karakas,
        significators=[
            SignificatorOut(
                planet=s.planet,
                planet_name=i18n.planet(s.planet, lang),
                score=s.score,
                strength=s.strength,
                roles=[
                    RoleOut(
                        kind=r.kind,
                        house=r.house,
                        via=r.via,
                        text=_role_text(r.kind, r.house, r.via, lang),
                    )  # fmt: skip
                    for r in s.roles
                ],
            )
            for s in res.significators
        ],
        afflictions=[
            AfflictionOut(
                planet=a.planet,
                planet_name=i18n.planet(a.planet, lang),
                degree=a.degree,
                reasons=[t(f"question.affliction.{r}", lang) for r in a.reasons],
            )
            for a in res.afflictions
        ],
        dasha_periods=[
            DashaUseOut(
                maha=d.maha,
                antar=d.antar,
                start=d.start,
                end=d.end,
                maha_score=d.maha_score,
                antar_score=d.antar_score,
            )  # fmt: skip
            for d in res.dasha_periods
        ],
        double_transit_months=[
            DoubleTransitOut(month=m.strftime("%Y-%m"), ref=ref, house=h)
            for m, ref, h in res.double_transit_months
        ],
        windows=[
            WindowWorking(
                rank=w.rank,
                contributions=w.contributions,
                months=[
                    MonthWorking(
                        month=res.months[i].month.strftime("%Y-%m"),
                        score=round(res.months[i].score, 2),
                        contributions=res.months[i].contributions,
                        dasha=list(res.months[i].dasha),
                        jupiter_sign=res.months[i].jupiter_sign,
                        saturn_sign=res.months[i].saturn_sign,
                    )
                    for i in w.months
                ],
            )
            for w in res.windows
        ],
        factor_weights=dict(cfg.factor_weight),
    )
