"""Varshphal-lite: the sidereal solar return and the Muntha.

The solar return (Varsha Pravesh) is the moment the transiting Sun returns
to its exact natal sidereal longitude (Tajika uses the sidereal zodiac with
the same ayanamsa as the natal chart). The annual chart is a D1 chart cast
for that moment at the birth place. The Muntha moves one sign a year from
the natal Lagna: sign = natal Lagna sign + completed years.

Full Tajika (Varshesha, Sahams, Mudda dasha, Tajika aspects) is post-launch
(CLAUDE.md Part 5, Step 10). Choices: docs/adr/0007-horoscopes.md.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from engine.chart import build_chart
from engine.ephemeris import session
from engine.geo import datetime_from_jd, julian_day_ut
from engine.models import BirthInput, Chart, Planet

_TOLERANCE_DAYS = 1e-6  # ~0.09 s


def _diff(s_lon: float, natal: float) -> float:
    """Signed angular difference in (-180, 180]."""
    return (s_lon - natal + 180.0) % 360.0 - 180.0


def solar_return(chart: Chart, year: int) -> datetime:
    """UTC moment in ``year`` when the sidereal Sun returns to its natal
    longitude (searched within ±4 days of the birthday)."""
    natal = chart.planet(Planet.SUN).longitude
    born = chart.moment.utc_datetime
    try:
        guess = born.replace(year=year)
    except ValueError:  # 29 February
        guess = born.replace(year=year, day=28)
    lo, hi = julian_day_ut(guess - timedelta(days=4)), julian_day_ut(guess + timedelta(days=4))
    with session(chart.settings.ayanamsa) as s:

        def f(jd: float) -> float:
            return _diff(s.sidereal(jd, Planet.SUN).longitude, natal)

        if f(lo) > 0 or f(hi) < 0:
            raise ValueError("solar return not bracketed")
        while hi - lo > _TOLERANCE_DAYS:
            mid = (lo + hi) / 2
            if f(mid) < 0:
                lo = mid
            else:
                hi = mid
    return datetime_from_jd((lo + hi) / 2).astimezone(UTC)


def varsha_containing(chart: Chart, on: date) -> tuple[datetime, datetime, int]:
    """(this solar return, next solar return, completed years) for the
    Varsha (annual period) that contains the local date ``on``."""
    year = on.year
    sr = solar_return(chart, year)
    if sr.date() > on:
        year -= 1
        sr = solar_return(chart, year)
    return sr, solar_return(chart, year + 1), year - chart.moment.utc_datetime.year


def annual_chart(chart: Chart, moment: datetime) -> Chart:
    """D1 chart for the solar return moment at the birth place."""
    b = chart.birth
    if b.manual_utc_offset is not None:
        local = (moment + b.manual_utc_offset).replace(tzinfo=None)
    else:
        local = moment.astimezone(ZoneInfo(b.tz_name)).replace(tzinfo=None)
    return build_chart(
        BirthInput(
            local_date=local.date(),
            local_time=time(local.hour, local.minute, local.second, local.microsecond),
            tz_name=b.tz_name,
            latitude=b.latitude,
            longitude=b.longitude,
            manual_utc_offset=b.manual_utc_offset,
        ),
        chart.settings,
    )


def muntha_sign(chart: Chart, completed_years: int) -> int:
    """Muntha sign: natal Lagna sign advanced one sign per completed year."""
    return (chart.lagna.sign - 1 + completed_years) % 12 + 1
