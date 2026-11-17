"""Prediction audit without ground truth (accuracy plan, days 1-2).

Checks that need no real life events, run over random births (deterministic
for a seed; no personal data):

* **population**: how the engine answers "when?" across many people: the
  share of strong / moderate / weak answers, how much of the searched range
  the top 3 windows cover (which sets the chance of a hit by luck), the
  predicted age of the top window, and how much of the top window comes
  from the age prior rather than the chart;
* **stability**: how far the answer moves when the birth time is shifted by
  a few minutes (time errors are common), and how often the Lagna sign or
  the Moon's nakshatra (which sets the dasha) changes;
* **ablation**: how much each factor (dasha, double transit, bindus, rules,
  age prior) changes the answer when it is switched off, and how close a
  "prior only" engine (age alone) comes to the full answer;
* **rule rates**: how often each rule fires across charts (a yoga present in
  most charts says little; a rule that never fires may be broken), and
  whether placements spread evenly over the 12 houses;
* **horoscopes**: whether personal daily scores vary from day to day and
  from person to person, differ from the generic Moon-sign reading, and are
  identical on repeated runs.

``scripts/prediction_audit.py`` runs it and writes the report.
"""

from __future__ import annotations

import random
import statistics
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Any

from engine.chart import build_chart
from engine.models import BirthInput, Chart, Planet
from horoscope.questions.config import FACTORS, TimingConfig, load_timing, load_topics
from horoscope.questions.timing import TimingResult, month_add, time_question
from rules.findings import build_findings
from rules.models import ChartFindings

TOPICS = ("marriage", "career_job", "childbirth", "foreign_travel_settlement", "property_vehicle")
RANGE_MONTHS = 120  # each question searches 10 years
SHIFTS = (5, 15, 60)  # birth-time shifts in minutes (both directions)
# Families where "fires for most people" is a warning (not routine placements).
ROUTINE_FAMILIES = ("placement", "lordship")


def random_births(n: int, seed: int) -> list[BirthInput]:
    """Births 1950-2004, anywhere in mainland India, any time of day."""
    rng = random.Random(seed)  # noqa: S311 (simulation)
    out = []
    for _ in range(n):
        d = date(1950, 1, 1) + timedelta(days=rng.randrange(365 * 55))
        out.append(
            BirthInput(
                local_date=d,
                local_time=time(rng.randrange(24), rng.randrange(60)),
                tz_name="Asia/Kolkata",
                latitude=round(rng.uniform(9.0, 31.0), 3),
                longitude=round(rng.uniform(70.0, 92.0), 3),
            )
        )
    return out


def shifted(b: BirthInput, minutes: int) -> BirthInput:
    dt = datetime.combine(b.local_date, b.local_time) + timedelta(minutes=minutes)
    return b.model_copy(update={"local_date": dt.date(), "local_time": dt.time()})


def start_age(topic: str) -> float:
    """Ask the question from the start of the topic's plausible ages."""
    prior = load_topics().get(topic).age_prior
    return prior.min if prior else 18.0


def ask(
    chart: Chart, findings: ChartFindings, topic: str, cfg: TimingConfig | None = None
) -> TimingResult:
    birth = chart.birth.local_date.replace(day=1)
    as_of = month_add(birth, round(start_age(topic) * 12))
    return time_question(chart, findings, topic, as_of, RANGE_MONTHS, cfg=cfg)


# ---------------------------------------------------------------- per answer


def top1(res: TimingResult) -> int | None:
    """Month index where the best window starts."""
    return res.windows[0].months[0] if res.windows else None


def covered(res: TimingResult, k: int = 3) -> set[int]:
    return {i for w in res.windows[:k] for i in w.months}


def jaccard(a: set[int], b: set[int]) -> float:
    return 1.0 if not a and not b else len(a & b) / len(a | b)


def age_at(chart: Chart, res: TimingResult, index: int) -> float:
    return (res.months[index].month - chart.birth.local_date).days / 365.25


def prior_share(res: TimingResult) -> float | None:
    """Share of the top window's (absolute) score contributions that comes
    from the age prior: 1.0 = the window is the age guess."""
    if not res.windows:
        return None
    c = res.windows[0].contributions
    total = sum(abs(v) for v in c.values())
    return abs(c.get("prior", 0.0)) / total if total else None


@dataclass
class Answer:
    topic: str
    likelihood: str
    windows: int
    coverage: float  # top-3 months / range
    top1_age: float | None
    prior_share: float | None
    top1: int | None
    covered: set[int]


def summarise_answer(chart: Chart, res: TimingResult) -> Answer:
    t1 = top1(res)
    return Answer(
        topic=res.topic,
        likelihood=res.likelihood,
        windows=len(res.windows),
        coverage=len(covered(res)) / len(res.months),
        top1_age=age_at(chart, res, t1) if t1 is not None else None,
        prior_share=prior_share(res),
        top1=t1,
        covered=covered(res),
    )


# ---------------------------------------------------------------- per birth


@dataclass
class BirthAudit:
    """Everything measured for one random birth."""

    answers: dict[str, Answer]
    rules: list[tuple[str, bool]]  # (rule id, cancelled) of active rules
    placements: list[tuple[str, int]]  # (planet, house)
    stability: list[dict[str, Any]] = field(default_factory=list)
    ablation: list[dict[str, Any]] = field(default_factory=list)


def _nakshatra(chart: Chart) -> int:
    return int(chart.planet(Planet.MOON).nakshatra)


def _variants(cfg: TimingConfig) -> dict[str, TimingConfig]:
    """One config per factor switched off, plus age prior only."""
    out = {}
    for f in FACTORS:
        out[f"without_{f}"] = cfg.model_copy(
            update={"factor_weight": {**cfg.factor_weight, f: 0.0}}
        )
    only = {f: (w if f == "prior" else 0.0) for f, w in cfg.factor_weight.items()}
    out["prior_only"] = cfg.model_copy(update={"factor_weight": only})
    return out


def audit_birth(b: BirthInput, *, deep: bool) -> BirthAudit:
    """Population answers and rule rates for every birth; stability and
    ablation only when ``deep`` (they cost several extra charts)."""
    cfg = load_timing()
    chart = build_chart(b)
    findings = build_findings(chart)
    full = {tp: ask(chart, findings, tp, cfg) for tp in TOPICS}
    out = BirthAudit(
        answers={tp: summarise_answer(chart, r) for tp, r in full.items()},
        rules=[(a.rule_id, a.cancelled) for a in findings.active],
        placements=[(p.planet.value, p.house) for p in chart.planets],
    )
    if not deep:
        return out
    base_lagna, base_nak = chart.lagna.sign, _nakshatra(chart)
    for minutes in SHIFTS:
        for sign in (-1, 1):
            c2 = build_chart(shifted(b, sign * minutes))
            f2 = build_findings(c2)
            for tp in TOPICS:
                a, r2 = out.answers[tp], ask(c2, f2, tp, cfg)
                t2 = top1(r2)
                out.stability.append(
                    {
                        "topic": tp,
                        "minutes": minutes,
                        "lagna_changed": c2.lagna.sign != base_lagna,
                        "nakshatra_changed": _nakshatra(c2) != base_nak,
                        "top1_move": (
                            abs(t2 - a.top1) if t2 is not None and a.top1 is not None else None
                        ),
                        "overlap": jaccard(a.covered, covered(r2)),
                        "label_changed": r2.likelihood != a.likelihood,
                    }
                )
    for name, variant in _variants(cfg).items():
        for tp in TOPICS:
            a, r2 = out.answers[tp], ask(chart, findings, tp, variant)
            t2 = top1(r2)
            out.ablation.append(
                {
                    "variant": name,
                    "topic": tp,
                    "top1_move": (
                        abs(t2 - a.top1) if t2 is not None and a.top1 is not None else None
                    ),
                    "overlap": jaccard(a.covered, covered(r2)),
                }
            )
    return out


# ---------------------------------------------------------------- aggregates


def _q(xs: Sequence[float], p: float) -> float | None:
    if not xs:
        return None
    s = sorted(xs)
    return s[min(len(s) - 1, int(p * (len(s) - 1) + 0.5))]


def _r(x: float | None, nd: int = 3) -> float | None:
    return None if x is None else round(x, nd)


def population(audits: Sequence[BirthAudit]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    topics = load_topics()
    for tp in TOPICS:
        ans = [a.answers[tp] for a in audits]
        labels = Counter(a.likelihood for a in ans)
        ages = [a.top1_age for a in ans if a.top1_age is not None]
        shares = [a.prior_share for a in ans if a.prior_share is not None]
        prior = topics.get(tp).age_prior
        out[tp] = {
            "n": len(ans),
            "labels": {k: _r(labels.get(k, 0) / len(ans)) for k in ("strong", "moderate", "weak")},
            "windows_mean": _r(statistics.fmean(a.windows for a in ans), 2),
            "coverage_mean": _r(statistics.fmean(a.coverage for a in ans)),
            "top1_age": {f"p{int(p * 100)}": _r(_q(ages, p), 1) for p in (0.1, 0.5, 0.9)},
            "top1_age_iqr": _r((_q(ages, 0.75) or 0) - (_q(ages, 0.25) or 0), 1),
            "prior_peak": [prior.peak_start, prior.peak_end] if prior else None,
            "prior_share_mean": _r(statistics.fmean(shares)) if shares else None,
        }
    return out


def stability(audits: Sequence[BirthAudit]) -> dict[str, Any]:
    rows = [s for a in audits for s in a.stability]
    out: dict[str, Any] = {}
    for minutes in SHIFTS:
        sub = [s for s in rows if s["minutes"] == minutes]
        first = [s for s in sub if s["topic"] == TOPICS[0]]  # chart-level, once per shift
        per_topic = {}
        for tp in TOPICS:
            t = [s for s in sub if s["topic"] == tp]
            moves = [s["top1_move"] for s in t if s["top1_move"] is not None]
            per_topic[tp] = {
                "top1_move_median": _q(moves, 0.5),
                "top1_move_p90": _q(moves, 0.9),
                "top1_moved_over_12": (
                    _r(sum(m > 12 for m in moves) / len(moves)) if moves else None
                ),
                "overlap_mean": _r(statistics.fmean(s["overlap"] for s in t)) if t else None,
                "label_changed": _r(sum(s["label_changed"] for s in t) / len(t)) if t else None,
            }
        out[str(minutes)] = {
            "lagna_changed": (
                _r(sum(s["lagna_changed"] for s in first) / len(first)) if first else None
            ),
            "nakshatra_changed": (
                _r(sum(s["nakshatra_changed"] for s in first) / len(first)) if first else None
            ),
            "topics": per_topic,
        }
    return out


def ablation(audits: Sequence[BirthAudit]) -> dict[str, Any]:
    rows = [s for a in audits for s in a.ablation]
    out: dict[str, Any] = {}
    for name in sorted({r["variant"] for r in rows}):
        sub = [r for r in rows if r["variant"] == name]
        moves = [r["top1_move"] for r in sub if r["top1_move"] is not None]
        out[name] = {
            "overlap_mean": _r(statistics.fmean(r["overlap"] for r in sub)),
            "top1_same": _r(sum(m == 0 for m in moves) / len(moves)) if moves else None,
            "top1_move_median": _q(moves, 0.5),
        }
    return out


def rule_rates(audits: Sequence[BirthAudit]) -> dict[str, Any]:
    from rules.findings import default_library

    n = len(audits)
    active: Counter[str] = Counter()
    cancelled: Counter[str] = Counter()
    for a in audits:
        for rid, canc in set(a.rules):
            (cancelled if canc else active)[rid] += 1
    rules = []
    for r in default_library().rules:
        rid, fam = r.spec.id, r.spec.family
        rate = active[rid] / n
        flag = None
        if active[rid] + cancelled[rid] == 0:
            flag = "never_fires"
        elif fam not in ROUTINE_FAMILIES and rate > 0.5:
            flag = "very_common"
        rules.append({"id": rid, "family": fam, "active": _r(rate, 4),
                      "cancelled": _r(cancelled[rid] / n, 4), "flag": flag})  # fmt: skip
    family_of: dict[str, str] = {r.spec.id: str(r.spec.family) for r in default_library().rules}
    any_of: Counter[str] = Counter()
    for a in audits:
        for family in {family_of.get(rid, "") for rid, canc in a.rules if not canc}:
            any_of[family] += 1
    houses: dict[str, Counter[int]] = {}
    for a in audits:
        for planet, house in a.placements:
            houses.setdefault(planet, Counter())[house] += 1
    spread = {
        planet: {
            "min": _r(min(c.get(h, 0) for h in range(1, 13)) / n),
            "max": _r(max(c.get(h, 0) for h in range(1, 13)) / n),
        }
        for planet, c in sorted(houses.items())
    }
    families = {fam: _r(any_of[fam] / n) for fam in sorted(set(family_of.values()))}
    return {"n": n, "rules": rules, "house_spread": spread, "family_any": families}


# ---------------------------------------------------------------- horoscopes


def horoscope_variety(births: Iterable[BirthInput], start: date, days: int) -> dict[str, Any]:
    """Personal daily overall scores: spread over days and over people;
    difference from the generic reading for the same Moon sign; repeat runs."""
    from horoscope.periods import period_for
    from horoscope.scoring import Subject, score_period

    per_person: list[list[int]] = []
    vs_generic: list[float] = []
    repeat_same = True
    generic: dict[tuple[int, date], int] = {}
    for b in births:
        chart = build_chart(b)
        findings = build_findings(chart)
        subject = Subject.personal(chart, findings)
        moon = chart.planet(Planet.MOON).sign
        scores = []
        for i in range(days):
            on = start + timedelta(days=i)
            ps = score_period(subject, period_for("daily", on))
            scores.append(ps.overall)
            key = (moon, on)
            if key not in generic:
                generic[key] = score_period(Subject.generic(moon), period_for("daily", on)).overall
            vs_generic.append(abs(ps.overall - generic[key]))
            if i == 0:
                again = score_period(Subject.personal(chart, build_findings(chart)),
                                     period_for("daily", on))  # fmt: skip
                repeat_same &= again.overall == ps.overall and {
                    k: v.score for k, v in again.areas.items()
                } == {k: v.score for k, v in ps.areas.items()}
        per_person.append(scores)
    day_sd = [statistics.pstdev(s) for s in per_person]
    people_sd = [statistics.pstdev(col) for col in zip(*per_person, strict=True)]
    flat = sum(len(set(s)) == 1 for s in per_person)
    return {
        "people": len(per_person),
        "days": days,
        "sd_over_days_median": _r(statistics.median(day_sd), 2),
        "sd_over_people_median": _r(statistics.median(people_sd), 2),
        "flat_people": flat,
        "range_min": min(min(s) for s in per_person),
        "range_max": max(max(s) for s in per_person),
        "vs_generic_mean": _r(statistics.fmean(vs_generic), 2),
        "repeat_identical": repeat_same,
    }


# ---------------------------------------------------------------- label calibration


def _window_stats(res: TimingResult) -> list[tuple[float, float, float]]:
    """(mean score, mean dasha factor, best double transit) per top-3 window,
    as horoscope.questions.timing._confidence reads them."""
    out = []
    for w in res.windows[:3]:
        ms = [res.months[i] for i in w.months]
        out.append(
            (
                statistics.fmean(m.score for m in ms),
                statistics.fmean(m.factors["dasha"] for m in ms),
                max(m.factors["double_transit"] for m in ms),
            )
        )
    return out


def label_stats(b: BirthInput) -> list[tuple[float, float, float]]:
    """Window statistics of one birth over the audited topics (exact time)."""
    chart = build_chart(b)
    findings = build_findings(chart)
    return [s for tp in TOPICS for s in _window_stats(ask(chart, findings, tp))]


def calibrate(
    stats: Sequence[tuple[float, float, float]],
    cfg: TimingConfig,
    strong: float = 0.20,
    weak: float = 0.30,
) -> dict[str, float]:
    """Score cut-offs that give ``strong`` and ``weak`` shares of windows over
    a population (the dasha and double-transit conditions for "strong" are
    kept). Labels are relative: "strong" = among the best-supported windows
    across many charts, never a probability."""
    c = cfg.confidence.strong
    scores = sorted(s for s, _d, _t in stats)
    moderate_cut = scores[int(weak * (len(scores) - 1))]
    eligible = sorted(
        (s for s, d, t in stats if d >= c.min_dasha and t >= c.min_double_transit), reverse=True
    )
    k = int(strong * len(stats))
    strong_cut = eligible[k - 1] if 0 < k <= len(eligible) else c.min_score
    return {"strong_min_score": round(strong_cut, 1), "moderate_min_score": round(moderate_cut, 1)}
