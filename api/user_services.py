"""Services behind the user-facing API v1 (Stage 8): profiles, charts,
dashas, interpretation, transits, personal horoscopes, questions, events,
check-ins, matching and panchang.

Routers stay thin (validation -> service -> repository). Every function
that takes a profile id resolves it through :func:`owned_profile`, which
answers 404 for another user's profile (never 403, so ids cannot be
probed). Computed charts and personal horoscopes are cached in Redis,
encrypted, under keys registered per profile so an edit or deletion can
remove them at once.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import logging
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.orm import Session

from api.i18n import t
from api.learning_services import birth_details, today_ist
from api.problems import ApiError
from api.schemas.common import FieldError
from api.schemas.insights import FindingsOut, MatchingIn, MatchingOut, QuestionIn, StoredQuestion
from api.schemas.profiles import CurrentDasha, Profile, ProfileIn
from api.services import chart_or_error, check_date, live_weights
from content.localize import LocalizedFindings, localize_findings, localize_matching
from db import models as m
from db.repositories import ProfileRepo, QuestionRepo
from engine.models import (
    Ayanamsa,
    Chart,
    ChartSettings,
    DashaPeriod,
    DashaSystem,
    HouseSystem,
    Panchang,
    TransitReport,
    VargaChart,
)
from horoscope.models import Horoscope
from horoscope.periods import IST, PeriodKind, period_for
from horoscope.questions.models import Answer

logger = logging.getLogger(__name__)

MAX_PROFILES = ProfileRepo.MAX_PER_USER


# ---------------------------------------------------------------- per-profile cache registry


def _redis() -> Any:
    from api.services import _redis as r

    return r()


def _registry(profile_id: uuid.UUID) -> str:
    return f"pcache:{profile_id}"


def _remember(store: Any, profile_id: uuid.UUID, key: str) -> None:
    try:
        store.sadd(_registry(profile_id), key)
        store.expire(_registry(profile_id), 400 * 24 * 3600)
    except Exception:
        logger.warning("cache registry write failed")


def forget_profile_cache(profile_id: uuid.UUID) -> None:
    """Remove every cached chart/horoscope of a profile (edit or deletion)."""
    store = _redis()
    if store is None:
        return
    try:
        keys = [
            k.decode() if isinstance(k, bytes) else k for k in store.smembers(_registry(profile_id))
        ]
        if keys:
            store.delete(*keys)
        store.delete(_registry(profile_id))
    except Exception:
        logger.warning("cache invalidation failed")


# ---------------------------------------------------------------- profiles


def owned_profile(session: Session, user: m.User, profile_id: uuid.UUID) -> m.BirthProfile:
    """The user's own profile, or 404 (also for another user's id)."""
    p = ProfileRepo(session).get(user, profile_id)
    if p is None:
        raise ApiError(404, "not_found")
    return p


def profile_settings(p: m.BirthProfile) -> ChartSettings:
    return ChartSettings.model_validate(p.settings or {})


def profile_out(p: m.BirthProfile) -> Profile:
    return Profile(
        id=p.id,
        name=p.name,
        relation=p.relation,
        gender=p.gender,
        birth=birth_details(p),
        birth_time_source=p.birth_time_source,
        settings=profile_settings(p),
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


def _fields(body: ProfileIn) -> dict[str, Any]:
    b = body.birth
    return {
        "name": body.name,
        "relation": body.relation.value,
        "gender": body.gender.value,
        "birth_date": b.date.isoformat(),
        "birth_time": b.time.isoformat() if b.time else None,
        "time_accuracy": b.time_accuracy.value if b.time else "unknown",
        "place_name": b.place.name,
        "place_id": b.place.geoname_id,
        "region": b.place.region,
        "latitude": b.place.latitude,
        "longitude": b.place.longitude,
        "tz_name": b.place.timezone,
        "utc_offset_override": b.utc_offset,
        "birth_time_source": body.birth_time_source,
        "settings": body.settings.model_dump(mode="json"),
    }


def _check_self(session: Session, user: m.User, body: ProfileIn, keep: uuid.UUID | None) -> None:
    if body.relation.value != "self":
        return
    for p in ProfileRepo(session).list_for(user):
        if p.relation == "self" and p.id != keep:
            raise ApiError(409, "self_profile_exists")


def list_profiles(session: Session, user: m.User) -> list[Profile]:
    return [profile_out(p) for p in ProfileRepo(session).list_for(user)]


def create_profile(session: Session, user: m.User, body: ProfileIn) -> Profile:
    chart_or_error(body.birth, body.settings, "body.birth")  # reject what cannot be computed
    repo = ProfileRepo(session)
    if len(repo.list_for(user)) >= MAX_PROFILES:
        raise ApiError(409, "profile_limit", f"max {MAX_PROFILES}")
    _check_self(session, user, body, None)
    p = repo.create(user, **_fields(body))
    session.refresh(p)
    return profile_out(p)


def update_profile(
    session: Session, user: m.User, profile_id: uuid.UUID, body: ProfileIn
) -> Profile:
    p = owned_profile(session, user, profile_id)
    chart_or_error(body.birth, body.settings, "body.birth")
    _check_self(session, user, body, p.id)
    for k, v in _fields(body).items():
        setattr(p, k, v)
    session.flush()
    session.refresh(p)
    forget_profile_cache(p.id)
    return profile_out(p)


def delete_profile(session: Session, user: m.User, profile_id: uuid.UUID) -> None:
    p = owned_profile(session, user, profile_id)
    forget_profile_cache(p.id)
    ProfileRepo(session).delete(user, p.id)


# ---------------------------------------------------------------- charts


def birth_hash(p: m.BirthProfile) -> str:
    """Hash of everything a chart depends on (cache keys; no plaintext)."""
    canonical = json.dumps(
        {"b": birth_details(p).model_dump(mode="json"), "s": p.settings or {}},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode()).hexdigest()[:24]


def profile_chart(
    p: m.BirthProfile,
    ayanamsa: Ayanamsa | None = None,
    house_system: HouseSystem | None = None,
) -> Chart:
    """D1 chart for a stored profile (Redis cache, encrypted; best effort)."""
    from api.settings import get_settings
    from db.cache import ChartCache, chart_cache_key

    settings = profile_settings(p)
    update = {k: v for k, v in (("ayanamsa", ayanamsa), ("house_system", house_system)) if v}
    if update:
        settings = settings.model_copy(update=update)
    birth = birth_details(p)
    store = _redis()
    cache = ChartCache(store, get_settings().chart_cache_ttl_seconds) if store else None
    if cache is not None:
        try:
            hit = cache.get(birth.to_engine(), settings)
            if hit is not None:
                return hit
        except Exception:
            logger.warning("chart cache read failed")
    chart = chart_or_error(birth, settings, "profile.birth")
    if cache is not None:
        try:
            cache.put(chart)
            _remember(store, p.id, chart_cache_key(chart.birth, chart.settings))
        except Exception:
            logger.warning("chart cache write failed")
    return chart


def varga(p: m.BirthProfile, division: int) -> VargaChart:
    from engine.vargas import varga_chart

    return varga_chart(profile_chart(p), division)


def chart_image(
    p: m.BirthProfile, division: int, opts: dict[str, Any], fmt: str, scale: int
) -> tuple[bytes, str]:
    from engine.vargas import varga_chart
    from render.chart_svg import render_chart
    from render.png import PngUnavailableError, chart_png

    chart = profile_chart(p)
    v = None if division == 1 else varga_chart(chart, division)
    if fmt == "svg":
        return render_chart(chart, v, **opts).encode("utf-8"), "image/svg+xml"
    try:
        return chart_png(chart, v, scale, **opts), "image/png"
    except PngUnavailableError as exc:
        raise ApiError(503, "png_unavailable") from exc


def _dasha_module(system: DashaSystem) -> Any:
    from engine.dasha import vimshottari, yogini

    if system is DashaSystem.VIMSHOTTARI:
        return vimshottari
    if system is DashaSystem.YOGINI:
        return yogini
    raise ApiError(
        422,
        "unsupported_dasha_system",
        errors=[FieldError(loc="query.system", msg="vimshottari or yogini")],
    )


def _max_levels(system: DashaSystem) -> int:
    return 5 if system is DashaSystem.VIMSHOTTARI else 2


def _levels(system: DashaSystem, levels: int) -> int:
    if levels > _max_levels(system):
        raise ApiError(
            422,
            "validation_error",
            errors=[FieldError(loc="query.levels", msg=f"max {_max_levels(system)} for {system}")],
        )
    return levels


def dasha_timeline(
    p: m.BirthProfile,
    system: DashaSystem,
    levels: int,
    start: datetime | None,
    end: datetime | None,
) -> list[DashaPeriod]:
    from engine.dasha.base import timeline

    mod = _dasha_module(system)
    levels = _levels(system, levels)
    chart = profile_chart(p)
    dasha = mod.vimshottari(chart) if system is DashaSystem.VIMSHOTTARI else mod.yogini(chart)
    birth = chart.moment.utc_datetime
    check_date(start, "query.from")
    check_date(end, "query.to")
    lo = _aware(start) if start else birth
    hi = _aware(end) if end else birth + dt.timedelta(days=round(120 * 365.25))
    if hi <= lo:
        raise ApiError(
            422, "validation_error", errors=[FieldError(loc="query.to", msg="must be after from")]
        )
    return list(timeline(mod.SEQUENCE, dasha.periods, levels, lo, hi))


def _aware(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def current_dasha(
    p: m.BirthProfile, at: datetime, system: DashaSystem, levels: int
) -> CurrentDasha:
    mod = _dasha_module(system)
    levels = _levels(system, levels)
    check_date(at, "query.date")
    chart = profile_chart(p)
    dasha = mod.vimshottari(chart) if system is DashaSystem.VIMSHOTTARI else mod.yogini(chart)
    try:
        periods = mod.current_periods(dasha, _aware(at), levels)
    except ValueError as exc:
        raise ApiError(
            422,
            "date_out_of_range",
            errors=[FieldError(loc="query.date", msg="outside the dasha range")],
        ) from exc
    return CurrentDasha(system=system, at=_aware(at), periods=list(periods))


# ---------------------------------------------------------------- interpretation


def findings(p: m.BirthProfile, lang: str, now: datetime) -> LocalizedFindings:
    from rules.findings import build_findings

    chart = profile_chart(p)
    return localize_findings(
        build_findings(chart, overrides=live_weights()[1]),
        chart,
        lang,
        seed=str(p.id),
        on=now.astimezone(IST).date(),
        at=now,
    )


def report(p: m.BirthProfile, lang: str, now: datetime) -> Any:
    """The birth-chart report for a saved profile, as of ``now``."""
    from content.reports.birth import birth_report
    from rules.findings import build_findings

    chart = profile_chart(p)
    findings = build_findings(chart, overrides=live_weights()[1])
    return birth_report(chart, findings, lang, seed=str(p.id), at=now)


def findings_out(f: LocalizedFindings) -> FindingsOut:
    return FindingsOut.model_validate(f.model_dump())


def ashtakavarga(p: m.BirthProfile) -> Any:
    from engine.strength.ashtakavarga import ashtakavarga as av

    return av(profile_chart(p))


def transits(p: m.BirthProfile, on: dt.date) -> TransitReport:
    from engine.transits import transits_on_natal

    check_date(on, "query.date")
    at = datetime.combine(on, dt.time(12, 0), tzinfo=IST)
    return transits_on_natal(profile_chart(p), at)


# ---------------------------------------------------------------- horoscopes


def personal_horoscope(
    session: Session, p: m.BirthProfile, kind: PeriodKind, on: dt.date, lang: str, now: datetime
) -> Horoscope:
    """Personal horoscope: computed on the first request per profile and
    period (then stored with its checkable predictions), cached in Redis
    (encrypted) until the period ends."""
    from api.deps import horoscope_versions
    from api.learning_services import generate_for_subject
    from horoscope.service import HoroscopeCache, cache_key

    check_date(on, "query.date")
    v = horoscope_versions()
    start = period_for(kind, on).start
    key = cache_key(f"{p.id}#{birth_hash(p)}", kind, start, lang, v)
    store = _redis()
    if store is not None:
        try:
            hit = HoroscopeCache(store).get(key, encrypted=True)
            if hit is not None:
                return hit
        except Exception:
            logger.warning("personal horoscope cache read failed")
    h = generate_for_subject(session, p, kind, on, lang, chart=profile_chart(p)).horoscope
    if store is not None:
        try:
            HoroscopeCache(store).put(key, h, now, encrypted=True)
            _remember(store, p.id, key)
        except Exception:
            logger.warning("personal horoscope cache write failed")
    return h


# ---------------------------------------------------------------- panchang & matching


def panchang_for(
    on: dt.date | None, lat: float | None, lng: float | None, place_id: int | None, now: datetime
) -> Panchang:
    from engine.geo import load_place_index, timezone_at
    from engine.panchang import PanchangError, panchang

    region: str | None = None
    if place_id is not None:
        try:
            place = load_place_index().place(place_id)
        except FileNotFoundError as exc:
            raise ApiError(503, "place_index_unavailable") from exc
        if place is None:
            raise ApiError(404, "not_found", "unknown place_id")
        lat, lng, tz, region = place.latitude, place.longitude, place.timezone, place.region
    elif lat is not None and lng is not None:
        tz = timezone_at(lat, lng) or "UTC"
        try:
            region = load_place_index().nearest_region(lat, lng)
        except FileNotFoundError:
            region = None
    else:
        raise ApiError(
            422,
            "validation_error",
            errors=[FieldError(loc="query", msg="give lat and lng, or place_id")],
        )
    from zoneinfo import ZoneInfo

    day = on or now.astimezone(ZoneInfo(tz)).date()
    check_date(day, "query.date")
    try:
        return panchang(day, lat, lng, tz, region=region)
    except PanchangError as exc:
        raise ApiError(422, "no_sunrise", "no sunrise at this place on this date") from exc


def matching(session: Session, user: m.User, body: MatchingIn, lang: str) -> MatchingOut:
    from engine.matching import match

    bride = profile_chart(owned_profile(session, user, body.bride_profile_id))
    groom = profile_chart(owned_profile(session, user, body.groom_profile_id))
    result = match(bride, groom)
    return MatchingOut(
        **result.model_dump(),
        text=localize_matching(result, lang),
        disclaimer=t("disclaimer.guidance", lang),
    )


# ---------------------------------------------------------------- questions


def ask(session: Session, p: m.BirthProfile, body: QuestionIn, lang: str) -> tuple[Answer, bool]:
    """Answer a question about a stored profile and store it with one
    prediction per window (idempotent). A question about another person is
    answered only on a family profile (owner decision 2026-11-11)."""
    from api.question_services import _ask, _window_extras
    from horoscope.questions.config import load_topics

    res = _ask(
        profile_chart(p), body, today_ist(), lang, str(p.id),
        gender=p.gender, karaka_mode=None, working=False, family=p.relation != "self",
    )  # fmt: skip
    a = res.answer
    area = load_topics().get(a.intake.topic).life_area if a.intake.topic else None
    windows = _window_extras(res) if a.windows else []
    _, created = QuestionRepo(session).save(p.id, a, topic_area=area, windows=windows)
    return a, created


def questions(session: Session, p: m.BirthProfile) -> list[StoredQuestion]:
    from api.question_services import stored_out

    return [stored_out(r) for r in QuestionRepo(session).list(p.id, limit=10_000)]
