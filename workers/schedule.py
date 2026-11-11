"""Celery Beat schedule (Asia/Kolkata; the app sets ``timezone``).

Generic horoscopes are generated ahead of time for every Moon sign and
launch language:

=========  ===========================================  ==================
job        when (IST)                                   generates
=========  ===========================================  ==================
daily      every day 21:00                              tomorrow
weekly     Saturday 21:00                               the week from Sunday
monthly    25th 21:00                                   next month
quarterly  25 Mar, 24 Jun, 24 Sep, 25 Dec 21:00         next quarter (7 days ahead)
yearly     15 December 21:00                            next calendar year
watchdog   every day 23:00                              alerts if any job due
                                                        today is incomplete
export     every day 02:30                              training snapshot
retrain    Sunday 03:30                                 shadow models + report
=========  ===========================================  ==================
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from celery.schedules import crontab

from horoscope.periods import PERIODS, Period, PeriodKind, next_period, period_for

GENERATE_TASK = "workers.tasks.generate_generic"
WATCHDOG_TASK = "workers.tasks.check_generic_complete"
EXPORT_TASK = "workers.tasks.training_export"
RETRAIN_TASK = "workers.tasks.weekly_retrain"
QUARTER_LEAD_DAYS = 7


def beat_schedule() -> dict[str, dict[str, Any]]:
    """The Beat schedule (times are Asia/Kolkata wall-clock)."""
    at9 = {"hour": 21, "minute": 0}
    return {
        "heartbeat": {"task": "workers.tasks.heartbeat", "schedule": 300.0},
        "horoscope-daily": {"task": GENERATE_TASK, "schedule": crontab(**at9), "args": ("daily",)},
        "horoscope-weekly": {
            "task": GENERATE_TASK,
            "schedule": crontab(day_of_week="sat", **at9),
            "args": ("weekly",),
        },
        "horoscope-monthly": {
            "task": GENERATE_TASK,
            "schedule": crontab(day_of_month="25", **at9),
            "args": ("monthly",),
        },
        # 7 days before 1 Apr / 1 Jan and 1 Jul / 1 Oct.
        "horoscope-quarterly-25": {
            "task": GENERATE_TASK,
            "schedule": crontab(day_of_month="25", month_of_year="3,12", **at9),
            "args": ("quarterly",),
        },
        "horoscope-quarterly-24": {
            "task": GENERATE_TASK,
            "schedule": crontab(day_of_month="24", month_of_year="6,9", **at9),
            "args": ("quarterly",),
        },
        "horoscope-yearly": {
            "task": GENERATE_TASK,
            "schedule": crontab(day_of_month="15", month_of_year="12", **at9),
            "args": ("yearly",),
        },
        "horoscope-watchdog": {"task": WATCHDOG_TASK, "schedule": crontab(hour=23, minute=0)},
        # Learning (shadow mode): nightly export, weekly retraining on Sunday.
        "training-export": {"task": EXPORT_TASK, "schedule": crontab(hour=2, minute=30)},
        "weekly-retrain": {
            "task": RETRAIN_TASK,
            "schedule": crontab(day_of_week="sun", hour=3, minute=30),
        },
    }


def target_period(kind: PeriodKind, today: date) -> Period:
    """The period a job running on ``today`` generates."""
    return next_period(kind, today)


def jobs_due(today: date) -> list[PeriodKind]:
    """Generation jobs scheduled on ``today`` (mirrors beat_schedule; the
    watchdog checks these)."""
    due: list[PeriodKind] = ["daily"]
    if today.weekday() == 5:  # Saturday
        due.append("weekly")
    if today.day == 25:
        due.append("monthly")
    nxt = period_for("quarterly", today).end + timedelta(days=1)
    if (nxt - today).days == QUARTER_LEAD_DAYS:
        due.append("quarterly")
    if (today.month, today.day) == (12, 15):
        due.append("yearly")
    return [k for k in PERIODS if k in due]
