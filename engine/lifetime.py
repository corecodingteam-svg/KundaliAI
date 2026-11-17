"""Lifetime timing for the birth-chart report: every Sade Sati cycle with its
phases, Dhaiya (Kantaka / Ashtama Shani) periods, and a key-events timeline.

Pure and deterministic: ``as_of`` is an input, never the clock.

Events:

* whole life: Maha dasha changes, Sade Sati starts, Saturn returns (Saturn
  re-entering its natal sign, about every 29.5 years) and Rahu-Ketu returns
  (about every 18.6 years);
* within ``window`` years of ``as_of``: Antar dasha changes, Jupiter returns,
  Jupiter entering the natal Moon or Lagna sign, Saturn entering the Lagna
  sign (over the Moon it is Sade Sati), and eclipses within 3 degrees of the
  natal Sun, Moon or Lagna.

A "return" or "entry" is a direct (forward) entry into the sign; retrograde
re-entries continue the earlier stay. Rahu always moves backwards, so its
entries count, with entries within two years merged.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from engine.dasha.vimshottari import dasha_timeline
from engine.models import (
    Chart,
    DhaiyaPeriod,
    KeyEvent,
    Lifetime,
    Planet,
    SadeSatiCycle,
)
from engine.transits import eclipses, ingress_dates, saturn_periods

YEAR = timedelta(days=365.25)
ECLIPSE_ORB = 3.0
REENTRY = timedelta(days=730)


def _age(chart: Chart, at: datetime) -> float:
    return round((at - chart.moment.utc_datetime) / YEAR, 2)


def _entries(
    chart: Chart, planet: Planet, sign: int, start: datetime, end: datetime
) -> list[datetime]:
    """First direct entries of ``planet`` into ``sign`` (re-entries merged)."""
    out: list[datetime] = []
    for ing in ingress_dates(planet, start, end, chart.settings.ayanamsa, chart.settings.node_type):
        if ing.sign != sign:
            continue
        nodes = planet in (Planet.RAHU, Planet.KETU)  # always retrograde in motion
        if ing.retrograde and not nodes:
            continue  # a retrograde re-entry continues the earlier stay
        if out and ing.at - out[-1] < REENTRY:
            continue
        out.append(ing.at)
    return out


def _sep(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def _saturn(
    chart: Chart, born: datetime, end: datetime
) -> tuple[list[SadeSatiCycle], tuple[DhaiyaPeriod, ...]]:
    periods = saturn_periods(chart.planet(Planet.MOON).sign, born, end, chart.settings.ayanamsa)
    whole = [p for p in periods if p.kind == "sade_sati" and p.phase is None]
    cycles = []
    for n, p in enumerate(whole, start=1):
        phases = tuple(
            q for q in periods
            if q.kind == "sade_sati" and q.phase is not None and p.start <= q.start < p.end
        )  # fmt: skip
        cycles.append(SadeSatiCycle(number=n, start=p.start, end=p.end, phases=phases,
                                    age_start=_age(chart, p.start), age_end=_age(chart, p.end)))  # fmt: skip
    dhaiya = tuple(
        DhaiyaPeriod(kind="kantaka" if p.kind == "kantaka" else "ashtama", start=p.start,
                     end=p.end, age_start=_age(chart, p.start), age_end=_age(chart, p.end))  # fmt: skip
        for p in periods
        if p.kind in ("kantaka", "ashtama")
    )
    return cycles, dhaiya


class _Events:
    def __init__(self, chart: Chart) -> None:
        self.chart = chart
        self.items: list[KeyEvent] = []

    def add(self, kind: str, at: datetime, intensity: str, **kw: Any) -> None:
        self.items.append(
            KeyEvent(kind=kind, start=at, intensity=intensity, age=_age(self.chart, at), **kw)
        )


def _dashas(ev: _Events, born: datetime, end: datetime, w0: datetime, w1: datetime) -> None:
    for d in dasha_timeline(ev.chart, 1, born, end):
        if d.start > born:
            ev.add("maha_dasha", d.start, "major", end=d.end, planets=(d.path[0],), path=d.path)
    for d in dasha_timeline(ev.chart, 2, w0, w1):
        if w0 <= d.start < w1 and d.level == 2 and d.start > born:
            ev.add("antar_dasha", d.start, "moderate", end=d.end, planets=(d.path[1],),
                   path=d.path)  # fmt: skip


def _transits(ev: _Events, born: datetime, end: datetime, w0: datetime, w1: datetime) -> None:
    chart = ev.chart
    natal = {p.planet: p for p in chart.planets}
    moon, lagna = natal[Planet.MOON], chart.lagna.sign
    later = born + timedelta(days=365 * 5)  # a "return" needs the planet to have moved on
    for planet, kind, span, intensity in (
        (Planet.SATURN, "saturn_return", (later, end), "major"),
        (Planet.RAHU, "nodes_return", (later, end), "moderate"),
        (Planet.JUPITER, "jupiter_return", (max(later, w0), w1), "moderate"),
    ):
        sign = natal[planet].sign
        for at in _entries(chart, planet, sign, *span):
            planets = ("rahu", "ketu") if planet == Planet.RAHU else (planet.value,)
            ev.add(kind, at, intensity, planets=planets, sign=sign)
    for planet, ref, sign, kind in (
        (Planet.JUPITER, "moon", moon.sign, "jupiter_over_moon"),
        (Planet.JUPITER, "lagna", lagna, "jupiter_over_lagna"),
        (Planet.SATURN, "lagna", lagna, "saturn_over_lagna"),
    ):
        for at in _entries(chart, planet, sign, w0, w1):
            ev.add(kind, at, "moderate", planets=(planet.value,), ref=ref, sign=sign)
    points = {"sun": natal[Planet.SUN].longitude, "moon": moon.longitude,
              "lagna": chart.lagna.longitude}  # fmt: skip
    for e in eclipses(w0, w1, chart.settings.ayanamsa):
        for ref, lon in points.items():
            if _sep(e.moon_longitude, lon) <= ECLIPSE_ORB:
                big = e.type in ("total", "annular", "hybrid")
                ev.add("eclipse_on_point", e.maximum, "moderate" if big else "minor",
                       planets=("sun", "moon"), ref=ref, eclipse_type=f"{e.kind}_{e.type}")  # fmt: skip


def lifetime(chart: Chart, as_of: datetime, years: int = 100, window: int = 10) -> Lifetime:
    born = chart.moment.utc_datetime
    end = born + years * YEAR
    w0, w1 = max(born, as_of - window * YEAR), min(end, as_of + window * YEAR)
    cycles, dhaiya = _saturn(chart, born, end)
    ev = _Events(chart)
    _dashas(ev, born, end, w0, w1)
    for c in cycles:
        if c.start > born:
            ev.add("sade_sati_start", c.start, "major", end=c.end, planets=("saturn",),
                   ref="moon", sign=chart.planet(Planet.MOON).sign)  # fmt: skip
    _transits(ev, born, end, w0, w1)
    ev.items.sort(key=lambda x: (x.start, x.kind))
    return Lifetime(
        as_of=as_of.astimezone(UTC), years=years, window_years=window, sade_sati=tuple(cycles),
        current_sade_sati=next((c.number for c in cycles if c.start <= as_of < c.end), None),
        dhaiya=dhaiya, events=tuple(ev.items),
    )  # fmt: skip
