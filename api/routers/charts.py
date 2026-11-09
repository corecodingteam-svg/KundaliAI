"""Internal preview endpoints for the Test & Validation Console (tester role)."""

from datetime import UTC, date, datetime

from fastapi import APIRouter

from api.deps import Lang, Role, build_meta, not_implemented, require_role
from api.problems import ApiError
from api.schemas.common import FieldError
from api.schemas.insights import QuestionPreviewIn
from api.schemas.profiles import ChartPreview, ChartPreviewIn, CurrentDasha, DashaBlock
from api.schemas.responses import ChartPreviewResponse, QuestionPreviewResponse
from engine.chart import build_chart
from engine.dasha import vimshottari, yogini
from engine.ephemeris import EphemerisError
from engine.models import DashaPeriod, DashaSystem
from engine.vargas import all_vargas, vargottama_bodies

router = APIRouter(tags=["internal"])

MIN_DATE, MAX_DATE = date(1800, 1, 2), date(2399, 12, 30)


def _current(system: DashaSystem, at: datetime, periods: tuple[DashaPeriod, ...]) -> CurrentDasha:
    return CurrentDasha(system=system, at=at, periods=list(periods))


@router.post(
    "/v1/charts/preview",
    response_model=ChartPreviewResponse,
    dependencies=[require_role(Role.TESTER)],
)
def preview_chart(body: ChartPreviewIn, lang: Lang) -> ChartPreviewResponse:
    """Birth details in → D1 chart, all 16 vargas and current Vimshottari/Yogini
    dashas out. **Nothing is stored.** Tester/admin role only."""
    if not MIN_DATE <= body.birth.date <= MAX_DATE:
        raise ApiError(
            422,
            "birth_outside_range",
            errors=[FieldError(loc="body.birth.date", msg="must be 1800-01-02 .. 2399-12-30")],
        )
    try:
        chart = build_chart(body.birth.to_engine(), body.settings)
    except ValueError as exc:  # unknown time zone
        raise ApiError(
            422,
            "validation_error",
            errors=[FieldError(loc="body.birth.place.timezone", msg=str(exc))],
        ) from exc
    except EphemerisError as exc:
        raise ApiError(503, "ephemeris_unavailable") from exc

    at = body.at or datetime.now(UTC)
    vim = vimshottari.vimshottari(chart, body.dasha_settings)
    yog = yogini.yogini(chart, body.dasha_settings)
    try:
        vim_now = vimshottari.current_periods(vim, at)
        yog_now = yogini.current_periods(yog, at)
    except ValueError:  # 'at' before birth's first period or beyond 120 years
        vim_now, yog_now = (), ()

    preview = ChartPreview(
        chart=chart,
        vargas=list(all_vargas(chart, body.varga_methods)),
        vargottama=list(vargottama_bodies(chart)),
        dasha=DashaBlock(
            vimshottari_current=_current(DashaSystem.VIMSHOTTARI, at, vim_now),
            yogini_current=_current(DashaSystem.YOGINI, at, yog_now),
            vimshottari_mahadashas=list(vim.periods),
            balance_at_birth_years=vim.balance_years,
        ),
    )
    return ChartPreviewResponse(data=preview, meta=build_meta(lang))


@router.post(
    "/v1/questions/preview",
    response_model=QuestionPreviewResponse,
    dependencies=[require_role(Role.TESTER)],
)
def preview_question(body: QuestionPreviewIn, lang: Lang) -> QuestionPreviewResponse:
    """Ask a timing question about an unsaved chart, with 'show working'.
    Tester/admin role only. **Draft** (Stage 7A)."""
    raise not_implemented("Stage 7A")
