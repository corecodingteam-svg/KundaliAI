"""Question answer payload (API). No timestamps of its own: the same chart,
question, "as of" date and versions give byte-identical JSON."""

from __future__ import annotations

import datetime as dt
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

TopicKey = Literal[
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
]
QuestionType = Literal["when", "will", "period_outlook"]
Label = Literal["strong", "moderate", "weak"]


class _Out(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class TopicChoice(_Out):
    topic: TopicKey
    name: str


class IntakeOut(_Out):
    """How the question was understood."""

    topic: TopicKey | None
    topic_name: str | None
    question_type: QuestionType
    question_type_name: str
    time_range_months: int = Field(ge=1, le=180)
    confidence: Literal["high", "low"] = Field(
        description="low = the topic is unclear; the app shows topic_choices"
    )
    source: Literal["keywords", "llm", "user"]
    needs_topic: bool
    matched: list[str] = Field(description="Keywords that matched")
    past: bool = Field(
        default=False,
        description="The question asks about something that already happened "
        "(use the past-event validation flow)",
    )


class ReasonOut(_Out):
    key: str = Field(description="Template key, e.g. reason.dasha")
    text: str


class WindowOut(_Out):
    """A period of support; never a certainty."""

    rank: int = Field(ge=1)
    start: dt.date = Field(description="First day of the first month")
    end: dt.date = Field(description="Last day of the last month")
    start_month: str = Field(pattern=r"^\d{4}-\d{2}$")
    end_month: str = Field(pattern=r"^\d{4}-\d{2}$")
    period: str = Field(description="Month range in the response language")
    score: int = Field(ge=0, le=100, description="Relative score (50 = a typical month)")
    confidence: Label
    confidence_label: str
    close_to_best: bool = Field(
        default=False,
        description="Scores within the tie margin of window #1: the order is not meaningful",
    )
    reasons: list[ReasonOut]
    prediction_id: UUID


class MonthOut(_Out):
    month: str = Field(pattern=r"^\d{4}-\d{2}$")
    score: int = Field(ge=0, le=100)
    window: int | None = Field(description="Rank of the window containing this month")


class DelayOut(_Out):
    key: str
    text: str


class LikelihoodOut(_Out):
    """For "will" questions (and every answer): a label, never a percentage."""

    label: Label
    text: str


class QuestionVersions(_Out):
    engine_version: str
    ruleset_version: str
    template_version: str
    model_version: str
    timing_version: str
    topics_version: str
    intake_version: str


# ---------------------------------------------------------------- show working


class RoleOut(_Out):
    kind: str
    house: int | None
    via: str | None
    text: str


class SignificatorOut(_Out):
    planet: str
    planet_name: str
    score: float = Field(ge=0, le=1)
    strength: float = Field(ge=0, le=1)
    roles: list[RoleOut]


class AfflictionOut(_Out):
    planet: str
    planet_name: str
    degree: float
    reasons: list[str]


class DashaUseOut(_Out):
    maha: str
    antar: str
    start: dt.datetime
    end: dt.datetime
    maha_score: float
    antar_score: float


class DoubleTransitOut(_Out):
    month: str
    ref: Literal["lagna", "moon"]
    house: int


class MonthWorking(_Out):
    month: str
    score: float
    contributions: dict[str, float]
    dasha: list[str] = Field(description="Most frequent Maha, Antar, Pratyantar lords")
    jupiter_sign: int
    saturn_sign: int


class WindowWorking(_Out):
    rank: int
    contributions: dict[str, float] = Field(description="Mean weighted contribution per factor")
    months: list[MonthWorking]


class Working(_Out):
    """'Show working' (tester previews only)."""

    karakas: list[str]
    significators: list[SignificatorOut]
    afflictions: list[AfflictionOut]
    dasha_periods: list[DashaUseOut]
    double_transit_months: list[DoubleTransitOut]
    windows: list[WindowWorking]
    factor_weights: dict[str, float]


# ---------------------------------------------------------------- answer


class Answer(_Out):
    """Answer computed only from engine timings (never an LLM)."""

    question_id: UUID
    text: str | None = Field(
        description="The question as asked (absent when only a topic was chosen)"
    )
    language: str
    as_of: dt.date = Field(description="The search starts with the following month")
    intake: IntakeOut
    topic_choices: list[TopicChoice] = Field(
        description="Topics to choose from when intake.needs_topic is true"
    )
    refused: bool = Field(description="True for sensitive or out-of-scope questions")
    refusal_key: str | None
    refusal: str | None
    range_start: dt.date | None
    range_end: dt.date | None
    summary: str
    likelihood: LikelihoodOut | None
    windows: list[WindowOut]
    delaying_factors: list[DelayOut]
    monthly_scores: list[MonthOut]
    prediction_ids: list[UUID]
    working: Working | None = None
    versions: QuestionVersions
    disclaimer: str
    about: Literal["self", "family"] = Field(
        default="self",
        description="family = asked on one of the user's saved family profiles; same rules and disclaimer",
    )
