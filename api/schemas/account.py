"""Draft schemas: life events, feedback, consent, devices, data export, admin."""

from __future__ import annotations

import datetime as dt
from enum import StrEnum
from typing import Any, Literal
from uuid import UUID

from pydantic import Field

from api.schemas.common import ApiModel, Page
from api.schemas.insights import StoredQuestion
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


class EventSource(StrEnum):
    """Who reported a life event."""

    USER = "user"
    ASTROLOGER = "astrologer"
    IMPORT = "import"


DatePrecision = Literal["day", "month", "year"]


class LifeEventIn(ApiModel):
    """A past (or recent) life event. With ``date_precision`` month or year,
    send the first day of the month or year."""

    type: EventType
    date: dt.date
    date_precision: DatePrecision = "day"
    note: str | None = Field(default=None, max_length=500, description="Encrypted at rest")


class LifeEventBatchIn(ApiModel):
    """Onboarding: 3-5 past events in one request (all or nothing)."""

    events: list[LifeEventIn] = Field(min_length=3, max_length=5)


class LifeEvent(LifeEventIn):
    """A stored life event."""

    id: UUID
    profile_id: UUID
    source: EventSource = EventSource.USER
    verified: bool = Field(description="Set by reviewers, not by the user")
    created_at: dt.datetime


class LifeEventPage(Page):
    """A page of life events."""

    items: list[LifeEvent]


class LifeEventList(ApiModel):
    """Events created by one batch request."""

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
    area: str = Field(description="Life area key")
    kind: Literal["positive", "caution"] | None = None
    text: str = Field(description="Check-in question in the response language")
    window_start: dt.date
    window_end: dt.date


class ReactionIn(ApiModel):
    """Thumbs up/down on a horoscope. Engagement only: never used as an
    accuracy label for learning."""

    scope: Literal["sign", "profile"]
    moon_sign: int | None = Field(default=None, ge=1, le=12, description="For scope=sign")
    profile_id: UUID | None = Field(default=None, description="For scope=profile")
    period: Literal["daily", "weekly", "monthly", "quarterly", "yearly"]
    start_date: dt.date = Field(description="First day of the horoscope period")
    reaction: Literal["up", "down"]


class Reaction(ReactionIn):
    """A stored reaction (one per user and horoscope; the last one counts)."""

    recorded_at: dt.datetime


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
    questions: list[StoredQuestion]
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
    status: Literal["pending", "approved", "rejected"] = "pending"
    created_at: dt.datetime
    payload: dict[str, Any]


class ReviewDecisionIn(ApiModel):
    """Approve or reject a review item. Approving a rule candidate never adds
    a rule: an astrologer writes it into rules/library."""

    decision: Literal["approved", "rejected"]
    note: str = Field(default="", max_length=1000)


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
    promotable: bool = False
    details: dict[str, Any] = Field(
        default_factory=dict,
        description="Full report: data quality, per-family metrics, weight moves",
    )


class ModelSummary(ApiModel):
    """A registered model (rule + factor weights, or event timing)."""

    id: str
    name: Literal["weights", "timing"]
    status: Literal["shadow", "live", "retired"]
    promotable: bool
    snapshot_hash: str | None
    mlflow_run_id: str | None
    metrics: dict[str, Any]
    created_at: dt.datetime


class ModelPage(Page):
    """Registered models, newest first."""

    items: list[ModelSummary]
