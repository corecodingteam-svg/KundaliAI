"""Vimshottari dasha (BPHS ch. 46): 120-year cycle, 5 levels.

The first Mahadasha is ruled by the lord of the Moon's birth nakshatra; the
fraction of the nakshatra still to be traversed by the Moon gives the balance
of that Mahadasha at birth. Sub-periods (Antar ... Prana) start with the
parent's own lord and are proportional to each lord's years.
"""

from __future__ import annotations

from datetime import datetime

from engine.chart import nakshatra_pada
from engine.constants import NAKSHATRA_LORDS
from engine.dasha.base import (
    US_PER_DAY,
    DashaCycle,
    Lord,
    active_chain,
    make_period,
    subdivide,
    timeline,
    to_us,
)
from engine.ephemeris import norm360
from engine.models import Chart, Dasha, DashaPeriod, DashaSettings, DashaSystem, Planet

YEARS: dict[Planet, int] = {
    Planet.KETU: 7,
    Planet.VENUS: 20,
    Planet.SUN: 6,
    Planet.MOON: 10,
    Planet.MARS: 7,
    Planet.RAHU: 18,
    Planet.JUPITER: 16,
    Planet.SATURN: 19,
    Planet.MERCURY: 17,
}
SEQUENCE = DashaCycle(
    system=DashaSystem.VIMSHOTTARI,
    lords=tuple(Lord(p.value, p, YEARS[p]) for p in NAKSHATRA_LORDS),
    max_levels=5,
)
CYCLE_YEARS = SEQUENCE.total_years  # 120


def year_us(settings: DashaSettings) -> int:
    """One dasha year in integer microseconds."""
    return round(settings.year_days * US_PER_DAY)


def nakshatra_progress(moon_longitude: float) -> tuple[int, float]:
    """Birth nakshatra (1-27) and the fraction of it already traversed."""
    lon = norm360(moon_longitude)
    nak, _ = nakshatra_pada(lon)
    elapsed = (lon * 27.0 / 360.0) - (nak - 1)
    return nak, min(max(elapsed, 0.0), 1.0 - 1e-15)


def vimshottari_from_moon(
    moon_longitude: float, birth_utc: datetime, settings: DashaSettings | None = None
) -> Dasha:
    """Mahadashas from the Moon's sidereal longitude at birth.

    Covers from the start of the birth Mahadasha (before birth) until at least
    120 years after birth.
    """
    settings = settings or DashaSettings()
    nak, elapsed = nakshatra_progress(moon_longitude)
    first = (nak - 1) % 9
    y_us = year_us(settings)
    birth_us = to_us(birth_utc)

    first_years = SEQUENCE.lords[first].years
    start = birth_us - round(elapsed * first_years * y_us)
    horizon = birth_us + CYCLE_YEARS * y_us
    periods: list[DashaPeriod] = []
    k = 0
    while start < horizon:
        lord = SEQUENCE.lords[(first + k) % 9]
        end = start + lord.years * y_us
        periods.append(make_period(SEQUENCE, 1, lord, (lord.name,), start, end))
        start, k = end, k + 1

    return Dasha(
        system=DashaSystem.VIMSHOTTARI,
        settings=settings,
        birth_utc=birth_utc,
        moon_longitude=moon_longitude,
        birth_nakshatra=nak,
        elapsed_fraction=elapsed,
        balance_years=(1.0 - elapsed) * first_years,
        periods=tuple(periods),
    )


def vimshottari(chart: Chart, settings: DashaSettings | None = None) -> Dasha:
    """Vimshottari dasha for a D1 chart."""
    return vimshottari_from_moon(
        chart.planet(Planet.MOON).longitude, chart.moment.utc_datetime, settings
    )


def sub_periods(period: DashaPeriod) -> tuple[DashaPeriod, ...]:
    """Next-level periods of a Vimshottari period (Antar of a Maha, etc.)."""
    return subdivide(SEQUENCE, period)


def current_periods(dasha: Dasha, at: datetime, levels: int = 5) -> tuple[DashaPeriod, ...]:
    """Active Maha, Antar, Pratyantar, Sookshma, Prana (first ``levels``) at ``at``."""
    return active_chain(SEQUENCE, dasha.periods, at, levels)


def dasha_timeline(
    chart: Chart,
    levels: int,
    from_date: datetime,
    to_date: datetime,
    settings: DashaSettings | None = None,
) -> list[DashaPeriod]:
    """Periods at levels 1..``levels`` overlapping [from_date, to_date), depth-first.

    Stable ordering makes it suitable for cursor pagination in the API.
    """
    return timeline(SEQUENCE, vimshottari(chart, settings).periods, levels, from_date, to_date)
