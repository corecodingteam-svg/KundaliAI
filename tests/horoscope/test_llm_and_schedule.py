"""LLM rephrasing guard; Beat schedule and idempotent generation."""

from __future__ import annotations

from datetime import UTC, date, datetime

import pytest
from celery.schedules import crontab

from horoscope.builder import build
from horoscope.llm import Rephraser, check, facts
from horoscope.periods import period_for
from horoscope.scoring import Subject, score_period
from horoscope.service import versions
from workers.celery_app import celery_app
from workers.generation import (
    METRIC_INCOMPLETE,
    check_complete,
    generate_set,
    generic_key,
)
from workers.schedule import beat_schedule, jobs_due, target_period

EN = "Work goes well this week; your efforts are likely to be noticed. Jupiter enters Cancer on 2 June 2026."
HI = "इस सप्ताह काम अच्छा चलता है। 2 जून 2026 को गुरु कर्क राशि में प्रवेश करता है।"


# ---------------------------------------------------------------- LLM guard


@pytest.mark.parametrize(
    ("reply", "reason"),
    [
        (
            "Work goes well this week and effort is noticed. Jupiter enters Cancer on 2 June 2026.",
            None,
        ),
        (
            "Work goes well this week. Jupiter enters Cancer on 2 June 2026, and Saturn helps.",
            "adds_planet",
        ),
        (
            "Work goes well this week. Jupiter enters Cancer on 2 June 2026 and again on 9 July.",
            "adds_number",
        ),
        (
            "Work goes well this week. Jupiter enters Cancer on 2 June 2026, a good time for marriage too.",
            "adds_area",
        ),
        (
            "Work goes well. Jupiter enters Cancer on 2 June 2026. Your finances improve.",
            "adds_area",
        ),
        ("Work goes well. Jupiter enters Leo on 2 June 2026.", "adds_sign"),
        ("Work goes well this week. Jupiter enters Cancer in June 2026 and March.", "adds_month"),
        ("इस सप्ताह काम अच्छा चलता है।", "wrong_script"),
        ("Work will definitely go well. Jupiter enters Cancer on 2 June 2026.", "banned_phrase"),
        ("", "empty"),
        ("Work " * 80, "too_long"),
    ],
)
def test_guard_english(reply: str, reason: str | None) -> None:
    assert check(EN, reply, "en") == reason


@pytest.mark.parametrize(
    ("reply", "reason"),
    [
        ("इस सप्ताह काम अच्छा रहेगा। 2 जून 2026 को गुरु कर्क राशि में जाता है।", None),
        (
            "इस सप्ताह काम अच्छा रहेगा। 2 जून 2026 को गुरु और शनि कर्क राशि में जाते हैं।",
            "adds_planet",
        ),
        ("इस सप्ताह काम अच्छा रहेगा। 5 जून 2026 को गुरु कर्क राशि में जाता है।", "adds_number"),
        ("इस सप्ताह काम अच्छा रहेगा। ५ जून २०२६ को गुरु कर्क राशि में जाता है।", "adds_number"),
        ("Work goes well this week. Jupiter enters Cancer on 2 June 2026.", "wrong_script"),
        ("इस सप्ताह काम अच्छा रहेगा। 2 जुलाई 2026 को गुरु कर्क राशि में जाता है।", "adds_month"),
    ],
)
def test_guard_hindi(reply: str, reason: str | None) -> None:
    assert check(HI, reply, "hi") == reason


def test_facts_extraction() -> None:
    f = facts(EN, "en")
    assert f["number"] == {"2", "2026"} and "jupiter" in f["planet"] and "cancer" in f["sign"]
    assert "june" in f["month"]


def test_rephraser_falls_back_and_counts() -> None:
    calls: list[str] = []

    def adds_planet(system: str, text: str) -> str:
        calls.append(system)
        return text + " Saturn also helps."

    r = Rephraser(adds_planet)
    out, used = r.rephrase(EN, "en")
    assert (out, used) == (EN, False) and r.rejected == 1 and r.reasons == {"adds_planet": 1}
    assert "do not add" in calls[0]

    def boom(system: str, text: str) -> str:
        raise TimeoutError

    r2 = Rephraser(boom)
    assert r2.rephrase(EN, "en") == (EN, False) and r2.reasons == {"error:TimeoutError": 1}

    good = Rephraser(lambda s, t: t.replace("goes well", "flows well"))
    out, used = good.rephrase(EN, "en")
    assert used and "flows well" in out and good.rejection_rate == 0.0


def test_rephraser_in_builder_marks_source() -> None:
    ps = score_period(Subject.generic(3), period_for("daily", date(2026, 11, 21)))
    v = versions()
    plain = build(ps, kind="generic", lang="en", subject="sign:3", versions=v, ref_sign=3)
    bad = Rephraser(lambda s, t: t + " Pluto says so on 31 December.")
    h = build(
        ps, kind="generic", lang="en", subject="sign:3", versions=v, ref_sign=3, rephraser=bad
    )
    assert h.summary == plain.summary and h.text_source == "template"
    ok = Rephraser(lambda s, t: t.replace("today", "today,", 1))
    h2 = build(
        ps, kind="generic", lang="en", subject="sign:3", versions=v, ref_sign=3, rephraser=ok
    )
    assert h2.text_source == "llm"


def test_llm_off_by_default() -> None:
    from api.settings import Settings

    assert Settings().llm_rephrase is False


# ---------------------------------------------------------------- schedule


def _cron(name: str) -> crontab:
    entry = beat_schedule()[name]
    sched = entry["schedule"]
    assert isinstance(sched, crontab)
    return sched


def test_beat_jobs_registered_at_ist_times() -> None:
    assert celery_app.conf.timezone == "Asia/Kolkata"
    sched = celery_app.conf.beat_schedule
    for name in ("horoscope-daily", "horoscope-weekly", "horoscope-monthly",
                 "horoscope-quarterly-25", "horoscope-quarterly-24", "horoscope-yearly"):  # fmt: skip
        assert name in sched and sched[name]["task"] == "workers.tasks.generate_generic"
        c = _cron(name)
        assert c.hour == {21} and c.minute == {0}
    assert _cron("horoscope-weekly").day_of_week == {6}  # Saturday
    assert _cron("horoscope-monthly").day_of_month == {25}
    assert _cron("horoscope-quarterly-25").month_of_year == {3, 12}
    assert _cron("horoscope-quarterly-25").day_of_month == {25}
    assert _cron("horoscope-quarterly-24").month_of_year == {6, 9}
    assert _cron("horoscope-yearly").day_of_month == {15} and _cron(
        "horoscope-yearly"
    ).month_of_year == {12}
    wd = _cron("horoscope-watchdog")
    assert wd.hour == {23} and wd.minute == {0}


@pytest.mark.parametrize(
    ("today", "due"),
    [
        (date(2026, 11, 20), ["daily"]),  # Friday
        (date(2026, 11, 21), ["daily", "weekly"]),  # Saturday
        (date(2026, 11, 25), ["daily", "monthly"]),
        (date(2026, 12, 15), ["daily", "yearly"]),
        (date(2026, 12, 25), ["daily", "monthly", "quarterly"]),
        (date(2027, 6, 24), ["daily", "quarterly"]),
        (date(2027, 9, 24), ["daily", "quarterly"]),
        (date(2027, 3, 25), ["daily", "monthly", "quarterly"]),
    ],
)
def test_jobs_due_and_targets(today: date, due: list[str]) -> None:
    assert jobs_due(today) == due
    for k in due:
        p = target_period(k, today)  # type: ignore[arg-type]
        assert p.start > today
        if k == "quarterly":
            assert (p.start - today).days == 7


class _Store:
    def __init__(self) -> None:
        self.d: dict[str, bytes] = {}

    def get(self, key: str) -> bytes | None:
        return self.d.get(key)

    def set(self, key: str, value: bytes, ex: int | None = None) -> bool:
        self.d[key] = value
        return True

    def incrby(self, key: str, amount: int = 1) -> int:
        self.d[key] = str(int(self.d.get(key, b"0")) + amount).encode()
        return int(self.d[key])


def test_generation_is_idempotent_and_watchdog_alerts(caplog: pytest.LogCaptureFixture) -> None:
    store, v = _Store(), versions()
    now = datetime(2026, 11, 21, 15, 30, tzinfo=UTC)  # 21:00 IST
    period = target_period("daily", date(2026, 11, 21))
    saved: list[object] = []
    first = generate_set(period, ["en", "hi"], v, store, now, save=saved.append)
    second = generate_set(period, ["en", "hi"], v, store, now, save=saved.append)
    assert (first.generated, first.skipped) == (24, 0)
    assert (second.generated, second.skipped) == (0, 24)
    assert len(saved) == 24
    assert check_complete([period], ["en", "hi"], v, store) == []
    weekly = target_period("weekly", date(2026, 11, 21))
    store.d.pop(generic_key(5, period, "hi", v))
    missing = check_complete([period, weekly], ["en", "hi"], v, store)
    assert len(missing) == 1 + 24 and int(store.d[METRIC_INCOMPLETE]) == 1
    assert any("incomplete" in r.getMessage() for r in caplog.records)


def test_generate_task_retries_on_failure() -> None:
    from workers.tasks import generate_generic

    assert generate_generic.max_retries == 5
    assert Exception in generate_generic.autoretry_for
