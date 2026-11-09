"""Vimshottari and Yogini dashas: balance, tiling, lookup, timeline."""

from datetime import UTC, date, datetime, time, timedelta
from itertools import pairwise

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from engine.chart import build_chart
from engine.dasha import chara, vimshottari, yogini
from engine.dasha.base import to_us
from engine.models import BirthInput, DashaPeriod, DashaSettings, Planet

BIRTH = datetime(1990, 5, 15, 5, 0, tzinfo=UTC)
YEAR = timedelta(days=365.25)
LUCKNOW = BirthInput(
    local_date=date(1990, 5, 15),
    local_time=time(10, 30),
    tz_name="Asia/Kolkata",
    latitude=26.8467,
    longitude=80.9462,
)


def assert_tiles(parent: DashaPeriod, children: tuple[DashaPeriod, ...]) -> None:
    assert children[0].start == parent.start
    assert children[-1].end == parent.end
    for a, b in pairwise(children):
        assert a.end == b.start
    assert all(c.path[:-1] == parent.path and c.level == parent.level + 1 for c in children)


# ---------------------------------------------------------------- Vimshottari


def test_moon_at_start_of_ashwini_gives_full_ketu() -> None:
    d = vimshottari.vimshottari_from_moon(0.0, BIRTH)
    assert d.periods[0].name == "ketu" and d.periods[0].start == BIRTH
    assert d.balance_years == pytest.approx(7.0)
    assert [p.name for p in d.periods[:9]] == [
        "ketu", "venus", "sun", "moon", "mars", "rahu", "jupiter", "saturn", "mercury",
    ]  # fmt: skip


def test_balance_half_way_through_rohini() -> None:
    # Rohini (Moon, 10 y) spans 40°-53°20'; half way = 46°40'.
    d = vimshottari.vimshottari_from_moon(40 + 20 / 3, BIRTH)
    assert d.birth_nakshatra == 4 and d.periods[0].name == "moon"
    assert d.balance_years == pytest.approx(5.0)
    assert abs((d.periods[0].end - (BIRTH + 5 * YEAR)).total_seconds()) < 1


def test_maha_durations_follow_years() -> None:
    d = vimshottari.vimshottari_from_moon(0.0, BIRTH)
    for p in d.periods:
        assert to_us(p.end) - to_us(p.start) == vimshottari.YEARS[p.lord] * round(
            365.25 * 86_400_000_000
        )


def test_antar_order_starts_with_maha_lord() -> None:
    d = vimshottari.vimshottari_from_moon(0.0, BIRTH)
    venus = d.periods[1]
    antars = vimshottari.sub_periods(venus)
    assert [a.name for a in antars][:3] == ["venus", "sun", "moon"]
    # Venus/Venus = 20 * 20 / 120 years = 3 y 4 m.
    assert (antars[0].end - antars[0].start) == pytest.approx(
        20 * 20 / 120 * YEAR, abs=timedelta(seconds=1)
    )
    assert_tiles(venus, antars)


def test_five_levels_and_level_limit() -> None:
    d = vimshottari.vimshottari_from_moon(123.4, BIRTH)
    p = d.periods[0]
    for _ in range(4):
        p = vimshottari.sub_periods(p)[0]
    assert p.level == 5
    with pytest.raises(ValueError, match="5 levels"):
        vimshottari.sub_periods(p)


def test_current_periods_nested() -> None:
    d = vimshottari.vimshottari(build_chart(LUCKNOW))
    at = datetime(2026, 11, 10, tzinfo=UTC)
    chain = vimshottari.current_periods(d, at)
    assert [p.level for p in chain] == [1, 2, 3, 4, 5]
    for parent, child in pairwise(chain):
        assert parent.start <= child.start and child.end <= parent.end
        assert child.path[:-1] == parent.path
    assert all(p.start <= at < p.end for p in chain)
    assert len(vimshottari.current_periods(d, at, levels=2)) == 2
    with pytest.raises(ValueError, match="outside"):
        vimshottari.current_periods(d, datetime(1900, 1, 1, tzinfo=UTC))


def test_covers_120_years_after_birth() -> None:
    d = vimshottari.vimshottari_from_moon(200.0, BIRTH)
    assert d.periods[0].start <= BIRTH
    assert d.periods[-1].end >= BIRTH + 120 * YEAR


def test_year_length_configurable() -> None:
    d = vimshottari.vimshottari_from_moon(0.0, BIRTH, DashaSettings(year_days=360))
    assert d.periods[0].end - d.periods[0].start == timedelta(days=7 * 360)


def test_timeline_window_and_order() -> None:
    chart = build_chart(LUCKNOW)
    start = datetime(2026, 1, 1, tzinfo=UTC)
    end = datetime(2027, 1, 1, tzinfo=UTC)
    tl = vimshottari.dasha_timeline(chart, 3, start, end)
    assert tl and tl[0].level == 1
    assert all(p.end > start and p.start < end for p in tl)
    assert {p.level for p in tl} == {1, 2, 3}
    # Depth-first: every period's parent appears before it.
    seen: set[tuple[str, ...]] = set()
    for p in tl:
        if p.level > 1:
            assert p.path[:-1] in seen
        seen.add(p.path)
    assert vimshottari.dasha_timeline(chart, 2, end, start) == []


@settings(max_examples=60, deadline=None)
@given(
    st.floats(min_value=0, max_value=359.9999, allow_nan=False),
    st.datetimes(min_value=datetime(1800, 1, 1), max_value=datetime(2300, 1, 1)),  # noqa: DTZ001
    st.lists(st.integers(min_value=0, max_value=8), min_size=4, max_size=4),
)
def test_property_vimshottari(moon: float, birth: datetime, path: list[int]) -> None:
    d = vimshottari.vimshottari_from_moon(moon, birth.replace(tzinfo=UTC))
    # One full cycle of 9 consecutive Mahas = exactly 120 years.
    nine = d.periods[:9]
    year_us = round(365.25 * 86_400_000_000)
    assert to_us(nine[-1].end) - to_us(nine[0].start) == 120 * year_us
    assert sum(vimshottari.YEARS[p.lord] for p in nine) == 120
    for a, b in pairwise(d.periods):
        assert a.end == b.start
    # Walk a random path down to Prana; each level tiles its parent exactly.
    parent = d.periods[path[0] % len(d.periods)]
    for idx in path:
        children = vimshottari.sub_periods(parent)
        assert_tiles(parent, children)
        parent = children[idx]


def test_deterministic() -> None:
    a = vimshottari.vimshottari(build_chart(LUCKNOW)).model_dump_json()
    assert a == vimshottari.vimshottari(build_chart(LUCKNOW)).model_dump_json()


# ---------------------------------------------------------------- Yogini


@pytest.mark.parametrize(
    ("nakshatra", "first"),
    [
        (1, "bhramari"),
        (5, "sankata"),
        (6, "mangala"),
        (7, "pingala"),
        (13, "sankata"),
        (27, "ulka"),
        (4, "siddha"),
    ],
)
def test_yogini_starting_yogini(nakshatra: int, first: str) -> None:
    moon = (nakshatra - 1) * 360 / 27 + 0.001
    assert yogini.yogini_from_moon(moon, BIRTH).periods[0].name == first


def test_yogini_cycle_is_36_years() -> None:
    assert yogini.CYCLE_YEARS == 36
    d = yogini.yogini_from_moon(0.0, BIRTH)
    eight = d.periods[:8]
    year_us = round(365.25 * 86_400_000_000)
    assert to_us(eight[-1].end) - to_us(eight[0].start) == 36 * year_us
    assert d.periods[0].lord == Planet.MARS  # Bhramari


def test_yogini_two_levels() -> None:
    d = yogini.yogini_from_moon(77.0, BIRTH)
    antars = yogini.sub_periods(d.periods[0])
    assert len(antars) == 8 and antars[0].name == d.periods[0].name
    assert_tiles(d.periods[0], antars)
    with pytest.raises(ValueError, match="2 levels"):
        yogini.sub_periods(antars[0])
    chain = yogini.current_periods(d, BIRTH + 3 * YEAR)
    assert [p.level for p in chain] == [1, 2]


@settings(max_examples=40, deadline=None)
@given(st.floats(min_value=0, max_value=359.9999, allow_nan=False))
def test_property_yogini_tiles(moon: float) -> None:
    d = yogini.yogini_from_moon(moon, BIRTH)
    for maha in d.periods[:8]:
        assert_tiles(maha, yogini.sub_periods(maha))


def test_chara_is_post_launch() -> None:
    with pytest.raises(NotImplementedError):
        chara.chara(build_chart(LUCKNOW))
