"""Builders shared by the live preview endpoints and the OpenAPI examples.

The API layer supplies "now"; ``engine/`` never reads a clock.
"""

from __future__ import annotations

import datetime as dt
import logging
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from api.i18n import t
from api.problems import ApiError
from api.schemas.common import FieldError
from api.schemas.insights import HoroscopePreviewIn, MatchingOut, MatchingPreviewIn
from api.schemas.profiles import (
    BirthDetails,
    BirthPlace,
    ChartImagePreviewIn,
    ChartPreview,
    ChartPreviewIn,
    CurrentDasha,
    DashaBlock,
    DashaNode,
)
from content.i18n import SIGN_KEYS
from content.localize import localize_findings, localize_matching
from engine.chart import build_chart
from engine.dasha import vimshottari, yogini
from engine.ephemeris import EphemerisError
from engine.geo import load_place_index
from engine.matching import match
from engine.models import (
    Chart,
    ChartSettings,
    DashaPeriod,
    DashaSystem,
    Panchang,
    PanchangSettings,
    Planet,
)
from engine.panchang import PanchangError, panchang
from engine.strength.ashtakavarga import ashtakavarga
from engine.transits import transits_on_natal
from engine.vargas import all_vargas, vargottama_bodies
from horoscope.models import Horoscope
from horoscope.periods import PeriodKind
from horoscope.service import birth_subject, generic_horoscope, personal_horoscope
from rules.findings import build_findings

logger = logging.getLogger(__name__)

VARGA_DIVISIONS = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)
MIN_DATE, MAX_DATE = dt.date(1800, 1, 2), dt.date(2399, 12, 30)


def chart_or_error(birth: BirthDetails, settings: ChartSettings, loc: str) -> Chart:
    """Build a D1 chart, mapping engine errors to problem responses."""
    if not MIN_DATE <= birth.date <= MAX_DATE:
        raise ApiError(
            422,
            "birth_outside_range",
            errors=[FieldError(loc=f"{loc}.date", msg="must be 1800-01-02 .. 2399-12-30")],
        )
    try:
        return build_chart(birth.to_engine(), settings)
    except ValueError as exc:  # unknown time zone
        raise ApiError(
            422, "validation_error", errors=[FieldError(loc=f"{loc}.place.timezone", msg=str(exc))]
        ) from exc
    except EphemerisError as exc:
        raise ApiError(503, "ephemeris_unavailable") from exc


def check_date(value: dt.date | datetime | None, loc: str) -> None:
    """422 ``date_out_of_range`` outside the ephemeris range (1800-2399)."""
    if value is None:
        return
    d = value.date() if isinstance(value, datetime) else value
    if not MIN_DATE <= d <= MAX_DATE:
        raise ApiError(
            422,
            "date_out_of_range",
            errors=[FieldError(loc=loc, msg="must be 1800-01-02 .. 2399-12-30")],
        )


def region_for(place: BirthPlace) -> str | None:
    """Region code for the month system: as sent by the app (from place
    search), else the nearest indexed place, else None (Amanta)."""
    if place.region:
        return place.region
    try:
        return load_place_index().nearest_region(place.latitude, place.longitude)
    except FileNotFoundError:
        return None


def panchang_at_birth(
    chart: Chart, settings: PanchangSettings, region: str | None = None
) -> Panchang | None:
    """Panchang of the Hindu day (sunrise to sunrise) containing the birth;
    None at latitudes without a sunrise that day."""
    b = chart.birth
    try:
        p = panchang(b.local_date, b.latitude, b.longitude, b.tz_name, settings, region)
        if chart.moment.utc_datetime < p.sunrise:
            p = panchang(
                b.local_date - timedelta(days=1),
                b.latitude,
                b.longitude,
                b.tz_name,
                settings,
                region,
            )
    except PanchangError:
        return None
    return p


def _current(system: DashaSystem, at: datetime, periods: tuple[DashaPeriod, ...]) -> CurrentDasha:
    return CurrentDasha(system=system, at=at, periods=list(periods))


def _tree(
    periods: list[DashaPeriod],
    subdivide: Callable[[DashaPeriod], tuple[DashaPeriod, ...]],
    depth: int,
) -> list[DashaNode]:
    nodes = []
    for p in periods:
        children = _tree(list(subdivide(p)), subdivide, depth - 1) if depth > 1 else []
        nodes.append(
            DashaNode(
                name=p.name,
                lord=p.lord.value,
                level=p.level,
                start=p.start,
                end=p.end,
                children=children,
            )
        )
    return nodes


def chart_preview(body: ChartPreviewIn, at: datetime, lang: str = "en") -> ChartPreview:
    """D1, vargas, dashas, panchang at birth, transits at ``at``, Ashtakavarga."""
    check_date(at, "body.at")
    chart = chart_or_error(body.birth, body.settings, "body.birth")
    vim = vimshottari.vimshottari(chart, body.dasha_settings)
    yog = yogini.yogini(chart, body.dasha_settings)
    try:
        vim_now = vimshottari.current_periods(vim, at)
        yog_now = yogini.current_periods(yog, at)
    except ValueError:  # 'at' outside the computed dasha range
        vim_now, yog_now = (), ()
    return ChartPreview(
        chart=chart,
        vargas=list(all_vargas(chart, body.varga_methods)),
        vargottama=list(vargottama_bodies(chart)),
        dasha=DashaBlock(
            vimshottari_current=_current(DashaSystem.VIMSHOTTARI, at, vim_now),
            yogini_current=_current(DashaSystem.YOGINI, at, yog_now),
            vimshottari_mahadashas=list(vim.periods),
            yogini_mahadashas=list(yog.periods),
            vimshottari_tree=(
                _tree(list(vim.periods), vimshottari.sub_periods, 3)
                if body.include_dasha_tree
                else None
            ),
            yogini_tree=(
                _tree(list(yog.periods), yogini.sub_periods, 2) if body.include_dasha_tree else None
            ),
            balance_at_birth_years=vim.balance_years,
        ),
        panchang_at_birth=panchang_at_birth(
            chart,
            body.panchang_settings.model_copy(update={"ayanamsa": body.settings.ayanamsa}),
            region_for(body.birth.place),
        ),
        transits=transits_on_natal(chart, at),
        ashtakavarga=ashtakavarga(chart),
        findings=localize_findings(
            build_findings(chart, overrides=live_weights()[1]),
            chart,
            lang,
            seed=SIGN_KEYS[chart.planet(Planet.MOON).sign - 1],
            on=at.date(),
            at=at,
        ),
        disclaimer=t("disclaimer.guidance", lang),
    )


def matching_preview(body: MatchingPreviewIn, lang: str) -> MatchingOut:
    """Guna Milan and Manglik for two unsaved births."""
    bride = chart_or_error(body.bride, body.settings, "body.bride")
    groom = chart_or_error(body.groom, body.settings, "body.groom")
    result = match(bride, groom, body.matching)
    return MatchingOut(
        **result.model_dump(),
        text=localize_matching(result, lang),
        disclaimer=t("disclaimer.guidance", lang),
    )


# ---------------------------------------------------------------- horoscopes


def _redis() -> Any:
    """Redis client, or None when unavailable (callers then compute)."""
    import redis

    from api.settings import get_settings

    try:
        client = redis.Redis.from_url(get_settings().redis_url, socket_timeout=0.5)
        client.ping()
        return client
    except redis.exceptions.RedisError:
        return None


def live_weights() -> tuple[Any, Any]:
    """(scoring config, rule overrides) in force: admin rule edits
    (enable/disable, weight) plus the live learned model when
    ``learning.live`` is on; (None, None) = the classical library weights."""
    from api.deps import learning_state
    from horoscope.config import load_config
    from rules.findings import Override

    state = learning_state()
    admin: dict[str, Override] = dict(state.admin_overrides or {})
    live = state.live
    if live is None:
        return None, admin or None
    merged = dict(admin)
    for rid, o in live.rule_overrides().items():
        base = admin.get(rid)
        merged[rid] = Override(enabled=base.enabled if base else o.enabled, weight=o.weight)
    return live.scoring_config(load_config()), merged


def _rephraser() -> Any:
    from api.settings import get_settings
    from horoscope.llm import default_rephraser

    s = get_settings()
    return default_rephraser(s.llm_rephrase, s.llm_model)


def generic_horoscope_served(
    sign: int, kind: PeriodKind, on: dt.date, lang: str, now: datetime
) -> Horoscope:
    """Pre-generated generic horoscope from the cache; computed (and cached)
    when missing, e.g. for a past date or before the nightly job."""
    from api.deps import horoscope_versions
    from horoscope.periods import period_for
    from horoscope.service import HoroscopeCache
    from workers.generation import generic_key

    v = horoscope_versions()
    store = _redis()
    key = generic_key(sign, period_for(kind, on), lang, v)
    if store is not None:
        try:
            hit = HoroscopeCache(store).get(key, encrypted=False)
            if hit is not None:
                return hit
        except Exception:
            logger.warning("generic horoscope cache read failed")
    h = generic_horoscope(sign, kind, on, lang, v, _rephraser(), cfg=live_weights()[0])
    if store is not None:
        try:
            HoroscopeCache(store).put(key, h, now, encrypted=False)
        except Exception:
            logger.warning("generic horoscope cache write failed")
    return h


def generic_horoscope_preview(sign: int, kind: PeriodKind, on: dt.date, lang: str) -> Horoscope:
    """Freshly computed generic horoscope (console; nothing is stored)."""
    from api.deps import horoscope_versions

    return generic_horoscope(
        sign, kind, on, lang, horoscope_versions(), _rephraser(), cfg=live_weights()[0]
    )


def personal_horoscope_preview(body: HoroscopePreviewIn, lang: str) -> Horoscope:
    """Personal horoscope for unsaved birth details (console; nothing stored)."""
    from api.deps import horoscope_versions

    check_date(body.date, "body.date")
    chart = chart_or_error(body.birth, body.settings, "body.birth")
    cfg, overrides = live_weights()
    return personal_horoscope(
        chart,
        body.period.value,
        body.date,
        lang,
        horoscope_versions(),
        birth_subject(chart),
        rephraser=_rephraser(),
        cfg=cfg,
        overrides=overrides,
    )


def chart_image_preview(body: ChartImagePreviewIn, lang: str) -> tuple[bytes, str]:
    """(image bytes, media type) for unsaved birth details."""
    from engine.vargas import varga_chart
    from render.chart_svg import render_chart
    from render.png import PngUnavailableError, chart_png

    if body.division not in VARGA_DIVISIONS:
        raise ApiError(
            422,
            "validation_error",
            errors=[FieldError(loc="body.division", msg="unsupported varga")],
        )
    chart = chart_or_error(body.birth, body.settings, "body.birth")
    varga = None if body.division == 1 else varga_chart(chart, body.division, body.varga_methods)
    opts = {"style": body.style, "lang": lang, "theme": body.theme, "degrees": body.degrees}
    if body.format == "svg":
        return render_chart(chart, varga, **opts).encode("utf-8"), "image/svg+xml"
    try:
        return chart_png(chart, varga, body.scale, **opts), "image/png"
    except PngUnavailableError as exc:
        raise ApiError(503, "png_unavailable") from exc


def report_preview(body: Any, at: datetime, lang: str) -> Any:
    """Birth-chart report (doshas, yogas, Sade Sati, key events) for unsaved
    birth details. Nothing is stored."""
    from content.reports.birth import birth_report

    chart = chart_or_error(body.birth, body.settings, "body.birth")
    findings = build_findings(chart, overrides=live_weights()[1])
    return birth_report(chart, findings, lang, seed=birth_subject(chart), at=at)
