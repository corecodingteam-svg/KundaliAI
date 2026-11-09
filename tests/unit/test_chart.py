"""D1 chart rules: placements, dignity, friendship, combustion, war, aspects, houses."""

from datetime import date, time
from pathlib import Path

import pytest
import swisseph as swe

from engine import ephemeris
from engine.chart import (
    angular_distance,
    build_chart,
    dignity,
    house_of,
    is_combust,
    nakshatra_pada,
    planetary_wars,
    sign_of,
)
from engine.ephemeris import EphemerisError, houses
from engine.models import (
    Ayanamsa,
    BirthInput,
    BodyPosition,
    ChartSettings,
    Dignity,
    HouseSystem,
    NodeType,
    Planet,
    Relationship,
)

LUCKNOW = BirthInput(
    local_date=date(1990, 5, 15),
    local_time=time(10, 30),
    tz_name="Asia/Kolkata",
    latitude=26.8467,
    longitude=80.9462,
)
S = ChartSettings()


def body(p: Planet, lon: float, lat: float = 0.0, speed: float = 1.0) -> BodyPosition:
    return BodyPosition(planet=p, longitude=lon, latitude=lat, speed=speed, retrograde=speed < 0)


# ---------------------------------------------------------------- primitives


@pytest.mark.parametrize(
    ("lon", "expected"),
    [
        (0.0, (1, 1)),
        (3.3333, (1, 1)),
        (10 / 3, (1, 2)),
        (40 / 3, (2, 1)),
        (120.0, (10, 1)),  # Magha starts at 0° Leo
        (359.9999, (27, 4)),
    ],
)
def test_nakshatra_pada(lon: float, expected: tuple[int, int]) -> None:
    assert nakshatra_pada(lon) == expected


def test_sign_and_distance() -> None:
    assert sign_of(0) == 1 and sign_of(29.999) == 1 and sign_of(30) == 2 and sign_of(359.9) == 12
    assert angular_distance(350, 10) == pytest.approx(20)
    assert angular_distance(10, 190) == pytest.approx(180)


# ---------------------------------------------------------------- dignity


def sun_signs(**over: int) -> dict[Planet, int]:
    base = {p: 1 for p in Planet}
    base.update({Planet(k): v for k, v in over.items()})
    return base


@pytest.mark.parametrize(
    ("planet", "lon", "expected"),
    [
        (Planet.SUN, 10.0, Dignity.EXALTED),  # Aries
        (Planet.SUN, 190.0, Dignity.DEBILITATED),  # Libra
        (Planet.SUN, 130.0, Dignity.MOOLATRIKONA),  # Leo 10°
        (Planet.SUN, 145.0, Dignity.OWN_SIGN),  # Leo 25°
        (Planet.MOON, 32.0, Dignity.EXALTED),  # Taurus 2°
        (Planet.MOON, 40.0, Dignity.MOOLATRIKONA),  # Taurus 10°
        (Planet.MOON, 215.0, Dignity.DEBILITATED),  # Scorpio
        (Planet.MERCURY, 160.0, Dignity.EXALTED),  # Virgo 10°
        (Planet.MERCURY, 167.0, Dignity.MOOLATRIKONA),  # Virgo 17°
        (Planet.MERCURY, 175.0, Dignity.OWN_SIGN),  # Virgo 25°
        (Planet.MERCURY, 345.0, Dignity.DEBILITATED),  # Pisces
        (Planet.MARS, 5.0, Dignity.MOOLATRIKONA),  # Aries 5°
        (Planet.MARS, 20.0, Dignity.OWN_SIGN),  # Aries 20°
        (Planet.JUPITER, 95.0, Dignity.EXALTED),  # Cancer
        (Planet.VENUS, 350.0, Dignity.EXALTED),  # Pisces
        (Planet.SATURN, 200.0, Dignity.EXALTED),  # Libra
        (Planet.SATURN, 315.0, Dignity.MOOLATRIKONA),  # Aquarius 15°
    ],
)
def test_dignity_tables(planet: Planet, lon: float, expected: Dignity) -> None:
    signs = sun_signs(**{planet.value: sign_of(lon)})
    assert dignity(planet, lon, signs, S) == expected


def test_compound_relationship_dignity() -> None:
    # Jupiter in Gemini (Mercury's sign). Natural: Jupiter regards Mercury as enemy.
    lon = 75.0
    # Mercury 2nd from Jupiter -> temporal friend -> enemy + friend = neutral.
    assert dignity(Planet.JUPITER, lon, sun_signs(jupiter=3, mercury=4), S) == Dignity.NEUTRAL
    # Mercury 7th from Jupiter -> temporal enemy -> great enemy.
    assert dignity(Planet.JUPITER, lon, sun_signs(jupiter=3, mercury=9), S) == Dignity.GREAT_ENEMY
    # Sun in Cancer (Moon's sign, natural friend), Moon 11th -> great friend.
    assert dignity(Planet.SUN, 100.0, sun_signs(sun=4, moon=2), S) == Dignity.GREAT_FRIEND


def test_node_exaltation_schemes() -> None:
    signs = sun_signs()
    assert dignity(Planet.RAHU, 40.0, signs, S) == Dignity.EXALTED  # Taurus
    assert dignity(Planet.KETU, 220.0, signs, S) == Dignity.EXALTED  # Scorpio
    assert dignity(Planet.RAHU, 220.0, signs, S) == Dignity.DEBILITATED
    gem = ChartSettings(node_exaltation="gemini")
    assert dignity(Planet.RAHU, 70.0, signs, gem) == Dignity.EXALTED
    assert dignity(Planet.KETU, 250.0, signs, gem) == Dignity.EXALTED
    assert dignity(Planet.RAHU, 40.0, signs, ChartSettings(node_exaltation="none")) is None
    assert dignity(Planet.URANUS, 40.0, signs, S) is None


# ---------------------------------------------------------------- combustion & war


def test_combustion_orbs_direct_and_retrograde() -> None:
    sun = 100.0
    assert is_combust(body(Planet.MERCURY, 113.0), sun)[0]  # 13° < 14°
    assert not is_combust(body(Planet.MERCURY, 113.0, speed=-0.5), sun)[0]  # retro orb 12°
    assert is_combust(body(Planet.VENUS, 109.0), sun)[0]  # 9° < 10°
    assert not is_combust(body(Planet.VENUS, 109.0, speed=-0.5), sun)[0]  # retro orb 8°
    assert is_combust(body(Planet.MOON, 89.0), sun)[0]  # 11° < 12°
    assert is_combust(body(Planet.RAHU, 100.0), sun) == (False, None)


def test_planetary_war_winner_by_latitude() -> None:
    pos = {p: body(p, 30.0 * i) for i, p in enumerate(Planet)}
    pos[Planet.MARS] = body(Planet.MARS, 100.0, lat=1.0)
    pos[Planet.SATURN] = body(Planet.SATURN, 100.5, lat=0.5)
    wars = planetary_wars(pos)
    assert len(wars) == 1
    assert wars[0].planets == (Planet.MARS, Planet.SATURN) and wars[0].winner == Planet.MARS
    pos[Planet.SATURN] = body(Planet.SATURN, 101.2, lat=0.5)
    assert planetary_wars(pos) == ()


# ---------------------------------------------------------------- houses


def test_whole_sign_frame() -> None:
    f = houses(2451545.0, 26.85, 80.95, Ayanamsa.LAHIRI, HouseSystem.WHOLE_SIGN)
    assert f.starts[0] == (f.ascendant // 30) * 30
    assert house_of(f.ascendant, f, HouseSystem.WHOLE_SIGN) == 1


def test_equal_houses_lagna_is_madhya() -> None:
    f = houses(2451545.0, 26.85, 80.95, Ayanamsa.LAHIRI, HouseSystem.EQUAL)
    assert f.madhyas[0] == f.ascendant
    assert angular_distance(f.starts[0], f.ascendant) == pytest.approx(15.0)
    assert house_of(f.ascendant + 14.9, f, HouseSystem.EQUAL) == 1
    assert house_of(f.ascendant + 15.1, f, HouseSystem.EQUAL) == 2


def test_sripati_matches_swiss_ephemeris_s() -> None:
    jd, lat, lng = 2451545.0, 26.85, 80.95
    f = houses(jd, lat, lng, Ayanamsa.LAHIRI, HouseSystem.SRIPATI)
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    cusps, _ = swe.houses_ex(jd, lat, lng, b"S", swe.FLG_SIDEREAL)
    for ours, theirs in zip(f.starts, cusps[:12], strict=True):
        assert angular_distance(ours, theirs) < 1e-9
    assert house_of(f.ascendant, f, HouseSystem.SRIPATI) == 1


# ---------------------------------------------------------------- full chart


def test_build_chart_structure() -> None:
    c = build_chart(LUCKNOW)
    assert [p.planet for p in c.planets] == [
        Planet.SUN,
        Planet.MOON,
        Planet.MARS,
        Planet.MERCURY,
        Planet.JUPITER,
        Planet.VENUS,
        Planet.SATURN,
        Planet.RAHU,
        Planet.KETU,
    ]
    assert c.engine_version and c.settings == ChartSettings()
    assert c.lagna.house == 1 and len(c.houses) == 12
    assert sum(len(h.occupants) for h in c.houses) == 9
    assert len(c.friendships) == 42
    ketu, rahu = c.planet(Planet.KETU), c.planet(Planet.RAHU)
    assert ketu.longitude == pytest.approx((rahu.longitude + 180) % 360, abs=1e-9)
    assert rahu.retrograde and ketu.retrograde  # mean node always retrograde


def test_aspects_parashari() -> None:
    c = build_chart(LUCKNOW)
    for pp in c.planets:
        s = pp.sign
        expected = {
            Planet.MARS: {4, 7, 8},
            Planet.JUPITER: {5, 7, 9},
            Planet.SATURN: {3, 7, 10},
            Planet.RAHU: {5, 7, 9},
            Planet.KETU: {5, 7, 9},
        }.get(pp.planet, {7})
        assert set(pp.aspected_signs) == {(s + d - 2) % 12 + 1 for d in expected}
    custom = build_chart(LUCKNOW, ChartSettings(node_aspects=(7,)))
    rahu = custom.planet(Planet.RAHU)
    assert rahu.aspected_signs == ((rahu.sign + 5) % 12 + 1,)


def test_friendship_not_symmetric() -> None:
    c = build_chart(LUCKNOW)
    f = {(x.planet, x.other): x for x in c.friendships}
    # Moon regards Mars as neutral; Mars regards Moon as friend.
    assert f[(Planet.MOON, Planet.MARS)].natural == Relationship.NEUTRAL
    assert f[(Planet.MARS, Planet.MOON)].natural == Relationship.FRIEND


def test_conjunctions_by_sign() -> None:
    c = build_chart(LUCKNOW)
    for conj in c.conjunctions:
        assert len(conj.planets) >= 2
        assert all(c.planet(p).sign == conj.sign for p in conj.planets)


def test_outer_planets_optional() -> None:
    c = build_chart(LUCKNOW, ChartSettings(include_outer_planets=True))
    outer = [p for p in c.planets if p.planet in (Planet.URANUS, Planet.NEPTUNE, Planet.PLUTO)]
    assert len(outer) == 3
    assert all(p.dignity is None and p.aspected_signs == () for p in outer)


@pytest.mark.parametrize("ayanamsa", list(Ayanamsa))
def test_all_ayanamsas(ayanamsa: Ayanamsa) -> None:
    c = build_chart(LUCKNOW, ChartSettings(ayanamsa=ayanamsa))
    assert 22.0 < c.ayanamsa_degrees < 25.0


def test_ayanamsa_values_differ_as_expected() -> None:
    vals = {a: build_chart(LUCKNOW, ChartSettings(ayanamsa=a)).ayanamsa_degrees for a in Ayanamsa}
    # KP is ~6' less than Lahiri; Raman ~1.5° less.
    assert 0.05 < vals[Ayanamsa.LAHIRI] - vals[Ayanamsa.KP] < 0.15
    assert 1.3 < vals[Ayanamsa.LAHIRI] - vals[Ayanamsa.RAMAN] < 1.6


def test_true_node_differs_from_mean() -> None:
    mean = build_chart(LUCKNOW).planet(Planet.RAHU).longitude
    true = (
        build_chart(LUCKNOW, ChartSettings(node_type=NodeType.TRUE)).planet(Planet.RAHU).longitude
    )
    assert 0 < angular_distance(mean, true) < 2.5


def test_deterministic_json() -> None:
    assert build_chart(LUCKNOW).model_dump_json() == build_chart(LUCKNOW).model_dump_json()


def test_missing_ephemeris_files_raise(tmp_path: Path) -> None:
    with pytest.raises(EphemerisError, match="missing"):
        ephemeris.set_ephemeris_path(tmp_path)


def test_date_outside_ephemeris_range_raises() -> None:
    old = LUCKNOW.model_copy(update={"local_date": date(1700, 1, 1)})
    with pytest.raises(EphemerisError, match="not used"):
        build_chart(old)


def test_thread_safety_each_thread_gets_ephemeris() -> None:
    """Regression: Linux pyswisseph keeps settings per thread (TLS). Charts built
    on fresh worker threads must still use the .se1 files and agree exactly."""
    from concurrent.futures import ThreadPoolExecutor

    expected = build_chart(LUCKNOW).model_dump_json()
    settings_list = [ChartSettings(ayanamsa=a) for a in Ayanamsa] * 3
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda s: build_chart(LUCKNOW, s), settings_list))
    assert results[0].model_dump_json() == expected
    by_ayanamsa = {r.settings.ayanamsa: r.model_dump_json() for r in results[:4]}
    assert all(r.model_dump_json() == by_ayanamsa[r.settings.ayanamsa] for r in results)
