"""Prediction audit (accuracy plan, days 1-2) and the timing-2 changes it
led to: labels capped by birth-time accuracy, windows close to the best
marked, calibrated label cut-offs."""

from __future__ import annotations

from datetime import date, time

import pytest

from api.i18n import t
from engine.chart import build_chart
from engine.models import BirthTimeAccuracy
from horoscope.questions import audit
from horoscope.questions.answer import answer
from horoscope.questions.config import load_timing
from horoscope.questions.intake import from_user
from horoscope.questions.timing import LABEL_ORDER, _capped
from horoscope.service import versions
from rules.findings import build_findings


def test_random_births_are_deterministic_and_shift_across_midnight() -> None:
    assert audit.random_births(5, 1) == audit.random_births(5, 1)
    assert audit.random_births(5, 1) != audit.random_births(5, 2)
    b = audit.random_births(1, 3)[0].model_copy(update={"local_date": date(2000, 1, 1),
                                                    "local_time": time(23, 55)})  # fmt: skip
    s = audit.shifted(b, 15)
    assert (s.local_date, s.local_time) == (date(2000, 1, 2), time(0, 10))
    assert audit.shifted(b, -15).local_time == time(23, 40)


def test_audit_birth_collects_every_check() -> None:
    audits = [audit.audit_birth(b, deep=True) for b in audit.random_births(3, 11)]
    n_topics = len(audit.TOPICS)
    for a in audits:
        assert set(a.answers) == set(audit.TOPICS)
        assert len(a.stability) == len(audit.SHIFTS) * 2 * n_topics
        assert len(a.ablation) == (len(load_timing().factor_weight) + 1) * n_topics
        assert len(a.placements) == 9 and a.rules
    pop = audit.population(audits)
    for x in pop.values():
        assert abs(sum(x["labels"].values()) - 1) < 0.01
        assert 0 < x["coverage_mean"] < 1
    stab = audit.stability(audits)
    assert set(stab) == {str(m) for m in audit.SHIFTS}
    ab = audit.ablation(audits)
    assert set(ab) == {f"without_{f}" for f in load_timing().factor_weight} | {"prior_only"}
    rates = audit.rule_rates(audits)
    assert rates["n"] == 3 and len(rates["rules"]) > 300
    assert set(rates["family_any"]) >= {"raja_yoga", "dosha", "placement"}
    assert not audit.audit_birth(audit.random_births(1, 11)[0], deep=False).stability


def test_horoscope_variety_is_repeatable() -> None:
    h = audit.horoscope_variety(audit.random_births(2, 5), date(2026, 11, 1), 3)
    assert h["repeat_identical"] and h["people"] == 2 and h["days"] == 3
    assert 0 <= h["range_min"] <= h["range_max"] <= 100


def test_calibrate_hits_the_target_shares() -> None:
    cfg = load_timing()
    c = cfg.confidence.strong
    stats = [(float(s), c.min_dasha + 0.1, c.min_double_transit + 0.1) for s in range(100)]
    cut = audit.calibrate(stats, cfg, strong=0.2, weak=0.3)
    strong = sum(s >= cut["strong_min_score"] for s, _d, _t in stats) / len(stats)
    weak = sum(s < cut["moderate_min_score"] for s, _d, _t in stats) / len(stats)
    assert strong == pytest.approx(0.2, abs=0.02) and weak == pytest.approx(0.3, abs=0.02)


def test_timing2_config() -> None:
    cfg = load_timing()
    assert cfg.version == "timing-2"
    assert cfg.confidence.time_cap == {"exact": "strong", "approx_15min": "moderate",
                                       "approx_1hr": "weak", "unknown": "weak"}  # fmt: skip
    assert cfg.confidence.tie_margin == 2.0
    assert [_capped("strong", c) for c in LABEL_ORDER] == list(LABEL_ORDER)
    assert _capped("weak", "strong") == "weak"


@pytest.mark.parametrize(
    ("accuracy", "allowed"),
    [
        (BirthTimeAccuracy.EXACT, {"strong", "moderate", "weak"}),
        (BirthTimeAccuracy.APPROX_15MIN, {"moderate", "weak"}),
        (BirthTimeAccuracy.APPROX_1HR, {"weak"}),
        (BirthTimeAccuracy.UNKNOWN, {"weak"}),
    ],
)
def test_labels_are_capped_by_birth_time_accuracy(
    accuracy: BirthTimeAccuracy, allowed: set[str]
) -> None:
    found: set[str] = set()
    for b in audit.random_births(25, 3):
        chart = build_chart(b.model_copy(update={"accuracy": accuracy}))
        res = audit.ask(chart, build_findings(chart), "marriage")
        found |= {w.confidence for w in res.windows}
        assert res.likelihood in allowed
        assert res.extra["time_cap"] == load_timing().confidence.time_cap[accuracy.value]
    assert found <= allowed
    if accuracy is BirthTimeAccuracy.EXACT:
        assert "strong" in found  # uncapped: strong labels still exist


def test_close_windows_are_marked_and_explained() -> None:
    margin = load_timing().confidence.tie_margin
    seen_close = seen_apart = False
    for b in audit.random_births(30, 9):
        chart = build_chart(b)
        findings = build_findings(chart)
        res = audit.ask(chart, findings, "marriage")
        best = res.windows[0]
        assert not best.close_to_best
        for w in res.windows[1:]:
            assert w.close_to_best == (best.score - w.score < margin)
            seen_close |= w.close_to_best
            seen_apart |= not w.close_to_best
    assert seen_close and seen_apart
    # the answer text says so, in English and Hindi
    for b in audit.random_births(30, 9):
        chart = build_chart(b)
        findings = build_findings(chart)
        res = audit.ask(chart, findings, "marriage")
        close = [w.rank for w in res.windows if w.close_to_best]
        if not close:
            continue
        as_of = res.as_of
        for lang in ("en", "hi"):
            intake = from_user("marriage", "when", len(res.months), None, as_of)
            a = answer(intake, chart=chart, findings=findings, as_of=as_of, lang=lang,
                       subject="audit-test", versions=versions()).answer  # fmt: skip
            assert t("question.close_windows", lang, n=close[-1]) in a.summary
            assert [w.close_to_best for w in a.windows] == [w.close_to_best for w in res.windows]
        break
