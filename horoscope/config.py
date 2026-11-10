"""Scoring configuration (versioned YAML, see horoscope/config/scoring_v1.yaml)."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from rules.models import LIFE_AREAS

CONFIG_DIR = Path(__file__).resolve().parent / "config"
DEFAULT_CONFIG = CONFIG_DIR / "scoring_v1.yaml"
PLANET_KEYS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
PERIOD_KEYS = ("daily", "weekly", "monthly", "quarterly", "yearly")
FACTORS = ("transit_moon", "transit_lagna", "bindus", "dasha", "rules", "events", "varshphal")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class EventWeights(_Strict):
    sade_sati: dict[int, dict[str, float]]
    dhaiya: dict[str, dict[str, float]]
    retrograde: dict[str, dict[str, float]]
    eclipse: dict[str, float]
    eclipse_own_sign_factor: float
    chandrashtama: dict[str, float]


class VarshphalWeights(_Strict):
    muntha_good_houses: list[int]
    muntha_bad_houses: list[int]
    muntha_effect: float


class KeyDateWeights(_Strict):
    moon_house_weight: float
    tithi_good: list[int]
    tithi_bad: list[int]
    tithi_weight: float
    tara_bad: list[int]
    tara_weight: float
    ingress_planets: list[str]
    ingress_planets_by_period: dict[str, list[str]]


class ScoringConfig(_Strict):
    """All tunable weights of period scoring."""

    version: str
    scale: float = Field(gt=0)
    area_houses: dict[str, dict[int, float]]
    karaka_areas: dict[str, list[str]]
    gochar_good_houses: dict[str, list[int]]
    transit_planet_weight: dict[str, dict[str, float]]
    factor_weight: dict[str, dict[str, float]]
    dasha_level_weight: dict[int, float]
    dasha_dusthana_lord: float
    dasha_yogakaraka: float
    base_relevance: float
    karaka_relevance: float
    events: EventWeights
    varshphal: VarshphalWeights
    overall_area_weight: dict[str, float]
    key_dates: KeyDateWeights
    area_remedy_planet: dict[str, str]
    prediction_thresholds: dict[str, int]

    @model_validator(mode="after")
    def _complete(self) -> ScoringConfig:
        missing = [a for a in LIFE_AREAS if a not in self.area_houses]
        missing += [a for a in LIFE_AREAS if a not in self.overall_area_weight]
        missing += [p for p in PLANET_KEYS if p not in self.gochar_good_houses]
        for period in PERIOD_KEYS:
            tw = self.transit_planet_weight.get(period, {})
            fw = self.factor_weight.get(period, {})
            missing += [f"{period}.{p}" for p in PLANET_KEYS if p not in tw]
            missing += [f"{period}.{f}" for f in FACTORS if f not in fw]
        if missing:
            raise ValueError(f"scoring config incomplete: {missing}")
        return self

    def relevance(self, area: str, house: int, planet: str | None = None) -> float:
        """How much a house (and a planet's karakatva) bears on a life area."""
        r = self.area_houses[area].get(house, 0.0) + self.base_relevance
        if planet and area in self.karaka_areas.get(planet, []):
            r += self.karaka_relevance
        return r


@lru_cache(maxsize=4)
def load_config(path: str | None = None) -> ScoringConfig:
    """Scoring config from ``path``, ``KUNDALI_SCORING_CONFIG`` or the default."""
    p = Path(path or os.environ.get("KUNDALI_SCORING_CONFIG") or DEFAULT_CONFIG)
    return ScoringConfig.model_validate(yaml.safe_load(p.read_text(encoding="utf-8")))
