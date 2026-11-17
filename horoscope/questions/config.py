"""Question timing configuration and topic definitions (Stage 7A, ADR 0009).

* ``horoscope/questions/config/timing_v1.yaml``: factor weights, window and
  confidence settings (``timing_version``), tunable by the learning layer;
* ``rules/library/questions/<topic>.yaml``: houses, karakas, divisional
  chart, supporting/obstructing rules, delay checks and the age prior of
  each launch topic (``topics_version``).
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = Path(__file__).resolve().parent / "config"
DEFAULT_TIMING = CONFIG_DIR / "timing_v2.yaml"
TOPICS_DIR = ROOT / "rules" / "library" / "questions"

TOPICS = (
    "marriage",
    "career_job",
    "business",
    "finance_wealth",
    "property_vehicle",
    "foreign_travel_settlement",
    "education",
    "childbirth",
    "relationship",
    "legal_matters",
    "health_wellbeing",
    "general_period_outlook",
)
QUESTION_TYPES = ("when", "will", "period_outlook")
FACTORS = ("dasha", "double_transit", "bindus", "rules", "prior")
PLANETS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
DELAY_CHECKS = (
    "lord_afflicted",
    "saturn_on_house",
    "node_on_house",
    "karaka_weak",
    "obstructing_rule",
)
VARGAS = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)
KarakaMode = Literal["neutral", "traditional"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class AgePrior(_Strict):
    min: float = Field(ge=0)
    peak_start: float
    peak_end: float
    max: float

    @model_validator(mode="after")
    def _order(self) -> AgePrior:
        if not self.min <= self.peak_start <= self.peak_end <= self.max:
            raise ValueError("age prior must satisfy min <= peak_start <= peak_end <= max")
        return self

    def value(self, age: float) -> float:
        """-1 outside [min, max], +1 in the peak, linear in between."""
        if age < self.min or age > self.max:
            return -1.0
        if self.peak_start <= age <= self.peak_end:
            return 1.0
        if age < self.peak_start:
            span = self.peak_start - self.min
            return (age - self.min) / span if span else 1.0
        span = self.max - self.peak_end
        return (self.max - age) / span if span else 1.0


class Topic(_Strict):
    """One question topic (rules/library/questions/<id>.yaml)."""

    id: str
    life_area: str
    houses: dict[int, float] = Field(description="House -> relevance 0-1 (primary = 1.0)")
    primary_house: int = Field(ge=1, le=12)
    karakas: list[str]
    karakas_traditional: dict[str, list[str]] = Field(default_factory=dict)
    varga: int
    supporting_rules: list[str] = Field(default_factory=list)
    obstructing_rules: list[str] = Field(default_factory=list)
    delay_checks: list[str] = Field(default_factory=list)
    age_prior: AgePrior | None = None
    event_types: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check(self) -> Topic:
        bad: list[object] = [h for h in self.houses if not 1 <= h <= 12]
        bad += [p for p in self.karakas if p not in PLANETS]
        bad += [p for ps in self.karakas_traditional.values() for p in ps if p not in PLANETS]
        bad += [c for c in self.delay_checks if c not in DELAY_CHECKS]
        if self.primary_house not in self.houses or self.houses[self.primary_house] != 1.0:
            bad.append(
                f"primary_house {self.primary_house} must have relevance 1.0"
            )  # i18n: ignore (config error)
        if self.varga not in VARGAS:
            bad.append(f"varga {self.varga}")
        if bad:
            raise ValueError(f"topic {self.id}: invalid {bad}")
        return self

    def karakas_for(self, mode: KarakaMode, gender: str | None) -> list[str]:
        """Neutral karakas, or the traditional gender-specific ones when the
        setting asks for them and the gender is known."""
        if mode == "traditional" and gender in self.karakas_traditional:
            return list(self.karakas_traditional[gender])
        return list(self.karakas)


class TopicSet(_Strict):
    version: str
    topics: dict[str, Topic]

    def get(self, topic: str) -> Topic:
        return self.topics[topic]


class Roles(_Strict):
    occupant: float
    lord: float
    aspect: float
    star_lord: float
    karaka: float
    varga: float
    node_agent: float


class DashaWeights(_Strict):
    level_weight: dict[int, float]
    affliction: float
    connection_bonus: float


class DoubleTransit(_Strict):
    ref_weight: dict[str, float]
    both: float
    jupiter_only: float
    saturn_only: float


class Bindus(_Strict):
    planets: list[str]
    sav_weight: float


class RuleWeights(_Strict):
    listed_weight: float
    area_weight: float


class Windows(_Strict):
    count: int = Field(ge=1, le=6)
    max_months: int = Field(ge=1)
    grow_delta: float
    buffer_months: int = Field(ge=0)
    min_evidence: float


class StrongCut(_Strict):
    min_score: float
    min_dasha: float
    min_double_transit: float


class ModerateCut(_Strict):
    min_score: float


CapLabel = Literal["strong", "moderate", "weak"]


def _no_cap() -> dict[str, CapLabel]:
    return {
        "exact": "strong",
        "approx_15min": "strong",
        "approx_1hr": "strong",
        "unknown": "strong",
    }


class Confidence(_Strict):
    strong: StrongCut
    moderate: ModerateCut
    # Highest label allowed for each birth-time accuracy (timing-2: a +-15
    # minute shift changes the label of 12-19% of answers and moves the best
    # window by more than a year in 25-29%; docs/reports/prediction-audit.md).
    time_cap: dict[str, CapLabel] = Field(default_factory=_no_cap)
    # Windows scoring within this many points of the best are "close to the
    # best": their order is not meaningful (timing-2: 0 = off).
    tie_margin: float = Field(default=0.0, ge=0)


class BacktestSettings(_Strict):
    years_before: list[int]
    range_factor: float = Field(gt=1)
    min_reliable: int
    bootstrap: int
    seed: int
    confidence: float


class TimingConfig(_Strict):
    """All tunable weights of question timing."""

    version: str
    range_months: dict[str, int]
    sample_days: list[int]
    significator_roles: Roles
    malefics: list[str]
    factor_weight: dict[str, float]
    scale: float = Field(gt=0)
    dasha: DashaWeights
    double_transit: DoubleTransit
    bindus: Bindus
    rules: RuleWeights
    windows: Windows
    confidence: Confidence
    backtest: BacktestSettings
    karaka_mode: KarakaMode = "neutral"

    @model_validator(mode="after")
    def _complete(self) -> TimingConfig:
        missing = [f for f in FACTORS if f not in self.factor_weight]
        missing += [k for k in ("default", "max", "outlook_default") if k not in self.range_months]
        if missing:
            raise ValueError(f"timing config incomplete: {missing}")
        return self


@lru_cache(maxsize=4)
def load_timing(path: str | None = None) -> TimingConfig:
    """Timing config from ``path``, ``KUNDALI_TIMING_CONFIG`` or the default."""
    p = Path(path or os.environ.get("KUNDALI_TIMING_CONFIG") or DEFAULT_TIMING)
    return TimingConfig.model_validate(yaml.safe_load(p.read_text(encoding="utf-8")))


@lru_cache(maxsize=2)
def load_topics(directory: str | None = None) -> TopicSet:
    """Every launch topic (all must be present)."""
    d = Path(directory) if directory else TOPICS_DIR
    manifest = yaml.safe_load((d / "_topics.yaml").read_text(encoding="utf-8"))
    topics = {}
    for tid in manifest["topics"]:
        data = yaml.safe_load((d / f"{tid}.yaml").read_text(encoding="utf-8"))
        topics[tid] = Topic.model_validate(data)
        if topics[tid].id != tid:
            raise ValueError(f"{tid}.yaml: id is {topics[tid].id!r}")
    missing = [t for t in TOPICS if t not in topics]
    if missing:
        raise ValueError(f"question topics missing: {missing}")
    return TopicSet(version=str(manifest["version"]), topics=topics)
