"""Ashtakavarga: BPHS bindu tables, fixed totals, SAV = 337 for every chart."""

from datetime import date, datetime, time

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from engine.chart import build_chart, placement
from engine.constants import SEVEN_PLANETS
from engine.models import BirthInput, Chart, Planet
from engine.strength.ashtakavarga import (
    BINDU_HOUSES,
    ROW_TOTALS,
    ashtakavarga,
    bhinnashtakavarga,
    transit_bindus,
)
from engine.strength.shadbala import bhava_bala, shadbala

LUCKNOW = BirthInput(
    local_date=date(1990, 5, 15),
    local_time=time(10, 30),
    tz_name="Asia/Kolkata",
    latitude=26.8467,
    longitude=80.9462,
)


def all_in(chart: Chart, sign: int) -> Chart:
    """The same chart with every planet and the Lagna moved to one sign."""
    lon = (sign - 1) * 30 + 10.0
    planets = tuple(
        pp.model_copy(update=placement(lon, pp.house).model_dump()) for pp in chart.planets
    )
    return chart.model_copy(update={"planets": planets, "lagna": placement(lon, 1)})


def test_table_row_totals() -> None:
    for planet, rows in BINDU_HOUSES.items():
        assert sum(len(h) for h in rows.values()) == ROW_TOTALS[planet]
        assert len(rows) == 8
    assert sum(ROW_TOTALS.values()) == 337


def test_hand_checked_all_contributors_in_aries() -> None:
    """With every contributor in Aries, the Sun's bindu in sign h is the number
    of contributors whose list contains house h (worked by hand from BPHS):
    house 1 -> Sun, Mars, Saturn = 3; house 11 -> all but Venus = 7;
    house 12 -> Mercury, Venus, Lagna = 3; house 7 -> Sun, Mars, Venus, Saturn = 4."""
    chart = all_in(build_chart(LUCKNOW), 1)
    sun = bhinnashtakavarga(chart, Planet.SUN)
    assert (sun[0], sun[10], sun[11], sun[6]) == (3, 7, 3, 4)
    # Jupiter's 11th house appears in every list except Saturn's (3, 5, 6, 12).
    assert bhinnashtakavarga(chart, Planet.JUPITER)[10] == 7


def test_rotation_invariance() -> None:
    """Moving every contributor by k signs rotates every BAV by k."""
    base = build_chart(LUCKNOW)
    a = bhinnashtakavarga(all_in(base, 1), Planet.MOON)
    b = bhinnashtakavarga(all_in(base, 4), Planet.MOON)
    assert b == a[-3:] + a[:-3]


def test_transit_bindus() -> None:
    chart = build_chart(LUCKNOW)
    av = ashtakavarga(chart)
    assert transit_bindus(chart, Planet.SATURN, 12) == av.bhinnashtakavarga[Planet.SATURN][11]
    with pytest.raises(ValueError, match="no Bhinnashtakavarga"):
        transit_bindus(chart, Planet.RAHU, 1)
    with pytest.raises(ValueError, match="1-12"):
        transit_bindus(chart, Planet.SUN, 13)


@settings(max_examples=60, deadline=None)
@given(
    st.datetimes(min_value=datetime(1800, 1, 2), max_value=datetime(2399, 12, 1)),  # noqa: DTZ001
    st.floats(min_value=-60, max_value=60),
    st.floats(min_value=-180, max_value=180),
)
def test_property_sav_is_337(dt: datetime, lat: float, lng: float) -> None:
    chart = build_chart(
        BirthInput(
            local_date=dt.date(),
            local_time=dt.time().replace(microsecond=0),
            tz_name="UTC",
            latitude=lat,
            longitude=lng,
        )
    )
    av = ashtakavarga(chart)
    assert av.total == sum(av.sarvashtakavarga) == 337
    for p in SEVEN_PLANETS:
        row = av.bhinnashtakavarga[p]
        assert sum(row) == ROW_TOTALS[p] and all(0 <= b <= 8 for b in row)


def test_shadbala_is_post_launch() -> None:
    chart = build_chart(LUCKNOW)
    with pytest.raises(NotImplementedError):
        shadbala(chart)
    with pytest.raises(NotImplementedError):
        bhava_bala(chart)
