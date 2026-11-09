"""Guna Milan: hand-checked textbook cases for every koota, cancellations, Manglik."""

from datetime import date, time

import pytest

from engine.chart import build_chart, placement
from engine.matching import (
    NAKSHATRA_GANA,
    NAKSHATRA_YONI,
    YONI_ANIMALS,
    YONI_MATRIX,
    manglik,
    match,
    nadi,
    tara,
    vashya,
    verdict_key,
)
from engine.models import BirthInput, Chart, MatchingSettings, Planet

BASE = build_chart(
    BirthInput(
        local_date=date(1990, 5, 15),
        local_time=time(10, 30),
        tz_name="Asia/Kolkata",
        latitude=26.8467,
        longitude=80.9462,
    )
)
NAK = 360 / 27


def chart_with(lagna: float | None = None, **lons: float) -> Chart:
    """BASE with chosen sidereal longitudes (planet name -> degrees)."""
    planets = tuple(
        (
            pp.model_copy(update=placement(lons[pp.planet.value], pp.house).model_dump())
            if pp.planet.value in lons
            else pp
        )
        for pp in BASE.planets
    )
    update: dict[str, object] = {"planets": planets}
    if lagna is not None:
        update["lagna"] = placement(lagna, 1)
    return BASE.model_copy(update=update)


def moon_at(sign: int, deg: float) -> Chart:
    return chart_with(moon=(sign - 1) * 30 + deg)


def moon_nak(nakshatra: int, offset: float = 1.0) -> Chart:
    return chart_with(moon=(nakshatra - 1) * NAK + offset)


def koota(bride: Chart, groom: Chart, name: str, s: MatchingSettings | None = None) -> float:
    return next(k.points for k in match(bride, groom, s).kootas if k.koota == name)


# ---------------------------------------------------------------- the eight kootas


def test_varna() -> None:
    # Cancer (Brahmin) bride, Gemini (Shudra) groom -> 0; reversed -> 1.
    assert koota(moon_at(4, 10), moon_at(3, 10), "varna") == 0
    assert koota(moon_at(3, 10), moon_at(4, 10), "varna") == 1
    assert koota(moon_at(1, 10), moon_at(5, 10), "varna") == 1  # same varna


def test_vashya_groups_and_points() -> None:
    assert vashya(9, 10) == "manava" and vashya(9, 20) == "chatushpada"
    assert vashya(10, 10) == "chatushpada" and vashya(10, 20) == "jalachara"
    assert koota(moon_at(5, 10), moon_at(3, 10), "vashya") == 0  # Vanachara-Manava
    assert koota(moon_at(1, 10), moon_at(4, 10), "vashya") == 1  # Chatushpada-Jalachara
    assert koota(moon_at(10, 20), moon_at(12, 10), "vashya") == 2  # both Jalachara


def test_tara() -> None:
    assert tara(1, 1) == 1
    assert tara(1, 3) == 3  # Ashwini -> Krittika = Vipat
    assert tara(1, 10) == 1  # 10th = Janma again
    assert tara(3, 1) == 8  # Krittika -> Ashwini = 26th -> 8
    # Ashwini bride / Krittika groom: bride->groom Vipat (bad), groom->bride 8 (good).
    assert koota(moon_nak(1), moon_nak(3), "tara") == 1.5
    assert koota(moon_nak(1), moon_nak(2), "tara") == 3.0  # taras 2 and 9


def test_yoni_matrix_properties() -> None:
    n = len(YONI_ANIMALS)
    assert all(YONI_MATRIX[i][j] == YONI_MATRIX[j][i] for i in range(n) for j in range(n))
    assert all(YONI_MATRIX[i][i] == 4 for i in range(n))
    sworn = {
        frozenset({YONI_ANIMALS[i], YONI_ANIMALS[j]})
        for i in range(n)
        for j in range(n)
        if YONI_MATRIX[i][j] == 0
    }
    assert sworn == {
        frozenset(p)
        for p in (
            ("horse", "buffalo"), ("elephant", "lion"), ("sheep", "monkey"), ("serpent", "mongoose"),
            ("dog", "deer"), ("cat", "rat"), ("cow", "tiger"),
        )
    }  # fmt: skip
    # Every animal except the mongoose has one male and one female nakshatra.
    animals = [a for a, _ in NAKSHATRA_YONI]
    assert all(animals.count(a) == 2 for a in YONI_ANIMALS if a != "mongoose")


def test_yoni_points() -> None:
    assert koota(moon_nak(1), moon_nak(13), "yoni") == 0  # Ashwini horse vs Hasta buffalo
    assert koota(moon_nak(1), moon_nak(24), "yoni") == 4  # both horse
    assert koota(moon_nak(10), moon_nak(9), "yoni") == 0  # rat vs cat


def test_graha_maitri() -> None:
    assert koota(moon_at(5, 5), moon_at(4, 5), "graha_maitri") == 5  # Sun & Moon: mutual friends
    assert koota(moon_at(1, 5), moon_at(3, 5), "graha_maitri") == 0.5  # Mars enemy, Mercury neutral
    assert koota(moon_at(10, 5), moon_at(5, 5), "graha_maitri") == 0  # Saturn & Sun: mutual enemies
    assert koota(moon_at(1, 5), moon_at(8, 5), "graha_maitri") == 5  # same lord (Mars)


def test_gana_table() -> None:
    assert NAKSHATRA_GANA.count("deva") == NAKSHATRA_GANA.count("manushya") == 9
    assert koota(moon_nak(1), moon_nak(5), "gana") == 6  # deva-deva
    assert koota(moon_nak(1), moon_nak(2), "gana") == 5  # bride deva, groom manushya
    assert koota(moon_nak(2), moon_nak(1), "gana") == 6  # bride manushya, groom deva
    assert koota(moon_nak(1), moon_nak(3), "gana") == 1  # bride deva, groom rakshasa
    assert koota(moon_nak(3), moon_nak(2), "gana") == 0  # bride rakshasa, groom manushya


def test_bhakoot_and_cancellation() -> None:
    assert koota(moon_at(1, 5), moon_at(7, 5), "bhakoot") == 7  # 1/7
    # Gemini & Capricorn = 8/6: lords Mercury/Saturn are not mutual friends.
    r = next(k for k in match(moon_at(3, 5), moon_at(10, 5)).kootas if k.koota == "bhakoot")
    assert r.points == 0 and r.dosha and not r.cancelled
    # Aries & Scorpio = 8/6 with the same lord (Mars): cancelled.
    r = next(k for k in match(moon_at(1, 5), moon_at(8, 5)).kootas if k.koota == "bhakoot")
    assert r.dosha and r.cancelled and r.points == 0
    assert r.cancellation_keys == ("matching.cancel.same_sign_lord",)
    restore = MatchingSettings(restore_points_on_cancellation=True)
    assert koota(moon_at(1, 5), moon_at(8, 5), "bhakoot", restore) == 7
    off = MatchingSettings(bhakoot_cancellations=())
    r = next(k for k in match(moon_at(1, 5), moon_at(8, 5), off).kootas if k.koota == "bhakoot")
    assert not r.cancelled


def test_nadi_sequence_and_dosha() -> None:
    adi = [n for n in range(1, 28) if nadi(n) == "adi"]
    assert adi == [1, 6, 7, 12, 13, 18, 19, 24, 25]
    assert [n for n in range(1, 28) if nadi(n) == "antya"] == [3, 4, 9, 10, 15, 16, 21, 22, 27]
    assert koota(moon_nak(1), moon_nak(2), "nadi") == 8
    # Ashwini & Ardra: both Adi, different signs and nakshatras -> dosha, no cancellation.
    r = next(k for k in match(moon_nak(1), moon_nak(6)).kootas if k.koota == "nadi")
    assert r.points == 0 and r.dosha and not r.cancelled
    # Krittika pada 1 (Aries) vs pada 2 (Taurus): same nakshatra, different sign/pada.
    r = next(k for k in match(moon_nak(3, 1.0), moon_nak(3, 4.0)).kootas if k.koota == "nadi")
    assert r.cancelled
    assert set(r.cancellation_keys) == {
        "matching.cancel.same_nakshatra_different_sign",
        "matching.cancel.different_pada",
    }


def test_total_is_sum_and_max_36() -> None:
    r = match(moon_nak(1), moon_nak(2))
    assert r.total == sum(k.points for k in r.kootas)
    assert sum(k.max_points for k in r.kootas) == r.max_total == 36
    assert all(k.explanation_key.startswith(f"matching.{k.koota}.") for k in r.kootas)


def test_verdict_bands() -> None:
    assert verdict_key(17.5) == "matching.verdict.not_recommended"
    assert verdict_key(18) == "matching.verdict.average"
    assert verdict_key(28) == "matching.verdict.good"
    assert verdict_key(33) == "matching.verdict.excellent"


# ---------------------------------------------------------------- manglik


def test_manglik_present_without_cancellation() -> None:
    # Lagna Aries, Mars in Libra (7th), Moon/Venus in Aries -> 7th from all three.
    c = chart_with(lagna=5.0, mars=190.0, moon=5.0, venus=10.0, jupiter=95.0)
    m = manglik(c)
    assert m.present and m.manglik and not m.cancelled
    assert set(m.from_references) == {"lagna", "moon", "venus"}
    assert m.mars_houses == {"lagna": 7, "moon": 7, "venus": 7}


def test_manglik_cancelled_by_own_sign_and_jupiter() -> None:
    c = chart_with(lagna=5.0, mars=15.0, moon=100.0, venus=100.0, jupiter=95.0)
    m = manglik(c)  # Mars in Aries in the 1st: own sign
    assert m.present and m.cancelled and not m.manglik
    assert "manglik.cancel.own_or_exalted_sign" in m.cancellation_keys
    c2 = chart_with(
        lagna=5.0, mars=190.0, moon=5.0, venus=10.0, jupiter=10.0
    )  # Jupiter aspects Libra (7th)
    assert "manglik.cancel.jupiter_conjunct_or_aspect" in manglik(c2).cancellation_keys


def test_manglik_house_set_configurable() -> None:
    # Mars in the 2nd (Taurus) from an Aries Lagna; Moon/Venus elsewhere.
    c = chart_with(lagna=5.0, mars=40.0, moon=250.0, venus=250.0, jupiter=95.0)
    assert manglik(c).present
    no2 = MatchingSettings(manglik_houses=(1, 4, 7, 8, 12))
    assert not manglik(c, no2).present


def test_both_manglik_cancels() -> None:
    c = chart_with(lagna=5.0, mars=190.0, moon=5.0, venus=10.0, jupiter=95.0)
    assert match(c, c).manglik_cancelled_by_both
    assert not match(c, c, MatchingSettings(cancel_manglik_if_both=False)).manglik_cancelled_by_both


@pytest.mark.parametrize("planet", [Planet.MOON])
def test_inputs_are_not_mutated(planet: Planet) -> None:
    before = BASE.model_dump_json()
    match(BASE, BASE)
    assert BASE.model_dump_json() == before
