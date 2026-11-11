"""Horoscope factor weights (scoring_v1.yaml ``factor_weight``), tuned from
prediction check-ins the same way as Model A.

Each answered prediction (happened = 1, partly = 0.5, did_not_happen = 0;
not_sure is never exported; thumbs up/down never used) credits the factor
groups that pushed the area score in the prediction's direction, in
proportion to their share of that push. Per (period, factor): prior
Beta(w x K, (1 - w) x K) from the classical weight w (K = 20); weight =
posterior mean (or lift x w with ``calibrate_to_base_rate``), bounded to
w x (1 +/- 0.30), applied only after 50+ (share-weighted) observations.
A classical weight of 0 stays 0.
"""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

import polars as pl

from horoscope.config import ScoringConfig
from learning.config import LearningConfig, load_learning_config
from learning.shadow import factor_group

OUTCOME = {"happened": 1.0, "partly": 0.5, "did_not_happen": 0.0}


@dataclass
class FactorWeights:
    factor_weight: dict[str, dict[str, float]]  # full table (classical where unchanged)
    stats: dict[tuple[str, str], tuple[float, float]]  # (alpha, beta)
    changed: bool
    observations: int
    moves: list[dict[str, Any]] = field(default_factory=list)


def shares(contributions: dict[str, float], direction: float) -> dict[str, float]:
    """Share of the push in ``direction`` per factor group (sums to 1)."""
    push: dict[str, float] = defaultdict(float)
    for fid, v in contributions.items():
        g = factor_group(fid)
        if g is not None:
            push[g] += v
    pos = {g: max(0.0, direction * v) for g, v in push.items()}
    total = sum(pos.values())
    return {g: v / total for g, v in pos.items() if v > 0} if total > 0 else {}


def fit(
    feedback: pl.DataFrame, classical: ScoringConfig, cfg: LearningConfig | None = None
) -> FactorWeights:
    cfg = cfg or load_learning_config()
    tune = cfg.factor_weights
    stats: dict[tuple[str, str], list[float]] = defaultdict(lambda: [0.0, 0.0])
    hits = total = 0.0
    used = 0
    for r in feedback.iter_rows(named=True):
        y = OUTCOME.get(r["outcome"])
        if y is None or r["period"] not in classical.factor_weight:
            continue
        direction = 1.0 if r["kind"] == "positive" else -1.0
        sh = shares(json.loads(r["contributions"]), direction)
        if not sh:
            continue
        used += 1
        hits += y
        total += 1
        for g, s in sh.items():
            st = stats[(r["period"], g)]
            st[0] += y * s
            st[1] += (1 - y) * s
    rate = hits / total if total else 0.0
    k = tune.prior_strength
    table = {p: dict(fw) for p, fw in classical.factor_weight.items()}
    moves: list[dict[str, Any]] = []
    for (period, g), (a, b) in sorted(stats.items()):
        n = a + b
        w0 = classical.factor_weight[period].get(g, 0.0)
        if n < tune.min_observations or w0 <= 0:
            continue
        if tune.calibrate_to_base_rate:
            if rate <= 0:
                continue
            m = w0 * ((rate * k + a) / (k + n)) / rate
        else:
            m = (min(w0, 1.0) * k + a) / (k + n)
        w = round(min(w0 * (1 + tune.bound), max(w0 * (1 - tune.bound), m)), 6)
        if abs(w - w0) > 1e-9:
            table[period][g] = w
            moves.append({"period": period, "factor": g, "base": w0, "weight": w,
                          "change": round(w - w0, 6), "observations": round(n, 2)})  # fmt: skip
    moves.sort(key=lambda m: (-abs(m["change"]), m["period"], m["factor"]))
    return FactorWeights(
        factor_weight=table,
        stats={k2: (v[0], v[1]) for k2, v in stats.items()},
        changed=bool(moves),
        observations=used,
        moves=moves,
    )
