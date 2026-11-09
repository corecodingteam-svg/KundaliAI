"""Yogini dasha: 8 yoginis, 36-year cycle, 2 levels (Maha + Antar).

Starting yogini: (birth nakshatra number + 3) mod 8, with remainder 1 =
Mangala ... 7 = Siddha, 0 = Sankata. Balance at birth uses the same
nakshatra-fraction rule as Vimshottari. Source: BPHS ch. 46 (Yogini dasha).
"""

from __future__ import annotations

from datetime import datetime

from engine.dasha.base import DashaCycle, Lord, active_chain, make_period, subdivide, to_us
from engine.dasha.vimshottari import nakshatra_progress, year_us
from engine.models import Chart, Dasha, DashaPeriod, DashaSettings, DashaSystem, Planet

SEQUENCE = DashaCycle(
    system=DashaSystem.YOGINI,
    lords=(
        Lord("mangala", Planet.MOON, 1),
        Lord("pingala", Planet.SUN, 2),
        Lord("dhanya", Planet.JUPITER, 3),
        Lord("bhramari", Planet.MARS, 4),
        Lord("bhadrika", Planet.MERCURY, 5),
        Lord("ulka", Planet.SATURN, 6),
        Lord("siddha", Planet.VENUS, 7),
        Lord("sankata", Planet.RAHU, 8),
    ),
    max_levels=2,
)
CYCLE_YEARS = SEQUENCE.total_years  # 36
HORIZON_YEARS = 120


def first_yogini_index(nakshatra: int) -> int:
    """0-based index into SEQUENCE of the yogini running at birth."""
    remainder = (nakshatra + 3) % 8
    return (remainder - 1) % 8  # remainder 0 -> Sankata (index 7)


def yogini_from_moon(
    moon_longitude: float, birth_utc: datetime, settings: DashaSettings | None = None
) -> Dasha:
    """Yogini mahadashas from birth until at least 120 years after birth."""
    settings = settings or DashaSettings()
    nak, elapsed = nakshatra_progress(moon_longitude)
    first = first_yogini_index(nak)
    y_us = year_us(settings)
    birth_us = to_us(birth_utc)
    first_years = SEQUENCE.lords[first].years
    start = birth_us - round(elapsed * first_years * y_us)
    horizon = birth_us + HORIZON_YEARS * y_us
    periods: list[DashaPeriod] = []
    k = 0
    while start < horizon:
        lord = SEQUENCE.lords[(first + k) % 8]
        end = start + lord.years * y_us
        periods.append(make_period(SEQUENCE, 1, lord, (lord.name,), start, end))
        start, k = end, k + 1
    return Dasha(
        system=DashaSystem.YOGINI,
        settings=settings,
        birth_utc=birth_utc,
        moon_longitude=moon_longitude,
        birth_nakshatra=nak,
        elapsed_fraction=elapsed,
        balance_years=(1.0 - elapsed) * first_years,
        periods=tuple(periods),
    )


def yogini(chart: Chart, settings: DashaSettings | None = None) -> Dasha:
    """Yogini dasha for a D1 chart."""
    return yogini_from_moon(
        chart.planet(Planet.MOON).longitude, chart.moment.utc_datetime, settings
    )


def sub_periods(period: DashaPeriod) -> tuple[DashaPeriod, ...]:
    """Antar periods of a Yogini Mahadasha."""
    return subdivide(SEQUENCE, period)


def current_periods(dasha: Dasha, at: datetime, levels: int = 2) -> tuple[DashaPeriod, ...]:
    """Active Maha and Antar yogini at ``at``."""
    return active_chain(SEQUENCE, dasha.periods, at, levels)
