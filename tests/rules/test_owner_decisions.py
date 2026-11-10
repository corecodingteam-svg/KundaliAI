"""Owner decisions on ADR 0005 (2026-11-10): one test per change, on charts
worked out by hand (positions chosen so only the intended condition holds)."""

from engine.models import Chart, Planet
from rules.context import Context
from rules.dsl import load_library
from rules.findings import build_findings
from rules.models import RuleSettings
from tests.rules.helpers import en, sign_lon, synthetic

LIB = load_library()
RULES = LIB.by_id()


def hit(rule_id: str, chart: Chart, settings: RuleSettings | None = None) -> bool:
    return RULES[rule_id].condition.evaluate(Context(chart, settings or RuleSettings())).ok


def reasons(rule_id: str, chart: Chart) -> tuple[str, ...]:
    return tuple(en(RULES[rule_id].condition.evaluate(Context(chart)).reasons))


# 3. Fourth sambandha + all Dhana pairs among lords of 1, 2, 5, 9, 11


def test_placement_and_aspect_sambandha() -> None:
    # Aries Lagna: 9th lord Jupiter in Capricorn (Saturn's sign); 10th lord Saturn in
    # Scorpio aspects Capricorn (3rd aspect). Not together, no exchange, no mutual aspect.
    c = synthetic(lagna=sign_lon(1, 5), jupiter=sign_lon(10), saturn=sign_lon(8))
    assert hit("raja_yoga.lords_10_9", c)
    assert "which aspects it" in reasons("raja_yoga.lords_10_9", c)[0]


def test_dhana_pairs_complete() -> None:
    pairs = {r.spec.id for r in LIB.rules if r.spec.family == "dhana_yoga"}
    houses = (1, 2, 5, 9, 11)
    expected = {f"dhana_yoga.lords_{a}_{b}" for i, a in enumerate(houses) for b in houses[i + 1 :]}
    assert pairs == expected and len(pairs) == 10


# 4. Viparita strength reduction


def _viparita(mars_sign: int) -> Chart:
    # Aries Lagna: 6th lord Mercury in Scorpio (8th). Venus/Sun in Aquarius, Moon and
    # Saturn in Gemini: none of them joins or aspects Scorpio.
    return synthetic(
        lagna=sign_lon(1, 5), mercury=sign_lon(8), mars=sign_lon(mars_sign), venus=sign_lon(11),
        sun=sign_lon(11, 20), moon=sign_lon(3), saturn=sign_lon(3, 20), jupiter=sign_lon(2),
    )  # fmt: skip


def test_viparita_reduced_by_lagna_lord_association() -> None:
    alone = build_findings(_viparita(3), with_activation=False)  # Mars in Gemini
    joined = build_findings(_viparita(8), with_activation=False)  # Mars with Mercury
    a = next(r for r in alone.active if r.rule_id == "viparita_raja_yoga.harsha")
    j = next(r for r in joined.active if r.rule_id == "viparita_raja_yoga.harsha")
    assert not any("strength reduced" in x for x in en(a.reasons))
    assert any(
        x.startswith("strength reduced by 0.25: Mercury is with Mars") for x in en(j.reasons)
    )
    assert j.strength < a.strength


# 5. Neecha Bhanga additional conditions


def _bhanga_reasons(chart: Chart) -> tuple[str, ...]:
    m = RULES["yoga.neecha_bhanga.sun"].condition.evaluate(Context(chart))
    assert m.ok
    return tuple(en(m.reasons))


def test_neecha_bhanga_planet_exalted_in_debilitation_sign() -> None:
    # Sun in Libra; Saturn (exalted in Libra) in Capricorn = kendra from Aries Lagna.
    c = synthetic(
        lagna=sign_lon(1, 5), sun=sign_lon(7), saturn=sign_lon(10), moon=sign_lon(3),
        venus=sign_lon(2), mars=sign_lon(5),
    )  # fmt: skip
    r = _bhanga_reasons(c)
    assert any("planet exalted in Libra, Saturn, is in a kendra" in x for x in r)
    assert not any("dispositor" in x or "exchanges" in x for x in r)


def test_neecha_bhanga_aspected_by_dispositor() -> None:
    # Taurus Lagna, Moon Gemini; Venus in Aries aspects Libra (7th); Mars, Saturn in Cancer.
    c = synthetic(
        lagna=sign_lon(2, 5), sun=sign_lon(7), venus=sign_lon(1), moon=sign_lon(3),
        mars=sign_lon(4), saturn=sign_lon(4, 20),
    )  # fmt: skip
    r = _bhanga_reasons(c)
    assert "Sun is aspected by Venus, its dispositor" in r
    assert not any("kendra" in x for x in r)


def test_neecha_bhanga_exchange_with_dispositor() -> None:
    # Gemini Lagna, Moon Cancer; Sun in Libra and Venus in Leo exchange signs.
    c = synthetic(
        lagna=sign_lon(3, 5), sun=sign_lon(7), venus=sign_lon(5), moon=sign_lon(4),
        mars=sign_lon(2), saturn=sign_lon(2, 20),
    )  # fmt: skip
    assert "Sun exchanges signs with Venus" in _bhanga_reasons(c)


# 6. Adhi full / partial


ADHI = {
    "moon": sign_lon(1), "mercury": sign_lon(6), "jupiter": sign_lon(7), "venus": sign_lon(8),
    "sun": sign_lon(5), "mars": sign_lon(3), "saturn": sign_lon(10), "rahu": sign_lon(4),
}  # fmt: skip


def test_adhi_full_requires_three_benefics_and_no_malefic() -> None:
    full = synthetic(**ADHI)
    assert hit("yoga.adhi", full) and not hit("yoga.adhi_partial", full)
    two = synthetic(**{**ADHI, "venus": sign_lon(11)})
    assert not hit("yoga.adhi", two) and hit("yoga.adhi_partial", two)
    malefic = synthetic(**{**ADHI, "mars": sign_lon(7, 20)})
    assert not hit("yoga.adhi", malefic) and hit("yoga.adhi_partial", malefic)
    f = build_findings(two, with_activation=False)
    p = next(r for r in f.active if r.rule_id == "yoga.adhi_partial")
    assert p.strength <= 0.6 and "reported at 0.6 of full strength" in en(p.reasons)


# 9. Kemadruma shown as present-but-cancelled with the factor


def test_kemadruma_cancelled_is_reported_with_factor() -> None:
    c = synthetic(
        lagna=sign_lon(2, 1), moon=sign_lon(1), sun=sign_lon(3), mercury=sign_lon(3),
        venus=sign_lon(3, 20), mars=sign_lon(6), jupiter=sign_lon(9), saturn=sign_lon(6, 20),
        rahu=sign_lon(2),
    )  # fmt: skip
    f = build_findings(c, with_activation=False)
    k = next(r for r in f.active if r.rule_id == "yoga.kemadruma")
    assert k.cancelled and k.cancellation_keys == ["rule.cancel.moon_aspected_by_jupiter"]
    assert en(k.cancellation_reasons) == ["Jupiter aspects Moon (Aries)"]
    assert k in f.yogas()  # not hidden
    assert k not in f.yogas(include_cancelled=False)


# 10. Kaal Sarp (Rahu -> Ketu) vs Kaal Amrit (Ketu -> Rahu)

AHEAD = dict(sun=sign_lon(2), moon=sign_lon(3), mars=sign_lon(4), mercury=sign_lon(2, 20),
             jupiter=sign_lon(5), venus=sign_lon(3, 25), saturn=sign_lon(6))  # fmt: skip
BEHIND = {k: (v + 180.0) % 360.0 for k, v in AHEAD.items()}


def test_kaal_sarp_vs_kaal_amrit_by_direction() -> None:
    sarp = synthetic(lagna=sign_lon(1, 1), rahu=sign_lon(1, 5), **AHEAD)
    amrit = synthetic(lagna=sign_lon(1, 1), rahu=sign_lon(1, 5), **BEHIND)
    assert hit("dosha.kaal_sarp.anant", sarp) and not hit("dosha.kaal_amrit", sarp)
    assert hit("dosha.kaal_amrit", amrit) and not hit("dosha.kaal_sarp.anant", amrit)
    assert "from Ketu to Rahu" in reasons("dosha.kaal_amrit", amrit)[0]
    assert RULES["dosha.kaal_amrit"].spec.nature == "mixed"  # milder, separate wording


def test_partial_kaal_sarp_still_a_setting_off_by_default() -> None:
    assert RuleSettings().kaal_sarp_partial is False
    one_out = synthetic(
        lagna=sign_lon(1, 1), rahu=sign_lon(1, 5), **{**AHEAD, "saturn": sign_lon(8)}
    )
    assert not hit("dosha.kaal_sarp.anant", one_out)
    assert hit("dosha.kaal_sarp.anant", one_out, RuleSettings(kaal_sarp_partial=True))


# 11. Pitra narrow by default, wide as a setting


def test_pitra_wide_only_as_setting() -> None:
    # Sun with Saturn in Leo, nodes far away, Rahu not in the 9th (Aries Lagna).
    c = synthetic(lagna=sign_lon(1, 5), sun=sign_lon(5), saturn=sign_lon(5, 20), rahu=sign_lon(3))
    assert not hit("dosha.pitra", c)
    assert hit("dosha.pitra", c, RuleSettings(pitra_wide=True))


# 12. Benefic classification


def test_mercury_benefic_by_association() -> None:
    alone = Context(synthetic(mercury=sign_lon(3), sun=sign_lon(2), mars=sign_lon(6),
                              saturn=sign_lon(8), rahu=sign_lon(10), jupiter=sign_lon(5)))  # fmt: skip
    assert alone.is_benefic(Planet.MERCURY)
    with_jup = Context(synthetic(mercury=sign_lon(5), jupiter=sign_lon(5, 10), sun=sign_lon(4),
                                 mars=sign_lon(6), saturn=sign_lon(8), rahu=sign_lon(10)))  # fmt: skip
    assert with_jup.is_benefic(Planet.MERCURY)
    with_sun = Context(synthetic(mercury=sign_lon(3), sun=sign_lon(3, 10)))
    assert with_sun.is_malefic(Planet.MERCURY)


def test_moon_benefic_settings() -> None:
    def ctx(elong: float, rule: str) -> Context:
        return Context(
            synthetic(sun=sign_lon(1, 0), moon=elong % 360.0), RuleSettings(moon_benefic=rule)
        )

    assert ctx(50, "waxing").is_benefic(Planet.MOON) and not ctx(50, "ashtami").is_benefic(
        Planet.MOON
    )
    assert not ctx(200, "waxing").is_benefic(Planet.MOON) and ctx(200, "ashtami").is_benefic(
        Planet.MOON
    )
    assert not ctx(300, "ashtami").is_benefic(Planet.MOON)


# 13. House -> life-area mapping; nothing about death or lifespan


def test_life_area_mapping_matches_owner_topics() -> None:
    def areas(rule_id: str) -> set[str]:
        return set(RULES[rule_id].spec.life_areas)

    assert areas("placement.jupiter_h4") == {"family", "education", "wealth"}
    assert areas("placement.jupiter_h5") == {"education", "love_marriage", "family"}
    assert areas("placement.saturn_h8") == {"wealth", "education"}
    assert areas("placement.sun_h9") == {"spirituality", "travel", "education", "family"}
    assert areas("placement.venus_h12") == {"travel", "spirituality", "wealth"}
    # The 8th house never contributes health (no death/lifespan readings).
    only_8th = [f"placement.{p.value}_h8" for p in Planet] + ["lordship.l8_h8"]
    for rid in only_8th:
        if rid in RULES:
            assert "health" not in RULES[rid].spec.life_areas, rid
    for r in LIB.rules:
        assert "death" not in r.yaml_source.lower() and "lifespan" not in r.yaml_source.lower()


def test_sources_unverified_until_astrologer_checks() -> None:
    assert all(not r.spec.source.verified for r in LIB.rules)
