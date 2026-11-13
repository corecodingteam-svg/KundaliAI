"""Services behind the question and backtest endpoints (Stage 7A). Routers
stay thin; SQL lives in db.repositories. Timings come only from the engine
(horoscope.questions.timing); the optional LLM may only classify the text."""

from __future__ import annotations

import datetime as dt
import json
import uuid
from collections.abc import Mapping
from typing import Any

from sqlalchemy.orm import Session

from api.problems import ApiError
from api.schemas.insights import ConsoleQuestionIn, QuestionIn, QuestionPreviewIn, StoredQuestion
from api.schemas.profiles import BirthDetails
from api.schemas.questions import (
    BacktestCase,
    BacktestRunIn,
    BacktestRunOut,
    BacktestSummary,
    ValidationIn,
    ValidationOut,
    ValidationPage,
    ValidationResult,
)
from db import models as m
from db.repositories import BacktestRepo, QuestionRepo, SubjectRepo
from engine.models import Chart, ChartSettings
from horoscope.questions import backtest as bt
from horoscope.questions.answer import Result, answer
from horoscope.questions.config import load_topics
from horoscope.questions.intake import Intake, classify, default_llm, from_user
from horoscope.questions.models import Answer
from horoscope.service import birth_subject
from learning.config import training_eligible
from rules.findings import build_findings

CONSOLE_ACTOR = "console"


def today_ist(now: dt.datetime | None = None) -> dt.date:
    from horoscope.periods import IST

    return (now or dt.datetime.now(dt.UTC)).astimezone(IST).date()


def _llm() -> Any:
    from api.settings import get_settings

    s = get_settings()
    return default_llm(s.question_llm, s.llm_model)


def intake_for(q: QuestionIn, as_of: dt.date, family: bool = False) -> Intake:
    """Classifier for free text; the user's chosen topic wins over it.
    ``family``: asked on one of the user's saved family profiles, so a
    question about that person is allowed (owner decision 2026-11-11)."""
    if q.topic is not None:
        return from_user(q.topic, q.question_type, q.range_months, q.text, as_of, family=family)
    assert q.text is not None  # noqa: S101 (validated: text or topic)
    it = classify(q.text, as_of, llm=_llm(), family=family)
    if q.question_type is not None or q.range_months is not None:
        from dataclasses import replace

        it = replace(
            it,
            question_type=q.question_type or it.question_type,
            time_range_months=q.range_months or it.time_range_months,
        )
    return it


def _ask(
    chart: Chart,
    q: QuestionIn,
    as_of: dt.date,
    lang: str,
    subject: str,
    *,
    gender: str | None,
    karaka_mode: Any,
    working: bool,
    family: bool = False,
) -> Result:
    from api.deps import horoscope_versions
    from api.services import live_weights

    _, overrides = live_weights()
    findings = build_findings(chart, overrides=overrides)
    return answer(
        intake_for(q, as_of, family),
        chart=chart,
        findings=findings,
        as_of=as_of,
        lang=lang,
        subject=subject,
        versions=horoscope_versions(),
        text=q.text,
        gender=gender,
        karaka_mode=karaka_mode,
        working=working,
        family=family,
    )


def preview(body: QuestionPreviewIn, lang: str) -> Answer:
    """Answer for unsaved birth details (console; nothing stored)."""
    from api.services import chart_or_error, check_date

    check_date(body.as_of, "body.as_of")
    chart = chart_or_error(body.birth, body.settings, "body.birth")
    res = _ask(
        chart, body.question, body.as_of or today_ist(), lang, birth_subject(chart),
        gender=body.gender, karaka_mode=body.karaka_mode, working=body.working,
        family=body.relation == "family",
    )  # fmt: skip
    return res.answer


def _window_extras(res: Result) -> list[Mapping[str, Any]]:
    if res.timing is None:
        return []
    out: list[Mapping[str, Any]] = []
    for w in res.timing.windows:
        contrib = {f"timing.{k}": v for k, v in w.contributions.items()}
        ids = [k for k, v in sorted(contrib.items(), key=lambda kv: (-kv[1], kv[0])) if v > 0]
        out.append({"contributions": contrib, "factor_ids": ids + [f.key for f in w.reasons]})
    return out


def ask_for_subject(
    session: Session, profile: m.BirthProfile, body: ConsoleQuestionIn, lang: str
) -> tuple[Answer, bool]:
    """Answer for a console subject and store it with one prediction per
    window (idempotent). Returns (answer, newly stored)."""
    from api.learning_services import birth_details
    from api.services import chart_or_error, check_date

    check_date(body.as_of, "body.as_of")
    chart = chart_or_error(birth_details(profile), ChartSettings(), "profile.birth")
    res = _ask(
        chart, body, body.as_of or today_ist(), lang, str(profile.id),
        gender=profile.gender, karaka_mode=body.karaka_mode, working=False,
        family=profile.relation != "self",
    )  # fmt: skip
    a = res.answer
    area = load_topics().get(a.intake.topic).life_area if a.intake.topic else None
    windows = _window_extras(res) if a.windows else []
    _, created = QuestionRepo(session).save(profile.id, a, topic_area=area, windows=windows)
    return a, created


def stored_out(row: m.Question) -> StoredQuestion:
    data = json.loads(row.payload)  # stored without the (separately encrypted) text
    a = Answer.model_validate({**data, "text": row.text})
    return StoredQuestion(question_id=row.id, created_at=row.created_at, answer=a)


def questions_for(session: Session, profile: m.BirthProfile) -> list[StoredQuestion]:
    return [stored_out(r) for r in QuestionRepo(session).list(profile.id)]


# ---------------------------------------------------------------- backtest


def _birth(p: m.BirthProfile) -> BirthDetails:
    from api.learning_services import birth_details

    return birth_details(p)


def db_cases(
    session: Session, *, include_undocumented: bool, today: dt.date
) -> tuple[list[tuple[bt.Case, m.BirthProfile, m.LifeEvent]], dict[str, int]]:
    """Backtest cases from verified events of consented people. By default
    only training-eligible birth times (learning.config)."""
    from api.services import chart_or_error

    skipped: dict[str, int] = {}
    out = []
    charts: dict[uuid.UUID, tuple[Chart, Any]] = {}
    for c in BacktestRepo(session).cases(bt.event_types(), today):
        p = c.profile
        ok, reason = training_eligible(
            rodden_rating=p.rodden_rating,
            birth_time_source=p.birth_time_source,
            time_accuracy=p.time_accuracy,
            has_time=p.birth_time is not None,
        )
        if not ok and not include_undocumented:
            skipped[f"not_eligible:{reason}"] = skipped.get(f"not_eligible:{reason}", 0) + 1
            continue
        if p.id not in charts:
            try:
                chart = chart_or_error(_birth(p), ChartSettings(), "profile.birth")
            except ApiError:
                skipped["invalid_birth"] = skipped.get("invalid_birth", 0) + 1
                continue
            charts[p.id] = (chart, build_findings(chart))
        chart, findings = charts[p.id]
        gender = p.gender if p.gender in ("male", "female") else None
        case = bt.Case(str(c.event.id), chart, findings, c.event.type, c.event.event_date, gender)
        out.append((case, p, c.event))
    return out, skipped


def _summary_out(summary: Mapping[str, Any]) -> BacktestSummary:
    return BacktestSummary.model_validate(summary)


def run_out(row: m.BacktestRun, cases: list[m.BacktestResult] | None = None) -> BacktestRunOut:
    return BacktestRunOut(
        id=row.id,
        created_at=row.created_at,
        run_by=row.run_by,
        params={k: v for k, v in row.params.items() if k != "skipped"},
        skipped=dict(row.params.get("skipped", {})),
        versions=dict(row.versions),
        summary=_summary_out(row.summary),
        cases=[
            BacktestCase(
                profile_id=r.profile_id,
                topic=r.topic,
                event_type=r.event_type,
                event_month=r.event_month,
                as_of=r.as_of,
                years_before=r.years_before,
                rank=r.rank,
                range_months=r.range_months,
                in_top1=r.in_top1,
                in_top3=r.in_top3,
                distance=r.distance,
                window_months=r.window_months,
                random_hit=r.random_hit,
                age_hit=r.age_hit,
            )  # fmt: skip
            for r in cases or []
        ],
    )


def run_backtest(session: Session, body: BacktestRunIn, run_by: str) -> m.BacktestRun:
    """Run and store a backtest over the database's verified events."""
    from api.deps import horoscope_versions

    v = horoscope_versions()
    versions = {"engine_version": v.engine_version, "model_version": v.model_version,
                "ruleset_version": v.ruleset_version}  # fmt: skip
    triples, skipped = db_cases(
        session, include_undocumented=body.include_undocumented_times, today=today_ist()
    )
    by_key = {c.key: (p, e) for c, p, e in triples}
    rows, sk = bt.run([c for c, _, _ in triples], body.years_before, versions=versions,
                      topic=body.topic)  # fmt: skip
    for k, n in sk.items():
        skipped[k] = skipped.get(k, 0) + n
    summary = bt.summarise(rows)
    results = []
    for r in rows:
        p, e = by_key[r.key]
        d = r.as_dict()
        d.pop("key")
        d.pop("n_months")
        results.append({**d, "profile_id": p.id, "event_id": e.id})
    from horoscope.questions.config import load_timing

    versions |= {"timing_version": load_timing().version, "topics_version": load_topics().version}
    params = {"years_before": body.years_before, "topic": body.topic,
              "include_undocumented_times": body.include_undocumented_times, "skipped": skipped}  # fmt: skip
    return BacktestRepo(session).save_run(
        run_by=run_by, params=params, summary=summary, versions=versions, results=results
    )


def subject_profile(session: Session, profile_id: uuid.UUID) -> m.BirthProfile:
    p = SubjectRepo(session).profile(profile_id)
    if p is None:
        raise ApiError(404, "not_found")
    return p


# ---------------------------------------------------------------- past-event validation

DOCUMENTED = ("birth_certificate", "hospital_record")


def time_group(source: str | None, has_time: bool) -> str:
    """Birth-time quality group (owner decision 2026-11-13): documented times
    train and are measured; family-memory times are measured separately;
    estimates and unknown times are not measured."""
    if not has_time:
        return "not_measured"
    if source in DOCUMENTED:
        return "documented"
    if source == "family_memory":
        return "family_memory"
    return "not_measured"


def _matched_window(row: bt.CaseResult, res: Result) -> int | None:
    if res.timing is None:
        return None
    idx = 12 * row.years_before
    for i, w in enumerate(res.timing.windows[:3], start=1):
        if w.months[0] <= idx <= w.months[-1]:
            return i
    return None


def validation_out(row: m.BacktestResult, run: m.BacktestRun) -> ValidationResult:
    return ValidationResult(
        topic=row.topic,
        event_type=row.event_type,
        event_month=row.event_month,
        as_of=row.as_of,
        years_before=row.years_before,
        range_months=row.range_months,
        rank=row.rank,
        in_top1=row.in_top1,
        in_top3=row.in_top3,
        matched_window=run.params.get("matched_window"),
        distance=row.distance,
        window_months=row.window_months,
        random_hit=row.random_hit,
        age_hit=row.age_hit,
        group=run.params.get("group", "not_measured"),
    )


def validate_past(
    session: Session, profile: m.BirthProfile, body: ValidationIn, lang: str, run_by: str
) -> ValidationOut:
    """Blind check on a past event: record it, predict as of ``years_before``
    years earlier from the birth chart only (the real date is never an
    input), then score where the real month fell."""
    from api.deps import horoscope_versions
    from api.learning_services import add_events, birth_details, event_out
    from api.services import chart_or_error
    from db.repositories import EventRepo
    from horoscope.questions.intake import from_user

    topic = bt.topic_for_event(body.event_type.value)
    if topic is None:
        raise ApiError(422, "event_not_timeable", body.event_type.value)
    if body.birth_time_source is not None:
        profile.birth_time_source = body.birth_time_source
        session.flush()
    fields = {"type": body.event_type.value, "event_date": body.event_date,
              "date_precision": body.date_precision, "note": body.note,
              "source": "user", "verified": False}  # fmt: skip
    norm = EventRepo.normalise(dict(fields))
    event = EventRepo(session).duplicate(profile.id, norm["type"], norm["event_date"])
    if event is None:
        (out_event,) = add_events(session, profile, [fields], batch=False)
        event = EventRepo(session).get(profile.id, out_event.id)
    assert event is not None  # noqa: S101 (just stored)
    chart = chart_or_error(birth_details(profile), ChartSettings(), "profile.birth")
    findings = build_findings(chart)
    gender = profile.gender if profile.gender in ("male", "female") else None
    case = bt.Case(str(event.id), chart, findings, event.type, event.event_date, gender)
    v = horoscope_versions()
    versions = {"engine_version": v.engine_version, "model_version": v.model_version,
                "ruleset_version": v.ruleset_version}  # fmt: skip
    row = bt.run_case(case, body.years_before, versions=versions)
    if row is None:
        raise ApiError(422, "event_too_early", "the prediction date would fall before birth")
    intake = from_user(topic, "when", row.range_months, body.text, row.as_of, family=False)
    res = answer(
        intake, chart=chart, findings=findings, as_of=row.as_of, lang=lang,
        subject=str(profile.id), versions=v, text=body.text, gender=gender,
        karaka_mode=None, working=False, family=profile.relation != "self",
    )  # fmt: skip
    group = time_group(profile.birth_time_source, profile.birth_time is not None)
    matched = _matched_window(row, res)
    d = row.as_dict()
    d.pop("key")
    d.pop("n_months")
    from horoscope.questions.config import load_timing

    stored = BacktestRepo(session).save_run(
        run_by=run_by,
        params={"mode": BacktestRepo.VALIDATION, "years_before": body.years_before,
                "topic": topic, "group": group, "matched_window": matched,
                "include_undocumented_times": group != "documented", "skipped": {}},  # fmt: skip
        summary=bt.summarise([row]),
        versions={**versions, "timing_version": load_timing().version,
                  "topics_version": load_topics().version},  # fmt: skip
        results=[{**d, "profile_id": profile.id, "event_id": event.id}],
    )
    result_row = BacktestRepo(session).results(stored.id)[0]
    return ValidationOut(
        answer=res.answer,
        result=validation_out(result_row, stored),
        event=event_out(event),
        run_id=stored.id,
    )


def validations_for(session: Session, profile: m.BirthProfile) -> ValidationPage:
    items = [validation_out(x, r) for r, x in BacktestRepo(session).validations(profile.id)]
    return ValidationPage(items=items, top3_hits=sum(i.in_top3 for i in items), total=len(items))
