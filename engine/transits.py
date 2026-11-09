"""Transits (gochar): positions, natal houses, Sade Sati / Dhaiya, sign
ingresses, retrograde stations, eclipses and fast daily tables.

All times are UTC. Event times are refined by bisection to < 0.1 s.
Method choices: docs/adr/0004-panchang-transits-matching.md.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

import swisseph as swe

from engine.chart import nakshatra_pada, sign_distance, sign_of
from engine.ephemeris import Session, session
from engine.geo import datetime_from_jd, julian_day_ut
from engine.models import (
    Ayanamsa,
    Chart,
    ChartSettings,
    Eclipse,
    Ingress,
    NatalTransit,
    NodeType,
    Planet,
    SaturnPhase,
    SaturnStatus,
    Station,
    TransitPosition,
    TransitReport,
)

TRANSIT_PLANETS = (
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.MERCURY,
    Planet.JUPITER,
    Planet.VENUS,
    Planet.SATURN,
    Planet.RAHU,
    Planet.KETU,
)
# Scan step (days) per planet: small enough that a sign cannot be entered and
# left again within one step, even around a station.
_STEP = {Planet.MOON: 0.25}
_DEFAULT_STEP = 1.0
_BISECT_DAYS = 1e-6  # ~0.09 s

# Saturn relative to the natal Moon sign (inclusive count).
SADE_SATI_PHASES = {12: 1, 1: 2, 2: 3}
DHAIYA = {4: "kantaka", 8: "ashtama"}
_SATURN_WINDOW_YEARS = 32  # > one Saturn cycle (29.5 y) either side
# Runs separated by a shorter gap belong to one period: Saturn left the signs
# and came back by retrogression. A genuinely new Sade Sati is ~22 years away.
_MERGE_GAP = timedelta(days=3 * 365)


def _position(s: Session, jd: float, planet: Planet, node_type: NodeType) -> TransitPosition:
    b = s.sidereal(jd, planet, node_type)
    sign = sign_of(b.longitude)
    nak, pada = nakshatra_pada(b.longitude)
    return TransitPosition(
        planet=planet,
        longitude=b.longitude,
        sign=sign,
        degree_in_sign=b.longitude - (sign - 1) * 30.0,
        nakshatra=nak,
        pada=pada,
        speed=b.speed,
        retrograde=b.retrograde,
    )


def transit_positions(
    at: datetime,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
    node_type: NodeType = NodeType.MEAN,
) -> tuple[TransitPosition, ...]:
    """Sidereal positions of the nine grahas at an aware datetime."""
    jd = julian_day_ut(at)
    with session(ayanamsa) as s:
        return tuple(_position(s, jd, p, node_type) for p in TRANSIT_PLANETS)


# ---------------------------------------------------------------- event search


def _bisect(pred: Callable[[float], bool], lo: float, hi: float) -> float:
    """First JD in (lo, hi] where pred flips from pred(lo) (pred monotone on the bracket)."""
    start = pred(lo)
    while hi - lo > _BISECT_DAYS:
        mid = (lo + hi) / 2
        if pred(mid) == start:
            lo = mid
        else:
            hi = mid
    return hi


def _jd_range(start: datetime, end: datetime) -> tuple[float, float]:
    if end <= start:
        raise ValueError("end must be after start")
    return julian_day_ut(start), julian_day_ut(end)


def ingress_dates(
    planet: Planet,
    start: datetime,
    end: datetime,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
    node_type: NodeType = NodeType.MEAN,
) -> tuple[Ingress, ...]:
    """Every sidereal sign change of ``planet`` in [start, end), including
    retrograde re-entries."""
    j0, j1 = _jd_range(start, end)
    step = _STEP.get(planet, _DEFAULT_STEP)
    out: list[Ingress] = []
    with session(ayanamsa) as s:

        def sign_at(jd: float) -> int:
            return sign_of(s.sidereal(jd, planet, node_type).longitude)

        t, cur = j0, sign_at(j0)
        while t < j1:
            nxt = min(t + step, j1)
            new = sign_at(nxt)
            if new != cur:
                at = _bisect(lambda x, c=cur: sign_at(x) != c, t, nxt)  # type: ignore[misc]
                body = s.sidereal(at, planet, node_type)
                out.append(
                    Ingress(
                        planet=planet,
                        sign=sign_of(body.longitude),
                        at=datetime_from_jd(at),
                        retrograde=body.retrograde,
                    )
                )
            t, cur = nxt, new
    return tuple(out)


def stations(
    planet: Planet,
    start: datetime,
    end: datetime,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
) -> tuple[Station, ...]:
    """Retrograde and direct stations (longitude speed changes sign).
    The Sun, Moon and mean nodes never station; true nodes are not scanned."""
    if planet in (Planet.SUN, Planet.MOON, Planet.RAHU, Planet.KETU):
        return ()
    j0, j1 = _jd_range(start, end)
    out: list[Station] = []
    with session(ayanamsa) as s:

        def retro(jd: float) -> bool:
            return s.sidereal(jd, planet).speed < 0

        t, cur = j0, retro(j0)
        while t < j1:
            nxt = min(t + _DEFAULT_STEP, j1)
            new = retro(nxt)
            if new != cur:
                at = _bisect(retro, t, nxt)
                out.append(
                    Station(
                        planet=planet,
                        kind="retrograde" if new else "direct",
                        at=datetime_from_jd(at),
                        longitude=s.sidereal(at, planet).longitude,
                    )
                )
            t, cur = nxt, new
    return tuple(out)


_SOLAR_TYPES = (
    (swe.ECL_ANNULAR_TOTAL, "hybrid"),
    (swe.ECL_TOTAL, "total"),
    (swe.ECL_ANNULAR, "annular"),
    (swe.ECL_PARTIAL, "partial"),
)
_LUNAR_TYPES = (
    (swe.ECL_TOTAL, "total"),
    (swe.ECL_PARTIAL, "partial"),
    (swe.ECL_PENUMBRAL, "penumbral"),
)


def eclipses(
    start: datetime,
    end: datetime,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
) -> tuple[Eclipse, ...]:
    """Solar and lunar eclipses (global maximum) in [start, end), by time."""
    j0, j1 = _jd_range(start, end)
    out: list[Eclipse] = []
    with session(ayanamsa) as s:
        for kind, finder, types in (
            ("solar", s.next_solar_eclipse, _SOLAR_TYPES),
            ("lunar", s.next_lunar_eclipse, _LUNAR_TYPES),
        ):
            t = j0
            while True:
                flags, jd = finder(t)
                if jd >= j1 or jd <= 0:
                    break
                etype = next(name for bit, name in types if flags & bit)
                sun = s.sidereal(jd, Planet.SUN).longitude
                moon = s.sidereal(jd, Planet.MOON).longitude
                out.append(
                    Eclipse(
                        kind=kind,
                        type=etype,
                        maximum=datetime_from_jd(jd),
                        sun_longitude=sun,
                        moon_longitude=moon,
                        nakshatra=nakshatra_pada(moon)[0],
                    )
                )
                t = jd + 1.0
    return tuple(sorted(out, key=lambda e: e.maximum))


# ---------------------------------------------------------------- Saturn periods


def _runs(
    ingresses: tuple[Ingress, ...],
    start_sign: int,
    start: datetime,
    end: datetime,
    member: Callable[[int], bool],
) -> list[tuple[datetime, datetime, list[tuple[int, datetime, datetime]]]]:
    """Maximal intervals where ``member(sign)`` holds, with per-sign sub-spans."""
    segments: list[tuple[int, datetime, datetime]] = []
    cur_sign, cur_start = start_sign, start
    for ing in ingresses:
        segments.append((cur_sign, cur_start, ing.at))
        cur_sign, cur_start = ing.sign, ing.at
    segments.append((cur_sign, cur_start, end))

    runs: list[tuple[datetime, datetime, list[tuple[int, datetime, datetime]]]] = []
    for seg in segments:
        if not member(seg[0]):
            continue
        if runs and seg[1] - runs[-1][1] < _MERGE_GAP:
            runs[-1] = (runs[-1][0], seg[2], [*runs[-1][2], seg])
        else:
            runs.append((seg[1], seg[2], [seg]))
    return runs


def saturn_periods(
    moon_sign: int,
    start: datetime,
    end: datetime,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
) -> tuple[SaturnPhase, ...]:
    """Sade Sati (whole period, phase=None, plus phases 1-3) and Dhaiya
    (Kantaka / Ashtama) periods in [start, end).

    A period runs from Saturn's first entry into the sign(s) until its final
    exit, so retrograde back-and-forth (even briefly leaving and re-entering)
    stays within one period. Each phase spans Saturn's first entry into that
    phase's sign until its last exit, so phases can overlap around stations. Periods
    already running at ``start`` (or still running at ``end``) are clipped.
    """
    ingresses = ingress_dates(Planet.SATURN, start, end, ayanamsa)
    first_sign = transit_sign(Planet.SATURN, start, ayanamsa)

    def rel(sign: int) -> int:
        return sign_distance(moon_sign, sign)

    out: list[SaturnPhase] = []
    for a, b, segs in _runs(
        ingresses, first_sign, start, end, lambda s: rel(s) in SADE_SATI_PHASES
    ):
        out.append(SaturnPhase(kind="sade_sati", phase=None, start=a, end=b))
        for phase in (1, 2, 3):
            spans = [(x, y) for sign, x, y in segs if SADE_SATI_PHASES[rel(sign)] == phase]
            if spans:
                out.append(
                    SaturnPhase(kind="sade_sati", phase=phase, start=spans[0][0], end=spans[-1][1])
                )
    for house, kind in DHAIYA.items():
        for a, b, _segs in _runs(ingresses, first_sign, start, end, lambda s, h=house: rel(s) == h):  # type: ignore[misc]
            out.append(SaturnPhase(kind=kind, start=a, end=b))
    return tuple(sorted(out, key=lambda p: (p.start, p.phase or 0)))


def transit_sign(planet: Planet, at: datetime, ayanamsa: Ayanamsa = Ayanamsa.LAHIRI) -> int:
    """Sidereal sign of a planet at an instant."""
    with session(ayanamsa) as s:
        return sign_of(s.sidereal(julian_day_ut(at), planet).longitude)


def saturn_status(
    moon_sign: int, at: datetime, ayanamsa: Ayanamsa = Ayanamsa.LAHIRI
) -> SaturnStatus:
    """Sade Sati / Dhaiya status at ``at``: the current period if active,
    otherwise the next one."""
    window = timedelta(days=round(_SATURN_WINDOW_YEARS * 365.25))
    periods = saturn_periods(moon_sign, at - window, at + window, ayanamsa)

    def pick(pred: Callable[[SaturnPhase], bool]) -> tuple[bool, SaturnPhase | None]:
        cands = [p for p in periods if pred(p)]
        current = next((p for p in cands if p.start <= at < p.end), None)
        if current:
            return True, current
        return False, next((p for p in cands if p.start > at), None)

    ss_active, ss = pick(lambda p: p.kind == "sade_sati" and p.phase is None)
    dh_active, dh = pick(lambda p: p.kind in ("kantaka", "ashtama"))
    # Current phase from Saturn's actual sign (phases overlap around stations);
    # outside the three signs during a retrograde gap there is no phase.
    phase_no = SADE_SATI_PHASES.get(
        sign_distance(moon_sign, transit_sign(Planet.SATURN, at, ayanamsa))
    )
    phase = None
    if ss_active and ss is not None and phase_no is not None:
        phase = next(
            (
                p
                for p in periods
                if p.kind == "sade_sati" and p.phase == phase_no and ss.start <= p.start < ss.end
            ),
            None,
        )
    return SaturnStatus(
        at=at,
        moon_sign=moon_sign,
        sade_sati_active=ss_active,
        sade_sati_phase=phase_no if ss_active else None,
        sade_sati=ss,
        sade_sati_phase_period=phase,
        dhaiya_active=dh_active,
        dhaiya=dh,
    )


def transits_on_natal(chart: Chart, at: datetime) -> TransitReport:
    """Transit positions with houses from the natal Lagna and Moon (whole
    sign), plus Sade Sati / Dhaiya status. ``at`` is passed in, never read
    from a clock."""
    st: ChartSettings = chart.settings
    lagna_sign = chart.lagna.sign
    moon_sign = chart.planet(Planet.MOON).sign
    positions = tuple(
        NatalTransit(
            **p.model_dump(),
            house_from_lagna=sign_distance(lagna_sign, p.sign),
            house_from_moon=sign_distance(moon_sign, p.sign),
        )
        for p in transit_positions(at, st.ayanamsa, st.node_type)
    )
    return TransitReport(
        at=at.astimezone(UTC),
        settings=st,
        positions=positions,
        saturn=saturn_status(moon_sign, at, st.ayanamsa),
    )


# ---------------------------------------------------------------- daily tables


@dataclass(frozen=True, slots=True)
class DailyTable:
    """Sidereal positions at a fixed UTC time on consecutive days (for
    horoscope scoring). ``longitudes[planet][i]`` is day ``dates[i]``."""

    dates: tuple[date, ...]
    longitudes: dict[Planet, tuple[float, ...]]
    speeds: dict[Planet, tuple[float, ...]]

    def sign(self, planet: Planet, i: int) -> int:
        return sign_of(self.longitudes[planet][i])


def daily_positions(
    first: date,
    days: int,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
    node_type: NodeType = NodeType.MEAN,
    hour_utc: float = 0.5,
) -> DailyTable:
    """Positions of the nine grahas at ``hour_utc`` (default 00:30 UTC =
    06:00 IST) for ``days`` consecutive days."""
    jd0 = julian_day_ut(datetime(first.year, first.month, first.day, tzinfo=UTC)) + hour_utc / 24
    lons: dict[Planet, list[float]] = {p: [] for p in TRANSIT_PLANETS}
    spd: dict[Planet, list[float]] = {p: [] for p in TRANSIT_PLANETS}
    with session(ayanamsa) as s:
        for i in range(days):
            jd = jd0 + i
            for p in TRANSIT_PLANETS:
                if p is Planet.KETU:
                    rahu_lon = lons[Planet.RAHU][-1]
                    lons[p].append((rahu_lon + 180.0) % 360.0)
                    spd[p].append(spd[Planet.RAHU][-1])
                    continue
                b = s.sidereal(jd, p, node_type)
                lons[p].append(b.longitude)
                spd[p].append(b.speed)
    return DailyTable(
        dates=tuple(first + timedelta(days=i) for i in range(days)),
        longitudes={p: tuple(v) for p, v in lons.items()},
        speeds={p: tuple(v) for p, v in spd.items()},
    )
