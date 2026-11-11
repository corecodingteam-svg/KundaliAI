"""Services behind the console learning endpoints (events, check-ins, consent,
stored horoscopes) and the admin learning endpoints. Routers stay thin; all
SQL is in db.repositories."""

from __future__ import annotations

import datetime as dt
import uuid
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.orm import Session

from api.deps import horoscope_versions, learning_state
from api.i18n import t
from api.problems import ApiError
from api.schemas.account import (
    Consent,
    LifeEvent,
    ModelSummary,
    PendingFeedback,
    ReviewItem,
)
from api.schemas.learning import (
    RunSummary,
    ShadowView,
    StoredHoroscope,
    StoredPrediction,
    Subject,
    SubjectCounts,
)
from api.schemas.profiles import BirthDetails, BirthPlace
from content.i18n import format_date
from db import models as m
from db.repositories import (
    EventError,
    EventRepo,
    FeedbackRepo,
    HoroscopeRepo,
    PredictionRepo,
    SubjectRepo,
)
from horoscope.config import load_config
from horoscope.periods import IST, PeriodKind
from learning.config import training_eligible
from learning.shadow import ShadowScorer
from rules.findings import default_library

# Consent notice versions (text in content/i18n: consent.training.<key>).
CONSENT_TEXTS = {"2026-11-v1": "consent.training.v1"}


def today_ist(now: datetime | None = None) -> dt.date:
    return (now or datetime.now(UTC)).astimezone(IST).date()


def event_error(exc: EventError) -> ApiError:
    status = (
        409 if exc.code in ("duplicate_event", "feedback_not_due", "model_not_promotable") else 422
    )
    return ApiError(status, exc.code, exc.detail or None)


# ---------------------------------------------------------------- mapping


def event_out(e: m.LifeEvent) -> LifeEvent:
    return LifeEvent(
        id=e.id,
        profile_id=e.profile_id,
        type=e.type,
        date=e.event_date,
        date_precision=e.date_precision,
        note=e.note,
        source=e.source,
        verified=e.verified,
        created_at=e.created_at,
    )


def consent_out(u: m.User) -> Consent | None:
    if u.training_consent_version is None or u.training_consent_at is None:
        return None
    return Consent(
        training_consent=u.training_consent,
        consent_text_version=u.training_consent_version,
        updated_at=u.training_consent_at,
    )


def subject_out(repo: SubjectRepo, tp: m.TestProfile, bp: m.BirthProfile | None) -> Subject:
    counts = repo.counts(bp.id) if bp else {"events": 0, "predictions": 0, "feedback": 0}
    ok, reason = (
        training_eligible(
            rodden_rating=bp.rodden_rating,
            birth_time_source=bp.birth_time_source,
            time_accuracy=bp.time_accuracy,
            has_time=bp.birth_time is not None,
        )
        if bp
        else (False, "no_profile")
    )
    return Subject(
        test_profile_id=tp.id,
        profile_id=bp.id if bp else None,
        label=tp.label,
        created_by=tp.created_by,
        time_accuracy=bp.time_accuracy if bp else None,
        birth_time_source=bp.birth_time_source if bp else None,
        rodden_rating=bp.rodden_rating if bp else None,
        training_eligible=ok,
        eligibility_reason=reason,
        consent=consent_out(repo.owner(bp)) if bp else None,
        counts=SubjectCounts(**counts),
    )


def prediction_out(p: m.Prediction, outcome: str | None, today: dt.date) -> StoredPrediction:
    status = "answered" if outcome else ("pending" if p.window_end < today else "upcoming")
    return StoredPrediction(
        prediction_id=p.id,
        area=p.life_area,
        kind=p.kind,
        period=p.period,
        window_start=p.window_start,
        window_end=p.window_end,
        score=p.score,
        shadow=ShadowView(**p.shadow) if p.shadow else None,
        model_version=p.model_version,
        status=status,
        outcome=outcome,
    )


def pending_out(p: m.Prediction, lang: str) -> PendingFeedback:
    start = format_date(p.window_start, lang, "long")
    end = format_date(p.window_end, lang, "long")
    if p.source == "question":  # a question window (Stage 7A)
        topic = t(f"question.topic_lower.{p.topic}", lang)
        text = t("feedback.question.topic", lang, topic=topic, start=start, end=end)
    else:
        area = t(f"life_area_lower.{p.life_area}", lang)
        text = t(f"feedback.question.{p.kind or 'neutral'}", lang, area=area, start=start, end=end)
    return PendingFeedback(
        prediction_id=p.id,
        profile_id=p.profile_id,
        area=p.life_area,
        kind=p.kind,
        text=text,
        window_start=p.window_start,
        window_end=p.window_end,
    )


def model_out(row: m.ModelVersion) -> ModelSummary:
    return ModelSummary(
        id=row.id,
        name=row.name,
        status=row.status,
        promotable=row.promotable,
        snapshot_hash=row.snapshot_hash,
        mlflow_run_id=row.mlflow_run_id,
        metrics=row.metrics,
        created_at=row.created_at,
    )


def run_out(row: m.TrainingRun) -> RunSummary:
    rep = row.report or {}
    keep = ("people", "events", "feedback", "excluded", "recommendation", "promotable", "rows")
    return RunSummary(
        id=row.id,
        kind=row.kind,
        status=row.status,
        snapshot_hash=row.snapshot_hash,
        model_version=row.model_version,
        created_at=row.created_at,
        summary={k: rep[k] for k in keep if k in rep},
    )


def review_out(row: m.ReviewItem) -> ReviewItem:
    return ReviewItem(
        id=row.id,
        kind=row.kind,
        status=row.status,
        created_at=row.created_at,
        payload=row.payload,
    )


# ---------------------------------------------------------------- subjects


def subject_profile(session: Session, profile_id: uuid.UUID) -> m.BirthProfile:
    """A console/import subject's birth profile, or 404 (never an app user's)."""
    p = SubjectRepo(session).profile(profile_id)
    if p is None:
        raise ApiError(404, "not_found")
    return p


def birth_details(p: m.BirthProfile) -> BirthDetails:
    return BirthDetails(
        date=dt.date.fromisoformat(p.birth_date),
        time=dt.time.fromisoformat(p.birth_time) if p.birth_time else None,
        time_accuracy=p.time_accuracy,
        place=BirthPlace(
            geoname_id=p.place_id,
            name=p.place_name or "-",
            latitude=p.latitude,
            longitude=p.longitude,
            timezone=p.tz_name,
            region=p.region,
        ),
        utc_offset=p.utc_offset_override,
    )


def set_consent(
    session: Session, profile: m.BirthProfile, granted: bool, version: str, actor: str
) -> Consent:
    from db.repositories import AuditRepo, UserRepo

    if version not in CONSENT_TEXTS:
        raise ApiError(422, "unknown_consent_version", version)
    user = SubjectRepo(session).owner(profile)
    UserRepo(session).set_training_consent(user, granted, version)
    AuditRepo(session).record(
        actor, "consent.training", "user", str(user.id), {"granted": granted, "version": version}
    )
    out = consent_out(user)
    assert out is not None  # noqa: S101 (just set)
    return out


def generate_for_subject(
    session: Session,
    profile: m.BirthProfile,
    kind: PeriodKind,
    on: dt.date,
    lang: str,
    chart: Any = None,
) -> StoredHoroscope:
    """Personal horoscope for a profile; stores it and its predictions with
    live scores, factor contributions and the shadow model's scores.
    ``chart``: the profile's chart when already computed (app users' own
    chart settings); default: default settings (console subjects)."""
    from api.services import chart_or_error, check_date, live_weights
    from engine.models import ChartSettings
    from horoscope.service import personal_scored

    check_date(on, "body.date")
    if chart is None:
        chart = chart_or_error(birth_details(profile), ChartSettings(), "profile.birth")
    cfg, overrides = live_weights()
    h, ps = personal_scored(
        chart, kind, on, lang, horoscope_versions(), str(profile.id), cfg=cfg, overrides=overrides
    )
    used_cfg = cfg or load_config()
    base: dict[str, float] = {r.spec.id: r.spec.base_weight for r in default_library().rules}
    base.update({k: o.weight for k, o in (overrides or {}).items()})
    shadow = learning_state().shadow
    scorer = ShadowScorer(shadow, used_cfg, base) if shadow is not None else None
    HoroscopeRepo(session).save(h, profile_id=profile.id)
    scores: Mapping[str, tuple[int, Mapping[str, float]]] = {
        a: (r.score, r.contributions) for a, r in ps.areas.items()
    }
    new = PredictionRepo(session).save_from_horoscope(
        profile.id, h, scores=scores, shadow=scorer.record if scorer else None
    )
    today = today_ist()
    ids = {p.prediction_id for p in h.predictions}
    rows = [p for p in PredictionRepo(session).for_profile(profile.id) if p.id in ids]
    return StoredHoroscope(
        horoscope=h, stored=new, predictions=[prediction_out(p, None, today) for p in rows]
    )


def predictions_for(session: Session, profile: m.BirthProfile) -> list[StoredPrediction]:
    answered = {p.id: f.outcome for p, f in FeedbackRepo(session).for_profile(profile.id)}
    today = today_ist()
    return [
        prediction_out(p, answered.get(p.id), today)
        for p in PredictionRepo(session).for_profile(profile.id)
    ]


def add_events(
    session: Session, profile: m.BirthProfile, items: list[dict[str, Any]], batch: bool
) -> list[LifeEvent]:
    repo = EventRepo(session)
    try:
        rows = (
            repo.add_batch(profile, today_ist(), items)
            if batch
            else [repo.add(profile, today_ist(), **items[0])]
        )
    except EventError as exc:
        raise event_error(exc) from exc
    return [event_out(e) for e in rows]
