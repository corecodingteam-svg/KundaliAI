"""Internal preview endpoints for the Test & Validation Console (tester role)."""

from datetime import UTC, datetime

from fastapi import APIRouter

from api.deps import Lang, Role, build_meta, not_implemented, require_role
from api.schemas.insights import MatchingPreviewIn, QuestionPreviewIn
from api.schemas.profiles import ChartPreviewIn
from api.schemas.responses import (
    ChartPreviewResponse,
    MatchingResponse,
    QuestionPreviewResponse,
)
from api.services import chart_preview, matching_preview

router = APIRouter(tags=["internal"])


@router.post(
    "/v1/charts/preview",
    response_model=ChartPreviewResponse,
    dependencies=[require_role(Role.TESTER)],
)
def preview_chart(body: ChartPreviewIn, lang: Lang) -> ChartPreviewResponse:
    """Birth details in → D1 chart, all 16 vargas, current Vimshottari/Yogini
    dashas, panchang at birth, transits (Sade Sati/Dhaiya) at ``at`` and
    Ashtakavarga out. **Nothing is stored.** Tester/admin role only."""
    at = body.at or datetime.now(UTC)
    return ChartPreviewResponse(data=chart_preview(body, at, lang), meta=build_meta(lang))


@router.post(
    "/v1/matching/preview",
    response_model=MatchingResponse,
    dependencies=[require_role(Role.TESTER)],
)
def preview_matching(body: MatchingPreviewIn, lang: Lang) -> MatchingResponse:
    """Ashtakoota Guna Milan (36 points) and Manglik check for two unsaved
    births. **Nothing is stored.** Tester/admin role only."""
    return MatchingResponse(data=matching_preview(body, lang), meta=build_meta(lang))


@router.post(
    "/v1/questions/preview",
    response_model=QuestionPreviewResponse,
    dependencies=[require_role(Role.TESTER)],
)
def preview_question(body: QuestionPreviewIn, lang: Lang) -> QuestionPreviewResponse:
    """Ask a timing question about an unsaved chart, with 'show working'.
    Tester/admin role only. **Draft** (Stage 7A)."""
    raise not_implemented("Stage 7A")
