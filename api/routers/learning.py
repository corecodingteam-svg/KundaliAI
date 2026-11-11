"""Stage 7 endpoints.

* ``/v1/console/...`` (tester role, Test Console only): console subjects,
  life events (single + 3-5 onboarding batch), stored horoscopes and their
  predictions, check-ins, thumbs up/down, training consent, learning summary.
  The user-facing versions of these arrive in Stage 8.
* ``/v1/admin/...`` (admin role): learning.live flag, model registry
  (promote / retire), weekly report, review queue.
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Path, Query, Response, status

from api import learning_services as svc
from api.deps import DbSession, Lang, Role, build_meta, require_role
from api.i18n import t
from api.problems import ApiError
from api.schemas.account import (
    ConsentIn,
    FeedbackIn,
    LearningFlag,
    LearningFlagIn,
    LearningReport,
    LifeEventList,
    LifeEventPage,
    ModelPage,
    PendingFeedbackPage,
    Reaction,
    ReactionIn,
    ReviewDecisionIn,
    ReviewPage,
)
from api.schemas.account import Feedback as FeedbackOut
from api.schemas.learning import (
    ConsoleEventBatchIn,
    ConsoleEventIn,
    ConsoleHoroscopeIn,
    EventVerifyIn,
    LearningSummary,
    StoredPredictionPage,
    SubjectPage,
    SubjectTimeIn,
)
from api.schemas.responses import (
    ConsentResponse,
    FeedbackResponse,
    LearningFlagResponse,
    LearningReportResponse,
    LearningSummaryResponse,
    LifeEventListResponse,
    LifeEventPageResponse,
    LifeEventResponse,
    ModelPageResponse,
    ModelResponse,
    PendingFeedbackPageResponse,
    ReactionResponse,
    ReviewItemResponse,
    ReviewPageResponse,
    StoredHoroscopeResponse,
    StoredPredictionPageResponse,
    SubjectPageResponse,
    SubjectResponse,
)
from db.repositories import (
    LEARNING_LIVE_FLAG,
    EventError,
    EventRepo,
    FeedbackRepo,
    LearningRepo,
    PredictionRepo,
    ReactionRepo,
    SubjectRepo,
    TrainingRepo,
)
from learning.live import STATE_CACHE, WEIGHTS_MODEL

console = APIRouter(tags=["internal"], dependencies=[require_role(Role.TESTER)])
admin = APIRouter(tags=["admin"], dependencies=[require_role(Role.ADMIN)])

ProfileId = Annotated[UUID, Path(description="Birth profile id of a console subject")]
EventId = Annotated[UUID, Path(description="Life event id")]
ConsoleActor = "console"


# ---------------------------------------------------------------- subjects


@console.get("/v1/console/subjects", response_model=SubjectPageResponse)
def list_console_subjects(session: DbSession, lang: Lang) -> SubjectPageResponse:
    """Saved console test profiles with event/prediction/feedback counts,
    training eligibility and consent. Tester role."""
    repo = SubjectRepo(session)
    items = [svc.subject_out(repo, tp, bp) for tp, bp in repo.list()]
    return SubjectPageResponse(data=SubjectPage(items=items), meta=build_meta(lang))


@console.post(
    "/v1/console/subjects/{test_profile_id}",
    response_model=SubjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_console_subject(
    test_profile_id: Annotated[UUID, Path(description="Console test profile id")],
    body: SubjectTimeIn,
    session: DbSession,
    lang: Lang,
) -> SubjectResponse:
    """Create (or return) the birth profile behind a console test profile,
    so events, predictions and consent can be recorded. Idempotent.
    Tester role."""
    repo = SubjectRepo(session)
    bp = repo.ensure(test_profile_id)
    if bp is None:
        raise ApiError(404, "not_found")
    if body.birth_time_source is not None:
        bp.birth_time_source = body.birth_time_source
    if body.rodden_rating is not None:
        bp.rodden_rating = body.rodden_rating
    session.flush()
    tp = next(tp for tp, b in repo.list() if b is not None and b.id == bp.id)
    return SubjectResponse(data=svc.subject_out(repo, tp, bp), meta=build_meta(lang))


# ---------------------------------------------------------------- events


@console.get("/v1/console/profiles/{profile_id}/events", response_model=LifeEventPageResponse)
def list_console_events(
    profile_id: ProfileId, session: DbSession, lang: Lang
) -> LifeEventPageResponse:
    """Life events of a console subject. Tester role."""
    p = svc.subject_profile(session, profile_id)
    items = [svc.event_out(e) for e in EventRepo(session).list(p.id)]
    return LifeEventPageResponse(data=LifeEventPage(items=items), meta=build_meta(lang))


def _event_fields(e: ConsoleEventIn) -> dict[str, object]:
    return {
        "type": e.type.value,
        "event_date": e.date,
        "date_precision": e.date_precision,
        "note": e.note,
        "source": e.source.value,
        "verified": e.verified,
    }


@console.post(
    "/v1/console/profiles/{profile_id}/events",
    response_model=LifeEventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_console_event(
    profile_id: ProfileId, body: ConsoleEventIn, session: DbSession, lang: Lang
) -> LifeEventResponse:
    """Record one life event (month/year precision: stored as the first day).
    Rejects future dates, dates before birth and duplicates. Tester role."""
    p = svc.subject_profile(session, profile_id)
    (event,) = svc.add_events(session, p, [_event_fields(body)], batch=False)
    return LifeEventResponse(data=event, meta=build_meta(lang))


@console.post(
    "/v1/console/profiles/{profile_id}/events/batch",
    response_model=LifeEventListResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_console_event_batch(
    profile_id: ProfileId, body: ConsoleEventBatchIn, session: DbSession, lang: Lang
) -> LifeEventListResponse:
    """Onboarding: 3-5 past events, stored all or nothing. Tester role."""
    p = svc.subject_profile(session, profile_id)
    items = svc.add_events(session, p, [_event_fields(e) for e in body.events], batch=True)
    return LifeEventListResponse(data=LifeEventList(items=items), meta=build_meta(lang))


@console.patch(
    "/v1/console/profiles/{profile_id}/events/{event_id}", response_model=LifeEventResponse
)
def verify_console_event(
    profile_id: ProfileId, event_id: EventId, body: EventVerifyIn, session: DbSession, lang: Lang
) -> LifeEventResponse:
    """Reviewer sets or clears an event's verified flag (audited). Tester role."""
    p = svc.subject_profile(session, profile_id)
    event = EventRepo(session).set_verified(p.id, event_id, body.verified, ConsoleActor)
    if event is None:
        raise ApiError(404, "not_found")
    return LifeEventResponse(data=svc.event_out(event), meta=build_meta(lang))


@console.delete(
    "/v1/console/profiles/{profile_id}/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_console_event(profile_id: ProfileId, event_id: EventId, session: DbSession) -> Response:
    """Delete a life event. Tester role."""
    p = svc.subject_profile(session, profile_id)
    if not EventRepo(session).delete(p.id, event_id):
        raise ApiError(404, "not_found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------- consent


@console.get("/v1/console/profiles/{profile_id}/consent", response_model=ConsentResponse)
def get_console_consent(profile_id: ProfileId, session: DbSession, lang: Lang) -> ConsentResponse:
    """Training consent of a console subject (404 until it has been set). Tester role."""
    p = svc.subject_profile(session, profile_id)
    c = svc.consent_out(SubjectRepo(session).owner(p))
    if c is None:
        raise ApiError(404, "not_found")
    return ConsentResponse(data=c, meta=build_meta(lang))


@console.put("/v1/console/profiles/{profile_id}/consent", response_model=ConsentResponse)
def set_console_consent(
    profile_id: ProfileId, body: ConsentIn, session: DbSession, lang: Lang
) -> ConsentResponse:
    """Grant or withdraw training consent (timestamp + consent-text version,
    audited). A withdrawal excludes the subject from the next and every
    later training run. Tester role."""
    p = svc.subject_profile(session, profile_id)
    c = svc.set_consent(session, p, body.training_consent, body.consent_text_version, ConsoleActor)
    return ConsentResponse(data=c, meta=build_meta(lang))


# ---------------------------------------------------------------- horoscopes, check-ins


@console.post(
    "/v1/console/profiles/{profile_id}/horoscope",
    response_model=StoredHoroscopeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_console_horoscope(
    profile_id: ProfileId, body: ConsoleHoroscopeIn, session: DbSession, lang: Lang
) -> StoredHoroscopeResponse:
    """Generate and store a personal horoscope; its predictions are stored
    with the live score, factor contributions and the shadow model's score.
    Idempotent per period and versions. Tester role."""
    p = svc.subject_profile(session, profile_id)
    out = svc.generate_for_subject(session, p, body.period.value, body.date, lang)
    return StoredHoroscopeResponse(data=out, meta=build_meta(lang))


@console.get(
    "/v1/console/profiles/{profile_id}/predictions", response_model=StoredPredictionPageResponse
)
def list_console_predictions(
    profile_id: ProfileId, session: DbSession, lang: Lang
) -> StoredPredictionPageResponse:
    """Stored predictions with live and shadow scores, status (upcoming /
    pending / answered) and answer. Tester role."""
    p = svc.subject_profile(session, profile_id)
    items = svc.predictions_for(session, p)
    return StoredPredictionPageResponse(
        data=StoredPredictionPage(items=items), meta=build_meta(lang)
    )


@console.get(
    "/v1/console/profiles/{profile_id}/feedback/pending",
    response_model=PendingFeedbackPageResponse,
)
def list_console_pending_feedback(
    profile_id: ProfileId, session: DbSession, lang: Lang
) -> PendingFeedbackPageResponse:
    """Predictions whose window has ended and that have no answer yet. Tester role."""
    p = svc.subject_profile(session, profile_id)
    rows = FeedbackRepo(session).pending([p.id], svc.today_ist())
    items = [svc.pending_out(r, lang) for r in rows]
    return PendingFeedbackPageResponse(data=PendingFeedbackPage(items=items), meta=build_meta(lang))


@console.post(
    "/v1/console/predictions/{prediction_id}/feedback",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_console_feedback(
    prediction_id: Annotated[UUID, Path(description="Stored prediction id")],
    body: FeedbackIn,
    session: DbSession,
    lang: Lang,
) -> FeedbackResponse:
    """Check-in for a console subject's prediction: happened / partly /
    did_not_happen / not_sure. Allowed once the window has ended (409
    ``feedback_not_due`` before); answering again revises it. Tester role."""
    pred = PredictionRepo(session).get(prediction_id)
    if pred is None:
        raise ApiError(404, "not_found")
    p = svc.subject_profile(session, pred.profile_id)
    user = SubjectRepo(session).owner(p)
    try:
        row = FeedbackRepo(session).submit(
            pred, user.id, body.outcome, body.comment, svc.today_ist()
        )
    except EventError as exc:
        raise svc.event_error(exc) from exc
    out = FeedbackOut(
        prediction_id=pred.id,
        outcome=row.outcome,
        comment=row.comment,
        recorded_at=row.updated_at,
    )
    return FeedbackResponse(data=out, meta=build_meta(lang))


@console.post(
    "/v1/console/profiles/{profile_id}/reactions",
    response_model=ReactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_console_reaction(
    profile_id: ProfileId, body: ReactionIn, session: DbSession, lang: Lang
) -> ReactionResponse:
    """Thumbs up/down on a horoscope, recorded for the subject's user.
    Engagement only: stored apart from check-ins and never used as an
    accuracy label. Tester role."""
    p = svc.subject_profile(session, profile_id)
    if (body.scope == "sign") != (body.moon_sign is not None) or (
        body.scope == "profile" and body.profile_id is None
    ):
        raise ApiError(
            422, "validation_error", "scope=sign needs moon_sign; profile needs profile_id"
        )
    if body.scope == "profile" and body.profile_id != p.id:
        raise ApiError(404, "not_found")
    row = ReactionRepo(session).set(
        SubjectRepo(session).owner(p).id,
        scope=body.scope,
        sign=body.moon_sign,
        profile_id=body.profile_id,
        period=body.period,
        start=body.start_date,
        reaction=body.reaction,
    )
    out = Reaction(**body.model_dump(), recorded_at=row.updated_at)
    return ReactionResponse(data=out, meta=build_meta(lang))


@console.get("/v1/console/learning", response_model=LearningSummaryResponse)
def get_console_learning(session: DbSession, lang: Lang) -> LearningSummaryResponse:
    """Learning state for the console: flag, model in force, shadow model,
    registry, recent runs, data volume, reaction counts. Read-only. Tester role."""
    repo = LearningRepo(session)
    STATE_CACHE.invalidate()
    from api.deps import learning_state

    state = learning_state()
    shadow = repo.latest("shadow", WEIGHTS_MODEL)
    out = LearningSummary(
        live=repo.learning_live(),
        model_version=state.model_version,
        shadow_model_version=shadow.id if shadow else None,
        models=[svc.model_out(r) for r in repo.models(20)],
        runs=[svc.run_out(r) for r in repo.runs(10)],
        data_volume=TrainingRepo(session).counts(),
        reactions=ReactionRepo(session).counts(),
    )
    return LearningSummaryResponse(data=out, meta=build_meta(lang))


# ---------------------------------------------------------------- admin


def _flag_out(repo: LearningRepo) -> LearningFlag:
    from datetime import UTC, datetime

    row = repo.flag(LEARNING_LIVE_FLAG)
    live_model = repo.latest("live", WEIGHTS_MODEL)
    on = bool(row and row.value.get("live"))
    return LearningFlag(
        live=on,
        model_version=live_model.id if on and live_model else "none",
        updated_at=row.updated_at if row else datetime(1970, 1, 1, tzinfo=UTC),
    )


@admin.get("/v1/admin/learning", response_model=LearningFlagResponse)
def admin_get_learning_flag(session: DbSession, lang: Lang) -> LearningFlagResponse:
    """Whether the promoted ML model drives live results."""
    return LearningFlagResponse(data=_flag_out(LearningRepo(session)), meta=build_meta(lang))


@admin.put("/v1/admin/learning", response_model=LearningFlagResponse)
def admin_set_learning_flag(
    body: LearningFlagIn, session: DbSession, lang: Lang
) -> LearningFlagResponse:
    """Switch learning.live on or off (audited). Turning it on needs a
    promoted (status live) weights model: 409 ``no_live_model`` otherwise.
    Live responses then use its weights and report its id as model_version."""
    repo = LearningRepo(session)
    if body.live and repo.latest("live", WEIGHTS_MODEL) is None:
        raise ApiError(409, "no_live_model")
    repo.set_flag(LEARNING_LIVE_FLAG, {"live": body.live}, "admin")
    session.commit()  # before the cache is refreshed (build_meta reads the new state)
    STATE_CACHE.invalidate()
    return LearningFlagResponse(data=_flag_out(repo), meta=build_meta(lang))


@admin.get("/v1/admin/models", response_model=ModelPageResponse)
def admin_list_models(
    session: DbSession, lang: Lang, limit: Annotated[int, Query(ge=1, le=100)] = 50
) -> ModelPageResponse:
    """Model registry (shadow / live / retired), newest first."""
    items = [svc.model_out(r) for r in LearningRepo(session).models(limit)]
    return ModelPageResponse(data=ModelPage(items=items), meta=build_meta(lang))


ModelId = Annotated[str, Path(pattern=r"^[a-z0-9_.:-]+$", description="Model version id")]


@admin.post("/v1/admin/models/{model_id}/promote", response_model=ModelResponse)
def admin_promote_model(model_id: ModelId, session: DbSession, lang: Lang) -> ModelResponse:
    """Make a promotable model live (the previous live model is retired).
    409 ``model_not_promotable`` unless it beat both baselines."""
    repo = LearningRepo(session)
    try:
        row = repo.promote(model_id, "admin")
    except KeyError as exc:
        raise ApiError(404, "not_found") from exc
    except EventError as exc:
        raise svc.event_error(exc) from exc
    session.commit()
    STATE_CACHE.invalidate()
    return ModelResponse(data=svc.model_out(row), meta=build_meta(lang))


@admin.post("/v1/admin/models/{model_id}/retire", response_model=ModelResponse)
def admin_retire_model(model_id: ModelId, session: DbSession, lang: Lang) -> ModelResponse:
    """Retire a model (a retired live model stops driving results at once)."""
    try:
        row = LearningRepo(session).retire(model_id, "admin")
    except KeyError as exc:
        raise ApiError(404, "not_found") from exc
    session.commit()
    STATE_CACHE.invalidate()
    return ModelResponse(data=svc.model_out(row), meta=build_meta(lang))


@admin.get("/v1/admin/reports/learning", response_model=LearningReportResponse)
def admin_get_learning_report(session: DbSession, lang: Lang) -> LearningReportResponse:
    """Latest weekly retraining report vs baselines (404 before the first run)."""
    run = LearningRepo(session).latest_run("retrain")
    if run is None:
        raise ApiError(404, "not_found")
    rep = run.report
    out = LearningReport(
        generated_at=run.finished_at or run.created_at,
        model_version=run.model_version or "none",
        data_volume={k: int(v) for k, v in rep.get("data_volume", {}).items()},
        metrics={k: float(v) for k, v in rep.get("metrics", {}).items()},
        baselines={k: float(v) for k, v in rep.get("baselines", {}).items()},
        recommendation=t(
            f"learning.recommendation.{rep.get('recommendation', 'keep_shadow')}", lang
        ),
        promotable=bool(rep.get("promotable")),
        details=rep,
    )
    return LearningReportResponse(data=out, meta=build_meta(lang))


@admin.get("/v1/admin/review-queue", response_model=ReviewPageResponse)
def admin_list_review_queue(
    session: DbSession,
    lang: Lang,
    status_: Annotated[
        str | None, Query(alias="status", pattern=r"^(pending|approved|rejected)$")
    ] = "pending",
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> ReviewPageResponse:
    """Items awaiting astrologer review (interpretations, event labels, rule
    candidates from rule discovery)."""
    items = [svc.review_out(r) for r in LearningRepo(session).queue(status_, limit)]
    return ReviewPageResponse(data=ReviewPage(items=items), meta=build_meta(lang))


@admin.post("/v1/admin/review-queue/{item_id}/decision", response_model=ReviewItemResponse)
def admin_decide_review_item(
    item_id: Annotated[UUID, Path(description="Review item id")],
    body: ReviewDecisionIn,
    session: DbSession,
    lang: Lang,
) -> ReviewItemResponse:
    """Approve or reject a review item (audited). Approving a rule candidate
    never adds a rule by itself."""
    try:
        row = LearningRepo(session).decide(item_id, body.decision, "admin", body.note)
    except KeyError as exc:
        raise ApiError(404, "not_found") from exc
    return ReviewItemResponse(data=svc.review_out(row), meta=build_meta(lang))
