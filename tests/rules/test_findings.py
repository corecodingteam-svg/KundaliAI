"""build_findings: determinism, overrides, scores, doshas, remedies, timings."""

from datetime import timedelta

from rules.findings import Override, build_findings
from rules.models import LIFE_AREAS
from tests.rules.helpers import BASE, sign_lon, synthetic


def test_deterministic() -> None:
    a = build_findings(BASE).model_dump_json()
    assert a == build_findings(BASE).model_dump_json()


def test_versions_and_shape() -> None:
    f = build_findings(BASE, ruleset_version="1.0.0+r7")
    assert f.ruleset_version == "1.0.0+r7" and f.engine_version == BASE.engine_version
    assert set(f.life_area_scores) == set(LIFE_AREAS)
    assert all(0 <= v <= 100 for v in f.life_area_scores.values())
    # Every chart has exactly 9 planet placements and 12 lordship placements.
    assert sum(r.family == "placement" for r in f.active) == 9
    assert sum(r.family == "lordship" for r in f.active) == 12


def test_overrides_disable_and_reweight() -> None:
    base = build_findings(BASE, with_activation=False)
    assert any(r.rule_id == "yoga.sasa" for r in base.active)
    off = build_findings(BASE, overrides={"yoga.sasa": Override(False, 0.8)}, with_activation=False)
    assert not any(r.rule_id == "yoga.sasa" for r in off.active)
    heavy = build_findings(
        BASE, overrides={"yoga.sasa": Override(True, 1.0)}, with_activation=False
    )
    assert next(r.weight for r in heavy.active if r.rule_id == "yoga.sasa") == 1.0
    assert heavy.life_area_scores["career"] >= base.life_area_scores["career"]


def test_manglik_dosha_uses_engine_severity_and_cancellation() -> None:
    f = build_findings(BASE, with_activation=False)
    m = next(d for d in f.doshas if d.rule_id == "dosha.manglik")
    assert m.severity == "strong" and m.cancelled and m.remedy_keys == []
    assert all(k.startswith("manglik.cancel.") for k in m.cancellation_keys)


def test_uncancelled_dosha_brings_remedies_with_disclaimer() -> None:
    f = build_findings(BASE, with_activation=False)
    shrapit = next(d for d in f.doshas if d.rule_id == "dosha.shrapit")
    assert not shrapit.cancelled and shrapit.remedy_keys
    linked = [r for r in f.remedies if r.linked_to == "dosha.shrapit"]
    assert linked and all(r.requires_disclaimer for r in linked)
    assert f.disclaimer_key == "disclaimer.guidance"


def test_afflicted_planet_remedies() -> None:
    """Saturn debilitated in Aries with no Neecha Bhanga: Taurus Lagna, Moon in
    Virgo; Mars (lord of Aries) in Cancer, Venus (lord of Libra) in Aries and
    the Sun (exalted in Aries) in Aries are in no kendra from either; Mars does
    not aspect Aries; no exchange; Saturn's navamsa (Gemini) is not Libra."""
    c = synthetic(
        lagna=sign_lon(2, 5), saturn=sign_lon(1), mars=sign_lon(4), venus=sign_lon(1, 20),
        moon=sign_lon(6), sun=sign_lon(1, 28),
    )  # fmt: skip
    f = build_findings(c, with_activation=False)
    assert not any(r.rule_id == "yoga.neecha_bhanga.saturn" for r in f.active)
    saturn = [r for r in f.remedies if r.linked_to == "planet.saturn.debilitated"]
    assert {r.kind for r in saturn} == {"mantra", "charity", "fasting"}


def test_activation_windows_from_vimshottari() -> None:
    f = build_findings(BASE)
    sasa = next(r for r in f.active if r.rule_id == "yoga.sasa")
    assert sasa.activation and all(w.path[-1] == "saturn" for w in sasa.activation)
    assert {w.level for w in sasa.activation} == {"maha", "antar"}
    starts = [w.start for w in sasa.activation]
    assert starts == sorted(starts)
    assert all(w.end > BASE.moment.utc_datetime for w in sasa.activation)
    assert max(w.start for w in sasa.activation) < BASE.moment.utc_datetime + timedelta(days=36600)
    placement = next(r for r in f.active if r.family == "placement")
    assert {w.level for w in placement.activation} == {"maha"}


def test_cancelled_rules_do_not_score() -> None:
    f = build_findings(BASE, with_activation=False)
    manglik = next(r for r in f.active if r.rule_id == "dosha.manglik")
    assert manglik.cancelled
    without = build_findings(
        BASE, overrides={"dosha.manglik": Override(False, 0.5)}, with_activation=False
    )
    assert without.life_area_scores == f.life_area_scores
