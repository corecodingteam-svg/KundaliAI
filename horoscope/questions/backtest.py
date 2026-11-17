"""Backtesting the timing engine against verified past events (Stage 7A,
ADR 0009).

For each event (topic from its type, month or day precision):

* run the timing engine **as of** ``years_before`` years before the event
  month (the search starts at event − years_before), over
  ``range_factor x years_before`` years, so the event falls mid-range;
* record the **rank** of the event month among all months (1 = best),
  whether it fell in the **top-1** or any of the **top-3** windows, and the
  **distance** in months to the nearest window (0 inside);
* baselines on the same range with the same window lengths:
  (a) **random windows**: expected hit rate = covered months / range months
  (exact), expected distance by a seeded simulation;
  (b) **age-based windows**: windows placed on the months where the topic's
  age distribution (config age prior, smoothed to a bell around the peak)
  is highest.

Summaries (by topic and by version): top-3 hit rate with a Wilson 95%
interval, top-1 hit rate, median distance with a bootstrap interval, and the
paired improvement over each baseline with a bootstrap interval. A result is
"better than baselines" only when both intervals are above zero; fewer than
``min_reliable`` (30) events is flagged "not yet reliable".

Pure Python (no numpy), deterministic for the same cases, config and seed.
"""

from __future__ import annotations

import math
import random
import statistics
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import asdict, dataclass
from datetime import date
from typing import Any

from engine.models import Chart
from horoscope.questions.config import TimingConfig, Topic, load_timing, load_topics
from horoscope.questions.timing import TimingResult, month_add, time_question
from rules.models import ChartFindings

Z95 = 1.959963984540054


@dataclass(frozen=True)
class Case:
    """One event to backtest. ``key`` is opaque (no personal data)."""

    key: str
    chart: Chart
    findings: ChartFindings
    event_type: str
    event_date: date
    gender: str | None = None


@dataclass(frozen=True)
class CaseResult:
    key: str
    topic: str
    event_type: str
    event_month: date
    as_of: date
    years_before: int
    range_months: int
    rank: int
    n_months: int
    in_top1: bool
    in_top3: bool
    distance: int
    window_months: int
    random_hit: float
    random_distance: float
    age_hit: bool
    age_distance: int
    engine_version: str
    timing_version: str
    topics_version: str
    model_version: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def topic_for_event(event_type: str) -> str | None:
    """The question topic whose ``event_types`` include this event type."""
    for tid, tp in load_topics().topics.items():
        if event_type in tp.event_types:
            return tid
    return None


def event_types() -> list[str]:
    return sorted({e for tp in load_topics().topics.values() for e in tp.event_types})


# ---------------------------------------------------------------- one case


def _distance(i: int, spans: Sequence[tuple[int, int]]) -> int:
    return min((0 if lo <= i <= hi else min(abs(i - lo), abs(i - hi))) for lo, hi in spans)


def _age_density(tp: Topic, age: float) -> float:
    """Smoothed age distribution: a bell centred on the peak ages, zero
    outside the plausible range."""
    p = tp.age_prior
    if p is None:
        return 1.0
    if age < p.min or age > p.max:
        return 0.0
    mode = (p.peak_start + p.peak_end) / 2
    sd = max(1.0, (p.max - p.min) / 4)
    return math.exp(-0.5 * ((age - mode) / sd) ** 2)


def _place(values: Sequence[float], lengths: Sequence[int]) -> list[tuple[int, int]]:
    """Non-overlapping windows of the given lengths on the highest values
    (best total first; ties → earliest)."""
    n = len(values)
    free = [True] * n
    out = []
    for length in lengths:
        best: tuple[float, int] | None = None
        for s in range(0, n - length + 1):
            if all(free[s : s + length]):
                v = sum(values[s : s + length])
                if best is None or v > best[0] + 1e-12:
                    best = (v, s)
        if best is None:
            continue
        s = best[1]
        out.append((s, s + length - 1))
        for i in range(s, s + length):
            free[i] = False
    return out


def _random_distance(
    n: int, lengths: Sequence[int], event: int, rng: random.Random, draws: int
) -> float:
    total = 0
    for _ in range(draws):
        spans = []
        taken: set[int] = set()
        for length in lengths:
            for _try in range(50):
                s = rng.randrange(0, max(1, n - length + 1))
                if not taken & set(range(s, s + length)):
                    break
            spans.append((s, s + length - 1))
            taken |= set(range(s, s + length))
        total += _distance(event, spans)
    return total / draws


def run_case(
    case: Case, years_before: int, *, versions: dict[str, str], cfg: TimingConfig | None = None
) -> CaseResult | None:
    """Backtest one event; None when the event has no topic or the as-of
    date would fall before birth."""
    out = run_case_full(case, years_before, versions=versions, cfg=cfg)
    return out[0] if out else None


def run_case_full(
    case: Case, years_before: int, *, versions: dict[str, str], cfg: TimingConfig | None = None
) -> tuple[CaseResult, TimingResult] | None:
    """:func:`run_case` plus the engine's timing result (for extra baselines)."""
    cfg = cfg or load_timing()
    topic = topic_for_event(case.event_type)
    if topic is None:
        return None
    event_month = case.event_date.replace(day=1)
    start = month_add(event_month, -12 * years_before)
    if month_add(start, -1) <= case.chart.birth.local_date:
        return None
    months = min(round(cfg.backtest.range_factor * years_before * 12), cfg.range_months["max"])
    return _score(case, topic, start, months, 12 * years_before, years_before, versions, cfg)


def run_from_age(
    case: Case, *, versions: dict[str, str], months: int = 180, cfg: TimingConfig | None = None
) -> tuple[CaseResult, TimingResult] | None:
    """The question as a user asks it: "when?" from the start of the topic's
    plausible ages (age prior minimum), over ``months`` months; the event
    falls wherever it falls (no position is given away). None when the event
    is outside the range. Reported with ``years_before = 0``."""
    cfg = cfg or load_timing()
    topic = topic_for_event(case.event_type)
    if topic is None:
        return None
    prior = load_topics().get(topic).age_prior
    birth_month = case.chart.birth.local_date.replace(day=1)
    start = month_add(birth_month, round((prior.min if prior else 18.0) * 12))
    event_month = case.event_date.replace(day=1)
    idx = (event_month.year - start.year) * 12 + event_month.month - start.month
    months = min(months, cfg.range_months["max"])
    if not 0 <= idx < months:
        return None
    return _score(case, topic, start, months, idx, 0, versions, cfg)


def _score(
    case: Case, topic: str, start: date, months: int, idx: int, years_before: int,
    versions: dict[str, str], cfg: TimingConfig,
) -> tuple[CaseResult, TimingResult]:  # fmt: skip
    """Engine and baselines for an event at month ``idx`` of the range."""
    tp = load_topics().get(topic)
    event_month = case.event_date.replace(day=1)
    as_of = month_add(start, -1)  # the search starts with the month after as_of
    birth = case.chart.birth.local_date
    res = time_question(
        case.chart, case.findings, topic, as_of, months, gender=case.gender, cfg=cfg
    )
    order = sorted(range(len(res.months)), key=lambda i: (-res.months[i].score, i))
    rank = order.index(idx) + 1
    spans = [(w.months[0], w.months[-1]) for w in res.windows]
    lengths = [hi - lo + 1 for lo, hi in spans]
    in_top1 = bool(spans) and spans[0][0] <= idx <= spans[0][1]
    in_top3 = any(lo <= idx <= hi for lo, hi in spans[:3])
    covered = sum(lengths[:3])
    rng = random.Random(f"{case.key}|{years_before}|{cfg.backtest.seed}")  # noqa: S311 (simulation)
    ages = [((month_add(start, i) - birth).days + 14) / 365.25 for i in range(months)]
    age_spans = _place([_age_density(tp, a) for a in ages], lengths[:3])
    row = CaseResult(
        key=case.key,
        topic=topic,
        event_type=case.event_type,
        event_month=event_month,
        as_of=as_of,
        years_before=years_before,
        range_months=months,
        rank=rank,
        n_months=months,
        in_top1=in_top1,
        in_top3=in_top3,
        distance=_distance(idx, spans) if spans else months,
        window_months=covered,
        random_hit=round(covered / months, 6),
        random_distance=round(_random_distance(months, lengths[:3], idx, rng, 200), 4),
        age_hit=any(lo <= idx <= hi for lo, hi in age_spans),
        age_distance=_distance(idx, age_spans) if age_spans else months,
        engine_version=versions.get("engine_version", ""),
        timing_version=res.timing_version,
        topics_version=res.topics_version,
        model_version=versions.get("model_version", "none"),
    )
    return row, res


def run(
    cases: Iterable[Case],
    years_before: int,
    *,
    versions: dict[str, str],
    cfg: TimingConfig | None = None,
    topic: str | None = None,
    progress: Callable[[int], None] | None = None,
) -> tuple[list[CaseResult], dict[str, int]]:
    """Backtest every case; returns results and skip counts by reason."""
    out: list[CaseResult] = []
    skipped: dict[str, int] = defaultdict(int)
    for i, c in enumerate(cases):
        t = topic_for_event(c.event_type)
        if t is None:
            skipped["no_topic"] += 1
            continue
        if topic and t != topic:
            skipped["other_topic"] += 1
            continue
        r = run_case(c, years_before, versions=versions, cfg=cfg)
        if r is None:
            skipped["before_birth"] += 1
        else:
            out.append(r)
        if progress:
            progress(i + 1)
    return out, dict(skipped)


# ---------------------------------------------------------------- statistics


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def bootstrap(
    values: Sequence[float], stat: Callable[[Sequence[float]], float], n_boot: int, seed: int,
    confidence: float,
) -> tuple[float, float]:  # fmt: skip
    if not values:
        return (0.0, 0.0)
    rng = random.Random(seed)  # noqa: S311 (bootstrap, not security)
    k = len(values)
    stats = sorted(stat([values[rng.randrange(k)] for _ in range(k)]) for _ in range(n_boot))
    lo = stats[int((1 - confidence) / 2 * n_boot)]
    hi = stats[min(n_boot - 1, int((1 + confidence) / 2 * n_boot))]
    return (lo, hi)


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def summarise_group(rows: Sequence[CaseResult], cfg: TimingConfig | None = None) -> dict[str, Any]:
    cfg = cfg or load_timing()
    b = cfg.backtest
    n = len(rows)
    hits = [1.0 if r.in_top3 else 0.0 for r in rows]
    k = int(sum(hits))
    d_random = [h - r.random_hit for h, r in zip(hits, rows, strict=True)]
    d_age = [h - (1.0 if r.age_hit else 0.0) for h, r in zip(hits, rows, strict=True)]
    dist = [float(r.distance) for r in rows]
    lr = bootstrap(d_random, _mean, b.bootstrap, b.seed, b.confidence)
    la = bootstrap(d_age, _mean, b.bootstrap, b.seed + 1, b.confidence)
    better = n > 0 and lr[0] > 0 and la[0] > 0
    return {
        "n": n,
        "hit3": round(k / n, 4) if n else None,
        "hit3_ci": [round(x, 4) for x in wilson(k, n)],
        "hit1": round(sum(r.in_top1 for r in rows) / n, 4) if n else None,
        "median_distance": statistics.median(dist) if dist else None,
        "median_distance_ci": [round(x, 2) for x in bootstrap(dist, statistics.median, b.bootstrap,
                                                               b.seed + 2, b.confidence)],  # fmt: skip
        "median_rank": statistics.median([r.rank for r in rows]) if rows else None,
        "random_hit3": round(_mean([r.random_hit for r in rows]), 4) if n else None,
        "random_median_distance": (
            statistics.median([r.random_distance for r in rows]) if rows else None
        ),
        "age_hit3": round(_mean([1.0 if r.age_hit else 0.0 for r in rows]), 4) if n else None,
        "age_median_distance": statistics.median([r.age_distance for r in rows]) if rows else None,
        "lift_random": round(_mean(d_random), 4) if n else None,
        "lift_random_ci": [round(x, 4) for x in lr],
        "lift_age": round(_mean(d_age), 4) if n else None,
        "lift_age_ci": [round(x, 4) for x in la],
        "better_than_baselines": better,
        "reliable": n >= b.min_reliable,
    }


def version_key(r: CaseResult) -> str:
    return f"{r.engine_version}/{r.timing_version}/{r.topics_version}/{r.model_version}"


def summarise(rows: Sequence[CaseResult], cfg: TimingConfig | None = None) -> dict[str, Any]:
    """Overall, by topic and by version."""
    cfg = cfg or load_timing()
    by_topic: dict[str, list[CaseResult]] = defaultdict(list)
    by_version: dict[str, list[CaseResult]] = defaultdict(list)
    for r in rows:
        by_topic[r.topic].append(r)
        by_version[version_key(r)].append(r)
    return {
        "overall": summarise_group(rows, cfg),
        "by_topic": {k: summarise_group(v, cfg) for k, v in sorted(by_topic.items())},
        "by_version": {k: summarise_group(v, cfg) for k, v in sorted(by_version.items())},
        "min_reliable": cfg.backtest.min_reliable,
    }
