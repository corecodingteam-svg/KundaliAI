"""Accuracy scorecard (accuracy plan, days 3-4): Benchmark C (classical
rules of thumb), the fixed dev / test split, the "from age" protocol, and
the sanity checks the scorecard must pass (planted signal found)."""

from __future__ import annotations

from datetime import date

from engine.constants import SIGN_LORDS
from horoscope.questions import scorecard
from horoscope.questions.backtest import Case, run_case_full, run_from_age
from horoscope.questions.classical import jittered, load_classical, month_values, significators
from horoscope.questions.config import load_topics
from horoscope.questions.synthetic import people, planted
from horoscope.questions.timing import month_add

VERSIONS = {"engine_version": "test", "model_version": "none"}


def _person() -> object:
    return people(1, 4)[0]


def test_classical_significators_and_values() -> None:
    p = _person()
    chart = p.chart  # type: ignore[attr-defined]
    sig = significators(chart, "marriage")
    seventh = (chart.lagna.sign + 5) % 12 + 1
    assert SIGN_LORDS[seventh].value in sig and "venus" in sig
    occupants = {x.planet.value for x in chart.planets if x.house == 7}
    assert occupants <= sig
    case = Case("k", chart, p.findings, "marriage", date(2000, 6, 1))  # type: ignore[attr-defined]
    out = run_case_full(case, 2, versions=VERSIONS)
    assert out is not None
    vals = month_values(chart, "marriage", out[1].months)
    w = load_classical().weights
    assert len(vals) == len(out[1].months) and max(vals) <= sum(w.values())
    assert min(vals) >= 0 and len(set(vals)) > 1
    assert jittered(vals, "s") == jittered(vals, "s") != jittered(vals, "t")
    assert month_values(chart, "health_wellbeing", out[1].months) == [0.0] * len(vals)
    assert load_classical().version == "classical-1"


def test_split_is_fixed_by_person_and_about_30_percent() -> None:
    keys = [f"wd:Q{i}" for i in range(4000)]
    test = [k for k in keys if scorecard.split_of(k) == "test"]
    assert 0.27 < len(test) / len(keys) < 0.33
    assert all(scorecard.split_of(k) == "test" for k in test)  # stable


def test_from_age_protocol_places_the_event_where_it_falls() -> None:
    p = _person()
    chart = p.chart  # type: ignore[attr-defined]
    prior = load_topics().get("marriage").age_prior
    assert prior is not None
    start = month_add(chart.birth.local_date.replace(day=1), round(prior.min * 12))
    event = month_add(start, 40)
    case = Case("k", chart, p.findings, "marriage", event)  # type: ignore[attr-defined]
    out = run_from_age(case, versions=VERSIONS)
    assert out is not None
    row, res = out
    assert row.years_before == scorecard.FROM_AGE and res.months[0].month == start
    assert row.range_months == 180
    late = Case("k", chart, p.findings, "marriage", month_add(start, 200))  # type: ignore[attr-defined]
    assert run_from_age(late, versions=VERSIONS) is None


def test_scorecard_finds_a_planted_signal() -> None:
    persons = people(60, 20261119)
    cases = planted(persons, "marriage", 1)
    scored = [
        s
        for c in cases
        for y in (scorecard.FROM_AGE, 2)
        if (s := scorecard.score_case(c, y, source="planted", group="documented", person=c.key,
                                      versions=VERSIONS))  # fmt: skip
    ]
    report = scorecard.summarise(scored, ["dev", "test"])
    assert set(report["versions"]) == {"timing", "classical"}
    node = report["results"]["planted"]
    for split in node.values():
        for years, x in split.items():
            assert years in ("0", "2")
            assert set(x) == {"overall", "by_topic", "by_group"}
    every = scorecard.group_summary(scored)
    assert every["n"] == len(scored) and every["vs_random"]["better"]
    assert every["engine_hit3"] > every["random_hit3"]
