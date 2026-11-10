"""Horoscope builder: scores → text in one language (Stage 5 templates).

Every sentence comes from ``content/templates/<lang>/horoscope.yaml`` (and
``periods.yaml``) or the i18n packs, filled with engine facts and chosen
deterministically from ``(subject, period start, key)``. The optional LLM
rephraser only rewords the summary and is fact-checked (horoscope.llm).
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

from content import i18n
from content.i18n import format_date, t
from content.localize import period_intro
from content.messages import render
from content.templates import TemplateStore, score_band, store
from horoscope.config import ScoringConfig, load_config
from horoscope.llm import Rephraser
from horoscope.lucky import NEW_DELHI, Place, lucky
from horoscope.models import (
    AreaOut,
    DashaOut,
    EventOut,
    Horoscope,
    KeyDateOut,
    LuckyOut,
    PredictionOut,
    RemedyOut,
    TimeWindowOut,
    VarshphalOut,
    Versions,
)
from horoscope.scoring import Event, PeriodScore
from rules.findings import default_library
from rules.models import LIFE_AREAS

# Stable namespace for prediction ids (uuid5): same subject, period, area,
# kind and versions → same id, so re-generation is idempotent.
PREDICTION_NS = uuid.UUID("6f0f3c1e-3b7a-5d1e-9a41-6b6e2a2f7c10")
REMEDY_KINDS = ("mantra", "charity", "fasting")
MAX_EVENT_SENTENCES = 3
EVENT_PRIORITY = {
    "sade_sati": 0,
    "dhaiya": 1,
    "eclipse": 2,
    "ingress": 3,
    "retrograde": 4,
    "direct": 5,
}
SLOW = {"jupiter", "saturn", "rahu"}


class _Text:
    """Template rendering bound to one language and seed."""

    def __init__(self, lang: str, seed: tuple[object, ...], tpl: TemplateStore) -> None:
        self.lang, self.seed, self.tpl = lang, seed, tpl

    def h(self, key: str, part: str, **ctx: Any) -> str:
        return self.tpl.render(self.lang, "horoscope", key, part, ctx, self.seed) or ""


def prediction_id(
    subject: str, period: str, start: date, area: str, kind: str, v: Versions
) -> uuid.UUID:
    name = "|".join(
        [subject, period, start.isoformat(), area, kind, v.engine_version, v.ruleset_version,
         v.template_version, v.model_version, v.scoring_version]
    )  # fmt: skip
    return uuid.uuid5(PREDICTION_NS, name)


def _event_text(e: Event, tx: _Text) -> str:
    lang = tx.lang
    when = format_date(e.on, lang, "long") if e.on else ""
    planet = i18n.planet(e.planet, lang) if e.planet else ""
    if e.kind == "sade_sati":
        return tx.h("event", "sade_sati", phase=e.detail or "")
    if e.kind == "dhaiya":
        return tx.h("event", "dhaiya")
    if e.kind == "eclipse":
        return tx.h("event", f"eclipse_{e.detail}", date=when, sign=i18n.sign(e.sign or 1, lang))
    if e.kind == "ingress":
        return tx.h("event", "ingress", planet=planet, sign=i18n.sign(e.sign or 1, lang), date=when)
    return tx.h("event", e.kind, planet=planet, date=when)


def _event_note(e: Event, lang: str) -> str:
    planet = i18n.planet(e.planet, lang) if e.planet else ""
    if e.kind == "ingress":
        return t("horoscope.note.ingress", lang, planet=planet, sign=i18n.sign(e.sign or 1, lang))
    if e.kind == "eclipse":
        return t(f"horoscope.note.eclipse_{e.detail}", lang, sign=i18n.sign(e.sign or 1, lang))
    if e.kind in ("retrograde", "direct"):
        return t(f"horoscope.note.{e.kind}", lang, planet=planet)
    if e.kind == "sade_sati":
        return t("horoscope.note.sade_sati", lang, phase=e.detail or "")
    return t(f"horoscope.note.{e.kind}", lang)


def _summary(
    ps: PeriodScore, tx: _Text, when: str, events: list[Event], dasha: list[DashaOut], subject: str
) -> str:
    lang = tx.lang
    ranked = sorted(LIFE_AREAS, key=lambda a: (-ps.areas[a].score, a))
    best, worst = ranked[0], ranked[-1]
    parts = [
        period_intro(ps.period.kind, ps.overall, ps.period.start, lang, subject),
        tx.h("summary", "best", area=t(f"life_area_lower.{best}", lang), when=when),
        tx.h(
            "summary",
            "watch" if ps.areas[worst].score < 50 else "balanced",
            area=t(f"life_area_lower.{worst}", lang),
            when=when,
        ),
    ]
    picked = sorted(
        (e for e in events if e.kind not in ("ingress",) or e.planet in SLOW),
        key=lambda e: (EVENT_PRIORITY.get(e.kind, 9), e.on or ps.period.start),
    )[:MAX_EVENT_SENTENCES]
    parts += [_event_text(e, tx) for e in picked]
    if dasha:
        lords = "–".join(d.name for d in dasha[:2])
        parts.append(tx.h("summary", "dasha", lord=lords))
    if ps.varshphal is not None:
        parts.append(
            tx.h(
                "summary",
                "varshphal",
                house=i18n.house(ps.varshphal.muntha_house, lang),
                sign=i18n.sign(ps.varshphal.annual_lagna, lang),
            )
        )
    return " ".join(p for p in parts if p)


def _advice(
    ps: PeriodScore, tx: _Text, when: str, events: list[Event]
) -> tuple[list[str], list[str]]:
    ranked = sorted(LIFE_AREAS, key=lambda a: (-ps.areas[a].score, a))
    dos = [tx.h(f"advice.{a}", "do", when=when) for a in ranked[:2]]
    donts = [tx.h(f"advice.{ranked[-1]}", "dont", when=when)]
    kinds = {e.kind for e in events}
    if "sade_sati" in kinds or "dhaiya" in kinds:
        dos.append(tx.h("advice.event", "saturn_do", when=when))
    if any(e.kind in ("retrograde", "direct") and e.planet == "mercury" for e in events):
        donts.append(tx.h("advice.event", "mercury_dont", when=when))
    if "eclipse" in kinds:
        donts.append(tx.h("advice.event", "eclipse_dont", when=when))
    if (
        ps.areas["health"].contributions.get("event.chandrashtama", 0) < 0
        and ps.period.kind == "daily"
    ):
        donts.append(tx.h("advice.event", "chandrashtama_dont", when=when))
    return [x for x in dos if x][:3], [x for x in donts if x][:3]


def _remedies(
    ps: PeriodScore, cfg: ScoringConfig, lang: str, events: list[Event]
) -> list[RemedyOut]:
    worst = min(LIFE_AREAS, key=lambda a: (ps.areas[a].score, a))
    planets = [cfg.area_remedy_planet[worst]]
    if any(e.kind in ("sade_sati", "dhaiya") for e in events) and "saturn" not in planets:
        planets.append("saturn")
    remedies = default_library().remedies
    out = []
    for p in planets:
        for kind in REMEDY_KINDS:
            key = f"remedy.planet.{p}.{kind}"
            if key in remedies:
                out.append(
                    RemedyOut(
                        key=key,
                        kind=kind,
                        kind_name=t(f"remedy_kind.{kind}", lang),
                        planet=p,
                        text=t(key, lang),
                    )
                )
                break
    return out


def build(
    ps: PeriodScore,
    *,
    kind: str,
    lang: str,
    subject: str,
    versions: Versions,
    ref_sign: int,
    place: Place = NEW_DELHI,
    rephraser: Rephraser | None = None,
    cfg: ScoringConfig | None = None,
    tpl: TemplateStore | None = None,
) -> Horoscope:
    """Assemble a horoscope. ``subject`` (``sign:5`` or a profile/birth hash)
    seeds the template variants and prediction ids; ``ref_sign`` is the
    Lagna (personal) or Moon sign (generic) used for the lucky planet."""
    cfg = cfg or load_config()
    tx = _Text(lang, (subject, ps.period.start.isoformat(), ps.period.kind), tpl or store())
    when = t(f"period_word.{ps.period.kind}", lang)
    areas = [
        AreaOut(
            area=a,
            name=t(f"life_area.{a}", lang),
            score=r.score,
            band=score_band(r.score),
            text=tx.h(
                f"area.{a}", score_band(r.score), when=when, area=t(f"life_area_lower.{a}", lang)
            ),
            drivers=r.drivers(1 if r.score >= 50 else -1),
        )
        for a, r in ps.areas.items()
    ]
    dasha = [
        DashaOut(level=level, lord=lord, name=i18n.planet(lord, lang)) for level, lord in ps.dasha
    ]
    summary = _summary(ps, tx, when, ps.events, dasha, subject)
    source: Any = "template"
    if rephraser is not None:
        summary, used = rephraser.rephrase(summary, lang)
        source = "llm" if used else "template"
    key_dates = [
        KeyDateOut(
            date=k.on,
            kind=k.kind,
            area=k.area,
            text=t(f"horoscope.keydate.{k.kind}", lang, area=t(f"life_area_lower.{k.area}", lang)),
            reasons=[render(m, lang) for m in k.reasons],
        )
        for k in ps.key_days
    ] + [
        KeyDateOut(date=e.on, kind="event", text=_event_note(e, lang))
        for e in ps.events
        if e.on is not None
    ]
    key_dates.sort(key=lambda k: (k.date, k.kind, k.area or ""))
    events = [
        EventOut(kind=e.kind, date=e.on, planet=e.planet, text=_event_note(e, lang))
        for e in ps.events
    ]
    # Lucky: on the period date (daily) or its best day.
    lk = lucky(
        ps.best_day,
        ps.moon_sign,
        ref_sign,
        ps.best_day_signs,
        cfg,
        place,
        dasha_lord=ps.dasha[0][1] if ps.dasha else None,
    )
    lucky_out = LuckyOut(
        date=lk.on,
        planet=lk.planet,
        planet_name=i18n.planet(lk.planet, lang),
        colour_key=f"colour.{lk.colour}",
        colour=t(f"colour.{lk.colour}", lang),
        number=lk.number,
        time_window=(
            TimeWindowOut(start=lk.window[0], end=lk.window[1], place=t(place.name_key, lang))
            if lk.window
            else None
        ),
        rule=t(f"horoscope.lucky_rule.{lk.reason}", lang, planet=i18n.planet(lk.planet, lang)),
    )
    dos, donts = _advice(ps, tx, when, ps.events)
    thr = cfg.prediction_thresholds
    if ps.period.days == 1:
        span = t("horoscope.span.day", lang, date=format_date(ps.period.start, lang, "long"))
    else:
        span = t(
            "horoscope.span.range",
            lang,
            start=format_date(ps.period.start, lang, "long"),
            end=format_date(ps.period.end, lang, "long"),
        )
    predictions = []
    for a in LIFE_AREAS:
        r = ps.areas[a]
        pk = (
            "positive"
            if r.score >= thr["positive"]
            else ("caution" if r.score <= thr["caution"] else None)
        )
        if pk is None:
            continue
        predictions.append(
            PredictionOut(
                prediction_id=prediction_id(
                    subject, ps.period.kind, ps.period.start, a, pk, versions
                ),
                area=a,
                kind=pk,
                text=tx.h(
                    f"prediction.{a}",
                    pk,
                    when=when,
                    span=span,
                ),
                text_key=f"horoscope:prediction.{a}.{pk}",  # i18n: ignore (stored key)
                window_start=ps.period.start,
                window_end=ps.period.end,
                rule_ids=r.drivers(1 if pk == "positive" else -1, limit=6),
            )
        )
    v = ps.varshphal
    return Horoscope(
        kind=kind,
        period=ps.period.kind,
        start=ps.period.start,
        end=ps.period.end,
        language=lang,
        moon_sign=ps.moon_sign,
        moon_sign_key=i18n.SIGN_KEYS[ps.moon_sign - 1],
        moon_sign_name=i18n.sign(ps.moon_sign, lang),
        overall_score=ps.overall,
        overall_band=score_band(ps.overall),
        areas=areas,
        summary=summary,
        text_source=source,
        key_dates=key_dates,
        events=events,
        lucky=lucky_out,
        dos=dos,
        donts=donts,
        remedies=_remedies(ps, cfg, lang, ps.events),
        remedies_disclaimer=t("disclaimer.remedies", lang),
        predictions=predictions,
        dasha=dasha,
        varshphal=(
            VarshphalOut(
                solar_return=v.solar_return,
                next_return=v.next_return,
                completed_years=v.years,
                annual_lagna=v.annual_lagna,
                muntha_sign=v.muntha_sign,
                muntha_house=v.muntha_house,
            )
            if v
            else None
        ),
        versions=versions,
        disclaimer=t("disclaimer.guidance", lang),
    )
