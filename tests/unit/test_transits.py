"""Transits against widely published dates (Lahiri, geocentric)."""

import time as clock
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, time, timedelta
from itertools import pairwise

import pytest

from engine.chart import build_chart
from engine.models import BirthInput, Planet
from engine.transits import (
    daily_positions,
    eclipses,
    ingress_dates,
    saturn_periods,
    saturn_status,
    stations,
    transit_positions,
    transits_on_natal,
)


def utc(y: int, m: int, d: int, h: int = 0) -> datetime:
    return datetime(y, m, d, h, tzinfo=UTC)


def ist_date(dt: datetime) -> date:
    return (dt + timedelta(hours=5, minutes=30)).date()


SAG_MOON_CHART = BirthInput(  # Moon in Sagittarius (sign 9)
    local_date=date(1990, 5, 15),
    local_time=time(10, 30),
    tz_name="Asia/Kolkata",
    latitude=26.8467,
    longitude=80.9462,
)


def test_saturn_enters_pisces_2025() -> None:
    (ing,) = ingress_dates(Planet.SATURN, utc(2025, 1, 1), utc(2026, 1, 1))
    assert ing.sign == 12 and ist_date(ing.at) == date(2025, 3, 29)


def test_jupiter_2025_including_atichari_dip_into_cancer() -> None:
    ings = ingress_dates(Planet.JUPITER, utc(2025, 1, 1), utc(2026, 1, 1))
    assert [(i.sign, ist_date(i.at)) for i in ings] == [
        (3, date(2025, 5, 14)),
        (4, date(2025, 10, 18)),
        (3, date(2025, 12, 5)),
    ]
    assert ings[2].retrograde


def test_sankrantis_2026() -> None:
    ings = {
        i.sign: ist_date(i.at) for i in ingress_dates(Planet.SUN, utc(2026, 1, 1), utc(2026, 5, 1))
    }
    assert ings[10] == date(2026, 1, 14)  # Makar Sankranti
    assert ings[1] == date(2026, 4, 14)  # Mesha Sankranti


def test_moon_changes_sign_about_every_2_25_days() -> None:
    n = len(ingress_dates(Planet.MOON, utc(2026, 1, 1), utc(2027, 1, 1)))
    assert 160 <= n <= 165


def test_saturn_stations_2025() -> None:
    st = stations(Planet.SATURN, utc(2025, 1, 1), utc(2026, 1, 1))
    assert [(s.kind, s.at.date()) for s in st] == [
        ("retrograde", date(2025, 7, 13)),
        ("direct", date(2025, 11, 28)),
    ]
    assert stations(Planet.SUN, utc(2025, 1, 1), utc(2026, 1, 1)) == ()


def test_known_eclipses() -> None:
    e2024 = eclipses(utc(2024, 4, 1), utc(2024, 4, 30))
    assert [(e.kind, e.type) for e in e2024] == [("solar", "total")]
    assert abs(e2024[0].maximum - datetime(2024, 4, 8, 18, 17, 20, tzinfo=UTC)) < timedelta(
        minutes=2
    )
    e2026 = eclipses(utc(2026, 1, 1), utc(2027, 1, 1))
    assert [(e.kind, e.type, e.maximum.date()) for e in e2026] == [
        ("solar", "annular", date(2026, 2, 17)),
        ("lunar", "total", date(2026, 3, 3)),
        ("solar", "total", date(2026, 8, 12)),
        ("lunar", "partial", date(2026, 8, 28)),
    ]


def test_sade_sati_sagittarius_moon_2014_to_2023() -> None:
    periods = saturn_periods(9, utc(2010, 1, 1), utc(2030, 1, 1))
    whole = [p for p in periods if p.kind == "sade_sati" and p.phase is None]
    assert len(whole) == 1
    assert ist_date(whole[0].start) == date(2014, 11, 2)
    assert ist_date(whole[0].end) == date(2023, 1, 17)
    phases = {p.phase: p for p in periods if p.kind == "sade_sati" and p.phase}
    assert ist_date(phases[2].start) == date(2017, 1, 26)
    assert ist_date(phases[3].start) == date(2020, 1, 24)
    (dhaiya,) = [p for p in periods if p.kind == "kantaka"]
    assert ist_date(dhaiya.start) == date(2025, 3, 29)


def test_sade_sati_capricorn_moon_ends_march_2025() -> None:
    whole = [
        p
        for p in saturn_periods(10, utc(2015, 1, 1), utc(2030, 1, 1))
        if p.kind == "sade_sati" and p.phase is None
    ]
    assert ist_date(whole[0].start) == date(2017, 1, 26)
    assert ist_date(whole[0].end) == date(2025, 3, 29)


def test_saturn_status() -> None:
    s = saturn_status(9, utc(2016, 1, 1))
    assert s.sade_sati_active and s.sade_sati_phase == 1
    s = saturn_status(9, utc(2026, 11, 10))
    assert not s.sade_sati_active and s.dhaiya_active and s.dhaiya and s.dhaiya.kind == "kantaka"
    assert s.sade_sati is not None and s.sade_sati.start > utc(2026, 11, 10)  # next one


def test_transits_on_natal_houses() -> None:
    chart = build_chart(SAG_MOON_CHART)
    rep = transits_on_natal(chart, utc(2026, 11, 10, 6))
    by = {p.planet: p for p in rep.positions}
    sat = by[Planet.SATURN]
    assert sat.sign == 12 and sat.house_from_moon == 4 and sat.house_from_lagna == 9  # Lagna Cancer
    assert by[Planet.KETU].longitude == pytest.approx((by[Planet.RAHU].longitude + 180) % 360)
    assert rep.saturn.dhaiya_active


def test_transit_positions_match_daily_table() -> None:
    table = daily_positions(date(2026, 1, 1), 3)
    pos = {p.planet: p for p in transit_positions(utc(2026, 1, 2) + timedelta(minutes=30))}
    for planet in (Planet.SUN, Planet.MOON, Planet.SATURN, Planet.KETU):
        # Same instant via JD arithmetic vs utc_to_jd: agree to ~1e-8 degrees.
        assert table.longitudes[planet][1] == pytest.approx(pos[planet].longitude, abs=1e-6)


def test_year_of_daily_positions_under_1s() -> None:
    t0 = clock.perf_counter()
    table = daily_positions(date(2026, 1, 1), 365)
    assert clock.perf_counter() - t0 < 1.0
    assert len(table.dates) == 365 and table.dates[-1] == date(2026, 12, 31)


def test_thread_safe() -> None:
    expected = transit_positions(utc(2026, 11, 10))
    with ThreadPoolExecutor(max_workers=4) as pool:
        out = list(pool.map(lambda _: transit_positions(utc(2026, 11, 10)), range(8)))
    assert all(o == expected for o in out)


def test_bad_range() -> None:
    with pytest.raises(ValueError, match="after"):
        ingress_dates(Planet.SUN, utc(2026, 1, 2), utc(2026, 1, 1))


def test_sade_sati_segments_and_retrograde_periods() -> None:
    (whole,) = [
        p
        for p in saturn_periods(9, utc(2010, 1, 1), utc(2030, 1, 1))
        if p.kind == "sade_sati" and p.phase is None
    ]
    segs = whole.segments
    assert segs[0].start == whole.start and segs[-1].end == whole.end
    for a, b in pairwise(segs):
        assert a.end == b.start
    # 2017: back into Scorpio by retrogression; 2022: brief exit to Aquarius and back.
    assert [(g.sign, g.inside, g.entered_retrograde) for g in segs] == [
        (8, True, False), (9, True, False), (8, True, True), (9, True, False),
        (10, True, False), (11, False, False), (10, True, True),
    ]  # fmt: skip
    gap = segs[5]
    assert ist_date(gap.start) == date(2022, 4, 29) and ist_date(gap.end) == date(2022, 7, 12)
    retro = whole.retrograde_periods
    assert len(retro) == 8  # one retrograde season per year 2015-2022
    assert all(whole.start <= w.start < w.end <= whole.end for w in retro)
    assert retro[0].start.date() == date(2015, 3, 14)


def test_dhaiya_segments() -> None:
    (k,) = [p for p in saturn_periods(9, utc(2024, 1, 1), utc(2030, 1, 1)) if p.kind == "kantaka"]
    assert [(g.sign, g.inside) for g in k.segments] == [(12, True), (1, False), (12, True)]
    assert ist_date(k.end) == date(2028, 2, 23)
