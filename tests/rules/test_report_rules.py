"""Rules added for the birth-chart report (ADR 0011): Angarak, Vish,
Gandmool, Paap Kartari, Parivartana (Maha / Khala / Dainya)."""

from __future__ import annotations

from rules.context import Context
from rules.dsl import load_library, parivartana_kind
from rules.models import RuleSettings
from tests.rules.helpers import synthetic

LIB = {r.spec.id: r for r in load_library().rules}
NAK = 360.0 / 27  # one nakshatra


def _fires(rule_id: str, chart: object) -> bool:
    return bool(LIB[rule_id].condition.evaluate(Context(chart, RuleSettings())).ok)  # type: ignore[arg-type]


def test_parivartana_kinds() -> None:
    assert parivartana_kind(1, 10) == "maha"
    assert parivartana_kind(3, 10) == "khala"
    assert parivartana_kind(3, 6) == "dainya"  # a dusthana wins over the 3rd
    assert parivartana_kind(8, 2) == "dainya"


def test_conjunction_doshas() -> None:
    assert _fires("dosha.angarak", synthetic(mars=100.0, rahu=105.0))
    assert not _fires("dosha.angarak", synthetic(mars=100.0, rahu=200.0))
    assert _fires("dosha.vish", synthetic(saturn=40.0, moon=50.0))
    assert not _fires("dosha.vish", synthetic(saturn=40.0, moon=70.0))


def test_gandmool_by_moon_nakshatra() -> None:
    for n in (1, 9, 10, 18, 19, 27):
        assert _fires("dosha.gandmool", synthetic(moon=(n - 1) * NAK + 1.0)), n
    for n in (2, 8, 11, 17, 20, 26):
        assert not _fires("dosha.gandmool", synthetic(moon=(n - 1) * NAK + 1.0)), n


def test_paap_kartari_from_lagna_and_moon() -> None:
    lagna = 95.0  # Cancer: 12th = Gemini, 2nd = Leo
    hemmed = {"saturn": 75.0, "mars": 125.0}
    assert _fires("dosha.paap_kartari.lagna", synthetic(lagna=lagna, **hemmed))
    one_side = {"saturn": 75.0, "mars": 200.0}
    assert not _fires("dosha.paap_kartari.lagna", synthetic(lagna=lagna, **one_side))
    # a benefic on one side does not make it Paap Kartari
    assert not _fires("dosha.paap_kartari.lagna",
                      synthetic(lagna=lagna, saturn=75.0, mars=200.0, jupiter=125.0))  # fmt: skip
    moon = 215.0  # Scorpio: 12th = Libra, 2nd = Sagittarius
    assert _fires("dosha.paap_kartari.moon", synthetic(moon=moon, sun=190.0, rahu=250.0))


def test_parivartana_rules_fire_by_kind() -> None:
    # Lagna Aries: Sun in Aries (1st) and Mars in Leo (5th) exchange -> Maha.
    maha = synthetic(lagna=5.0, sun=10.0, mars=130.0)
    assert _fires("yoga.parivartana.maha", maha)
    # Mars in Gemini (3rd) and Mercury in Aries (1st) -> Khala.
    khala = synthetic(lagna=5.0, mars=70.0, mercury=10.0, sun=200.0)
    assert _fires("yoga.parivartana.khala", khala)
    # Mars in Virgo (6th) and Mercury in Aries (1st) -> Dainya.
    dainya = synthetic(lagna=5.0, mars=160.0, mercury=10.0, sun=200.0)
    assert _fires("yoga.parivartana.dainya", dainya)
    assert not _fires("yoga.parivartana.maha", dainya)
