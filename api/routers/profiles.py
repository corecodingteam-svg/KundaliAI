"""Profile-scoped endpoints for app users (Stage 8): profiles, charts,
dashas, interpretation, transits, personal horoscopes, questions and life
events. Every profile id is checked against the caller (404 otherwise);
logic lives in api.user_services / api.account_services."""

from datetime import UTC, date, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Path, Query, Request, Response, status

from api import account_services as acct
from api import user_services as svc
from api.deps import CurrentUser, DbSession, Heavy, Lang, build_meta, version_headers
from api.i18n import t
from api.pagination import conditional, conditional_bytes, index_key, paginate
from api.schemas.account import LifeEventBatchIn, LifeEventIn, LifeEventList, LifeEventPage
from api.schemas.insights import (
    DoshaList,
    HoroscopePeriod,
    QuestionIn,
    QuestionPage,
    StoredQuestion,
    YogaList,
)
from api.schemas.profiles import DashaTimeline, ProfileIn, ProfilePage
from api.schemas.responses import (
    AshtakavargaResponse,
    BirthReportResponse,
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
from horoscope.periods import IST
from horoscope.service import HoroscopeCache

router = APIRouter()

ProfileId = Annotated[UUID, Path(description="Profile id (yours; others answer 404)")]
EventId = Annotated[UUID, Path(description="Event id")]
Cursor = Annotated[str | None, Query(description="next_cursor from the previous page")]
Limit = Annotated[int, Query(ge=1, le=100)]
VARGA_PATTERN = r"^D(1|2|3|4|7|9|10|12|16|20|24|27|30|40|45|60)$"
Varga = Annotated[str, Path(pattern=VARGA_PATTERN, description="Division, e.g. D9")]
CHART_MAX_AGE = 3600


def _division(varga: str) -> int:
    return int(varga[1:])


def _created_key(item: object) -> tuple[str, str]:
    return (getattr(item, "created_at").isoformat(), str(getattr(item, "id")))  # noqa: B009


# ---------------------------------------------------------------- profiles


@router.post(
    "/v1/profiles",
    response_model=ProfileResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["profiles"],
)
def create_profile(
    body: ProfileIn, session: DbSession, user: CurrentUser, lang: Lang
) -> ProfileResponse:
    """Create a birth profile: yourself (``relation: self``, at most one) or
    a family member (max 20 profiles). Name and birth details are encrypted
    at rest. 409 ``profile_limit`` / ``self_profile_exists``."""
    return ProfileResponse(data=svc.create_profile(session, user, body), meta=build_meta(lang))


@router.get("/v1/profiles", response_model=ProfilePageResponse, tags=["profiles"])
def list_profiles(
    session: DbSession, user: CurrentUser, lang: Lang, cursor: Cursor = None, limit: Limit = 20
) -> ProfilePageResponse:
    """Your profiles, oldest first."""
    items, nxt = paginate(svc.list_profiles(session, user), _created_key, cursor, limit)
    return ProfilePageResponse(
        data=ProfilePage(items=items, next_cursor=nxt), meta=build_meta(lang)
    )


@router.get("/v1/profiles/{profile_id}", response_model=ProfileResponse, tags=["profiles"])
def get_profile(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
) -> ProfileResponse:
    """One profile (ETag: revalidate with If-None-Match)."""
    out = ProfileResponse(
        data=svc.profile_out(svc.owned_profile(session, user, profile_id)), meta=build_meta(lang)
    )
    conditional(request, response, out, max_age=0)
    return out


@router.put("/v1/profiles/{profile_id}", response_model=ProfileResponse, tags=["profiles"])
def update_profile(
    profile_id: ProfileId, body: ProfileIn, session: DbSession, user: CurrentUser, lang: Lang
) -> ProfileResponse:
    """Replace a profile. Its cached charts and horoscopes are dropped."""
    return ProfileResponse(
        data=svc.update_profile(session, user, profile_id, body), meta=build_meta(lang)
    )


@router.delete(
    "/v1/profiles/{profile_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    tags=["profiles"],
)
def delete_profile(profile_id: ProfileId, session: DbSession, user: CurrentUser) -> Response:
    """Delete a profile and everything derived from it (events, questions,
    predictions, check-ins, cached charts and horoscopes)."""
    svc.delete_profile(session, user, profile_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------- charts


@router.get("/v1/profiles/{profile_id}/kundali", response_model=ChartResponse, tags=["charts"])
def get_kundali(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
    ayanamsa: Annotated[Ayanamsa | None, Query(description="Override profile setting")] = None,
    house_system: Annotated[
        HouseSystem | None, Query(description="Override profile setting")
    ] = None,
) -> ChartResponse:
    """Full D1 chart: planets, Lagna, houses, nakshatras, dignity,
    combustion, aspects."""
    p = svc.owned_profile(session, user, profile_id)
    out = ChartResponse(data=svc.profile_chart(p, ayanamsa, house_system), meta=build_meta(lang))
    conditional(request, response, out, max_age=CHART_MAX_AGE)
    return out


@router.get(
    "/v1/profiles/{profile_id}/charts/{varga}", response_model=VargaChartResponse, tags=["charts"]
)
def get_varga_chart(
    profile_id: ProfileId,
    varga: Varga,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
) -> VargaChartResponse:
    """Any divisional chart (D1-D60)."""
    p = svc.owned_profile(session, user, profile_id)
    out = VargaChartResponse(data=svc.varga(p, _division(varga)), meta=build_meta(lang))
    conditional(request, response, out, max_age=CHART_MAX_AGE)
    return out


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
        },
        304: {"description": "Not modified (If-None-Match)"},  # i18n: ignore (OpenAPI doc)
    },
)
def get_varga_chart_image(
    profile_id: ProfileId,
    varga: Varga,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    style: Annotated[Literal["north", "south"], Query()] = "north",
    theme: Annotated[Literal["light", "dark"], Query()] = "light",
    format: Annotated[Literal["svg", "png"], Query()] = "svg",
    scale: Annotated[int, Query(ge=1, le=3, description="PNG scale (1x, 2x, 3x)")] = 1,
    degrees: Annotated[bool, Query(description="Show degrees next to planets")] = False,
) -> Response:
    """North or South Indian chart image (SVG; PNG at 1x/2x/3x), labels in
    the request language. Versions are sent as X-Engine-Version etc."""
    if format == "png":
        from api.auth import heavy

        heavy(request)
    p = svc.owned_profile(session, user, profile_id)
    opts = {"style": style, "lang": lang, "theme": theme, "degrees": degrees}
    content, media = svc.chart_image(p, _division(varga), opts, format, scale)
    resp = Response(content=content, media_type=media, headers=version_headers(lang))
    conditional_bytes(request, resp, content, max_age=CHART_MAX_AGE)
    return resp


# ---------------------------------------------------------------- dasha


@router.get("/v1/profiles/{profile_id}/dasha", response_model=DashaTimelineResponse, tags=["dasha"])
def get_dasha_timeline(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
    system: Annotated[DashaSystem, Query(description="vimshottari or yogini")] = (
        DashaSystem.VIMSHOTTARI
    ),
    levels: Annotated[int, Query(ge=1, le=5, description="Yogini: max 2")] = 2,
    from_: Annotated[datetime | None, Query(alias="from", description="Default: birth")] = None,
    to: Annotated[datetime | None, Query(description="Default: birth + 120 years")] = None,
    cursor: Cursor = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 200,
) -> DashaTimelineResponse:
    """Dasha periods (depth-first: each period before its sub-periods)
    overlapping [from, to), paginated."""
    p = svc.owned_profile(session, user, profile_id)
    periods = svc.dasha_timeline(p, system, levels, from_, to)
    indexed = list(enumerate(periods))
    page, nxt = paginate(indexed, lambda ip: index_key(ip[0]), cursor, limit)
    out = DashaTimelineResponse(
        data=DashaTimeline(
            system=system, levels=levels, items=[x for _, x in page], next_cursor=nxt
        ),
        meta=build_meta(lang),
    )
    conditional(request, response, out, max_age=CHART_MAX_AGE)
    return out


@router.get(
    "/v1/profiles/{profile_id}/dasha/current", response_model=CurrentDashaResponse, tags=["dasha"]
)
def get_current_dasha(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    date: Annotated[datetime | None, Query(description="Default: now")] = None,
    system: Annotated[DashaSystem, Query(description="vimshottari or yogini")] = (
        DashaSystem.VIMSHOTTARI
    ),
    levels: Annotated[int, Query(ge=1, le=5, description="Yogini: max 2")] = 5,
) -> CurrentDashaResponse:
    """Active Maha … Prana periods at a date."""
    p = svc.owned_profile(session, user, profile_id)
    at = date or datetime.now(UTC)
    return CurrentDashaResponse(
        data=svc.current_dasha(p, at, system, levels), meta=build_meta(lang)
    )


# ---------------------------------------------------------------- interpretation


@router.get(
    "/v1/profiles/{profile_id}/findings", response_model=FindingsResponse, tags=["interpretation"]
)
def get_findings(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
) -> FindingsResponse:
    """All matched rules with strength, reasons and timing, life-area
    scores, doshas and remedies, in the response language, with the
    guidance disclaimer."""
    p = svc.owned_profile(session, user, profile_id)
    f = svc.findings(p, lang, datetime.now(UTC))
    out = FindingsResponse(data=svc.findings_out(f), meta=build_meta(lang))
    conditional(request, response, out, max_age=CHART_MAX_AGE)
    return out


@router.get(
    "/v1/profiles/{profile_id}/yogas", response_model=YogaListResponse, tags=["interpretation"]
)
def get_yogas(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
) -> YogaListResponse:
    """Yogas present (uncancelled) in the chart."""
    p = svc.owned_profile(session, user, profile_id)
    f = svc.findings(p, lang, datetime.now(UTC))
    data = YogaList(
        items=f.yogas(),
        ruleset_version=f.ruleset_version,
        disclaimer=t("disclaimer.guidance", lang),
    )
    out = YogaListResponse(data=data, meta=build_meta(lang))
    conditional(request, response, out, max_age=CHART_MAX_AGE)
    return out


@router.get(
    "/v1/profiles/{profile_id}/report", response_model=BirthReportResponse,
    tags=["interpretation"],
)  # fmt: skip
def get_profile_report(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
) -> BirthReportResponse:
    """The birth-chart report: every dosha (present, mild, cancelled or not
    present, with reasons, notes and optional traditional remedies), yogas
    grouped by type with the notable ones first, every Sade Sati cycle and
    Dhaiya period, and the key events of the life (dasha changes, returns,
    transits and eclipses on natal points). Guidance only; see the
    disclaimer."""
    p = svc.owned_profile(session, user, profile_id)
    out = BirthReportResponse(data=svc.report(p, lang, datetime.now(UTC)), meta=build_meta(lang))
    conditional(request, response, out, max_age=3600)
    return out


@router.get(
    "/v1/profiles/{profile_id}/doshas", response_model=DoshaListResponse, tags=["interpretation"]
)
def get_doshas(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
) -> DoshaListResponse:
    """Dosha checks with cancellations and remedies (remedies are optional
    traditional suggestions; see the disclaimer)."""
    p = svc.owned_profile(session, user, profile_id)
    f = svc.findings(p, lang, datetime.now(UTC))
    data = DoshaList(
        items=f.doshas,
        remedies=f.remedies,
        ruleset_version=f.ruleset_version,
        disclaimer=t("disclaimer.guidance", lang),
    )
    out = DoshaListResponse(data=data, meta=build_meta(lang))
    conditional(request, response, out, max_age=CHART_MAX_AGE)
    return out


@router.get(
    "/v1/profiles/{profile_id}/ashtakavarga",
    response_model=AshtakavargaResponse,
    tags=["interpretation"],
)
def get_ashtakavarga(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
) -> AshtakavargaResponse:
    """Bhinnashtakavarga (7 planets) and Sarvashtakavarga (total 337)."""
    p = svc.owned_profile(session, user, profile_id)
    out = AshtakavargaResponse(data=svc.ashtakavarga(p), meta=build_meta(lang))
    conditional(request, response, out, max_age=CHART_MAX_AGE)
    return out


@router.get(
    "/v1/profiles/{profile_id}/transits", response_model=TransitsResponse, tags=["transits"]
)
def get_transits(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
    date: Annotated[
        date | None, Query(description="Default: today (IST); noon IST is used")
    ] = None,
) -> TransitsResponse:
    """Gochar from Lagna and Moon, Sade Sati and Dhaiya on a date."""
    p = svc.owned_profile(session, user, profile_id)
    on = date or datetime.now(UTC).astimezone(IST).date()
    out = TransitsResponse(data=svc.transits(p, on), meta=build_meta(lang))
    conditional(request, response, out, max_age=CHART_MAX_AGE)
    return out


# ---------------------------------------------------------------- horoscope & questions


@router.get(
    "/v1/profiles/{profile_id}/horoscope", response_model=HoroscopeResponse, tags=["horoscope"]
)
def get_personal_horoscope(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    request: Request,
    response: Response,
    period: Annotated[HoroscopePeriod, Query()] = HoroscopePeriod.DAILY,
    date: Annotated[date | None, Query(description="Any date in the period; default today")] = None,
) -> HoroscopeResponse:
    """Personalised horoscope from dasha, transits from Moon and Lagna,
    Ashtakavarga and active yogas (yearly: Varshphal-lite). Computed on the
    first request per profile and period, then cached until the period
    ends; its checkable predictions are stored for later check-ins."""
    p = svc.owned_profile(session, user, profile_id)
    now = datetime.now(UTC)
    on = date or now.astimezone(IST).date()
    h = svc.personal_horoscope(session, p, period.value, on, lang, now)
    out = HoroscopeResponse(data=h, meta=build_meta(lang))
    conditional(request, response, out, max_age=HoroscopeCache.ttl(h.end, now, timedelta(0)))
    return out


@router.post(
    "/v1/profiles/{profile_id}/questions",
    response_model=QuestionAnswerResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["questions"],
    dependencies=[Heavy],
)
def ask_question(
    profile_id: ProfileId, body: QuestionIn, session: DbSession, user: CurrentUser, lang: Lang
) -> QuestionAnswerResponse:
    """Ask a question ("When will I get married?") in English or Hindi, or
    pick a topic from the list when ``intake.needs_topic`` was true. Returns
    the top 3 windows (relative score, strong / moderate / weak indicators,
    reasons), delaying factors, the monthly score series and a likelihood
    label; never a certainty or a percentage. Timings come only from engine
    calculations.

    * A general **health and wellbeing** outlook is answered gently from
      the 1st and 6th houses, always suggesting a doctor; specific diseases,
      diagnosis, surgery outcomes, death and lifespan are refused.
    * A question about **another person** ("When will my son marry?") is
      answered only when asked on that person's saved family profile; on
      your own profile it is refused, asking you to select theirs.
    * Other sensitive questions (gambling, harming others) are refused.

    Every answer is stored with one prediction per window for later
    check-ins (idempotent for the same question on the same day)."""
    p = svc.owned_profile(session, user, profile_id)
    answer, _ = svc.ask(session, p, body, lang)
    return QuestionAnswerResponse(data=answer, meta=build_meta(lang))


@router.get(
    "/v1/profiles/{profile_id}/questions", response_model=QuestionPageResponse, tags=["questions"]
)
def list_questions(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    cursor: Cursor = None,
    limit: Limit = 20,
) -> QuestionPageResponse:
    """Question history, newest first."""
    p = svc.owned_profile(session, user, profile_id)

    def key(q: StoredQuestion) -> tuple[str, str]:
        return (q.created_at.isoformat(), str(q.question_id))

    rows = sorted(svc.questions(session, p), key=key, reverse=True)
    items, nxt = paginate(rows, key, cursor, limit, descending=True)
    return QuestionPageResponse(
        data=QuestionPage(items=items, next_cursor=nxt), meta=build_meta(lang)
    )


# ---------------------------------------------------------------- life events


def _event_fields(e: LifeEventIn) -> dict[str, object]:
    return {
        "type": e.type.value,
        "event_date": e.date,
        "date_precision": e.date_precision,
        "note": e.note,
    }


@router.post(
    "/v1/profiles/{profile_id}/events",
    response_model=LifeEventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["events"],
)
def create_life_event(
    profile_id: ProfileId, body: LifeEventIn, session: DbSession, user: CurrentUser, lang: Lang
) -> LifeEventResponse:
    """Record a life event. Month/year precision: send the first day of the
    month/year. Rejects future dates, dates before birth and duplicates
    (409 ``duplicate_event``). Notes are encrypted at rest."""
    (event,) = acct.add_events(session, user, profile_id, [_event_fields(body)], batch=False)
    return LifeEventResponse(data=event, meta=build_meta(lang))


@router.post(
    "/v1/profiles/{profile_id}/events/batch",
    response_model=LifeEventListResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["events"],
)
def create_life_event_batch(
    profile_id: ProfileId,
    body: LifeEventBatchIn,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
) -> LifeEventListResponse:
    """Onboarding: 3-5 past events in one request, stored all or nothing."""
    items = acct.add_events(
        session, user, profile_id, [_event_fields(e) for e in body.events], batch=True
    )
    return LifeEventListResponse(data=LifeEventList(items=items), meta=build_meta(lang))


@router.get(
    "/v1/profiles/{profile_id}/events", response_model=LifeEventPageResponse, tags=["events"]
)
def list_life_events(
    profile_id: ProfileId,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
    cursor: Cursor = None,
    limit: Limit = 50,
) -> LifeEventPageResponse:
    """Life events of a profile, by date."""
    rows = acct.events(session, user, profile_id)
    items, nxt = paginate(
        rows, lambda e: (e.date.isoformat(), e.created_at.isoformat(), str(e.id)), cursor, limit
    )
    return LifeEventPageResponse(
        data=LifeEventPage(items=items, next_cursor=nxt), meta=build_meta(lang)
    )


@router.delete(
    "/v1/profiles/{profile_id}/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    tags=["events"],
)
def delete_life_event(
    profile_id: ProfileId, event_id: EventId, session: DbSession, user: CurrentUser
) -> Response:
    """Delete a life event."""
    acct.delete_event(session, user, profile_id, event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
