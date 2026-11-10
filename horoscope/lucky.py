"""Lucky colour, number and time window (rule-based; ADR 0007).

1. Candidates, in order: the day lord (vara lord of the date), the lord of
   the reference sign (Moon sign for generic, Lagna for personal), and for
   personal horoscopes the running Mahadasha lord.
2. Each candidate scores +1 if its transit that day is favourable from the
   natal Moon (gochar table), +0.5 if it is a natural friend of (or is) the
   reference sign lord. The highest wins; ties go to the earlier candidate.
3. Colour and number are the traditional ones of the winning planet (Navagraha
   colours; Vedic numerology: Sun 1, Moon 2, Jupiter 3, Rahu 4, Mercury 5,
   Venus 6, Ketu 7, Saturn 8, Mars 9).
4. Time window: the first daytime hora (Chaldean order from the day lord,
   sunrise to sunset in twelve equal parts) ruled by the winning planet that
   does not overlap Rahu Kaal; failing that, the day lord's first such hora;
   failing that (nodes, polar days), none.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time

from engine.chart import sign_distance
from engine.constants import NATURAL_FRIENDSHIP, SIGN_LORDS, VARA_LORDS
from engine.models import Planet, Relationship
from engine.panchang import PanchangError, panchang
from horoscope.config import ScoringConfig

COLOUR = {
    "sun": "red", "moon": "white", "mars": "coral_red", "mercury": "green",
    "jupiter": "yellow", "venus": "pink", "saturn": "dark_blue", "rahu": "grey", "ketu": "brown",
}  # fmt: skip
NUMBER = {
    "sun": 1,
    "moon": 2,
    "jupiter": 3,
    "rahu": 4,
    "mercury": 5,
    "venus": 6,
    "ketu": 7,
    "saturn": 8,
    "mars": 9,
}
CHALDEAN = ("saturn", "jupiter", "mars", "sun", "venus", "mercury", "moon")
_FRIENDLY = {Relationship.FRIEND, Relationship.GREAT_FRIEND}


@dataclass(frozen=True)
class Place:
    name_key: str
    latitude: float
    longitude: float
    tz_name: str


NEW_DELHI = Place("place.new_delhi", 28.6139, 77.2090, "Asia/Kolkata")


@dataclass(frozen=True)
class Lucky:
    on: date
    planet: str
    reason: str  # day_lord | sign_lord | dasha_lord
    colour: str
    number: int
    window: tuple[time, time] | None


def day_lord(on: date) -> str:
    vara = (on.weekday() + 1) % 7 + 1  # 1 = Sunday
    return VARA_LORDS[vara - 1].value


def _hora_window(on: date, planet: str, place: Place) -> tuple[time, time] | None:
    if planet not in CHALDEAN:
        return None
    try:
        p = panchang(on, place.latitude, place.longitude, place.tz_name)
    except PanchangError:
        return None
    rise, sset = p.sunrise, p.sunset
    rk0, rk1 = p.rahu_kaal.start, p.rahu_kaal.end
    part = (sset - rise) / 12
    first = CHALDEAN.index(day_lord(on))
    for k in range(12):
        if CHALDEAN[(first + k) % 7] != planet:
            continue
        a: datetime = rise + part * k
        b: datetime = a + part
        if b <= rk0 or a >= rk1:
            return a.time().replace(second=0, microsecond=0), b.time().replace(
                second=0, microsecond=0
            )
    return None


def lucky(
    on: date,
    moon_sign: int,
    ref_sign: int,
    transit_signs: dict[str, int],
    cfg: ScoringConfig,
    place: Place,
    dasha_lord: str | None = None,
) -> Lucky:
    """Apply the rules above. ``transit_signs`` are the planets' signs on ``on``."""
    ref_lord = SIGN_LORDS[ref_sign]
    cands = [(day_lord(on), "day_lord"), (ref_lord.value, "sign_lord")]
    if dasha_lord:
        cands.append((dasha_lord, "dasha_lord"))
    best: tuple[float, int, str, str] | None = None
    for i, (p, why) in enumerate(cands):
        h = sign_distance(moon_sign, transit_signs[p])
        score = 1.0 if h in cfg.gochar_good_houses[p] else 0.0
        if p == ref_lord.value or (
            p not in ("rahu", "ketu") and NATURAL_FRIENDSHIP[ref_lord].get(Planet(p)) in _FRIENDLY
        ):
            score += 0.5
        key = (-score, i, p, why)
        if best is None or key < best:
            best = key
    assert best is not None  # noqa: S101 (candidates is never empty)
    planet, why = best[2], best[3]
    window = _hora_window(on, planet, place) or _hora_window(on, day_lord(on), place)
    return Lucky(on, planet, why, COLOUR[planet], NUMBER[planet], window)
