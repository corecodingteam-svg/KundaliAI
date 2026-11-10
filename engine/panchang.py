"""Panchang: tithi, vara, nakshatra, yoga, karana, lunar month, sun/moon
rise and set, Rahu Kaal, Yamaganda, Gulika, Abhijit and Brahma muhurat.

The Hindu day runs from sunrise to the next sunrise. For a civil date we take
the first sunrise after local midnight; each element is reported for every
span that overlaps [sunrise, next sunrise), the first being the one prevailing
at sunrise. Boundaries are found by Newton iteration on the relevant angle
(converges to < 0.1 ms). Method choices: docs/adr/0004-panchang-transits-matching.md.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

import yaml

from engine.constants import (
    GULIKA_PART,
    MASA_KEYS,
    NAKSHATRA_KEYS,
    RAHU_KAAL_PART,
    TITHI_KEYS,
    VARA_LORDS,
    YAMAGANDA_PART,
    YOGA_KEYS,
    karana_key,
)
from engine.ephemeris import Session, session
from engine.geo import datetime_from_jd, julian_day_ut
from engine.models import (
    LunarMonth,
    Panchang,
    PanchangSettings,
    PanchangSpan,
    Planet,
    TimeWindow,
)

_Angle = Callable[[float], tuple[float, float]]  # jd -> (angle in [0,360), deg/day)
_TOL_DAYS = 1e-9
REGIONS_FILE = Path(__file__).resolve().parent / "tables" / "month_system_regions.yaml"


class PanchangError(ValueError):
    """No sunrise/sunset at this place and date (polar day or night)."""


def _crossing(f: _Angle, target: float, t0: float, direction: int) -> float:
    """JD where angle f reaches ``target`` (mod 360), searching forward
    (direction=+1) or backward (-1) from ``t0``."""
    a, rate = f(t0)
    gap = (target - a) % 360.0 if direction > 0 else -((a - target) % 360.0)
    t = t0 + gap / rate
    for _ in range(50):
        a, rate = f(t)
        step = (((target - a) + 180.0) % 360.0 - 180.0) / rate
        t += step
        if abs(step) < _TOL_DAYS:
            break
    return t


def _spans(
    f: _Angle,
    count: int,
    key: Callable[[int], str],
    sunrise: float,
    next_sunrise: float,
    tz: ZoneInfo,
) -> tuple[PanchangSpan, ...]:
    seg = 360.0 / count
    a, _ = f(sunrise)
    i = min(int(a * count // 360.0), count - 1)
    start = _crossing(f, i * seg, sunrise, -1)
    out: list[PanchangSpan] = []
    while start < next_sunrise:
        end = _crossing(f, ((i + 1) % count) * seg, start, +1)
        out.append(
            PanchangSpan(
                number=i + 1,
                key=key(i + 1),
                start=datetime_from_jd(start).astimezone(tz),
                end=datetime_from_jd(end).astimezone(tz),
            )
        )
        start, i = end, (i + 1) % count
    return tuple(out)


def _window(a: float, b: float, tz: ZoneInfo) -> TimeWindow:
    return TimeWindow(
        start=datetime_from_jd(a).astimezone(tz), end=datetime_from_jd(b).astimezone(tz)
    )


def _local_midnight_jd(day: date, tz: ZoneInfo) -> float:
    return julian_day_ut(datetime.combine(day, time(0), tzinfo=tz))


def _months(
    s: Session, elong: _Angle, sunrise: float, paksha: str
) -> tuple[LunarMonth, LunarMonth]:
    """(amanta, purnimanta). Amanta month from the Sun's sign at the bounding
    new moons; adhika (leap) when no sankranti falls between them. Purnimanta
    is the next month during Krishna paksha."""
    prev_nm = _crossing(elong, 0.0, sunrise, -1)
    next_nm = _crossing(elong, 0.0, sunrise, +1)
    s1 = int(s.sidereal(prev_nm, Planet.SUN).longitude // 30.0) + 1
    s2 = int(s.sidereal(next_nm, Planet.SUN).longitude // 30.0) + 1
    adhika = s1 == s2
    number = s1 % 12 + 1
    amanta = LunarMonth(
        system="amanta", number=number, key=f"masa.{MASA_KEYS[number - 1]}", adhika=adhika
    )
    p_number = number % 12 + 1 if paksha == "krishna" else number
    purnimanta = LunarMonth(
        system="purnimanta", number=p_number, key=f"masa.{MASA_KEYS[p_number - 1]}", adhika=adhika
    )
    return amanta, purnimanta


@lru_cache(maxsize=1)
def purnimanta_regions() -> frozenset[str]:
    """GeoNames region codes that use Purnimanta (engine/tables/month_system_regions.yaml)."""
    data = yaml.safe_load(REGIONS_FILE.read_text(encoding="utf-8"))
    return frozenset(data["purnimanta"])


def month_system_for(
    setting: str, region: str | None
) -> tuple[Literal["amanta", "purnimanta"], Literal["user", "region", "default"]]:
    """The month system to show and why: a user preference wins; otherwise the
    region decides; with no region, Amanta."""
    if setting == "amanta":
        return "amanta", "user"
    if setting == "purnimanta":
        return "purnimanta", "user"
    if region is None:
        return "amanta", "default"
    return ("purnimanta" if region in purnimanta_regions() else "amanta"), "region"


def panchang(
    day: date,
    latitude: float,
    longitude: float,
    tz_name: str,
    settings: PanchangSettings | None = None,
    region: str | None = None,
) -> Panchang:
    """Panchang for a civil date at a place.

    ``region`` is the GeoNames "<country>.<admin1>" code of the place (e.g.
    "IN.36" for Uttar Pradesh); with ``month_system="auto"`` it selects
    Purnimanta or Amanta. Both month names are always returned.
    """
    settings = settings or PanchangSettings()
    tz = ZoneInfo(tz_name)
    jd0 = _local_midnight_jd(day, tz)
    jd1 = _local_midnight_jd(day + timedelta(days=1), tz)
    rise = settings.sunrise

    with session(settings.ayanamsa) as s:

        def need(value: float | None, what: str) -> float:
            if value is None:
                raise PanchangError(f"no {what} at lat {latitude} on {day.isoformat()}")
            return value

        sr = need(s.rise_set(jd0, Planet.SUN, "rise", latitude, longitude, rise), "sunrise")
        ss = need(s.rise_set(sr, Planet.SUN, "set", latitude, longitude, rise), "sunset")
        nsr = need(
            s.rise_set(ss, Planet.SUN, "rise", latitude, longitude, rise), "next sunrise"
        )  # i18n: ignore (error detail key)
        pss = need(s.rise_set(sr - 1.0, Planet.SUN, "set", latitude, longitude, rise), "sunset")
        mr = s.rise_set(jd0, Planet.MOON, "rise", latitude, longitude, rise)
        ms = s.rise_set(jd0, Planet.MOON, "set", latitude, longitude, rise)

        def sun_moon(jd: float) -> tuple[float, float, float, float]:
            sun = s.sidereal(jd, Planet.SUN)
            moon = s.sidereal(jd, Planet.MOON)
            return sun.longitude, sun.speed, moon.longitude, moon.speed

        def elong(jd: float) -> tuple[float, float]:
            sl, sv, ml, mv = sun_moon(jd)
            return (ml - sl) % 360.0, mv - sv

        def moon(jd: float) -> tuple[float, float]:
            _, _, ml, mv = sun_moon(jd)
            return ml, mv

        def yoga(jd: float) -> tuple[float, float]:
            sl, sv, ml, mv = sun_moon(jd)
            return (ml + sl) % 360.0, mv + sv

        tithis = _spans(elong, 30, lambda n: f"tithi.{TITHI_KEYS[n - 1]}", sr, nsr, tz)
        nakshatras = _spans(moon, 27, lambda n: f"nakshatra.{NAKSHATRA_KEYS[n - 1]}", sr, nsr, tz)
        yogas = _spans(yoga, 27, lambda n: f"yoga.{YOGA_KEYS[n - 1]}", sr, nsr, tz)
        karanas = _spans(elong, 60, lambda n: f"karana.{karana_key(n)}", sr, nsr, tz)
        paksha = "shukla" if tithis[0].number <= 15 else "krishna"
        month_amanta, month_purnimanta = _months(s, elong, sr, paksha)

    vara = (day.weekday() + 1) % 7 + 1
    system, reason = month_system_for(settings.month_system, region)
    day_len, night_len = ss - sr, sr - pss

    def eighth(part: int) -> TimeWindow:
        return _window(sr + (part - 1) * day_len / 8, sr + part * day_len / 8, tz)

    return Panchang(
        date=day,
        latitude=latitude,
        longitude=longitude,
        tz_name=tz_name,
        settings=settings,
        sunrise=datetime_from_jd(sr).astimezone(tz),
        sunset=datetime_from_jd(ss).astimezone(tz),
        next_sunrise=datetime_from_jd(nsr).astimezone(tz),
        moonrise=datetime_from_jd(mr).astimezone(tz) if mr is not None and mr < jd1 else None,
        moonset=datetime_from_jd(ms).astimezone(tz) if ms is not None and ms < jd1 else None,
        vara=vara,
        vara_lord=VARA_LORDS[vara - 1],
        paksha=paksha,
        tithis=tithis,
        nakshatras=nakshatras,
        yogas=yogas,
        karanas=karanas,
        region=region,
        month=month_amanta if system == "amanta" else month_purnimanta,
        month_amanta=month_amanta,
        month_purnimanta=month_purnimanta,
        month_system_reason=reason,
        rahu_kaal=eighth(RAHU_KAAL_PART[vara]),
        yamaganda=eighth(YAMAGANDA_PART[vara]),
        gulika_kaal=eighth(GULIKA_PART[vara]),
        abhijit_muhurat=_window(sr + 7 * day_len / 15, sr + 8 * day_len / 15, tz),
        abhijit_auspicious=not (settings.abhijit_wednesday_exception and vara == 4),
        brahma_muhurat=_window(sr - 2 * night_len / 15, sr - night_len / 15, tz),
    )
