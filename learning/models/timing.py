"""Model B: event timing. A LightGBM classifier per event family predicts the
probability of an event of that family in a month.

* rows: monthly feature rows inside the family's mask (age range, no
  year-only ambiguity)
* time-based split: months before ``cutoff`` train, months from ``cutoff``
  test (no shuffling across time)
* features: dasha lords/houses/strengths/lordships, transits from Moon and
  Lagna, Ashtakavarga bindus, the most frequent active rules (strength, 0 if
  inactive) and the family's rule scores. **Age and gender are not used**
  (they belong to the base-rate baseline).
* metrics on test: ROC-AUC, precision@k, Brier score, calibration curve,
  each compared with the two baselines (person-level bootstrap CI).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any

import numpy as np
import polars as pl

from learning.config import LearningConfig, load_learning_config
from learning.evaluation import Comparison, binary_metrics, bootstrap_auc_diff
from learning.features import CATEGORICAL
from learning.models.baselines import base_rate_model, base_rate_predict, rule_scores

TOP_RULES = 40
EXCLUDED = {"training_id", "month", "month_idx", "age", "gender", "active_rules", "active_strengths", "row_id"}  # fmt: skip


@dataclass
class FamilyResult:
    family: str
    status: str  # ok | insufficient_data
    metrics: dict[str, Any] = field(default_factory=dict)
    baselines: dict[str, dict[str, Any]] = field(default_factory=dict)
    comparisons: list[Comparison] = field(default_factory=list)
    model_text: str | None = None
    features: list[str] = field(default_factory=list)

    @property
    def beats_both(self) -> bool:
        return (
            self.status == "ok"
            and len(self.comparisons) == 2
            and all(c.beats for c in self.comparisons)
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "family": self.family,
            "status": self.status,
            "metrics": self.metrics,
            "baselines": self.baselines,
            "comparisons": [c.as_dict() for c in self.comparisons],
            "beats_both": self.beats_both,
        }


def split(features: pl.DataFrame, cutoff: date, family: str) -> tuple[pl.DataFrame, pl.DataFrame]:
    rows = features.filter(pl.col(f"mask_{family}"))
    return rows.filter(pl.col("month") < cutoff), rows.filter(pl.col("month") >= cutoff)


def person_index(df: pl.DataFrame) -> np.ndarray:
    ids = df["training_id"].to_list()
    lookup = {t: i for i, t in enumerate(sorted(set(ids)))}
    return np.asarray([lookup[t] for t in ids], dtype=np.int64)


def top_rules(train: pl.DataFrame, k: int = TOP_RULES) -> list[str]:
    counts = (
        train.select(pl.col("active_rules").explode().alias("r"))
        .drop_nulls()
        .group_by("r")
        .len()
        .sort(["len", "r"], descending=[True, False])
    )
    return counts["r"].head(k).to_list()


def matrix(df: pl.DataFrame, rules: list[str], extra: pl.DataFrame) -> tuple[np.ndarray, list[str]]:
    base_cols = [
        c for c in df.columns
        if c not in EXCLUDED and not c.startswith(("label_", "mask_"))
    ]  # fmt: skip
    long = (
        df.select("row_id", "active_rules", "active_strengths")
        .explode("active_rules", "active_strengths")
        .filter(pl.col("active_rules").is_in(rules))
    )
    if long.height:
        pivot = long.pivot(
            on="active_rules", index="row_id", values="active_strengths", aggregate_function="first"
        )
    else:
        pivot = pl.DataFrame({"row_id": []}, schema={"row_id": pl.Int64})
    pivot = df.select("row_id").join(pivot, on="row_id", how="left")
    pivot = pivot.with_columns(
        [pl.lit(0.0).alias(r) for r in rules if r not in pivot.columns]
    ).select("row_id", *[pl.col(r).fill_null(0.0).alias(f"rule:{r}") for r in rules])
    full = (
        df.select("row_id", *base_cols)
        .join(pivot, on="row_id")
        .join(extra, on="row_id")
        .sort("row_id")
    )
    names = [c for c in full.columns if c != "row_id"]
    return full.select(names).to_numpy().astype(np.float64), names


def fit_family(
    features: pl.DataFrame,
    family: str,
    cutoff: date,
    table: pl.DataFrame,
    cfg: LearningConfig | None = None,
) -> FamilyResult:
    """Train, test and compare one family."""
    import lightgbm as lgb  # worker-only (needs libgomp/libomp)
    from sklearn.linear_model import LogisticRegression

    cfg = cfg or load_learning_config()
    tc, ev = cfg.timing, cfg.evaluation
    label = f"label_{family}"
    train, test = split(features, cutoff, family)
    train, test = train.sort("row_id"), test.sort("row_id")
    if (
        train.height == 0
        or test.height == 0
        or int(train[label].sum()) < tc.min_positive_train
        or int(test[label].sum()) < tc.min_positive_test
    ):
        return FamilyResult(
            family,
            "insufficient_data",
            metrics={
                "train_positives": int(train[label].sum()) if train.height else 0,
                "test_positives": int(test[label].sum()) if test.height else 0,
            },
        )
    rs_train = rule_scores(train, table, family)
    rs_test = rule_scores(test, table, family)
    rules = top_rules(train)
    x_tr, names = matrix(train, rules, rs_train)
    x_te, _ = matrix(test, rules, rs_test)
    y_tr = train[label].to_numpy().astype(np.float64)
    y_te = test[label].to_numpy().astype(np.float64)
    cat = [i for i, n in enumerate(names) if n in CATEGORICAL]
    clf = lgb.LGBMClassifier(**tc.lightgbm)
    clf.fit(x_tr, y_tr, categorical_feature=cat)
    p_model = clf.predict_proba(x_te)[:, 1]
    # Baseline 1: unweighted rules (probability via a one-feature logistic fit)
    u_tr = rs_train["unweighted"].to_numpy().reshape(-1, 1)
    u_te = rs_test["unweighted"].to_numpy().reshape(-1, 1)
    lr = LogisticRegression().fit(u_tr, y_tr)
    p_rules = lr.predict_proba(u_te)[:, 1]
    # Baseline 2: age + gender base rate
    p_base = base_rate_predict(base_rate_model(train, family), test)
    person = person_index(test)
    k, bins = tc.precision_at_k, tc.calibration_bins
    comps = [
        bootstrap_auc_diff(y_te, p_model, p_rules, person, name="unweighted_rules",
                           n=ev.bootstrap, seed=ev.seed, confidence=ev.confidence),
        bootstrap_auc_diff(y_te, p_model, p_base, person, name="age_gender",
                           n=ev.bootstrap, seed=ev.seed, confidence=ev.confidence),
    ]  # fmt: skip
    return FamilyResult(
        family,
        "ok",
        metrics=binary_metrics(y_te, p_model, k, bins)
        | {"train_rows": train.height, "train_positives": int(y_tr.sum())},
        baselines={
            "unweighted_rules": binary_metrics(y_te, p_rules, k, bins),
            "age_gender": binary_metrics(y_te, p_base, k, bins),
        },
        comparisons=comps,
        model_text=clf.booster_.model_to_string(),
        features=names,
    )


def fit_all(
    features: pl.DataFrame, cutoff: date, table: pl.DataFrame, cfg: LearningConfig | None = None
) -> list[FamilyResult]:
    cfg = cfg or load_learning_config()
    return [fit_family(features, f, cutoff, table, cfg) for f in cfg.event_families]
