"""Varga formulas: hand-checked textbook positions (BPHS ch. 6 rules)."""

from datetime import date, time

import pytest
from hypothesis import given
from hypothesis import strategies as st

from engine.chart import build_chart, sign_of
from engine.models import BirthInput, Planet, VargaMethods
from engine.vargas import (
    DIVISIONS,
    VIMSHOPAKA_WEIGHTS,
    VimshopakaScheme,
    all_vargas,
    varga_chart,
    varga_sign,
    vargottama,
    vargottama_bodies,
    vimshopaka_bala,
)

(ARI, TAU, GEM, CAN, LEO, VIR, LIB, SCO, SAG, CAP, AQU, PIS) = range(1, 13)


def lon(sign: int, deg: float) -> float:
    return (sign - 1) * 30 + deg


# (division, sign, degree, expected varga sign, textbook note)
CASES = [
    # D2 Hora: odd 1st half Sun/Leo, 2nd Moon/Cancer; even reversed.
    (2, ARI, 10, LEO, "odd sign, first 15° -> Sun's hora"),
    (2, ARI, 20, CAN, "odd sign, second 15° -> Moon's hora"),
    (2, TAU, 10, CAN, "even sign, first 15° -> Moon's hora"),
    (2, TAU, 20, LEO, "even sign, second 15° -> Sun's hora"),
    # D3 Drekkana: same, 5th, 9th.
    (3, ARI, 5, ARI, "1st drekkana = same sign"),
    (3, ARI, 15, LEO, "2nd drekkana = 5th sign"),
    (3, ARI, 25, SAG, "3rd drekkana = 9th sign"),
    (3, CAP, 12, TAU, "Capricorn 2nd drekkana = Taurus"),
    # D4: 1st, 4th, 7th, 10th.
    (4, ARI, 8, CAN, "2nd quarter -> 4th sign"),
    (4, TAU, 25, AQU, "4th quarter -> 10th from Taurus"),
    # D7: odd from sign, even from 7th.
    (7, ARI, 0, ARI, "odd sign starts from itself"),
    (7, TAU, 0, SCO, "even sign starts from 7th"),
    (7, TAU, 29.9, TAU, "even sign, last saptamsa (7th from Scorpio)"),
    # D9 Navamsa: movable from itself, fixed from 9th, dual from 5th.
    (9, ARI, 1, ARI, "Aries 0-3°20' = Aries navamsa"),
    (9, ARI, 15, LEO, "Aries 13°20'-16°40' = Leo navamsa"),
    (9, TAU, 1, CAP, "fixed sign starts from 9th (Capricorn)"),
    (9, TAU, 15, TAU, "fixed sign middle navamsa is vargottama"),
    (9, GEM, 1, LIB, "dual sign starts from 5th (Libra)"),
    (9, GEM, 29, GEM, "dual sign last navamsa is vargottama"),
    (9, CAN, 0, CAN, "movable sign first navamsa is vargottama"),
    (9, PIS, 29.9, PIS, "last navamsa of the zodiac"),
    # D10: odd from sign, even from 9th.
    (10, ARI, 4, TAU, "odd sign, 2nd dasamsa"),
    (10, TAU, 1, CAP, "even sign starts from 9th"),
    # D12: from the sign.
    (12, ARI, 29, PIS, "12th dwadasamsa of Aries = Pisces"),
    (12, LEO, 3, VIR, "2nd dwadasamsa of Leo = Virgo"),
    # D16: movable Aries, fixed Leo, dual Sagittarius.
    (16, CAN, 0, ARI, "movable from Aries"),
    (16, TAU, 0, LEO, "fixed from Leo"),
    (16, GEM, 0, SAG, "dual from Sagittarius"),
    # D20: movable Aries, fixed Sagittarius, dual Leo.
    (20, LIB, 0, ARI, "movable from Aries"),
    (20, TAU, 0, SAG, "fixed from Sagittarius"),
    (20, GEM, 0, LEO, "dual from Leo"),
    # D24: odd from Leo, even from Cancer.
    (24, ARI, 0, LEO, "odd sign from Leo"),
    (24, TAU, 0, CAN, "even sign from Cancer"),
    (24, TAU, 29.9, GEM, "24th part of even sign"),
    # D27: fire Aries, earth Cancer, air Libra, water Capricorn.
    (27, LEO, 0, ARI, "fiery sign from Aries"),
    (27, TAU, 0, CAN, "earthy sign from Cancer"),
    (27, GEM, 0, LIB, "airy sign from Libra"),
    (27, CAN, 0, CAP, "watery sign from Capricorn"),
    # D30 Trimsamsa (Parashari unequal parts).
    (30, ARI, 3, ARI, "odd 0-5° Mars -> Aries"),
    (30, ARI, 7, AQU, "odd 5-10° Saturn -> Aquarius"),
    (30, ARI, 12, SAG, "odd 10-18° Jupiter -> Sagittarius"),
    (30, ARI, 20, GEM, "odd 18-25° Mercury -> Gemini"),
    (30, ARI, 27, LIB, "odd 25-30° Venus -> Libra"),
    (30, TAU, 3, TAU, "even 0-5° Venus -> Taurus"),
    (30, TAU, 8, VIR, "even 5-12° Mercury -> Virgo"),
    (30, TAU, 15, PIS, "even 12-20° Jupiter -> Pisces"),
    (30, TAU, 22, CAP, "even 20-25° Saturn -> Capricorn"),
    (30, TAU, 28, SCO, "even 25-30° Mars -> Scorpio"),
    # D40: odd Aries, even Libra.
    (40, ARI, 0, ARI, "odd from Aries"),
    (40, TAU, 0, LIB, "even from Libra"),
    # D45: movable Aries, fixed Leo, dual Sagittarius.
    (45, CAP, 0, ARI, "movable from Aries"),
    (45, LEO, 0, LEO, "fixed from Leo"),
    (45, SAG, 0, SAG, "dual from Sagittarius"),
    # D60: from the sign, 30' parts.
    (60, ARI, 0.6, TAU, "2nd shashtiamsa of Aries"),
    (60, LEO, 29.9, CAN, "60th shashtiamsa of Leo"),
]


@pytest.mark.parametrize(("division", "sign", "deg", "expected", "note"), CASES)
def test_textbook_positions(division: int, sign: int, deg: float, expected: int, note: str) -> None:
    assert varga_sign(lon(sign, deg), division) == expected, note


def test_exact_part_boundaries() -> None:
    # 3°20' is the start of the 2nd navamsa; 15° the start of Moon's hora.
    assert varga_sign(10 / 3 + 1e-12, 9) == TAU
    assert varga_sign(15.0, 2) == CAN
    assert varga_sign(5.0, 30) == AQU
    assert varga_sign(18.0, 30) == GEM


def test_parivritti_methods() -> None:
    m = VargaMethods(d2="parivritti", d3="parivritti", d30="parivritti")
    assert varga_sign(lon(TAU, 20), 2, m) == ARI + 3  # 4th hora overall = Cancer
    assert varga_sign(lon(TAU, 25), 3, m) == ARI + 5  # 6th drekkana overall = Virgo
    assert varga_sign(lon(ARI, 12.5), 30, m) == ARI  # 13th degree -> Aries again


@given(st.floats(min_value=0, max_value=359.999999, allow_nan=False))
def test_navamsa_is_continuous_108_count(longitude: float) -> None:
    assert varga_sign(longitude, 9) == int(longitude * 108 // 360) % 12 + 1


@given(st.floats(min_value=0, max_value=359.999999, allow_nan=False), st.sampled_from(DIVISIONS))
def test_every_division_returns_a_sign(longitude: float, division: int) -> None:
    assert 1 <= varga_sign(longitude, division) <= 12
    assert varga_sign(longitude, 1) == sign_of(longitude)


def test_unsupported_division() -> None:
    with pytest.raises(ValueError, match="D5"):
        varga_sign(10.0, 5)


LUCKNOW = BirthInput(
    local_date=date(1990, 5, 15),
    local_time=time(10, 30),
    tz_name="Asia/Kolkata",
    latitude=26.8467,
    longitude=80.9462,
)


def test_varga_chart_houses_from_varga_lagna() -> None:
    c = build_chart(LUCKNOW)
    d9 = varga_chart(c, 9)
    assert d9.lagna.house == 1
    for vp in d9.planets:
        assert vp.house == (vp.sign - d9.lagna.sign) % 12 + 1
        assert vp.vargottama == (vp.sign == c.planet(vp.planet).sign)
    assert varga_chart(c, 10).planets[0].vargottama is None


def test_d1_varga_equals_rashi_chart() -> None:
    c = build_chart(LUCKNOW)
    d1 = varga_chart(c, 1)
    assert d1.lagna.sign == c.lagna.sign
    assert all(vp.sign == c.planet(vp.planet).sign for vp in d1.planets)


def test_all_vargas_and_vargottama() -> None:
    c = build_chart(LUCKNOW)
    charts = all_vargas(c)
    assert [v.division for v in charts] == list(DIVISIONS)
    bodies = vargottama_bodies(c)
    for key in bodies:
        lon_ = c.lagna.longitude if key == "lagna" else c.planet(Planet(key)).longitude
        assert vargottama(lon_)


def test_vimshopaka_interface() -> None:
    for weights in VIMSHOPAKA_WEIGHTS.values():
        assert sum(weights.values()) == pytest.approx(20.0)
    with pytest.raises(NotImplementedError):
        vimshopaka_bala(build_chart(LUCKNOW), VimshopakaScheme.SHADVARGA)
