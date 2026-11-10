"""Builders shared by the live preview endpoints and the OpenAPI examples.

The API layer supplies "now"; ``engine/`` never reads a clock.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable
from datetime import datetime, timedelta

from api.i18n import t
from api.problems import ApiError
from api.schemas.common import FieldError
from api.schemas.insights import MatchingOut, MatchingPreviewIn
from api.schemas.profiles import (
    BirthDetails,
    BirthPlace,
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
from rules.findings import build_findings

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
            build_findings(chart),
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
