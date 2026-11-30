"""Stage 7A console endpoints (tester role, Test Console only): questions
for console subjects (stored as predictions) and backtests. The user-facing
``/v1/profiles/{id}/questions`` endpoints went live with account sign-in in
Stage 8 and use the same services."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Path, Query, status

from api import question_services as qs
from api.deps import DbSession, Lang, Role, build_meta, require_role
from api.problems import ApiError
from api.schemas.insights import ConsoleQuestionIn, QuestionPage
from api.schemas.questions import BacktestRunIn, BacktestRunPage, ValidationIn
from api.schemas.responses import (
    BacktestRunPageResponse,
    BacktestRunResponse,
    QuestionAnswerResponse,
    QuestionPageResponse,
    ValidationPageResponse,
    ValidationResponse,
)
from db.repositories import BacktestRepo

router = APIRouter(tags=["internal"], dependencies=[require_role(Role.TESTER)])

ProfileId = Annotated[UUID, Path(description="Birth profile id of a console subject")]


@router.post(
    "/v1/console/profiles/{profile_id}/questions",
    response_model=QuestionAnswerResponse,
    status_code=status.HTTP_201_CREATED,
)
def ask_console_question(
    profile_id: ProfileId, body: ConsoleQuestionIn, session: DbSession, lang: Lang
) -> QuestionAnswerResponse:
    """Ask a question for a console subject. The answer and one prediction
    per window are stored (idempotent for the same question, as-of date and
    versions), so check-ins can follow when the windows pass. Tester role."""
    p = qs.subject_profile(session, profile_id)
    a, _ = qs.ask_for_subject(session, p, body, lang)
    return QuestionAnswerResponse(data=a, meta=build_meta(lang))


@router.get("/v1/console/profiles/{profile_id}/questions", response_model=QuestionPageResponse)
def list_console_questions(
    profile_id: ProfileId, session: DbSession, lang: Lang
) -> QuestionPageResponse:
    """A console subject's stored questions, newest first. Tester role."""
    p = qs.subject_profile(session, profile_id)
    return QuestionPageResponse(
        data=QuestionPage(items=qs.questions_for(session, p)), meta=build_meta(lang)
    )


@router.post(
    "/v1/console/profiles/{profile_id}/validations",
    response_model=ValidationResponse,
    status_code=status.HTTP_201_CREATED,
)
def validate_console_past_event(
    profile_id: ProfileId, body: ValidationIn, session: DbSession, lang: Lang
) -> ValidationResponse:
    """Blind check on a past event ("When did I get married?"). The event is
    recorded as a life event; the engine predicts as of 2 or 5 years before
    it from the birth chart only (the real date is never an input) and the
    real month is scored: rank, inside window #1-3, months away, and the
    chance random windows of the same length would hit. Stored as a
    single-case backtest with its birth-time quality group. Tester role."""
    p = qs.subject_profile(session, profile_id)
    out = qs.validate_past(session, p, body, lang, qs.CONSOLE_ACTOR)
    return ValidationResponse(data=out, meta=build_meta(lang))


@router.get("/v1/console/profiles/{profile_id}/validations", response_model=ValidationPageResponse)
def list_console_validations(
    profile_id: ProfileId, session: DbSession, lang: Lang
) -> ValidationPageResponse:
    """A console subject's past-event validations, newest first, with the
    number inside the top-3 windows. Tester role."""
    p = qs.subject_profile(session, profile_id)
    return ValidationPageResponse(data=qs.validations_for(session, p), meta=build_meta(lang))


@router.post(
    "/v1/console/backtests",
    response_model=BacktestRunResponse,
    status_code=status.HTTP_201_CREATED,
)
def run_console_backtest(
    body: BacktestRunIn, session: DbSession, lang: Lang
) -> BacktestRunResponse:
    """Backtest the timing engine on verified past events of consented
    people: rank of the real event month, top-1/top-3 hits and distance,
    against random and age-based windows, with 95% intervals. Results with
    fewer than 30 events are flagged not reliable. Tester role."""
    run = qs.run_backtest(session, body, qs.CONSOLE_ACTOR)
    rows = BacktestRepo(session).results(run.id)
    return BacktestRunResponse(data=qs.run_out(run, rows), meta=build_meta(lang))


@router.get("/v1/console/backtests", response_model=BacktestRunPageResponse)
def list_console_backtests(
    session: DbSession, lang: Lang, limit: Annotated[int, Query(ge=1, le=50)] = 20
) -> BacktestRunPageResponse:
    """Recent backtest runs with their summaries (no per-event rows). Tester role."""
    items = [qs.run_out(r) for r in BacktestRepo(session).runs(limit)]
    return BacktestRunPageResponse(data=BacktestRunPage(items=items), meta=build_meta(lang))


@router.get("/v1/console/backtests/{run_id}", response_model=BacktestRunResponse)
def get_console_backtest(
    run_id: Annotated[UUID, Path(description="Backtest run id")], session: DbSession, lang: Lang
) -> BacktestRunResponse:
    """One backtest run with its per-event rows. Tester role."""
    repo = BacktestRepo(session)
    run = next((r for r in repo.runs(1000) if r.id == run_id), None)
    if run is None:
        raise ApiError(404, "not_found")
    return BacktestRunResponse(data=qs.run_out(run, repo.results(run.id)), meta=build_meta(lang))
