"""Internal (Test Console) schemas: console subjects, events, check-ins,
consent and the learning summary. Stage 7; the user-facing versions of these
endpoints arrive in Stage 8."""

from __future__ import annotations

import datetime as dt
from typing import Any, Literal
from uuid import UUID

from pydantic import Field

from api.schemas.account import Consent, EventSource, LifeEventIn, ModelSummary
from api.schemas.common import ApiModel, Page
from api.schemas.insights import HoroscopePeriod
from horoscope.models import Horoscope

TimeSource = Literal["birth_certificate", "hospital_record", "family_memory", "estimate"]
RoddenRating = Literal["AA", "A", "B", "C", "DD"]


class ConsoleEventIn(LifeEventIn):
    """A life event entered by a tester or astrologer."""

    source: EventSource = EventSource.ASTROLOGER
    verified: bool = False


class ConsoleEventBatchIn(ApiModel):
    """Onboarding test: 3-5 past events (all or nothing)."""

    events: list[ConsoleEventIn] = Field(min_length=3, max_length=5)


class EventVerifyIn(ApiModel):
    """Reviewer sets or clears the verified flag."""

    verified: bool


class SubjectCounts(ApiModel):
    events: int
    predictions: int
    feedback: int


class Subject(ApiModel):
    """A console test profile with its backing birth profile."""

    test_profile_id: UUID
    profile_id: UUID | None = Field(description="Null until events or predictions are added")
    label: str
    created_by: str
    time_accuracy: str | None = None
    birth_time_source: TimeSource | None = None
    rodden_rating: RoddenRating | None = None
    training_eligible: bool = Field(description="Birth time good enough for training")
    eligibility_reason: str
    consent: Consent | None = None
    counts: SubjectCounts


class SubjectPage(Page):
    items: list[Subject]


class SubjectTimeIn(ApiModel):
    """Optional birth-time provenance when creating a subject's profile."""

    birth_time_source: TimeSource | None = None
    rodden_rating: RoddenRating | None = None


class ConsoleHoroscopeIn(ApiModel):
    """Generate and store a personal horoscope for a console subject, so its
    predictions can be checked in after the window ends."""

    period: HoroscopePeriod = HoroscopePeriod.DAILY
    date: dt.date = Field(description="Any date in the period (Asia/Kolkata)")


class ShadowView(ApiModel):
    """What the shadow model says about the same prediction."""

    model_version: str
    score: int
    kind: Literal["positive", "caution"] | None
    weights_hash: str


class StoredPrediction(ApiModel):
    """A stored checkable prediction with its live and shadow scores."""

    prediction_id: UUID
    area: str
    kind: Literal["positive", "caution"] | None
    period: str | None
    window_start: dt.date
    window_end: dt.date
    score: int | None = Field(description="Live area score (classical unless learning is live)")
    shadow: ShadowView | None
    model_version: str
    status: Literal["upcoming", "pending", "answered"]
    outcome: Literal["happened", "partly", "did_not_happen", "not_sure"] | None = None


class StoredPredictionPage(Page):
    items: list[StoredPrediction]


class StoredHoroscope(ApiModel):
    """A generated horoscope and the predictions stored from it."""

    horoscope: Horoscope
    stored: int = Field(description="Predictions newly stored by this call")
    predictions: list[StoredPrediction]


class RunSummary(ApiModel):
    """A training export or retraining run (no personal data)."""

    id: UUID
    kind: Literal["export", "retrain"]
    status: str
    snapshot_hash: str | None
    model_version: str | None
    created_at: dt.datetime
    summary: dict[str, Any]


class LearningSummary(ApiModel):
    """Read-only learning state for the console."""

    live: bool = Field(description="Admin flag learning.live")
    model_version: str = Field(description="Model in force for live responses")
    shadow_model_version: str | None
    models: list[ModelSummary]
    runs: list[RunSummary]
    data_volume: dict[str, int]
    reactions: dict[str, int] = Field(description="Thumbs up/down counts (engagement only)")
