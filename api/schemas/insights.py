"""Draft schemas for interpretation, transits, horoscopes, questions,
panchang and matching (implemented in Stages 3-7A)."""

from __future__ import annotations

import datetime as dt
from enum import StrEnum
from typing import Literal
from uuid import UUID

from pydantic import Field

from api.schemas.common import DISCLAIMER_DESCRIPTION, ApiModel, Page
from api.schemas.profiles import BirthDetails
from engine.models import ChartSettings, MatchingResult, MatchingSettings, Planet


class LifeArea(StrEnum):
    """Life areas scored by the rule engine."""

    CAREER = "career"
    WEALTH = "wealth"
    LOVE_MARRIAGE = "love_marriage"
    HEALTH = "health"
    FAMILY = "family"
    EDUCATION = "education"
    TRAVEL = "travel"
    SPIRITUALITY = "spirituality"


class SignKey(StrEnum):
    """Sign keys used in URLs."""

    ARIES = "aries"
    TAURUS = "taurus"
    GEMINI = "gemini"
    CANCER = "cancer"
    LEO = "leo"
    VIRGO = "virgo"
    LIBRA = "libra"
    SCORPIO = "scorpio"
    SAGITTARIUS = "sagittarius"
    CAPRICORN = "capricorn"
    AQUARIUS = "aquarius"
    PISCES = "pisces"


# ---------------------------------------------------------------- findings (Stage 4)


class ActivationWindow(ApiModel):
    """When a combination is expected to give results."""

    start: dt.date
    end: dt.date
    dasha_path: list[str] = Field(description="e.g. ['jupiter', 'venus']")


class Finding(ApiModel):
    """One matched rule (yoga, placement, ...)."""

    rule_id: str
    family: str
    name: str = Field(description="Localised name")
    summary: str = Field(description="Localised one-paragraph interpretation")
    strength: float = Field(ge=0, le=1)
    planets: list[Planet]
    life_areas: list[LifeArea]
    nature: Literal["benefic", "malefic", "mixed"]
    activation: list[ActivationWindow]
    source: str = Field(description="Classical source, e.g. BPHS ch. 34")


class Dosha(ApiModel):
    """A dosha check result."""

    dosha: str = Field(examples=["manglik"])
    name: str
    present: bool
    severity: float = Field(ge=0, le=1)
    cancelled: bool
    cancellations: list[str]
    remedies: list[str] = Field(description="Shown with the disclaimer")


class Findings(ApiModel):
    """All interpreted combinations for a chart."""

    findings: list[Finding]
    life_area_scores: dict[LifeArea, int] = Field(description="0-100 per area")
    doshas: list[Dosha]
    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)


class FindingList(ApiModel):
    """Yogas only."""

    items: list[Finding]
    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)


class DoshaList(ApiModel):
    """Doshas only."""

    items: list[Dosha]
    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)


# ---------------------------------------------------------------- horoscopes (Stage 6)


class HoroscopePeriod(StrEnum):
    """Horoscope periods."""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


class AreaScore(ApiModel):
    """Score and text for one life area."""

    area: LifeArea
    score: int = Field(ge=0, le=100)
    summary: str


class KeyDate(ApiModel):
    """A notable date in the period."""

    date: dt.date
    note: str


class TimeWindow(ApiModel):
    """Local time window."""

    start: dt.time
    end: dt.time


class Lucky(ApiModel):
    """Rule-based lucky colour, number and time window."""

    colour: str
    number: int
    time_window: TimeWindow


class CheckablePrediction(ApiModel):
    """A prediction the user can confirm later (feedback loop)."""

    prediction_id: UUID
    area: LifeArea
    text: str
    window_start: dt.date
    window_end: dt.date


class Horoscope(ApiModel):
    """Generic (by Moon sign) or personal horoscope."""

    period: HoroscopePeriod
    start: dt.date
    end: dt.date
    moon_sign: SignKey | None = Field(description="Set for generic horoscopes")
    overall_score: int = Field(ge=0, le=100)
    areas: list[AreaScore]
    summary: str
    key_dates: list[KeyDate]
    lucky: Lucky
    dos: list[str]
    donts: list[str]
    predictions: list[CheckablePrediction]
    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)


# ---------------------------------------------------------------- questions (Stage 7A)


class QuestionIn(ApiModel):
    """A free-text question (English or Hindi)."""

    text: str = Field(min_length=3, max_length=500)
    time_range_months: int = Field(default=24, ge=1, le=120)


class TimingWindow(ApiModel):
    """A favourable window; never a certainty."""

    start: dt.date
    end: dt.date
    confidence: Literal["strong", "moderate", "weak"]
    score: int = Field(ge=0, le=100)
    reasons: list[str]


class MonthlyScore(ApiModel):
    """Score for one month."""

    month: str = Field(pattern=r"^\d{4}-\d{2}$")
    score: int = Field(ge=0, le=100)


class QuestionAnswer(ApiModel):
    """Answer computed only from engine timings (never an LLM)."""

    id: UUID
    text: str
    topic: str
    question_type: Literal["when", "will", "period_outlook"]
    refused: bool = Field(description="True for sensitive topics (health diagnosis, lifespan, ...)")
    refusal_reason: str | None
    windows: list[TimingWindow]
    delaying_factors: list[str]
    monthly_scores: list[MonthlyScore]
    prediction_ids: list[UUID]
    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)
    created_at: dt.datetime


class QuestionPage(Page):
    """A page of past questions."""

    items: list[QuestionAnswer]


class QuestionPreviewIn(ApiModel):
    """Tester endpoint: ask about an unsaved birth chart."""

    birth: BirthDetails
    settings: ChartSettings = Field(default_factory=ChartSettings)
    question: QuestionIn
    as_of: dt.date | None = Field(
        default=None, description="Pretend 'today' is this date (backtests)"
    )


class Significator(ApiModel):
    """'Show working': why a planet is relevant."""

    planet: Planet
    roles: list[str]


class QuestionPreview(QuestionAnswer):
    """Answer plus the working."""

    significators: list[Significator]


# ---------------------------------------------------------------- matching (Stage 3)
# Panchang, transits and Ashtakavarga responses use the engine models directly
# (engine.models.Panchang, TransitReport, Ashtakavarga).


class MatchingIn(ApiModel):
    """Two profiles of the same user (traditional roles: bride and groom)."""

    bride_profile_id: UUID
    groom_profile_id: UUID


class MatchingPreviewIn(ApiModel):
    """Tester endpoint: Guna Milan for two unsaved births."""

    bride: BirthDetails
    groom: BirthDetails
    settings: ChartSettings = Field(default_factory=ChartSettings)
    matching: MatchingSettings = Field(default_factory=MatchingSettings)


class MatchingOut(MatchingResult):
    """Engine result plus the guidance disclaimer."""

    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)
