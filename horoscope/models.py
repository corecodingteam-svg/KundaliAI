"""Horoscope output (API payload). Contains no timestamps of its own, so the
same inputs and versions give byte-identical JSON."""

from __future__ import annotations

import datetime as dt
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class _Out(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class AreaOut(_Out):
    area: str
    name: str
    score: int = Field(ge=0, le=100)
    band: str = Field(description="low / mixed / good / strong")
    text: str
    drivers: list[str] = Field(description="Factor ids with the largest effect, strongest first")


class KeyDateOut(_Out):
    date: dt.date
    kind: Literal["best", "challenging", "event"]
    area: str | None = None
    text: str
    reasons: list[str] = Field(default_factory=list)


class TimeWindowOut(_Out):
    start: dt.time
    end: dt.time
    place: str = Field(description="Place whose sunrise and Rahu Kaal were used")


class LuckyOut(_Out):
    """Rule-based (ADR 0007): favourable planet → colour, number and hora."""

    date: dt.date
    planet: str
    planet_name: str
    colour_key: str
    colour: str
    number: int
    time_window: TimeWindowOut | None
    rule: str = Field(description="Why this planet was chosen (localised)")


class RemedyOut(_Out):
    key: str
    kind: str
    kind_name: str
    planet: str
    text: str


class EventOut(_Out):
    kind: str
    date: dt.date | None
    planet: str | None
    text: str


class PredictionOut(_Out):
    """A checkable prediction (stored for feedback in Stage 7)."""

    prediction_id: UUID
    area: str
    kind: Literal["positive", "caution"]
    text: str
    text_key: str
    window_start: dt.date
    window_end: dt.date
    rule_ids: list[str] = Field(description="Factor and rule ids behind the prediction")


class VarshphalOut(_Out):
    solar_return: dt.datetime
    next_return: dt.datetime
    completed_years: int
    annual_lagna: int = Field(ge=1, le=12)
    muntha_sign: int = Field(ge=1, le=12)
    muntha_house: int = Field(ge=1, le=12)


class DashaOut(_Out):
    level: int
    lord: str
    name: str


class Versions(_Out):
    engine_version: str
    ruleset_version: str
    template_version: str
    model_version: str
    scoring_version: str


class Horoscope(_Out):
    """Generic (by Moon sign) or personal horoscope for one period."""

    kind: Literal["generic", "personal"]
    period: Literal["daily", "weekly", "monthly", "quarterly", "yearly"]
    start: dt.date
    end: dt.date
    language: str
    moon_sign: int = Field(ge=1, le=12)
    moon_sign_key: str
    moon_sign_name: str
    overall_score: int = Field(ge=0, le=100)
    overall_band: str
    areas: list[AreaOut]
    summary: str
    text_source: Literal["template", "llm"] = "template"
    key_dates: list[KeyDateOut]
    events: list[EventOut]
    lucky: LuckyOut
    dos: list[str]
    donts: list[str]
    remedies: list[RemedyOut]
    remedies_disclaimer: str
    predictions: list[PredictionOut]
    dasha: list[DashaOut] = Field(default_factory=list)
    varshphal: VarshphalOut | None = None
    versions: Versions
    disclaimer: str
