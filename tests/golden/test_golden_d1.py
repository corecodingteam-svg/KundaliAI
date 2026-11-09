"""Golden D1 charts: planets within 1", Lagna within 1', nakshatra/pada exact.

Tolerance is widened only when the reference itself is coarser (e.g. a value
given to whole arc-minutes is checked to 60").
"""

from datetime import date, time, timedelta

import pytest

from engine.chart import angular_distance, build_chart
from engine.models import Ayanamsa, BirthInput, Chart, ChartSettings, NodeType
from tests.golden.schema import GoldenCase, load_cases

PLANET_TOL_ARCSEC = 1.0
LAGNA_TOL_ARCSEC = 60.0

CASES = load_cases()


def _case_id(c: GoldenCase) -> str:
    return f"SELF-GENERATED:{c.id}" if c.self_generated else f"REFERENCE:{c.id}"


def _offset(text: str | None) -> timedelta | None:
    if not text:
        return None
    sign = -1 if text[0] == "-" else 1
    parts = [int(x) for x in text[1:].split(":")] + [0]
    return sign * timedelta(hours=parts[0], minutes=parts[1], seconds=parts[2])


def chart_for(case: GoldenCase) -> Chart:
    i = case.input
    birth = BirthInput(
        local_date=date.fromisoformat(i.date),
        local_time=time.fromisoformat(i.time),
        tz_name=i.tz,
        latitude=i.lat,
        longitude=i.lng,
        manual_utc_offset=_offset(i.utc_offset),
    )
    return build_chart(
        birth, ChartSettings(ayanamsa=Ayanamsa(i.ayanamsa), node_type=NodeType(i.node_type))
    )


def test_golden_file_present() -> None:
    assert CASES, "tests/golden/charts_d1.json has no cases"


@pytest.mark.golden
@pytest.mark.parametrize("case", CASES, ids=[_case_id(c) for c in CASES])
def test_golden_d1(case: GoldenCase) -> None:
    chart = chart_for(case)
    failures: list[str] = []
    for body, exp in case.expected.items():
        got = chart.lagna if body == "lagna" else chart.planet(body)  # type: ignore[arg-type]
        base_tol = LAGNA_TOL_ARCSEC if body == "lagna" else PLANET_TOL_ARCSEC
        tol = max(base_tol, exp.precision_arcsec)
        diff = angular_distance(got.longitude, exp.longitude) * 3600
        if diff > tol:
            failures.append(f'{body}: longitude off by {diff:.2f}" (tolerance {tol:g}")')
        if got.sign != exp.sign:
            failures.append(f"{body}: sign {got.sign} != {exp.sign}")
        if exp.nakshatra is not None and got.nakshatra != exp.nakshatra:
            failures.append(f"{body}: nakshatra {got.nakshatra} != {exp.nakshatra}")
        if exp.pada is not None and got.pada != exp.pada:
            failures.append(f"{body}: pada {got.pada} != {exp.pada}")
    assert not failures, f"{case.id} ({case.source}):\n  " + "\n  ".join(failures)
