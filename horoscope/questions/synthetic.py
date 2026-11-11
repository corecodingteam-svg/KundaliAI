"""Synthetic people and events for testing the backtest (Stage 7A).

* ``planted``: each person's event falls in a month with the classical
  timing signature the engine looks for: the Antar lord is a strong
  significator of the topic and Jupiter and Saturn both influence the
  primary house (double transit). A working engine must beat both
  baselines on these.
* ``null``: the event month is uniform over the topic's plausible ages, with
  no relation to the chart. The engine must show no improvement.

Deterministic for the same seed. No personal data: births are random.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, time, timedelta

from engine.chart import build_chart
from engine.models import BirthInput, Chart
from horoscope.questions.backtest import Case
from horoscope.questions.config import load_topics
from horoscope.questions.timing import month_add, time_question
from rules.findings import build_findings
from rules.models import ChartFindings

EVENT_FOR_TOPIC = {"marriage": "marriage", "career_job": "first_job", "childbirth": "childbirth"}


@dataclass(frozen=True)
class Person:
    key: str
    chart: Chart
    findings: ChartFindings


def people(n: int, seed: int) -> list[Person]:
    rng = random.Random(seed)  # noqa: S311 (test data)
    out = []
    for i in range(n):
        d = date(1965, 1, 1) + timedelta(days=rng.randrange(365 * 30))
        birth = BirthInput(
            local_date=d,
            local_time=time(rng.randrange(24), rng.randrange(60)),
            tz_name="Asia/Kolkata",
            latitude=round(rng.uniform(10, 30), 3),
            longitude=round(rng.uniform(72, 88), 3),
        )
        chart = build_chart(birth)
        out.append(Person(f"synthetic-{seed}-{i}", chart, build_findings(chart)))
    return out


def _age_months(p: Person, years: float) -> date:
    return month_add(p.chart.birth.local_date.replace(day=1), int(years * 12))


def planted(persons: list[Person], topic: str, seed: int, sig_min: float = 0.6) -> list[Case]:
    """Events in months with the planted signature (persons without such a
    month in the plausible ages are skipped)."""
    rng = random.Random(seed)  # noqa: S311 (test data)
    tp = load_topics().get(topic)
    prior = tp.age_prior
    lo, hi = (prior.peak_start - 2, prior.peak_end + 2) if prior else (22.0, 40.0)
    out = []
    for p in persons:
        start = _age_months(p, lo)
        months = int((hi - lo) * 12)
        res = time_question(p.chart, p.findings, topic, month_add(start, -1), months)
        sig = {s.planet: s.score for s in res.significators}
        cands = [
            m.month
            for m in res.months
            if m.dasha[1] and sig.get(m.dasha[1], 0.0) >= sig_min
            and m.double_transit is not None and m.double_transit[1] == tp.primary_house
        ]  # fmt: skip
        if cands:
            out.append(Case(p.key, p.chart, p.findings, EVENT_FOR_TOPIC[topic], rng.choice(cands)))
    return out


def null(persons: list[Person], topic: str, seed: int) -> list[Case]:
    """Events uniform over the plausible ages, unrelated to the chart."""
    rng = random.Random(seed)  # noqa: S311 (test data)
    prior = load_topics().get(topic).age_prior
    lo, hi = (prior.min, prior.max) if prior else (20.0, 45.0)
    out = []
    for p in persons:
        when = _age_months(p, rng.uniform(lo, hi))
        out.append(Case(p.key, p.chart, p.findings, EVENT_FOR_TOPIC[topic], when))
    return out
