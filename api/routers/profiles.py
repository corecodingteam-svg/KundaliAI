"""Profile-scoped endpoints. **Draft**: contract only (database lands in Stage 4)."""

from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Path, Query, Response, status

from api.deps import Lang, not_implemented
from api.schemas.account import LifeEventBatchIn, LifeEventIn
from api.schemas.insights import HoroscopePeriod, QuestionIn
from api.schemas.profiles import ProfileIn
from api.schemas.responses import (
    AshtakavargaResponse,
    ChartResponse,
    CurrentDashaResponse,
    DashaTimelineResponse,
    DoshaListResponse,
    FindingsResponse,
    HoroscopeResponse,
    LifeEventListResponse,
    LifeEventPageResponse,
    LifeEventResponse,
    ProfilePageResponse,
    ProfileResponse,
    QuestionAnswerResponse,
    QuestionPageResponse,
    TransitsResponse,
    VargaChartResponse,
    YogaListResponse,
)
from engine.models import Ayanamsa, DashaSystem, HouseSystem

router = APIRouter()

ProfileId = Annotated[UUID, Path(description="Profile id")]
Cursor = Annotated[str | None, Query(description="Cursor from the previous page")]
Limit = Annotated[int, Query(ge=1, le=100)]
VARGA_PATTERN = r"^D(1|2|3|4|7|9|10|12|16|20|24|27|30|40|45|60)$"
Varga = Annotated[str, Path(pattern=VARGA_PATTERN, description="Division, e.g. D9")]

# ---------------------------------------------------------------- profiles


@router.post(
    "/v1/profiles",
    response_model=ProfileResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["profiles"],
)
def create_profile(body: ProfileIn, lang: Lang) -> ProfileResponse:
    """Create a birth profile (self or family; max 20 per user)."""
    raise not_implemented("Stage 4")


@router.get("/v1/profiles", response_model=ProfilePageResponse, tags=["profiles"])
def list_profiles(lang: Lang, cursor: Cursor = None, limit: Limit = 20) -> ProfilePageResponse:
    """The caller's profiles."""
    raise not_implemented("Stage 4")


@router.get("/v1/profiles/{profile_id}", response_model=ProfileResponse, tags=["profiles"])
def get_profile(profile_id: ProfileId, lang: Lang) -> ProfileResponse:
    """One profile."""
    raise not_implemented("Stage 4")


@router.put("/v1/profiles/{profile_id}", response_model=ProfileResponse, tags=["profiles"])
def update_profile(profile_id: ProfileId, body: ProfileIn, lang: Lang) -> ProfileResponse:
    """Replace a profile. Cached charts and horoscopes for it are invalidated."""
    raise not_implemented("Stage 4")


@router.delete(
    "/v1/profiles/{profile_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    tags=["profiles"],
)
def delete_profile(profile_id: ProfileId) -> Response:
    """Delete a profile and everything derived from it."""
    raise not_implemented("Stage 4")


# ---------------------------------------------------------------- charts


@router.get("/v1/profiles/{profile_id}/kundali", response_model=ChartResponse, tags=["charts"])
def get_kundali(
    profile_id: ProfileId,
    lang: Lang,
    ayanamsa: Annotated[Ayanamsa | None, Query(description="Override profile setting")] = None,
    house_system: Annotated[
        HouseSystem | None, Query(description="Override profile setting")
    ] = None,
) -> ChartResponse:
    """Full D1 chart."""
    raise not_implemented("Stage 4")


@router.get(
    "/v1/profiles/{profile_id}/charts/{varga}", response_model=VargaChartResponse, tags=["charts"]
)
def get_varga_chart(profile_id: ProfileId, varga: Varga, lang: Lang) -> VargaChartResponse:
    """Any divisional chart (D1-D60)."""
    raise not_implemented("Stage 4")


@router.get(
    "/v1/profiles/{profile_id}/charts/{varga}/image",
    response_class=Response,
    tags=["charts"],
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
def get_varga_chart_image(
    profile_id: ProfileId,
    varga: Varga,
    lang: Lang,
    style: Annotated[Literal["north", "south"], Query()] = "north",
    theme: Annotated[Literal["light", "dark"], Query()] = "light",
    format: Annotated[Literal["svg", "png"], Query()] = "svg",
    scale: Annotated[int, Query(ge=1, le=3, description="PNG scale (1x, 2x, 3x)")] = 1,
    degrees: Annotated[bool, Query(description="Show degrees next to planets")] = False,
) -> Response:
    """North or South Indian chart image (SVG, optional PNG at 1x/2x/3x),
    labels in the request language. Versions are sent as X-Engine-Version
    etc. headers. Renderer ready (Stage 6); profiles are stored from Stage 8."""
    raise not_implemented("Stage 8")


# ---------------------------------------------------------------- dasha


@router.get("/v1/profiles/{profile_id}/dasha", response_model=DashaTimelineResponse, tags=["dasha"])
def get_dasha_timeline(
    profile_id: ProfileId,
    lang: Lang,
    system: Annotated[DashaSystem, Query()] = DashaSystem.VIMSHOTTARI,
    levels: Annotated[int, Query(ge=1, le=5)] = 2,
    from_: Annotated[datetime | None, Query(alias="from", description="Default: birth")] = None,
    to: Annotated[datetime | None, Query(description="Default: birth + 120 years")] = None,
    cursor: Cursor = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 200,
) -> DashaTimelineResponse:
    """Dasha periods (depth-first) overlapping [from, to), paginated."""
    raise not_implemented("Stage 4")


@router.get(
    "/v1/profiles/{profile_id}/dasha/current", response_model=CurrentDashaResponse, tags=["dasha"]
)
def get_current_dasha(
    profile_id: ProfileId,
    lang: Lang,
    date: Annotated[datetime | None, Query(description="Default: now")] = None,
    system: Annotated[DashaSystem, Query()] = DashaSystem.VIMSHOTTARI,
    levels: Annotated[int, Query(ge=1, le=5)] = 5,
) -> CurrentDashaResponse:
    """Active Maha … Prana periods at a date."""
    raise not_implemented("Stage 4")


# ---------------------------------------------------------------- interpretation


@router.get(
    "/v1/profiles/{profile_id}/findings", response_model=FindingsResponse, tags=["interpretation"]
)
def get_findings(profile_id: ProfileId, lang: Lang) -> FindingsResponse:
    """All matched rules, life-area scores and doshas."""
    raise not_implemented("Stage 4")


@router.get(
    "/v1/profiles/{profile_id}/yogas", response_model=YogaListResponse, tags=["interpretation"]
)
def get_yogas(profile_id: ProfileId, lang: Lang) -> YogaListResponse:
    """Yogas present in the chart."""
    raise not_implemented("Stage 4")


@router.get(
    "/v1/profiles/{profile_id}/doshas", response_model=DoshaListResponse, tags=["interpretation"]
)
def get_doshas(profile_id: ProfileId, lang: Lang) -> DoshaListResponse:
    """Dosha checks with cancellations and remedies."""
    raise not_implemented("Stage 4")


@router.get(
    "/v1/profiles/{profile_id}/ashtakavarga",
    response_model=AshtakavargaResponse,
    tags=["interpretation"],
)
def get_ashtakavarga(profile_id: ProfileId, lang: Lang) -> AshtakavargaResponse:
    """Bhinnashtakavarga and Sarvashtakavarga."""
    raise not_implemented("Stage 3")


@router.get(
    "/v1/profiles/{profile_id}/transits", response_model=TransitsResponse, tags=["transits"]
)
def get_transits(
    profile_id: ProfileId,
    lang: Lang,
    date: Annotated[date | None, Query(description="Default: today")] = None,
) -> TransitsResponse:
    """Gochar, Sade Sati and Dhaiya for a date."""
    raise not_implemented("Stage 3")


# ---------------------------------------------------------------- horoscope & questions


@router.get(
    "/v1/profiles/{profile_id}/horoscope", response_model=HoroscopeResponse, tags=["horoscope"]
)
def get_personal_horoscope(
    profile_id: ProfileId,
    lang: Lang,
    period: Annotated[HoroscopePeriod, Query()] = HoroscopePeriod.DAILY,
    date: Annotated[date | None, Query(description="Any date in the period; default today")] = None,
) -> HoroscopeResponse:
    """Personalised horoscope (cached until the period ends)."""
    raise not_implemented("Stage 6")


@router.post(
    "/v1/profiles/{profile_id}/questions",
    response_model=QuestionAnswerResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["questions"],
)
def ask_question(profile_id: ProfileId, body: QuestionIn, lang: Lang) -> QuestionAnswerResponse:
    """Ask a question ("When will I get married?") in English or Hindi, or
    pick a topic from the list when ``intake.needs_topic`` was true. Returns
    the top 3 windows (relative score, strong / moderate / weak indicators,
    reasons), delaying factors, the monthly score series and a likelihood
    label; never a certainty or a percentage. Sensitive questions (death,
    lifespan, medical, gambling, harming others, another person) are
    refused. Timings come only from engine calculations. Every answer is
    stored with one prediction per window for later check-ins. Live with
    Firebase auth in Stage 8 (the engine and storage are done: see the
    console endpoints)."""
    raise not_implemented("Stage 8")


@router.get(
    "/v1/profiles/{profile_id}/questions", response_model=QuestionPageResponse, tags=["questions"]
)
def list_questions(
    profile_id: ProfileId, lang: Lang, cursor: Cursor = None, limit: Limit = 20
) -> QuestionPageResponse:
    """Question history, newest first. Live with Firebase auth in Stage 8."""
    raise not_implemented("Stage 8")


# ---------------------------------------------------------------- life events


@router.post(
    "/v1/profiles/{profile_id}/events",
    response_model=LifeEventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["events"],
)
def create_life_event(profile_id: ProfileId, body: LifeEventIn, lang: Lang) -> LifeEventResponse:
    """Record a life event (3-5 past events at signup enable backtesting).
    Month/year precision: send the first day of the month/year."""
    raise not_implemented("Stage 8")


@router.post(
    "/v1/profiles/{profile_id}/events/batch",
    response_model=LifeEventListResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["events"],
)
def create_life_event_batch(
    profile_id: ProfileId, body: LifeEventBatchIn, lang: Lang
) -> LifeEventListResponse:
    """Onboarding: 3-5 past events in one request, stored all or nothing."""
    raise not_implemented("Stage 8")


@router.get(
    "/v1/profiles/{profile_id}/events", response_model=LifeEventPageResponse, tags=["events"]
)
def list_life_events(
    profile_id: ProfileId, lang: Lang, cursor: Cursor = None, limit: Limit = 50
) -> LifeEventPageResponse:
    """Life events for a profile."""
    raise not_implemented("Stage 8")


@router.delete(
    "/v1/profiles/{profile_id}/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    tags=["events"],
)
def delete_life_event(
    profile_id: ProfileId, event_id: Annotated[UUID, Path(description="Event id")]
) -> Response:
    """Delete a life event."""
    raise not_implemented("Stage 8")
