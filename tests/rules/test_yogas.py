"""Hand-checked yoga and dosha cases on synthetic charts (positions chosen by hand)."""

from engine.models import Chart
from rules.context import Context
from rules.dsl import load_library
from rules.findings import build_findings
from rules.models import RuleSettings
from tests.rules.helpers import BASE, en, sign_lon, synthetic

LIB = load_library()
RULES = LIB.by_id()


def hit(rule_id: str, chart: Chart, settings: RuleSettings | None = None) -> bool:
    return RULES[rule_id].condition.evaluate(Context(chart, settings or RuleSettings())).ok


def test_ruchaka_needs_own_or_exalted_mars_in_kendra() -> None:
    # Aries Lagna; Mars in Capricorn (exalted) = 10th house.
    assert hit("yoga.ruchaka", synthetic(lagna=sign_lon(1, 5), mars=sign_lon(10)))
    # Mars in Capricorn but Lagna Taurus -> 9th house: no.
    assert not hit("yoga.ruchaka", synthetic(lagna=sign_lon(2, 5), mars=sign_lon(10)))
    # Mars in Leo in a kendra: not own/exalted -> no.
    assert not hit("yoga.ruchaka", synthetic(lagna=sign_lon(2, 5), mars=sign_lon(5)))


def test_mahapurusha_from_moon_half_strength_and_label() -> None:
    # Mars exalted in the 9th from the Lagna but the 4th from the Moon.
    c = synthetic(lagna=sign_lon(2, 5), mars=sign_lon(10), moon=sign_lon(7))
    assert not hit("yoga.ruchaka", c)
    assert hit("yoga.ruchaka_from_moon", c)  # default setting: on
    assert not hit("yoga.ruchaka_from_moon", c, RuleSettings(mahapurusha_from_moon=False))
    f = build_findings(c, with_activation=False)
    r = next(a for a in f.active if a.rule_id == "yoga.ruchaka_from_moon")
    assert r.name_key == "rule.yoga.ruchaka_from_moon.name"
    assert r.strength <= 0.5 and "reported at 0.5 of full strength" in en(r.reasons)
    # Present from the Lagna as well -> only the full-strength rule fires.
    both = synthetic(lagna=sign_lon(1, 5), mars=sign_lon(10), moon=sign_lon(7))
    assert hit("yoga.ruchaka", both) and not hit("yoga.ruchaka_from_moon", both)


def test_gaja_kesari_and_strength_modifier() -> None:
    c = synthetic(moon=sign_lon(1), jupiter=sign_lon(4))  # 4th from Moon
    assert hit("yoga.gaja_kesari", c)
    assert not hit("yoga.gaja_kesari", synthetic(moon=sign_lon(1), jupiter=sign_lon(3)))
    # Debilitated Jupiter (Capricorn, 10th from Aries Moon) lowers strength.
    strong = build_findings(c, with_activation=False)
    weak = build_findings(synthetic(moon=sign_lon(1), jupiter=sign_lon(10)), with_activation=False)
    s1 = next(r.strength for r in strong.active if r.rule_id == "yoga.gaja_kesari")
    s2 = next(r.strength for r in weak.active if r.rule_id == "yoga.gaja_kesari")
    assert s2 < s1


def test_kemadruma_and_its_cancellations() -> None:
    # Moon in Aries, Lagna Taurus; no planet (other than Sun/nodes) in the 2nd/12th
    # from the Moon or in a kendra from the Moon or the Lagna.
    base = dict(
        lagna=sign_lon(2, 1), moon=sign_lon(1), sun=sign_lon(3), mercury=sign_lon(3),
        venus=sign_lon(3, 20), mars=sign_lon(6), jupiter=sign_lon(9), saturn=sign_lon(6, 20), rahu=sign_lon(2),
    )  # fmt: skip
    c = synthetic(**base)
    rule = RULES["yoga.kemadruma"]
    ctx = Context(c)
    assert rule.condition.evaluate(ctx).ok
    cancelled = [k for k, node in rule.cancellations if node.evaluate(ctx).ok]
    assert cancelled == [
        "moon_aspected_by_jupiter"
    ]  # Jupiter in Sag aspects Aries (9th aspect -> 5th from Sag)
    # Put Venus in the 7th from the Moon -> kendra cancellation as well.
    c2 = synthetic(**{**base, "venus": sign_lon(7)})
    assert "kendra_from_moon_occupied" in [
        k for k, n in rule.cancellations if n.evaluate(Context(c2)).ok
    ]
    # A planet in the 2nd from the Moon -> no Kemadruma at all.
    assert not hit("yoga.kemadruma", synthetic(**{**base, "mars": sign_lon(2)}))


def test_kaal_sarp_types_and_partial_setting() -> None:
    # Rahu at 5° Aries (1st from Aries Lagna); all planets in Aries-Virgo half.
    seven = dict(sun=sign_lon(2), moon=sign_lon(3), mars=sign_lon(4), mercury=sign_lon(2, 20),
                 jupiter=sign_lon(5), venus=sign_lon(3, 25), saturn=sign_lon(6))  # fmt: skip
    c = synthetic(lagna=sign_lon(1, 1), rahu=sign_lon(1, 5), **seven)
    assert hit("dosha.kaal_sarp.anant", c)
    assert not hit("dosha.kaal_sarp.kulik", c)
    # Saturn across the axis (Libra): full Kaal Sarp breaks; partial setting allows one.
    c2 = synthetic(lagna=sign_lon(1, 1), rahu=sign_lon(1, 5), **{**seven, "saturn": sign_lon(8)})
    assert not hit("dosha.kaal_sarp.anant", c2)
    assert hit("dosha.kaal_sarp.anant", c2, RuleSettings(kaal_sarp_partial=True))


def test_neecha_bhanga() -> None:
    # Sun debilitated in Libra; Venus (Libra's lord) in Capricorn = 10th from Aries Lagna.
    c = synthetic(lagna=sign_lon(1, 1), sun=sign_lon(7), venus=sign_lon(10), moon=sign_lon(2))
    m = RULES["yoga.neecha_bhanga.sun"].condition.evaluate(Context(c))
    assert m.ok and any("debilitation sign" in r for r in en(m.reasons))
    # Sun not debilitated -> no.
    assert not hit("yoga.neecha_bhanga.sun", synthetic(sun=sign_lon(5)))


def test_yogakaraka_counts_as_raja_yoga() -> None:
    # Cancer Lagna: Mars rules 5th (Scorpio) and 10th (Aries).
    c = synthetic(lagna=sign_lon(4, 5))
    m = RULES["raja_yoga.lords_10_5"].condition.evaluate(Context(c))
    assert m.ok and "rules both" in en(m.reasons)[0]


def test_guru_chandal_ketu_setting() -> None:
    c = synthetic(jupiter=sign_lon(9, 5), rahu=sign_lon(3, 10))  # Ketu in Sagittarius with Jupiter
    assert not hit("dosha.guru_chandal", c)
    assert hit("dosha.guru_chandal", c, RuleSettings(guru_chandal_include_ketu=True))


def test_sunapha_anapha_durudhara_exclusive() -> None:
    c = synthetic(moon=sign_lon(1), mars=sign_lon(2), saturn=sign_lon(5), jupiter=sign_lon(5),
                  mercury=sign_lon(6), venus=sign_lon(6), sun=sign_lon(7))  # fmt: skip
    found = {r for r in ("yoga.sunapha", "yoga.anapha", "yoga.durudhara") if hit(r, c)}
    assert found == {"yoga.sunapha"}


def test_lakshmi_uses_house_lord_tokens() -> None:
    # Aries Lagna: 9th lord Jupiter exalted in Cancer (4th, kendra); Lagna lord Mars fine.
    c = synthetic(lagna=sign_lon(1, 1), jupiter=sign_lon(4), mars=sign_lon(5), sun=sign_lon(11))
    m = RULES["yoga.lakshmi"].condition.evaluate(Context(c))
    assert m.ok and any("9th lord Jupiter" in r for r in en(m.reasons))


def test_reasons_are_plain_english() -> None:
    f = build_findings(BASE, with_activation=False)
    for r in f.active:
        assert r.reasons, r.rule_id
        assert all(isinstance(x, str) and x and "{" not in x for x in en(r.reasons))
