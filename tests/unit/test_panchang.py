"""Panchang: element boundaries, festivals with known dates, muhurta windows."""

import statistics
import time as clock
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from itertools import pairwise

import pytest

from engine.constants import TITHI_KEYS, karana_key
from engine.models import Panchang, PanchangSettings
from engine.panchang import PanchangError, panchang

LUCKNOW = (26.8467, 80.9462, "Asia/Kolkata")
MUMBAI = (19.0728, 72.8826, "Asia/Kolkata")


def lko(day: date, **settings: str) -> Panchang:
    return panchang(day, *LUCKNOW, PanchangSettings(**settings))


def test_name_tables() -> None:
    assert TITHI_KEYS[0] == "shukla_pratipada" and TITHI_KEYS[14] == "purnima"
    assert TITHI_KEYS[15] == "krishna_pratipada" and TITHI_KEYS[29] == "amavasya"
    assert [karana_key(n) for n in (1, 2, 8, 9, 57, 58, 59, 60)] == [
        "kimstughna", "bava", "vishti", "bava", "vishti", "shakuni", "chatushpada", "naga",
    ]  # fmt: skip


@pytest.mark.parametrize("day", [date(2026, 11, 10), date(2025, 6, 21), date(1942, 10, 15)])
def test_spans_tile_the_hindu_day(day: date) -> None:
    p = lko(day)
    assert p.sunrise < p.sunset < p.next_sunrise
    for spans, count in ((p.tithis, 30), (p.nakshatras, 27), (p.yogas, 27), (p.karanas, 60)):
        assert spans[0].start <= p.sunrise < spans[0].end
        assert spans[-1].end >= p.next_sunrise
        for a, b in pairwise(spans):
            assert a.end == b.start
            assert b.number == a.number % count + 1
    assert p.paksha == ("shukla" if p.tithis[0].number <= 15 else "krishna")


def test_kartika_shukla_pratipada_after_diwali_2026() -> None:
    p = lko(date(2026, 11, 10))
    assert p.tithis[0].key == "tithi.shukla_pratipada"
    assert p.month.key == "masa.kartika" and not p.month.adhika
    assert p.vara == 3 and p.vara_lord.value == "mars"  # Tuesday


def test_chaitra_2026_kshaya_pratipada() -> None:
    """New moon on the morning of 2026-03-19: Amavasya prevails at Mumbai
    sunrise, Shukla Pratipada starts after sunrise and ends before the next
    sunrise (a kshaya tithi), so 2026-03-20 opens on Dwitiya in Chaitra."""
    p = panchang(date(2026, 3, 19), *MUMBAI)
    assert p.tithis[0].key == "tithi.amavasya"
    prat = p.tithis[1]
    assert prat.key == "tithi.shukla_pratipada"
    assert p.sunrise < prat.start and prat.end < p.next_sunrise
    q = panchang(date(2026, 3, 20), *MUMBAI)
    assert q.tithis[0].key == "tithi.shukla_dwitiya" and q.month.key == "masa.chaitra"


def test_holi_purnima_2026_with_lunar_eclipse() -> None:
    p = lko(date(2026, 3, 3))
    assert any(t.key == "tithi.purnima" for t in p.tithis)


def test_adhika_masa() -> None:
    assert lko(date(2023, 7, 25)).month_amanta.adhika  # Adhika Shravana 2023
    assert lko(date(2023, 7, 25)).month_amanta.key == "masa.shravana"
    assert not lko(date(2023, 8, 25)).month_amanta.adhika  # Nija Shravana
    p = lko(date(2026, 5, 25))  # Adhika Jyeshtha 2026
    assert p.month_amanta.adhika and p.month_amanta.key == "masa.jyeshtha"


def test_purnimanta_is_next_month_in_krishna_paksha() -> None:
    p = lko(date(2026, 3, 5), month_system="purnimanta")
    assert p.paksha == "krishna"
    assert p.month_amanta.key == "masa.phalguna" and p.month.key == "masa.chaitra"
    q = lko(date(2026, 3, 20), month_system="purnimanta")
    assert q.paksha == "shukla" and q.month.key == q.month_amanta.key == "masa.chaitra"


def test_kaal_windows() -> None:
    p = lko(date(2026, 11, 10))  # Tuesday: Rahu 7th, Yamaganda 3rd, Gulika 5th part
    part = (p.sunset - p.sunrise) / 8
    one_s = timedelta(seconds=1)
    assert abs(p.rahu_kaal.start - (p.sunrise + 6 * part)) < one_s
    assert abs(p.yamaganda.start - (p.sunrise + 2 * part)) < one_s
    assert abs(p.gulika_kaal.start - (p.sunrise + 4 * part)) < one_s
    for w in (p.rahu_kaal, p.yamaganda, p.gulika_kaal):
        assert abs((w.end - w.start) - part) < timedelta(seconds=1)
    noon = p.sunrise + (p.sunset - p.sunrise) / 2
    assert abs(
        (p.abhijit_muhurat.start + (p.abhijit_muhurat.end - p.abhijit_muhurat.start) / 2) - noon
    ) < timedelta(seconds=1)
    assert p.brahma_muhurat.end < p.sunrise
    assert timedelta(minutes=40) < p.sunrise - p.brahma_muhurat.end < timedelta(minutes=60)


def test_sunrise_definitions_order() -> None:
    upper = lko(date(2026, 11, 10)).sunrise
    center = lko(date(2026, 11, 10), sunrise="disc_center").sunrise
    hindu = lko(date(2026, 11, 10), sunrise="hindu").sunrise
    assert upper < center < hindu
    assert hindu - upper < timedelta(minutes=6)
    assert upper.strftime("%H:%M") in ("06:21", "06:22")


def test_moonrise_may_be_absent_but_is_within_the_day() -> None:
    for d in range(30):
        p = lko(date(2026, 11, 1) + timedelta(days=d))
        for t in (p.moonrise, p.moonset):
            if t is not None:
                assert t.date() == p.date


def test_polar_night_raises() -> None:
    with pytest.raises(PanchangError):
        panchang(date(2026, 12, 21), 78.2, 15.6, "Arctic/Longyearbyen")


def test_new_york_uses_local_time() -> None:
    p = panchang(date(2026, 7, 4), 40.7143, -74.006, "America/New_York")
    assert p.sunrise.utcoffset() == timedelta(hours=-4)
    assert 5 <= p.sunrise.hour <= 6


def test_deterministic_and_thread_safe() -> None:
    expected = lko(date(2026, 11, 10)).model_dump_json()
    with ThreadPoolExecutor(max_workers=4) as pool:
        out = list(pool.map(lambda _: lko(date(2026, 11, 10)).model_dump_json(), range(8)))
    assert all(o == expected for o in out)


def test_panchang_under_50ms() -> None:
    timings = []
    for i in range(30):
        t0 = clock.perf_counter()
        lko(date(2026, 1, 1) + timedelta(days=i))
        timings.append(clock.perf_counter() - t0)
    p95 = statistics.quantiles(timings, n=20)[-1]
    assert p95 < 0.050, f"p95 {p95 * 1000:.1f} ms"


# ---------------------------------------------------------------- owner decisions (Stage 3)


@pytest.mark.parametrize(
    ("region", "month", "reason"),
    [
        ("IN.36", "masa.chaitra", "region"),  # Uttar Pradesh: Purnimanta
        ("IN.07", "masa.chaitra", "region"),  # Delhi: Purnimanta
        ("IN.16", "masa.phalguna", "region"),  # Maharashtra: Amanta
        ("IN.25", "masa.phalguna", "region"),  # Tamil Nadu: Amanta
        ("US.NY", "masa.phalguna", "region"),  # outside India: Amanta
        (None, "masa.phalguna", "default"),
    ],
)
def test_month_system_by_region(region: str | None, month: str, reason: str) -> None:
    p = panchang(date(2026, 3, 5), *LUCKNOW, region=region)  # Krishna paksha
    assert (p.month.key, p.month_system_reason, p.region) == (month, reason, region)
    assert p.month_amanta.key == "masa.phalguna" and p.month_purnimanta.key == "masa.chaitra"


def test_user_month_preference_overrides_region() -> None:
    p = panchang(
        date(2026, 3, 5), *LUCKNOW, PanchangSettings(month_system="amanta"), region="IN.36"
    )
    assert p.month.key == "masa.phalguna" and p.month_system_reason == "user"


def test_all_twelve_purnimanta_states() -> None:
    from engine.panchang import purnimanta_regions

    assert purnimanta_regions() == {
        "IN.36", "IN.34", "IN.35", "IN.24", "IN.07", "IN.23",
        "IN.10", "IN.39", "IN.11", "IN.12", "IN.38", "IN.37",
    }  # fmt: skip


def test_abhijit_wednesday_exception() -> None:
    wed = lko(date(2026, 11, 11))
    assert wed.vara == 4 and not wed.abhijit_auspicious
    assert lko(date(2026, 11, 10)).abhijit_auspicious  # Tuesday
    off = panchang(
        date(2026, 11, 11), *LUCKNOW, PanchangSettings(abhijit_wednesday_exception=False)
    )
    assert off.abhijit_auspicious
    assert wed.abhijit_muhurat == off.abhijit_muhurat  # the window itself is unchanged
