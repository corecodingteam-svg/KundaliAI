"""D1 (Rashi) chart: placements, dignity, friendship, combustion, war, aspects.

Method choices and classical sources: docs/adr/0002-d1-chart-methods.md and
the tables in engine/constants.py.
"""

from __future__ import annotations

from itertools import combinations

from engine import __version__ as engine_version
from engine.constants import (
    COMBUSTION_ORBS,
    COMPOUND,
    DEBILITATION_SIGN,
    DEFAULT_ASPECTS,
    EXALTATION,
    GRAHAS,
    MOOLATRIKONA,
    NAKSHATRA_LORDS,
    NATURAL_FRIENDSHIP,
    NODE_EXALTATION,
    SEVEN_PLANETS,
    SIGN_LORDS,
    SPECIAL_ASPECTS,
    TEMPORAL_FRIEND_DISTANCES,
    WAR_ORB,
    WAR_PLANETS,
)
from engine.ephemeris import HouseFrame, ayanamsa_value, houses, norm360, planet_positions
from engine.geo import resolve_birth_moment
from engine.models import (
    BirthInput,
    BodyPosition,
    Chart,
    ChartSettings,
    Conjunction,
    Dignity,
    Friendship,
    House,
    HouseSystem,
    Placement,
    Planet,
    PlanetaryWar,
    PlanetPlacement,
    Relationship,
)

# ---------------------------------------------------------------- primitives


def sign_of(longitude: float) -> int:
    """Sign 1-12 (Aries = 1) of a sidereal longitude."""
    return int(norm360(longitude) // 30.0) + 1


def nakshatra_pada(longitude: float) -> tuple[int, int]:
    """Nakshatra (1-27) and pada (1-4) of a sidereal longitude."""
    # Multiply before dividing: lon / (360/27) loses exactness at boundaries
    # (120.0 / 13.333... = 8.9999...), misplacing e.g. 0° Leo out of Magha.
    lon = norm360(longitude)
    quarter = min(int(lon * 108.0 // 360.0), 107)  # 108 padas in the zodiac
    return quarter // 4 + 1, quarter % 4 + 1


def angular_distance(a: float, b: float) -> float:
    """Smallest separation between two longitudes, in [0, 180]."""
    d = abs(norm360(a) - norm360(b))
    return 360.0 - d if d > 180.0 else d


def sign_distance(from_sign: int, to_sign: int) -> int:
    """Inclusive count from one sign to another (same sign = 1, opposite = 7)."""
    return (to_sign - from_sign) % 12 + 1


def house_of(longitude: float, frame: HouseFrame, system: HouseSystem) -> int:
    """House number (1-12) containing ``longitude``."""
    if system is HouseSystem.WHOLE_SIGN:
        return sign_distance(sign_of(frame.ascendant), sign_of(longitude))
    lon = norm360(longitude)
    for i in range(12):
        start, end = frame.starts[i], frame.starts[(i + 1) % 12]
        if (lon - start) % 360.0 < (end - start) % 360.0:
            return i + 1
    return 12  # unreachable for a well-formed frame; keeps typing total


def placement(longitude: float, house: int) -> Placement:
    """Sign, degree, nakshatra, pada and lords for a longitude."""
    sign = sign_of(longitude)
    nak, pada = nakshatra_pada(longitude)
    return Placement(
        longitude=longitude,
        sign=sign,
        degree_in_sign=longitude - (sign - 1) * 30.0,
        nakshatra=nak,
        pada=pada,
        nakshatra_lord=NAKSHATRA_LORDS[(nak - 1) % 9],
        sign_lord=SIGN_LORDS[sign],
        house=house,
    )


# ---------------------------------------------------------------- relationships


def temporal_friend(planet_sign: int, other_sign: int) -> bool:
    """Tatkalika friendship: other is 2,3,4,10,11,12 signs from planet."""
    return sign_distance(planet_sign, other_sign) in TEMPORAL_FRIEND_DISTANCES


def friendships(signs: dict[Planet, int]) -> tuple[Friendship, ...]:
    """Natural, temporal and compound relationship for every ordered pair of the seven planets."""
    out: list[Friendship] = []
    for p in SEVEN_PLANETS:
        for o in SEVEN_PLANETS:
            if p == o:
                continue
            natural = NATURAL_FRIENDSHIP[p][o]
            is_tf = temporal_friend(signs[p], signs[o])
            out.append(
                Friendship(
                    planet=p,
                    other=o,
                    natural=natural,
                    temporal=Relationship.FRIEND if is_tf else Relationship.ENEMY,
                    compound=COMPOUND[(natural, is_tf)],
                )
            )
    return tuple(out)


def dignity(  # noqa: PLR0911 (precedence table reads best as early returns)
    planet: Planet,
    longitude: float,
    signs: dict[Planet, int],
    settings: ChartSettings,
) -> Dignity | None:
    """Dignity of a planet; precedence exalted > debilitated > moolatrikona > own > compound relation."""
    sign = sign_of(longitude)
    deg = longitude - (sign - 1) * 30.0

    if planet in (Planet.RAHU, Planet.KETU):
        scheme = NODE_EXALTATION.get(settings.node_exaltation)
        if scheme is None:
            return None
        ex = scheme[planet]
        if sign == ex:
            return Dignity.EXALTED
        if sign == (ex + 6 - 1) % 12 + 1:
            return Dignity.DEBILITATED
        return None
    if planet not in EXALTATION:
        return None  # outer planets

    ex_sign, ex_lo, ex_hi = EXALTATION[planet]
    if sign == ex_sign and ex_lo <= deg < ex_hi:
        return Dignity.EXALTED
    if sign == DEBILITATION_SIGN[planet]:
        return Dignity.DEBILITATED
    mt_sign, mt_lo, mt_hi = MOOLATRIKONA[planet]
    if sign == mt_sign and mt_lo <= deg < mt_hi:
        return Dignity.MOOLATRIKONA
    lord = SIGN_LORDS[sign]
    if lord == planet:
        return Dignity.OWN_SIGN
    natural = NATURAL_FRIENDSHIP[planet][lord]
    compound = COMPOUND[(natural, temporal_friend(signs[planet], signs[lord]))]
    return Dignity(compound.value)


# ---------------------------------------------------------------- combustion, war, aspects


def is_combust(body: BodyPosition, sun_longitude: float) -> tuple[bool, float | None]:
    """Combustion by longitude distance from the Sun (separate retrograde orbs)."""
    if body.planet not in COMBUSTION_ORBS:
        return False, None
    direct, retro = COMBUSTION_ORBS[body.planet]
    dist = angular_distance(body.longitude, sun_longitude)
    return dist <= (retro if body.retrograde else direct), dist


def planetary_wars(pos: dict[Planet, BodyPosition]) -> tuple[PlanetaryWar, ...]:
    """Graha yuddha: two of Mars..Saturn within 1° of longitude.

    Winner is the planet with the greater (more northern) ecliptic latitude
    (Surya Siddhanta ch. 7); exact ties go to the brighter-by-convention planet
    listed first in WAR_PLANETS order.
    """
    wars: list[PlanetaryWar] = []
    for a, b in combinations(WAR_PLANETS, 2):
        sep = angular_distance(pos[a].longitude, pos[b].longitude)
        if sep < WAR_ORB:
            winner = a if pos[a].latitude >= pos[b].latitude else b
            wars.append(PlanetaryWar(planets=(a, b), separation=sep, winner=winner))
    return tuple(wars)


def aspect_distances(planet: Planet, settings: ChartSettings) -> tuple[int, ...]:
    """Sign aspects of a planet, counted inclusively (7 = opposite sign)."""
    if planet in (Planet.RAHU, Planet.KETU):
        return tuple(sorted(set(settings.node_aspects)))
    if planet in SEVEN_PLANETS:
        return SPECIAL_ASPECTS.get(planet, DEFAULT_ASPECTS)
    return ()  # outer planets: no Parashari aspects


# ---------------------------------------------------------------- build


def build_chart(birth: BirthInput, settings: ChartSettings | None = None) -> Chart:
    """Cast the D1 chart for ``birth`` using ``settings`` (defaults per ADR 0001)."""
    settings = settings or ChartSettings()
    moment = resolve_birth_moment(
        birth.local_date, birth.local_time, birth.tz_name, birth.manual_utc_offset
    )
    jd = moment.jd_ut
    pos = planet_positions(
        jd, settings.ayanamsa, settings.node_type, include_outer=settings.include_outer_planets
    )
    frame = houses(jd, birth.latitude, birth.longitude, settings.ayanamsa, settings.house_system)
    system = settings.house_system

    signs = {p: sign_of(b.longitude) for p, b in pos.items()}
    sun_lon = pos[Planet.SUN].longitude
    grahas = [p for p in pos if p in GRAHAS]

    planets: list[PlanetPlacement] = []
    for p, body in pos.items():
        combust, dist = is_combust(body, sun_lon)
        dists = aspect_distances(p, settings)
        aspected = tuple(sorted({(signs[p] + d - 2) % 12 + 1 for d in dists}))
        planets.append(
            PlanetPlacement(
                **placement(body.longitude, house_of(body.longitude, frame, system)).model_dump(),
                planet=p,
                latitude=body.latitude,
                speed=body.speed,
                retrograde=body.retrograde,
                dignity=dignity(p, body.longitude, signs, settings),
                combust=combust,
                distance_from_sun=dist,
                aspected_signs=aspected,
                aspected_planets=tuple(o for o in grahas if o != p and signs[o] in aspected),
            )
        )

    lagna = placement(frame.ascendant, 1)

    house_list = []
    for i in range(12):
        sign = sign_of(frame.madhyas[i])
        house_list.append(
            House(
                number=i + 1,
                sign=sign,
                lord=SIGN_LORDS[sign],
                start=frame.starts[i],
                madhya=frame.madhyas[i],
                occupants=tuple(pp.planet for pp in planets if pp.house == i + 1),
            )
        )

    by_sign: dict[int, list[Planet]] = {}
    for p in grahas:
        by_sign.setdefault(signs[p], []).append(p)
    conjunctions = tuple(
        Conjunction(sign=s, planets=tuple(ps)) for s, ps in sorted(by_sign.items()) if len(ps) > 1
    )

    return Chart(
        engine_version=engine_version,
        settings=settings,
        birth=birth,
        moment=moment,
        ayanamsa_degrees=ayanamsa_value(jd, settings.ayanamsa),
        lagna=lagna,
        planets=tuple(planets),
        houses=tuple(house_list),
        conjunctions=conjunctions,
        planetary_wars=planetary_wars(pos),
        friendships=friendships(signs),
    )
