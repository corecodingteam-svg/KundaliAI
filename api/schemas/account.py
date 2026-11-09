"""Draft schemas: life events, feedback, consent, devices, data export, admin."""

from __future__ import annotations

import datetime as dt
from enum import StrEnum
from typing import Any, Literal
from uuid import UUID

from pydantic import Field

from api.schemas.common import ApiModel, Page
from api.schemas.insights import QuestionAnswer
from api.schemas.profiles import Profile


class EventType(StrEnum):
    """Fixed life-event taxonomy (CLAUDE.md Step 12)."""

    MARRIAGE = "marriage"
    ENGAGEMENT = "engagement"
    DIVORCE = "divorce"
    CHILDBIRTH = "childbirth"
    FIRST_JOB = "first_job"
    JOB_CHANGE = "job_change"
    PROMOTION = "promotion"
    JOB_LOSS = "job_loss"
    BUSINESS_START = "business_start"
    RELOCATION = "relocation"
    FOREIGN_TRAVEL = "foreign_travel"
    PROPERTY_PURCHASE = "property_purchase"
    VEHICLE_PURCHASE = "vehicle_purchase"
    EDUCATION_MILESTONE = "education_milestone"
    MAJOR_ILLNESS = "major_illness"
    SURGERY = "surgery"
    ACCIDENT = "accident"
    DEATH_OF_PARENT = "death_of_parent"
    FINANCIAL_GAIN = "financial_gain"
    FINANCIAL_LOSS = "financial_loss"
    LEGAL_CASE = "legal_case"
    SPIRITUAL_INITIATION = "spiritual_initiation"
    OTHER = "other"


class LifeEventIn(ApiModel):
    """A past (or recent) life event."""

    type: EventType
    date: dt.date
    date_precision: Literal["day", "month", "year"] = "day"
    note: str | None = Field(default=None, max_length=500, description="Encrypted at rest")


class LifeEvent(LifeEventIn):
    """A stored life event."""

    id: UUID
    profile_id: UUID
    verified: bool = Field(description="Set by reviewers, not by the user")
    created_at: dt.datetime


class LifeEventPage(Page):
    """A page of life events."""

    items: list[LifeEvent]


class FeedbackIn(ApiModel):
    """Did a checkable prediction come true?"""

    outcome: Literal["happened", "partly", "did_not_happen", "not_sure"]
    comment: str | None = Field(default=None, max_length=500)


class Feedback(FeedbackIn):
    """Stored feedback."""

    prediction_id: UUID
    recorded_at: dt.datetime


class PendingFeedback(ApiModel):
    """A prediction whose window has ended and awaits a check-in."""

    prediction_id: UUID
    profile_id: UUID
    text: str
    window_start: dt.date
    window_end: dt.date


class PendingFeedbackPage(Page):
    """A page of pending check-ins."""

    items: list[PendingFeedback]


class ConsentIn(ApiModel):
    """Separate opt-in for using the user's data to train models."""

    training_consent: bool
    consent_text_version: str = Field(examples=["2026-11-v1"])


class Consent(ConsentIn):
    """Current consent state."""

    updated_at: dt.datetime


class DataExport(ApiModel):
    """Everything stored about the user (DPDP Act access right)."""

    generated_at: dt.datetime
    profiles: list[Profile]
    events: list[LifeEvent]
    feedback: list[Feedback]
    questions: list[QuestionAnswer]
    consent: Consent


class DeletionScheduled(ApiModel):
    """Account deletion accepted; completes within 30 days."""

    scheduled_for: dt.datetime


class DeviceIn(ApiModel):
    """Push-token registration."""

    token: str = Field(min_length=10, max_length=4096)
    platform: Literal["android", "ios", "web"]
    language: str = Field(default="en", pattern=r"^[a-z]{2,3}$")
    daily_horoscope: bool = True


class Device(ApiModel):
    """A registered device (token never echoed back)."""

    id: UUID
    platform: Literal["android", "ios", "web"]
    language: str
    daily_horoscope: bool
    created_at: dt.datetime


# ---------------------------------------------------------------- admin


class RuleSummary(ApiModel):
    """A rule in the rule library."""

    id: str
    family: str
    name: str
    enabled: bool
    base_weight: float = Field(ge=0, le=1)
    weight: float = Field(ge=0, le=1)
    version: str


class RulePage(Page):
    """A page of rules."""

    items: list[RuleSummary]
    ruleset_version: str


class RulePatch(ApiModel):
    """Enable/disable or reweight a rule (writes a new ruleset_version)."""

    enabled: bool | None = None
    weight: float | None = Field(default=None, ge=0, le=1)


class TemplateSummary(ApiModel):
    """An interpretation template."""

    id: str
    language: str
    variants: int
    status: Literal["draft", "approved", "retired"]
    version: str


class TemplatePage(Page):
    """A page of templates."""

    items: list[TemplateSummary]


class ReviewItem(ApiModel):
    """An item awaiting astrologer review."""

    id: UUID
    kind: Literal["interpretation", "event_label", "rule_candidate"]
    created_at: dt.datetime
    payload: dict[str, Any]


class ReviewPage(Page):
    """A page of review items."""

    items: list[ReviewItem]


class LearningFlagIn(ApiModel):
    """Switch the promoted ML model on/off for live results."""

    live: bool


class LearningFlag(LearningFlagIn):
    """Current learning-layer state."""

    model_version: str
    updated_at: dt.datetime


class LearningReport(ApiModel):
    """Weekly retraining report summary."""

    generated_at: dt.datetime
    model_version: str
    data_volume: dict[str, int]
    metrics: dict[str, float]
    baselines: dict[str, float]
    recommendation: str
