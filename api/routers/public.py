"""Generic horoscope, panchang and matching. **Draft** (Stages 3 and 6)."""

from datetime import UTC, date, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Path, Query, Response

from api.deps import Lang, build_meta, not_implemented
from api.schemas.insights import HoroscopePeriod, MatchingIn, SignKey
from api.schemas.responses import HoroscopeResponse, MatchingResponse, PanchangResponse
from api.services import generic_horoscope_served
from horoscope.periods import IST
from horoscope.service import HoroscopeCache

router = APIRouter()
SIGN_NUMBER = {s: i for i, s in enumerate(SignKey, start=1)}


@router.get("/v1/horoscope/{moon_sign}", response_model=HoroscopeResponse, tags=["horoscope"])
def get_generic_horoscope(
    moon_sign: Annotated[SignKey, Path(description="Moon sign (rashi)")],
    lang: Lang,
    response: Response,
    period: Annotated[HoroscopePeriod, Query()] = HoroscopePeriod.DAILY,
    date: Annotated[date | None, Query(description="Any date in the period; default today")] = None,
) -> HoroscopeResponse:
    """Generic horoscope by Moon sign (Chandra Lagna, transits only).
    Pre-generated nightly by Celery Beat and served from the cache; computed
    on demand for other dates. CDN-cacheable until the period ends."""
    now = datetime.now(UTC)
    on = date or now.astimezone(IST).date()
    h = generic_horoscope_served(SIGN_NUMBER[moon_sign], period.value, on, lang, now)
    response.headers["Cache-Control"] = (
        f"public, max-age={HoroscopeCache.ttl(h.end, now, timedelta(0))}"  # i18n: ignore (HTTP header)
    )
    return HoroscopeResponse(data=h, meta=build_meta(lang))


@router.get("/v1/panchang", response_model=PanchangResponse, tags=["panchang"])
def get_panchang(
    lang: Lang,
    date: Annotated[date | None, Query(description="Default: today at the place")] = None,
    lat: Annotated[float | None, Query(ge=-90, le=90)] = None,
    lng: Annotated[float | None, Query(ge=-180, le=180)] = None,
    place_id: Annotated[int | None, Query(description="GeoNames id instead of lat/lng")] = None,
) -> PanchangResponse:
    """Daily panchang for a place (lat/lng or place_id)."""
    raise not_implemented("Stage 3")


@router.post("/v1/matching", response_model=MatchingResponse, tags=["matching"])
def match_profiles(body: MatchingIn, lang: Lang) -> MatchingResponse:
    """Ashtakoota Guna Milan (36 points) and Manglik check for two profiles."""
    raise not_implemented("Stage 3")
