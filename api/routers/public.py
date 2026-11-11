"""Generic horoscope by Moon sign, panchang and matching (Stage 8)."""

from datetime import UTC, date, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Path, Query, Request, Response

from api import user_services as svc
from api.deps import CurrentUser, DbSession, Heavy, Lang, build_meta
from api.pagination import conditional
from api.schemas.insights import HoroscopePeriod, MatchingIn, SignKey
from api.schemas.responses import HoroscopeResponse, MatchingResponse, PanchangResponse
from api.services import check_date, generic_horoscope_served
from horoscope.periods import IST
from horoscope.service import HoroscopeCache

router = APIRouter()
SIGN_NUMBER = {s: i for i, s in enumerate(SignKey, start=1)}


@router.get("/v1/horoscope/{moon_sign}", response_model=HoroscopeResponse, tags=["horoscope"])
def get_generic_horoscope(
    moon_sign: Annotated[SignKey, Path(description="Moon sign (rashi)")],
    lang: Lang,
    request: Request,
    response: Response,
    period: Annotated[HoroscopePeriod, Query()] = HoroscopePeriod.DAILY,
    date: Annotated[date | None, Query(description="Any date in the period; default today")] = None,
) -> HoroscopeResponse:
    """Generic horoscope by Moon sign (Chandra Lagna, transits only).
    Pre-generated nightly by Celery Beat and served from the cache; computed
    on demand for other dates. Public and CDN-cacheable until the period
    ends (ETag for revalidation)."""
    now = datetime.now(UTC)
    on = date or now.astimezone(IST).date()
    check_date(on, "query.date")
    h = generic_horoscope_served(SIGN_NUMBER[moon_sign], period.value, on, lang, now)
    out = HoroscopeResponse(data=h, meta=build_meta(lang))
    ttl = HoroscopeCache.ttl(h.end, now, timedelta(0))
    conditional(request, response, out, max_age=ttl, public=True)
    return out


@router.get("/v1/panchang", response_model=PanchangResponse, tags=["panchang"])
def get_panchang(
    lang: Lang,
    request: Request,
    response: Response,
    date: Annotated[date | None, Query(description="Default: today at the place")] = None,
    lat: Annotated[float | None, Query(ge=-90, le=90)] = None,
    lng: Annotated[float | None, Query(ge=-180, le=180)] = None,
    place_id: Annotated[
        int | None,
        Query(ge=1, description="GeoNames id (from /v1/places/search) instead of lat/lng"),
    ] = None,
) -> PanchangResponse:
    """Daily panchang for a place (lat/lng or place_id): tithi, vara,
    nakshatra, yoga, karana with times, sunrise/sunset, moonrise/moonset,
    Rahu Kaal, Yamaganda, Gulika, Abhijit and Brahma muhurat. Public.
    Coordinates are not logged."""
    p = svc.panchang_for(date, lat, lng, place_id, datetime.now(UTC))
    out = PanchangResponse(data=p, meta=build_meta(lang))
    conditional(request, response, out, max_age=3600, public=True)
    return out


@router.post(
    "/v1/matching", response_model=MatchingResponse, tags=["matching"], dependencies=[Heavy]
)
def match_profiles(
    body: MatchingIn, session: DbSession, user: CurrentUser, lang: Lang
) -> MatchingResponse:
    """Ashtakoota Guna Milan (36 points, with the standard exceptions) and
    the Manglik check for two of your profiles, with text in the request
    language and the guidance disclaimer."""
    return MatchingResponse(data=svc.matching(session, user, body, lang), meta=build_meta(lang))
