"""Draft schemas for interpretation, transits, horoscopes, questions,
panchang and matching (implemented in Stages 3-7A)."""

from __future__ import annotations

import datetime as dt
from enum import StrEnum
from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from api.schemas.common import DISCLAIMER_DESCRIPTION, ApiModel, Page
from api.schemas.profiles import BirthDetails
from content.localize import (
    LocalizedDosha,
    LocalizedFindings,
    LocalizedRemedy,
    LocalizedRule,
    MatchingText,
)
from engine.models import ChartSettings, MatchingResult, MatchingSettings
from horoscope.questions.models import Answer, QuestionType, TopicKey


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
# The rule engine's models are used directly (rules.models).


class FindingsOut(LocalizedFindings):
    """All matched rules, life-area scores, doshas and remedies, with text in the
    response language and the disclaimer."""


class YogaList(ApiModel):
    """Yogas present (uncancelled) in the chart."""

    items: list[LocalizedRule]
    ruleset_version: str
    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)


class DoshaList(ApiModel):
    """Dosha checks with cancellations and remedies (remedies need the disclaimer)."""

    items: list[LocalizedDosha]
    remedies: list[LocalizedRemedy]
    ruleset_version: str
    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)


# ---------------------------------------------------------------- horoscopes (Stage 6)


class HoroscopePeriod(StrEnum):
    """Horoscope periods."""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


class HoroscopePreviewIn(ApiModel):
    """Birth details + period for an unsaved personal horoscope (console)."""

    birth: BirthDetails
    settings: ChartSettings = Field(default_factory=ChartSettings)
    period: HoroscopePeriod = HoroscopePeriod.DAILY
    date: dt.date = Field(description="Any date in the period (Asia/Kolkata)")


# ---------------------------------------------------------------- questions (Stage 7A)


class QuestionIn(ApiModel):
    """A question: free text (English or Hindi), or a topic chosen from the
    list (when the text was unclear), optionally with a type and range."""

    text: str | None = Field(default=None, min_length=3, max_length=500)
    topic: TopicKey | None = Field(
        default=None, description="Chosen topic; overrides the text classifier"
    )
    question_type: QuestionType | None = Field(
        default=None, description="when / will / period_outlook; default: from the text"
    )
    range_months: int | None = Field(
        default=None, ge=1, le=180, description="Months to search (default 60, outlook 12)"
    )

    @model_validator(mode="after")
    def _text_or_topic(self) -> QuestionIn:
        if self.text is None and self.topic is None:
            raise ValueError("give the question text or a topic")
        return self


class StoredQuestion(ApiModel):
    """A past question and its answer."""

    question_id: UUID
    created_at: dt.datetime
    answer: Answer


class QuestionPage(Page):
    """A page of past questions, newest first."""

    items: list[StoredQuestion]


class QuestionPreviewIn(ApiModel):
    """Tester endpoint: ask about an unsaved birth chart."""

    birth: BirthDetails
    settings: ChartSettings = Field(default_factory=ChartSettings)
    question: QuestionIn
    as_of: dt.date | None = Field(
        default=None, description="Pretend 'today' is this date (default today, IST)"
    )
    gender: Literal["male", "female", "other", "undisclosed"] | None = Field(
        default=None, description="Only used with traditional (gender-specific) karakas"
    )
    karaka_mode: Literal["neutral", "traditional"] | None = Field(
        default=None, description="Default from the timing config (neutral)"
    )
    working: bool = Field(default=True, description="Include 'show working'")
    relation: Literal["self", "family"] = Field(
        default="self",
        description=(
            "family = these are one of the user's saved family profiles, so the question may be "
            "about that person; with self, questions about another person are refused"
        ),
    )


class ConsoleQuestionIn(QuestionIn):
    """Tester endpoint: ask for a console subject and store the answer."""

    as_of: dt.date | None = None
    karaka_mode: Literal["neutral", "traditional"] | None = None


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
    """Engine result (keys) plus text in the response language and the disclaimer."""

    text: MatchingText = Field(description="Koota names and explanations, verdict, flags, Manglik")
    disclaimer: str = Field(description=DISCLAIMER_DESCRIPTION)
