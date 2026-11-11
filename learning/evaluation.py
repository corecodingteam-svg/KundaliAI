"""Held-out metrics and the promotion gate.

* ROC-AUC, precision@k, Brier score, calibration curve.
* Person-level bootstrap of the AUC difference (model - baseline): months of
  the same person are correlated, so whole people are resampled. A model
  beats a baseline when the lower end of the 95% interval is above zero.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

Arr = NDArray[np.float64]


def _groups(scores: Arr) -> tuple[NDArray[np.int64], int]:
    uniq, inv = np.unique(scores, return_inverse=True)
    return inv.astype(np.int64), len(uniq)


def weighted_auc(y: Arr, groups: NDArray[np.int64], n_groups: int, w: Arr) -> float:
    """AUC with row weights; ``groups`` = rank of each row's score (ties share one)."""
    pos = np.bincount(groups, weights=w * y, minlength=n_groups)
    neg = np.bincount(groups, weights=w * (1 - y), minlength=n_groups)
    den = pos.sum() * neg.sum()
    if den <= 0:
        return float("nan")
    below = np.cumsum(neg) - neg
    return float((pos * (below + 0.5 * neg)).sum() / den)


def auc(y: Arr, s: Arr) -> float:
    g, n = _groups(np.asarray(s, dtype=np.float64))
    return weighted_auc(np.asarray(y, dtype=np.float64), g, n, np.ones(len(y)))


def precision_at_k(y: Arr, s: Arr, k: int) -> float:
    k = min(k, len(y))
    if k == 0:
        return float("nan")
    order = np.lexsort((np.arange(len(s)), -np.asarray(s)))  # stable, highest first
    return float(np.asarray(y)[order[:k]].mean())


def brier(y: Arr, p: Arr) -> float:
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2)) if len(y) else float("nan")


def calibration(y: Arr, p: Arr, bins: int) -> list[dict[str, float]]:
    """Equal-width bins: mean predicted vs observed rate (non-empty bins)."""
    p = np.asarray(p, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, bins - 1)
    out = []
    for b in range(bins):
        m = idx == b
        if m.any():
            out.append(
                {
                    "bin": b,
                    "predicted": round(float(p[m].mean()), 6),
                    "observed": round(float(y[m].mean()), 6),
                    "n": int(m.sum()),
                }
            )
    return out


@dataclass(frozen=True)
class Comparison:
    baseline: str
    model_auc: float
    baseline_auc: float
    diff: float
    ci_low: float
    ci_high: float
    beats: bool

    def as_dict(self) -> dict[str, Any]:
        return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in asdict(self).items()}


def bootstrap_auc_diff(
    y: Arr,
    model: Arr,
    base: Arr,
    person: NDArray[np.int64],
    *,
    name: str,
    n: int,
    seed: int,
    confidence: float,
) -> Comparison:
    """Person-level bootstrap CI of AUC(model) - AUC(base)."""
    y = np.asarray(y, dtype=np.float64)
    gm, nm = _groups(np.asarray(model, dtype=np.float64))
    gb, nb = _groups(np.asarray(base, dtype=np.float64))
    ones = np.ones(len(y))
    a_m, a_b = weighted_auc(y, gm, nm, ones), weighted_auc(y, gb, nb, ones)
    people = int(person.max()) + 1 if len(person) else 0
    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(n):
        counts = np.bincount(rng.integers(0, people, size=people), minlength=people)
        w = counts[person].astype(np.float64)
        d = weighted_auc(y, gm, nm, w) - weighted_auc(y, gb, nb, w)
        if not np.isnan(d):
            diffs.append(d)
    if not diffs or np.isnan(a_m) or np.isnan(a_b):
        nan = float("nan")
        return Comparison(name, a_m, a_b, nan, nan, nan, False)
    alpha = (1 - confidence) / 2
    lo, hi = np.quantile(diffs, [alpha, 1 - alpha])
    return Comparison(name, a_m, a_b, a_m - a_b, float(lo), float(hi), bool(lo > 0))


def binary_metrics(y: Arr, p: Arr, k: int, bins: int) -> dict[str, Any]:
    return {
        "auc": round(auc(y, p), 6),
        "precision_at_k": round(precision_at_k(y, p, k), 6),
        "k": int(min(k, len(y))),
        "brier": round(brier(y, p), 6),
        "calibration": calibration(y, p, bins),
        "positives": int(np.asarray(y).sum()),
        "rows": len(y),
    }
