"""Accuracy scorecard (accuracy plan, days 3-4; programme Step 3).

Scores past events with the engine and three baselines, all placing
windows of the same lengths as the engine's top 3:

* **A, random**: the chance a random placement hits (window months / range);
* **B, age**: windows on the most typical ages for the topic;
* **C, classical**: simple rules of thumb (horoscope.questions.classical).

Results are split by topic, birth-time group (documented / family memory /
not measured) and a fixed **dev / test** split (30% of people, by a hash of
their id). Tuning may look at dev only; the test split is reported only
when asked (``scripts/scorecard.py --test``) and each such run is logged,
so it stays a fair check of a finished version. "Better than" a baseline
needs the 95% bootstrap interval of the paired difference to be above zero.
"""

from __future__ import annotations

import hashlib
import statistics
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from horoscope.questions.backtest import (
    Case,
    CaseResult,
    _distance,
    _mean,
    _place,
    bootstrap,
    run_case_full,
    run_from_age,
    wilson,
)
from horoscope.questions.classical import jittered, load_classical, month_values
from horoscope.questions.config import load_timing

TEST_SHARE = 3  # of 10 hash buckets
# Protocol "from age" (years_before = 0): asked from the start of the topic's
# plausible ages, 15 years searched; the event falls wherever it falls. The
# event-centred protocols (2 or 5 years before) always put the event mid-range,
# which handicaps the age baseline; "from age" is the fair comparison for B.
FROM_AGE = 0


def split_of(person: str) -> str:
    """Fixed dev / test split by person (never by event: no leakage)."""
    bucket = int(hashlib.sha256(person.encode()).hexdigest()[:8], 16) % 10
    return "test" if bucket < TEST_SHARE else "dev"


@dataclass(frozen=True)
class Scored:
    row: CaseResult
    source: str
    group: str
    split: str
    classical_hit: bool
    classical_distance: int


def score_case(
    case: Case, years_before: int, *, source: str, group: str, person: str,
    versions: dict[str, str],
) -> Scored | None:  # fmt: skip
    out = (
        run_from_age(case, versions=versions)
        if years_before == FROM_AGE
        else run_case_full(case, years_before, versions=versions)
    )
    if out is None:
        return None
    row, res = out
    lengths = [len(w.months) for w in res.windows[:3]]
    values = jittered(
        month_values(case.chart, row.topic, res.months), f"{case.key}|{years_before}|classical"
    )
    spans = _place(values, lengths)
    first = res.months[0].month
    idx = (row.event_month.year - first.year) * 12 + row.event_month.month - first.month
    return Scored(
        row=row,
        source=source,
        group=group,
        split=split_of(person),
        classical_hit=any(lo <= idx <= hi for lo, hi in spans),
        classical_distance=_distance(idx, spans) if spans else row.n_months,
    )


def _lift(diffs: list[float], seed: int) -> dict[str, Any]:
    b = load_timing().backtest
    lo, hi = bootstrap(diffs, _mean, b.bootstrap, seed, b.confidence)
    return {"mean": round(_mean(diffs), 4), "ci": [round(lo, 4), round(hi, 4)], "better": lo > 0}


def group_summary(items: Sequence[Scored]) -> dict[str, Any]:
    n = len(items)
    hits = [1.0 if s.row.in_top3 else 0.0 for s in items]
    k = int(sum(hits))
    rnd = [s.row.random_hit for s in items]
    age = [1.0 if s.row.age_hit else 0.0 for s in items]
    cls = [1.0 if s.classical_hit else 0.0 for s in items]
    seed = load_timing().backtest.seed
    return {
        "n": n,
        "reliable": n >= load_timing().backtest.min_reliable,
        "engine_hit3": round(k / n, 4) if n else None,
        "engine_hit3_ci": [round(x, 4) for x in wilson(k, n)],
        "random_hit3": round(_mean(rnd), 4) if n else None,
        "age_hit3": round(_mean(age), 4) if n else None,
        "classical_hit3": round(_mean(cls), 4) if n else None,
        "median_distance": statistics.median([s.row.distance for s in items]) if n else None,
        "classical_median_distance": (
            statistics.median([s.classical_distance for s in items]) if n else None
        ),
        "vs_random": _lift([h - r for h, r in zip(hits, rnd, strict=True)], seed),
        "vs_age": _lift([h - a for h, a in zip(hits, age, strict=True)], seed + 1),
        "vs_classical": _lift([h - c for h, c in zip(hits, cls, strict=True)], seed + 2),
    }


def summarise(items: Sequence[Scored], splits: Sequence[str]) -> dict[str, Any]:
    """By source -> split -> years before -> topic and birth-time group."""
    tree: dict[str, Any] = {}
    keyed: dict[tuple[str, str, int], list[Scored]] = defaultdict(list)
    for s in items:
        if s.split in splits:
            keyed[(s.source, s.split, s.row.years_before)].append(s)
    for (source, split, years), xs in sorted(keyed.items()):
        by_topic: dict[str, list[Scored]] = defaultdict(list)
        by_group: dict[str, list[Scored]] = defaultdict(list)
        for s in xs:
            by_topic[s.row.topic].append(s)
            by_group[s.group].append(s)
        node = tree.setdefault(source, {}).setdefault(split, {})
        node[str(years)] = {
            "overall": group_summary(xs),
            "by_topic": {k: group_summary(v) for k, v in sorted(by_topic.items())},
            "by_group": {k: group_summary(v) for k, v in sorted(by_group.items())},
        }
    return {
        "versions": {"timing": load_timing().version, "classical": load_classical().version},
        "splits": list(splits),
        "results": tree,
    }
