"""Model A: rule weights per rule x event family (Beta-Binomial).

Prior Beta(alpha0, beta0) from the rule's ``base_weight`` with ``K`` = 20
pseudo-observations (alpha0 = base x K, beta0 = (1 - base) x K).

Observations are the rule's activation windows (Vimshottari Maha-Antar
periods of its planets, the windows rules.findings reports) that are
*confirmed*: the window ended before the training cutoff and lies inside
the family's plausible age range. An event of the family inside the
window: alpha += 1; no such event: beta += 1. Year-precision events count
only when their whole year lies inside the window; a window that only
partly overlaps such a year is skipped (cannot be decided).

Weight = posterior mean, bounded to base x (1 +/- 0.30), applied only after
50+ observations. With ``calibrate_to_base_rate`` the posterior hit rate is
divided by the family's overall hit rate (lift) before scaling base_weight
(owner decision, ADR 0008 §5). A rule's single engine weight is the
observation-weighted mean over the families where a weight applies.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from typing import Any

import polars as pl

from learning.config import LearningConfig, load_learning_config
from learning.features import PersonChart, month_index


@dataclass
class Stat:
    alpha: float = 0.0
    beta: float = 0.0

    @property
    def n(self) -> float:
        return self.alpha + self.beta


@dataclass
class RuleWeights:
    stats: dict[tuple[str, str], Stat]
    family_rate: dict[str, float]
    per_family: dict[tuple[str, str], float]  # applied learned weights
    weights: dict[str, float]  # rule id -> weight (only changed rules)
    base: dict[str, float]
    observations: int = 0
    moves: list[dict[str, Any]] = field(default_factory=list)


def _age_years(pc: PersonChart, idx: int) -> float:
    return (idx - pc.birth_month) / 12.0


def collect(  # noqa: PLR0912 (window bookkeeping reads best in one loop)
    charts: list[PersonChart],
    events: pl.DataFrame,
    cutoff: date,
    rule_areas: dict[str, set[str]],
    cfg: LearningConfig,
) -> dict[tuple[str, str], Stat]:
    """Alpha/beta counts per (rule, family) from confirmed windows."""
    months: dict[tuple[str, str], set[int]] = defaultdict(set)
    years: dict[tuple[str, str], set[int]] = defaultdict(set)
    for r in events.filter(pl.col("family").is_not_null()).iter_rows(named=True):
        key = (r["training_id"], r["family"])
        if r["precision"] == "year":
            years[key].add(r["event_date"].year)
        else:
            months[key].add(month_index(r["event_date"]))
    fam_areas = {f: set(v.life_areas) for f, v in cfg.event_families.items()}
    cut = month_index(cutoff)
    level = "antar" if cfg.rule_weights.window_level == "antar" else "maha"
    stats: dict[tuple[str, str], Stat] = defaultdict(Stat)
    for pc in charts:
        for rid, windows in pc.windows.items():
            fams = [f for f, a in fam_areas.items() if a & rule_areas.get(rid, set())]
            for a, b, lvl in windows:
                if lvl != level or b >= cut:
                    continue
                for f in fams:
                    fam = cfg.event_families[f]
                    if _age_years(pc, a) < fam.min_age or _age_years(pc, b + 1) > fam.max_age:
                        continue
                    key = (pc.training_id, f)
                    hit = any(a <= m <= b for m in months.get(key, ()))
                    undecided = False
                    for y in years.get(key, ()):
                        ys, ye = y * 12, y * 12 + 11
                        if a <= ys and ye <= b:
                            hit = True
                        elif ys <= b and ye >= a:
                            undecided = True
                    if undecided and not hit:
                        continue
                    s = stats[(rid, f)]
                    if hit:
                        s.alpha += 1
                    else:
                        s.beta += 1
    return dict(stats)


def fit(
    charts: list[PersonChart],
    events: pl.DataFrame,
    cutoff: date,
    library: Any,
    cfg: LearningConfig | None = None,
) -> RuleWeights:
    cfg = cfg or load_learning_config()
    tune = cfg.rule_weights
    base = {r.spec.id: r.spec.base_weight for r in library.rules}
    areas = {r.spec.id: set(r.spec.life_areas) for r in library.rules}
    stats = collect(charts, events, cutoff, areas, cfg)
    totals: dict[str, Stat] = defaultdict(Stat)
    for (_, f), s in stats.items():
        totals[f].alpha += s.alpha
        totals[f].beta += s.beta
    rate = {f: (s.alpha / s.n if s.n else 0.0) for f, s in totals.items()}
    k = tune.prior_strength
    per_family: dict[tuple[str, str], float] = {}
    for (rid, f), s in stats.items():
        if s.n < tune.min_observations:
            continue
        b = base[rid]
        if tune.calibrate_to_base_rate:
            r = rate.get(f, 0.0)
            if r <= 0:
                continue
            p = (r * k + s.alpha) / (k + s.n)
            m = b * p / r
        else:
            m = (b * k + s.alpha) / (k + s.n)
        lo, hi = b * (1 - tune.bound), b * (1 + tune.bound)
        per_family[(rid, f)] = min(1.0, max(0.0, min(hi, max(lo, m))))
    combined: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for (rid, f), w in per_family.items():
        combined[rid].append((w, stats[(rid, f)].n))
    weights = {}
    moves = []
    for rid, items in sorted(combined.items()):
        total = sum(n for _, n in items)
        w = round(sum(wi * n for wi, n in items) / total, 6)
        if abs(w - base[rid]) > 1e-9:
            weights[rid] = w
            moves.append(
                {"rule_id": rid, "base": base[rid], "weight": w, "change": round(w - base[rid], 6),
                 "observations": int(total)}
            )  # fmt: skip
    moves.sort(key=lambda m: (-abs(m["change"]), m["rule_id"]))
    return RuleWeights(
        stats=stats,
        family_rate={f: round(v, 6) for f, v in sorted(rate.items())},
        per_family=per_family,
        weights=weights,
        base=base,
        observations=int(sum(s.n for s in stats.values())),
        moves=moves,
    )
