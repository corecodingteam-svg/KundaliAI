"""Data collection for the accuracy programme (Step 2): team quick entry,
sheet import, participant invite links, the review queue and progress.
Tester role, Test Console only (``/v1/console/...``)."""

from __future__ import annotations

import datetime as dt
from typing import Literal
from uuid import UUID

from pydantic import Field

from api.schemas.account import DatePrecision, EventType, LifeEvent
from api.schemas.common import ApiModel
from api.schemas.learning import TimeSource
from api.schemas.profiles import BirthDetails
from api.schemas.questions import ValidationResult

CollectSource = Literal["friends_family", "astrologer_case", "beta_user", "other"]
Gender = Literal["female", "male", "other", "undisclosed"]
TimeGroup = Literal["documented", "family_memory", "not_measured"]
Tester = Field(min_length=1, max_length=128, description="Console login: whose private list")


class PersonEventIn(ApiModel):
    """A past life event of the person."""

    type: EventType
    date: dt.date = Field(description="With precision month or year, any day in it")
    date_precision: DatePrecision = "month"
    note: str | None = Field(default=None, max_length=500, description="Encrypted at rest")


class PersonIn(ApiModel):
    """One person entered by the team (counts at once): birth details,
    where the birth time comes from, consent and 1-10 past events. Each
    timeable event is checked blind (as on the Ask tab)."""

    tester: str = Tester
    label: str = Field(min_length=1, max_length=80, description="Private id or name")
    birth: BirthDetails
    gender: Gender = "undisclosed"
    birth_time_source: TimeSource | None = None
    source: CollectSource
    training_consent: bool = Field(description="The person agreed (on paper or in a message)")
    events: list[PersonEventIn] = Field(min_length=1, max_length=10)
    years_before: Literal[2, 5] = 2


class NotChecked(ApiModel):
    """An event that was saved but not checked blind, and why."""

    type: str
    date: dt.date
    reason: Literal["not_timeable", "too_early", "year_only"]


class PersonOut(ApiModel):
    test_profile_id: UUID
    profile_id: UUID
    created: bool = Field(description="False when this birth was already in the tester's list")
    events_added: int
    events_existing: int
    group: TimeGroup
    checks: list[ValidationResult]
    not_checked: list[NotChecked]


class ImportIn(ApiModel):
    """A filled template sheet (CSV text). ``dry_run`` only checks it."""

    tester: str = Tester
    csv: str = Field(min_length=1, max_length=2_000_000)
    dry_run: bool = True
    skip_invalid: bool = Field(
        default=False, description="Import the people whose rows are all valid"
    )


class ImportProblem(ApiModel):
    row: int = Field(description="Sheet row (header = 1)")
    column: str
    code: str
    message: str = Field(description="In the request language")


class ImportSummary(ApiModel):
    people_created: int
    people_existing: int
    consent_withdrawn: int
    events_created: int
    events_existing: int
    training_eligible: int
    not_eligible: dict[str, int]


class ImportOut(ApiModel):
    rows: int
    people: int = Field(description="Valid people in the sheet")
    errors: list[ImportProblem]
    warnings: list[ImportProblem]
    imported: bool
    summary: ImportSummary | None = None


class InviteIn(ApiModel):
    """A one-time link for one person to enter their own details."""

    tester: str = Tester
    label: str = Field(
        min_length=1, max_length=80, description="Team note: who it is for (encrypted)"
    )
    source: CollectSource = "friends_family"
    language: str = Field(default="en", pattern=r"^[a-z]{2,3}$", description="Page language")
    days_valid: int = Field(default=14, ge=1, le=60)


class Invite(ApiModel):
    id: UUID
    label: str
    source: CollectSource
    language: str
    status: Literal["open", "used", "expired", "revoked"]
    created_at: dt.datetime
    expires_at: dt.datetime
    used_at: dt.datetime | None = None
    test_profile_id: UUID | None = None
    url: str | None = Field(
        default=None, description="Only in the create response: the link is shown once"
    )


class InvitePage(ApiModel):
    items: list[Invite]


class Submission(ApiModel):
    """A participant's own entry, waiting for review."""

    test_profile_id: UUID
    profile_id: UUID
    label: str
    source: CollectSource | None
    submitted_at: dt.datetime
    birth: BirthDetails
    gender: str
    birth_time_source: TimeSource | None
    group: TimeGroup
    events: list[LifeEvent]


class SubmissionPage(ApiModel):
    items: list[Submission]


class ReviewIn(ApiModel):
    tester: str = Tester
    years_before: Literal[2, 5] = 2


class TopicProgress(ApiModel):
    topic: str
    name: str
    focus: bool = Field(description="One of the owner's first topics")
    events: int
    people: int


class Progress(ApiModel):
    """Collection progress against the target (100+ people)."""

    target_people: int
    people: int
    people_consented: int
    pending_review: int
    by_source: dict[str, int]
    by_group: dict[str, int]
    events: int
    events_verified: int
    topics: list[TopicProgress]
    invites: dict[str, int]
