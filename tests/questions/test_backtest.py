"""Backtest (Stage 7A): a planted pattern is detected as better than both
baselines; random events show no improvement; statistics and report."""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest

from horoscope.questions import backtest as bt
from horoscope.questions import synthetic
from horoscope.questions.report import render

VERSIONS = {"engine_version": "test", "model_version": "none"}


@pytest.fixture(scope="module")
def people() -> list[synthetic.Person]:
    return synthetic.people(120, seed=11)


@pytest.fixture(scope="module")
def planted(people: list[synthetic.Person]) -> dict[str, Any]:
    rows, _ = bt.run(synthetic.planted(people, "marriage", seed=5), 5, versions=VERSIONS)
    return bt.summarise(rows)


@pytest.fixture(scope="module")
def null(people: list[synthetic.Person]) -> dict[str, Any]:
    rows, _ = bt.run(synthetic.null(people, "marriage", seed=6), 5, versions=VERSIONS)
    return bt.summarise(rows)


def test_planted_pattern_beats_both_baselines(planted: dict[str, Any]) -> None:
    ov = planted["overall"]
    assert ov["n"] >= 80 and ov["reliable"]
    assert ov["better_than_baselines"]
    assert ov["lift_random_ci"][0] > 0 and ov["lift_age_ci"][0] > 0
    assert ov["hit3"] > ov["random_hit3"] and ov["hit3"] > ov["age_hit3"]
    assert ov["median_distance"] <= 3


def test_random_events_show_no_improvement(null: dict[str, Any]) -> None:
    ov = null["overall"]
    assert ov["n"] >= 100
    assert not ov["better_than_baselines"]
    assert ov["lift_random_ci"][0] <= 0 <= ov["lift_random_ci"][1]


def test_summary_groups(planted: dict[str, Any]) -> None:
    assert set(planted["by_topic"]) == {"marriage"}
    assert list(planted["by_version"]) == ["test/timing-1/1.1.0/none"]
    assert planted["min_reliable"] == 30


def test_small_samples_are_not_reliable(people: list[synthetic.Person]) -> None:
    rows, _ = bt.run(synthetic.null(people[:10], "marriage", seed=6), 5, versions=VERSIONS)
    s = bt.summarise_group(rows)
    assert s["n"] == 10 and not s["reliable"] and not s["better_than_baselines"]


def test_case_metrics(people: list[synthetic.Person]) -> None:
    p = people[0]
    case = bt.Case(
        "k", p.chart, p.findings, "marriage", date(p.chart.birth.local_date.year + 28, 3, 9)
    )
    r = bt.run_case(case, 5, versions=VERSIONS)
    assert r is not None
    assert r.event_month.day == 1 and r.range_months == 120 and 1 <= r.rank <= 120
    assert r.as_of == date(r.event_month.year - 5, 2, 1)
    assert r.in_top3 == (r.distance == 0) and (not r.in_top1 or r.in_top3)
    assert 0 < r.random_hit < 1 and r.window_months == round(r.random_hit * 120)
    # deterministic
    assert bt.run_case(case, 5, versions=VERSIONS) == r
    # skipped: unknown event type, and an as-of date before birth
    assert bt.run_case(bt.Case("k", p.chart, p.findings, "other", case.event_date), 5,
                       versions=VERSIONS) is None  # fmt: skip
    young = bt.Case(
        "k", p.chart, p.findings, "first_job", date(p.chart.birth.local_date.year + 3, 1, 1)
    )
    assert bt.run_case(young, 5, versions=VERSIONS) is None


def test_event_topics() -> None:
    assert bt.topic_for_event("engagement") == "marriage"
    assert bt.topic_for_event("promotion") == "career_job"
    assert bt.topic_for_event("major_illness") is None  # health is never a question topic
    assert "death_of_parent" not in bt.event_types()


def test_statistics() -> None:
    lo, hi = bt.wilson(30, 100)
    assert 0.21 < lo < 0.22 and 0.39 < hi < 0.40
    assert bt.wilson(0, 0) == (0.0, 1.0)
    ci = bt.bootstrap([1.0] * 10, lambda xs: sum(xs) / len(xs), 200, 1, 0.95)
    assert ci == (1.0, 1.0)


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_report_html(planted: dict[str, Any], lang: str) -> None:
    page = render(
        planted, {"years_before": 5}, {"engine_version": "test"}, {"before_birth": 2}, lang
    )
    assert page.startswith("<!doctype html>") and "<svg" in page and "before_birth: 2" in page
    assert ("Backtest" if lang == "en" else "बैकटेस्ट") in page
    empty = bt.summarise([])
    assert "30" in render(empty, {}, {}, {}, lang)  # not-reliable warning names the threshold
