"""Property tests (hypothesis) over the whole 1800-2399 ephemeris range."""

from datetime import datetime

from hypothesis import given, settings
from hypothesis import strategies as st

from engine.chart import build_chart, nakshatra_pada, sign_of
from engine.models import Ayanamsa, BirthInput, ChartSettings, HouseSystem, NodeType, Planet

births = st.builds(
    lambda dt, lat, lng: BirthInput(
        local_date=dt.date(),
        local_time=dt.time().replace(microsecond=0),
        tz_name="UTC",
        latitude=lat,
        longitude=lng,
    ),
    st.datetimes(min_value=datetime(1800, 1, 2), max_value=datetime(2399, 12, 1)),  # noqa: DTZ001
    st.floats(min_value=-66.0, max_value=66.0),
    st.floats(min_value=-180.0, max_value=180.0),
)
chart_settings = st.builds(
    ChartSettings,
    ayanamsa=st.sampled_from(list(Ayanamsa)),
    house_system=st.sampled_from(list(HouseSystem)),
    node_type=st.sampled_from(list(NodeType)),
)


@settings(max_examples=150, deadline=None)
@given(births, chart_settings)
def test_chart_invariants(birth: BirthInput, s: ChartSettings) -> None:
    c = build_chart(birth, s)
    for body in (c.lagna, *c.planets):
        assert 0.0 <= body.longitude < 360.0
        assert sign_of(body.longitude) == body.sign
        assert 0.0 <= body.degree_in_sign < 30.0
        assert nakshatra_pada(body.longitude) == (body.nakshatra, body.pada)
        assert 1 <= body.house <= 12
    rahu, ketu = c.planet(Planet.RAHU), c.planet(Planet.KETU)
    assert ketu.longitude == (rahu.longitude + 180.0) % 360.0
    assert ketu.latitude == -rahu.latitude
    assert all(0.0 <= h.start < 360.0 and 0.0 <= h.madhya < 360.0 for h in c.houses)
    assert sum(len(h.occupants) for h in c.houses) == len(c.planets)


@settings(max_examples=40, deadline=None)
@given(births, chart_settings)
def test_same_input_same_output(birth: BirthInput, s: ChartSettings) -> None:
    assert build_chart(birth, s).model_dump_json() == build_chart(birth, s).model_dump_json()
