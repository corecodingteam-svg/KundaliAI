"""Learning-layer configuration (learning/config/learning_v1.yaml).

Pure Python (no numpy): imported by the API as well as the ML worker.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from rules.models import LIFE_AREAS

CONFIG_DIR = Path(__file__).resolve().parent / "config"
DEFAULT_CONFIG = CONFIG_DIR / "learning_v1.yaml"

EVENT_TYPES = (
    "marriage",
    "engagement",
    "divorce",
    "childbirth",
    "first_job",
    "job_change",
    "promotion",
    "job_loss",
    "business_start",
    "relocation",
    "foreign_travel",
    "property_purchase",
    "vehicle_purchase",
    "education_milestone",
    "major_illness",
    "surgery",
    "accident",
    "death_of_parent",
    "financial_gain",
    "financial_loss",
    "legal_case",
    "spiritual_initiation",
    "other",
)
DATE_PRECISIONS = ("day", "month", "year")
EVENT_SOURCES = ("user", "astrologer", "import")
FEEDBACK_OUTCOMES = ("happened", "partly", "did_not_happen", "not_sure")
TIME_SOURCES = ("birth_certificate", "hospital_record", "family_memory", "estimate")
RODDEN_RATINGS = ("AA", "A", "B", "C", "DD")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Eligibility(_Strict):
    rodden_ratings: list[str]
    time_sources: list[str]
    accept_self_reported_exact: bool = False


class EventFamily(_Strict):
    types: list[str]
    life_areas: list[str]
    polarity: Literal[1, -1]
    min_age: float = Field(ge=0)
    max_age: float = Field(gt=0)
    surface: bool = True


class WeightTuning(_Strict):
    prior_strength: float = Field(gt=0)
    bound: float = Field(ge=0, le=1)
    min_observations: int = Field(ge=1)
    calibrate_to_base_rate: bool = False
    window_level: Literal["antar", "maha"] = "antar"


class Timing(_Strict):
    test_years: int = Field(ge=1)
    min_positive_train: int = Field(ge=1)
    min_positive_test: int = Field(ge=1)
    precision_at_k: int = Field(ge=1)
    calibration_bins: int = Field(ge=2)
    lightgbm: dict[str, Any]


class Evaluation(_Strict):
    bootstrap: int = Field(ge=50)
    seed: int
    confidence: float = Field(gt=0.5, lt=1)


class LearningConfig(_Strict):
    version: str
    eligibility: Eligibility
    event_families: dict[str, EventFamily]
    rule_weights: WeightTuning
    factor_weights: WeightTuning
    timing: Timing
    evaluation: Evaluation

    @model_validator(mode="after")
    def _check(self) -> LearningConfig:
        seen: dict[str, str] = {}
        problems = []
        for name, fam in self.event_families.items():
            for t in fam.types:
                if t not in EVENT_TYPES or t == "other":
                    problems.append(f"{name}: unknown or unusable event type {t}")
                if t in seen:
                    problems.append(f"{t} in both {seen[t]} and {name}")
                seen[t] = name
            problems += [
                f"{name}: unknown life area {a}" for a in fam.life_areas if a not in LIFE_AREAS
            ]
            if fam.min_age >= fam.max_age:
                problems.append(f"{name}: min_age >= max_age")
        problems += [
            f"unknown time source {s}"
            for s in self.eligibility.time_sources
            if s not in TIME_SOURCES
        ]
        problems += [
            f"unknown Rodden rating {r}"
            for r in self.eligibility.rodden_ratings
            if r not in RODDEN_RATINGS
        ]
        if problems:
            raise ValueError("learning config invalid: " + "; ".join(problems))
        return self

    def family_of(self, event_type: str) -> str | None:
        """Event family of an event type (None for ``other``)."""
        for name, fam in self.event_families.items():
            if event_type in fam.types:
                return name
        return None


@lru_cache(maxsize=4)
def load_learning_config(path: str | None = None) -> LearningConfig:
    """Config from ``path``, ``KUNDALI_LEARNING_CONFIG`` or the default."""
    p = Path(path or os.environ.get("KUNDALI_LEARNING_CONFIG") or DEFAULT_CONFIG)
    return LearningConfig.model_validate(yaml.safe_load(p.read_text(encoding="utf-8")))


def training_eligible(
    *,
    rodden_rating: str | None,
    birth_time_source: str | None,
    time_accuracy: str | None,
    has_time: bool = True,
    cfg: LearningConfig | None = None,
) -> tuple[bool, str]:
    """(eligible, reason) for one birth record under the eligibility policy.

    Eligible when the time is documented: Rodden AA/A or a birth certificate
    or hospital record. A self-reported 'exact' time counts only when the
    owner switches on ``accept_self_reported_exact``.
    """
    c = (cfg or load_learning_config()).eligibility
    if not has_time or time_accuracy == "unknown":
        return False, "no_birth_time"
    if rodden_rating and rodden_rating in c.rodden_ratings:
        return True, "rodden"
    if rodden_rating in ("C", "DD"):  # no source / conflicting data: never trusted
        return False, "rodden_low"
    if birth_time_source and birth_time_source in c.time_sources:
        return True, "documented_time"
    if (
        c.accept_self_reported_exact
        and birth_time_source is None
        and rodden_rating is None
        and time_accuracy == "exact"
    ):
        return True, "self_reported_exact"
    return False, "time_accuracy_too_low"
