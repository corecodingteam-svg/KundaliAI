"""Birth-time resolution: tzdata history, DST gaps/overlaps, manual offsets."""

from datetime import UTC, date, datetime, time, timedelta

import pytest

from engine.geo import resolve_birth_moment


def utc(y: int, mo: int, d: int, h: int, mi: int) -> datetime:
    return datetime(y, mo, d, h, mi, tzinfo=UTC)


@pytest.mark.parametrize(
    ("city", "d", "t", "expected_utc"),
    [
        ("Lucknow", date(1990, 5, 15), time(10, 30), utc(1990, 5, 15, 5, 0)),
        ("Mumbai", date(2000, 3, 10), time(23, 50), utc(2000, 3, 10, 18, 20)),
        ("Chennai", date(1985, 12, 31), time(0, 15), utc(1985, 12, 30, 18, 45)),
        ("Kolkata", date(2010, 8, 15), time(6, 0), utc(2010, 8, 15, 0, 30)),
    ],
)
def test_indian_cities_ist(city: str, d: date, t: time, expected_utc: datetime) -> None:
    m = resolve_birth_moment(d, t, "Asia/Kolkata")
    assert m.utc_datetime == expected_utc, city
    assert m.utc_offset == timedelta(hours=5, minutes=30)
    assert not (m.dst_ambiguous or m.dst_nonexistent or m.historical_offset_used)
    assert not m.india_local_time_warning


def test_kathmandu_plus_0545() -> None:
    m = resolve_birth_moment(date(2000, 1, 1), time(12, 0), "Asia/Kathmandu")
    assert m.utc_offset == timedelta(hours=5, minutes=45)
    assert m.utc_datetime == utc(2000, 1, 1, 6, 15)
    assert not m.historical_offset_used


def test_kathmandu_before_1986_was_0530() -> None:
    m = resolve_birth_moment(date(1980, 6, 1), time(12, 0), "Asia/Kathmandu")
    assert m.utc_offset == timedelta(hours=5, minutes=30)
    assert m.historical_offset_used


def test_new_york_summer_edt() -> None:
    m = resolve_birth_moment(date(2020, 7, 4), time(12, 0), "America/New_York")
    assert m.utc_offset == timedelta(hours=-4)
    assert m.utc_datetime == utc(2020, 7, 4, 16, 0)
    assert not m.historical_offset_used


def test_new_york_winter_est() -> None:
    m = resolve_birth_moment(date(2020, 1, 15), time(12, 0), "America/New_York")
    assert m.utc_offset == timedelta(hours=-5)
    assert m.utc_datetime == utc(2020, 1, 15, 17, 0)


def test_india_1942_war_time_offset() -> None:
    """tzdata: India on UTC+6:30 from 1942-09-01 to 1945-10-15."""
    m = resolve_birth_moment(date(1942, 10, 15), time(6, 0), "Asia/Kolkata")
    assert m.utc_offset == timedelta(hours=6, minutes=30)
    assert m.utc_datetime == utc(1942, 10, 14, 23, 30)
    assert m.historical_offset_used
    assert m.india_local_time_warning


def test_india_mid_1942_back_on_ist_but_flagged() -> None:
    """tzdata has a gap in war time from 1942-05-15 to 1942-09-01."""
    m = resolve_birth_moment(date(1942, 6, 1), time(6, 0), "Asia/Kolkata")
    assert m.utc_offset == timedelta(hours=5, minutes=30)
    assert not m.historical_offset_used
    assert m.india_local_time_warning


def test_dst_gap_is_flagged_not_guessed_silently() -> None:
    """02:30 on 2021-03-14 never happened in New York (clocks 02:00 -> 03:00)."""
    m = resolve_birth_moment(date(2021, 3, 14), time(2, 30), "America/New_York")
    assert m.dst_nonexistent and not m.dst_ambiguous
    assert m.utc_datetime == utc(2021, 3, 14, 7, 30)  # pre-transition EST reading
    assert m.alternate_utc_datetime == utc(2021, 3, 14, 6, 30)  # EDT reading


def test_dst_overlap_is_flagged_with_alternate() -> None:
    """01:30 on 2021-11-07 happened twice in New York."""
    m = resolve_birth_moment(date(2021, 11, 7), time(1, 30), "America/New_York")
    assert m.dst_ambiguous and not m.dst_nonexistent
    assert m.utc_datetime == utc(2021, 11, 7, 5, 30)  # first occurrence (EDT)
    assert m.alternate_utc_datetime == utc(2021, 11, 7, 6, 30)


def test_manual_offset_overrides_tzdata() -> None:
    """Bombay Time (UTC+4:51) was used locally until 1955."""
    m = resolve_birth_moment(
        date(1950, 1, 1), time(12, 0), "Asia/Kolkata", timedelta(hours=4, minutes=51)
    )
    assert m.manual_offset_used
    assert m.utc_datetime == utc(1950, 1, 1, 7, 9)
    assert m.utc_offset == timedelta(hours=4, minutes=51)
    assert not m.historical_offset_used
    assert m.india_local_time_warning


def test_julian_day_j2000() -> None:
    m = resolve_birth_moment(date(2000, 1, 1), time(12, 0), "UTC")
    # UT1 - UTC was +0.355 s on 2000-01-01, i.e. +4.1e-6 days.
    assert m.jd_ut == pytest.approx(2451545.0, abs=1e-5)


def test_unknown_zone_raises() -> None:
    with pytest.raises(ValueError, match="unknown IANA"):
        resolve_birth_moment(date(2000, 1, 1), time(0, 0), "Mars/Olympus_Mons")
