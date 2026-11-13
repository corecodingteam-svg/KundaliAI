"""Stage 7A schemas: console question history and backtests."""

from __future__ import annotations

import datetime as dt
from typing import Literal
from uuid import UUID

from pydantic import Field

from api.schemas.account import EventType, LifeEvent
from api.schemas.common import ApiModel
from api.schemas.profiles import BirthTimeSource
from horoscope.questions.models import Answer, TopicKey


class BacktestRunIn(ApiModel):
    """Run a backtest over verified, consented past events."""

    years_before: Literal[2, 5] = Field(
        default=5, description="Run the engine this many years before each event"
    )
    topic: TopicKey | None = Field(default=None, description="One topic, or all topics")
    include_undocumented_times: bool = Field(
        default=False,
        description="Also use people whose birth time is not documented (default: training-eligible times only)",
    )


class BacktestGroup(ApiModel):
    """Accuracy of one group of events."""

    n: int
    hit3: float | None = Field(description="Share of events inside one of the top-3 windows")
    hit3_ci: list[float] = Field(description="Wilson 95% interval")
    hit1: float | None
    median_distance: float | None = Field(description="Months from the event to the nearest window")
    median_distance_ci: list[float]
    median_rank: float | None
    random_hit3: float | None = Field(
        description="Expected hit rate of random windows of the same length"
    )
    random_median_distance: float | None
    age_hit3: float | None = Field(description="Hit rate of age-based windows of the same length")
    age_median_distance: float | None
    lift_random: float | None
    lift_random_ci: list[float]
    lift_age: float | None
    lift_age_ci: list[float]
    better_than_baselines: bool = Field(description="Both 95% intervals above zero")
    reliable: bool = Field(description="At least min_reliable (30) events")


class BacktestSummary(ApiModel):
    overall: BacktestGroup
    by_topic: dict[str, BacktestGroup]
    by_version: dict[str, BacktestGroup]
    min_reliable: int


class BacktestCase(ApiModel):
    """One event's result (internal console only)."""

    profile_id: UUID
    topic: str
    event_type: str
    event_month: dt.date
    as_of: dt.date
    years_before: int
    rank: int
    range_months: int
    in_top1: bool
    in_top3: bool
    distance: int
    window_months: int
    random_hit: float
    age_hit: bool


class BacktestRunOut(ApiModel):
    id: UUID
    created_at: dt.datetime
    run_by: str
    params: dict[str, object]
    skipped: dict[str, int]
    versions: dict[str, str]
    summary: BacktestSummary
    cases: list[BacktestCase] = Field(default_factory=list, description="Only on the run detail")


class BacktestRunPage(ApiModel):
    items: list[BacktestRunOut]


# ---------------------------------------------------------------- past-event validation


class ValidationIn(ApiModel):
    """Validate the engine on a past event, blind: the engine predicts as of
    ``years_before`` years before the event from the birth chart only, then
    the real date is scored. The event is also recorded as a life event."""

    event_type: EventType = Field(description="Decides the topic (e.g. marriage, first_job)")
    event_date: dt.date = Field(description="When it really happened")
    date_precision: Literal["day", "month"] = Field(
        default="month", description="Year-only dates cannot be scored month by month"
    )
    years_before: Literal[2, 5] = 2
    text: str | None = Field(default=None, min_length=3, max_length=500)
    note: str | None = Field(default=None, max_length=500)
    birth_time_source: BirthTimeSource | None = Field(
        default=None, description="Updates the subject's birth-time source when given"
    )


class ValidationResult(ApiModel):
    """Where the real event fell against the blind prediction."""

    topic: str
    event_type: str
    event_month: dt.date
    as_of: dt.date
    years_before: int
    range_months: int
    rank: int = Field(description="Rank of the real month among all months (1 = best)")
    in_top1: bool
    in_top3: bool
    matched_window: int | None = Field(description="1-3 when the real month is inside a window")
    distance: int = Field(description="Months from the nearest of the top-3 windows (0 = inside)")
    window_months: int
    random_hit: float = Field(description="Chance that random windows of the same length hit")
    age_hit: bool
    group: Literal["documented", "family_memory", "not_measured"] = Field(
        description="Birth-time quality group: training uses documented only; accuracy is "
        "reported for documented and family memory separately; estimates are not measured"
    )


class ValidationOut(ApiModel):
    answer: Answer
    result: ValidationResult
    event: LifeEvent
    run_id: UUID


class ValidationPage(ApiModel):
    items: list[ValidationResult]
    top3_hits: int
    total: int
