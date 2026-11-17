"""Internal preview endpoints for the Test & Validation Console (tester role)."""

from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import APIRouter, Path, Query, Response

from api import question_services
from api.deps import Lang, Role, build_meta, require_role, version_headers
from api.schemas.insights import (
    HoroscopePeriod,
    HoroscopePreviewIn,
    MatchingPreviewIn,
    QuestionPreviewIn,
    SignKey,
)
from api.schemas.profiles import ChartImagePreviewIn, ChartPreviewIn
from api.schemas.responses import (
    BirthReportResponse,
    ChartPreviewResponse,
    HoroscopeResponse,
    MatchingResponse,
    QuestionPreviewResponse,
)
from api.services import (
    chart_image_preview,
    chart_preview,
    check_date,
    generic_horoscope_preview,
    matching_preview,
    personal_horoscope_preview,
    report_preview,
)
from horoscope.periods import IST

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
    "/v1/charts/preview/report",
    response_model=BirthReportResponse,
    dependencies=[require_role(Role.TESTER)],
)
def preview_birth_report(body: ChartPreviewIn, lang: Lang) -> BirthReportResponse:
    """The birth-chart report (doshas, yogas, Sade Sati, key events) for
    birth details, as of ``at`` (default now). **Nothing is stored.**
    Tester/admin role only."""
    at = body.at or datetime.now(UTC)
    return BirthReportResponse(data=report_preview(body, at, lang), meta=build_meta(lang))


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
    """Ask a question about unsaved birth details (free text in English or
    Hindi, or a chosen topic): detected topic and type, top 3 windows with
    confidence labels and reasons, delaying factors, the monthly score
    series and, with ``working``, the significators, dasha periods,
    double-transit months and factor contributions. Sensitive questions are
    refused. Timings come only from engine calculations. **Nothing is
    stored.** Tester/admin role only."""
    return QuestionPreviewResponse(
        data=question_services.preview(body, lang), meta=build_meta(lang)
    )


@router.get(
    "/v1/horoscope/{moon_sign}/preview",
    response_model=HoroscopeResponse,
    dependencies=[require_role(Role.TESTER)],
)
def preview_generic_horoscope(
    moon_sign: Annotated[SignKey, Path(description="Moon sign (rashi)")],
    lang: Lang,
    period: Annotated[HoroscopePeriod, Query()] = HoroscopePeriod.DAILY,
    date: Annotated[
        date | None, Query(description="Any date in the period; default today (IST)")
    ] = None,
) -> HoroscopeResponse:
    """Generic horoscope computed fresh (not from the cache), for review in
    the Test Console. **Nothing is stored.** Tester/admin role only."""
    on = date or datetime.now(UTC).astimezone(IST).date()
    check_date(on, "query.date")
    sign = list(SignKey).index(moon_sign) + 1
    h = generic_horoscope_preview(sign, period.value, on, lang)
    return HoroscopeResponse(data=h, meta=build_meta(lang))


@router.post(
    "/v1/horoscope/preview",
    response_model=HoroscopeResponse,
    dependencies=[require_role(Role.TESTER)],
)
def preview_personal_horoscope(body: HoroscopePreviewIn, lang: Lang) -> HoroscopeResponse:
    """Personal horoscope for unsaved birth details (dasha, transits from
    Moon and Lagna, Ashtakavarga, active yogas; yearly = Varshphal-lite).
    **Nothing is stored.** Tester/admin role only."""
    return HoroscopeResponse(data=personal_horoscope_preview(body, lang), meta=build_meta(lang))


@router.post(
    "/v1/charts/preview/image",
    response_class=Response,
    dependencies=[require_role(Role.TESTER)],
    responses={
        200: {
            "description": "Chart image",  # i18n: ignore (OpenAPI doc)
            "content": {
                "image/svg+xml": {"schema": {"type": "string"}},
                "image/png": {"schema": {"type": "string", "format": "binary"}},
            },
        }
    },
)
def preview_chart_image(body: ChartImagePreviewIn, lang: Lang) -> Response:
    """Production chart image (North/South Indian, any varga, light/dark,
    labels in the request language) for unsaved birth details. PNG needs
    the Cairo library (503 ``png_unavailable`` without it). **Nothing is
    stored.** Tester/admin role only."""
    content, media = chart_image_preview(body, lang)
    return Response(content=content, media_type=media, headers=version_headers(lang))
