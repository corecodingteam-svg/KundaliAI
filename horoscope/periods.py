"""Horoscope periods (calendar based, Asia/Kolkata dates).

* daily: one date
* weekly: Sunday to Saturday (owner decision, ADR 0007; the weekly job runs
  Saturday 21:00 IST for the week starting next day)
* monthly: calendar month
* quarterly: January-March, April-June, July-September, October-December
* yearly: calendar year for generic horoscopes; personal yearly horoscopes
  use the Varsha (solar return to solar return), see horoscope.scoring.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

PeriodKind = Literal["daily", "weekly", "monthly", "quarterly", "yearly"]
PERIODS: tuple[PeriodKind, ...] = ("daily", "weekly", "monthly", "quarterly", "yearly")
IST = ZoneInfo("Asia/Kolkata")


@dataclass(frozen=True, slots=True)
class Period:
    """A period with inclusive start and end dates."""

    kind: PeriodKind
    start: date
    end: date

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1

    def dates(self) -> list[date]:
        return [self.start + timedelta(days=i) for i in range(self.days)]

    def contains(self, d: date) -> bool:
        return self.start <= d <= self.end

    def end_instant(self, tz: ZoneInfo = IST) -> datetime:
        """First instant after the period (local midnight after ``end``)."""
        return datetime.combine(self.end + timedelta(days=1), time(0), tzinfo=tz)

    def start_instant(self, tz: ZoneInfo = IST) -> datetime:
        return datetime.combine(self.start, time(0), tzinfo=tz)


def period_for(kind: PeriodKind, on: date) -> Period:
    """The calendar period of ``kind`` containing ``on``."""
    if kind == "daily":
        return Period(kind, on, on)
    if kind == "weekly":
        start = on - timedelta(days=(on.weekday() + 1) % 7)  # back to Sunday
        return Period(kind, start, start + timedelta(days=6))
    if kind == "monthly":
        start = on.replace(day=1)
        nxt = (start + timedelta(days=32)).replace(day=1)
        return Period(kind, start, nxt - timedelta(days=1))
    if kind == "quarterly":
        q0 = 3 * ((on.month - 1) // 3) + 1
        start = date(on.year, q0, 1)
        nxt = date(on.year + 1, 1, 1) if q0 == 10 else date(on.year, q0 + 3, 1)
        return Period(kind, start, nxt - timedelta(days=1))
    if kind == "yearly":
        return Period(kind, date(on.year, 1, 1), date(on.year, 12, 31))
    raise ValueError(f"unknown period {kind!r}")


def next_period(kind: PeriodKind, today: date) -> Period:
    """The period after the one containing ``today`` (what a scheduled job
    generates)."""
    return period_for(kind, period_for(kind, today).end + timedelta(days=1))
