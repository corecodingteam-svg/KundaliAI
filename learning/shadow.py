"""Shadow scoring and the live-model switch (pure Python; the API imports it).

Every horoscope area score is a sum of contributions keyed by factor id
(``gochar.jupiter``, ``dasha.1.saturn``, ``rule.yoga.gaja_kesari`` ...; see
horoscope/scoring.py). Each contribution is linear in its factor weight
(scoring_v1.yaml ``factor_weight``) and, for ``rule.*``, in the rule weight.
A learned model therefore re-scores a stored prediction by rescaling the
contributions. **No astronomy is recomputed or changed**: positions, houses,
dashas and transits are exactly those of the live calculation.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from horoscope.config import ScoringConfig
from rules.findings import Override

# factor id prefix -> scoring_v1.yaml factor_weight key
FACTOR_GROUPS = {
    "gochar": "transit_moon",
    "gochar_lagna": "transit_lagna",
    "bindus": "bindus",
    "dasha": "dasha",
    "rule": "rules",
    "event": "events",
    "varshphal": "varshphal",
}


def factor_group(factor_id: str) -> str | None:
    """scoring factor (``transit_moon`` ...) a contribution id belongs to."""
    return FACTOR_GROUPS.get(factor_id.split(".", 1)[0])


def rule_of(factor_id: str) -> str | None:
    """Rule id of a ``rule.<id>`` contribution."""
    return factor_id[5:] if factor_id.startswith("rule.") else None


@dataclass(frozen=True)
class Weights:
    """A learned weight set: horoscope factor weights (full table, period ->
    factor -> weight) and rule weights (only rules whose weight changed)."""

    model_version: str
    factor_weight: dict[str, dict[str, float]]
    rule_weights: dict[str, float] = field(default_factory=dict)

    @staticmethod
    def from_params(model_version: str, params: Mapping[str, Any]) -> Weights:
        return Weights(
            model_version=model_version,
            factor_weight={
                p: {f: float(w) for f, w in fw.items()}
                for p, fw in dict(params.get("factor_weight", {})).items()
            },
            rule_weights={r: float(w) for r, w in dict(params.get("rule_weights", {})).items()},
        )

    def digest(self) -> str:
        canonical = json.dumps(
            {"f": self.factor_weight, "r": self.rule_weights}, sort_keys=True, separators=(",", ":")
        )
        return hashlib.sha256(canonical.encode()).hexdigest()[:16]

    def scoring_config(self, cfg: ScoringConfig) -> ScoringConfig:
        """``cfg`` with this model's factor weights (missing entries keep cfg's)."""
        merged = {p: {**fw, **self.factor_weight.get(p, {})} for p, fw in cfg.factor_weight.items()}
        return cfg.model_copy(update={"factor_weight": merged})

    def rule_overrides(self) -> dict[str, Override]:
        """Rule weight overrides for ``rules.findings.build_findings``."""
        return {r: Override(enabled=True, weight=w) for r, w in sorted(self.rule_weights.items())}


def squash(raw: float, scale: float) -> int:
    """Same 0-100 squash as horoscope.scoring."""
    return round(50 + 50 * math.tanh(raw / scale))


def prediction_kind(score: int, thresholds: Mapping[str, int]) -> str | None:
    if score >= thresholds["positive"]:
        return "positive"
    if score <= thresholds["caution"]:
        return "caution"
    return None


class ShadowScorer:
    """Re-scores stored area contributions with a learned weight set."""

    def __init__(
        self, weights: Weights, cfg: ScoringConfig, base_rule_weights: Mapping[str, float]
    ) -> None:
        self.weights = weights
        self.cfg = cfg
        self.base_rule_weights = base_rule_weights
        self._digest = weights.digest()

    def raw(self, period: str, contributions: Mapping[str, float]) -> float:
        classical = self.cfg.factor_weight[period]
        tuned = self.weights.factor_weight.get(period, {})
        total = 0.0
        for fid, value in contributions.items():
            g = factor_group(fid)
            ratio = 1.0
            if g is not None and classical.get(g):
                ratio = tuned.get(g, classical[g]) / classical[g]
            rid = rule_of(fid)
            if rid is not None and rid in self.weights.rule_weights:
                base = self.base_rule_weights.get(rid)
                if base:
                    ratio *= self.weights.rule_weights[rid] / base
            total += value * ratio
        return total

    def score(self, period: str, contributions: Mapping[str, float]) -> int:
        return squash(self.raw(period, contributions), self.cfg.scale)

    def record(self, period: str, contributions: Mapping[str, float]) -> dict[str, Any]:
        """What is stored in ``predictions.shadow``."""
        s = self.score(period, contributions)
        return {
            "model_version": self.weights.model_version,
            "score": s,
            "kind": prediction_kind(s, self.cfg.prediction_thresholds),
            "weights_hash": self._digest,
        }
