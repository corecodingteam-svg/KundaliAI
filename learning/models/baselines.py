"""Rule scores per event family, and the two mandatory baselines.

1. **Classical unweighted rules**: sum over the rules active in a month that
   bear on the family's life areas of strength x direction (benefic +1,
   malefic -1, mixed +0.25; flipped for "bad news" families), every rule
   weighted equally.
2. **Base rate**: the family's monthly event rate in the training data by
   5-year age band and gender only (no astrology), smoothed toward the
   family's overall rate.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import polars as pl

from learning.config import LearningConfig
from rules.findings import NATURE_SIGN

AGE_BAND = 5.0
SMOOTHING_ROWS = 200.0


def rule_table(cfg: LearningConfig, library: object) -> pl.DataFrame:
    """(rule_id, family, sign, base_weight) for every rule x relevant family."""
    rows = []
    for r in library.rules:  # type: ignore[attr-defined]
        spec = r.spec
        for name, fam in cfg.event_families.items():
            if set(spec.life_areas) & set(fam.life_areas):
                rows.append(
                    {
                        "rule_id": spec.id,
                        "family": name,
                        "sign": NATURE_SIGN[spec.nature] * fam.polarity,
                        "base_weight": spec.base_weight,
                    }
                )
    return pl.DataFrame(
        rows,
        schema={
            "rule_id": pl.Utf8,
            "family": pl.Utf8,
            "sign": pl.Float64,
            "base_weight": pl.Float64,
        },
    )


def rule_scores(
    features: pl.DataFrame,
    table: pl.DataFrame,
    family: str,
    weights: Mapping[str, float] | None = None,
) -> pl.DataFrame:
    """Per feature row (``row_id``): unweighted, classical (base weight) and
    ``weights`` (learned; default = base) rule scores for one family."""
    t = table.filter(pl.col("family") == family)
    if weights:
        w = pl.DataFrame(
            {"rule_id": list(weights), "learned": list(weights.values())},
            schema={"rule_id": pl.Utf8, "learned": pl.Float64},
        )
        t = t.join(w, on="rule_id", how="left")
    else:
        t = t.with_columns(pl.lit(None, dtype=pl.Float64).alias("learned"))
    t = t.with_columns(pl.coalesce("learned", "base_weight").alias("learned"))
    long = (
        features.select("row_id", "active_rules", "active_strengths")
        .explode("active_rules", "active_strengths")
        .rename({"active_rules": "rule_id", "active_strengths": "strength"})
        .join(t, on="rule_id", how="inner")
        .group_by("row_id")
        .agg(
            (pl.col("strength") * pl.col("sign")).sum().alias("unweighted"),
            (pl.col("strength") * pl.col("sign") * pl.col("base_weight")).sum().alias("classical"),
            (pl.col("strength") * pl.col("sign") * pl.col("learned")).sum().alias("learned"),
        )
    )
    return (
        features.select("row_id")
        .join(long, on="row_id", how="left")
        .with_columns(pl.col("unweighted", "classical", "learned").fill_null(0.0))
        .sort("row_id")
    )


def _band(age: pl.Expr) -> pl.Expr:
    return (age / AGE_BAND).floor().cast(pl.Int64)


def base_rate_model(train: pl.DataFrame, family: str) -> pl.DataFrame:
    """Smoothed monthly rate by (age band, gender) from training rows."""
    label = f"label_{family}"
    overall = float(train[label].cast(pl.Float64).to_numpy().mean()) if train.height else 0.0
    return (
        train.with_columns(_band(pl.col("age")).alias("band"))
        .group_by("band", "gender")
        .agg(pl.col(label).sum().alias("k"), pl.len().alias("n"))
        .with_columns(
            ((pl.col("k") + overall * SMOOTHING_ROWS) / (pl.col("n") + SMOOTHING_ROWS)).alias(
                "rate"
            )
        )
        .select("band", "gender", "rate")
        .with_columns(pl.lit(overall).alias("overall"))
    )


def base_rate_predict(model: pl.DataFrame, rows: pl.DataFrame) -> np.ndarray:
    overall = float(model.get_column("overall").to_numpy()[0]) if model.height else 0.0
    out = (
        rows.select("row_id", "age", "gender")
        .with_columns(_band(pl.col("age")).alias("band"))
        .join(model.select("band", "gender", "rate"), on=["band", "gender"], how="left")
        .sort("row_id")
        .with_columns(pl.col("rate").fill_null(overall))
    )
    return out["rate"].to_numpy().astype(np.float64)
