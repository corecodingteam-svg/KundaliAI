"""Golden charts: D1 (planets within 1", Lagna within 1', nakshatra/pada exact),
varga signs (exact) and Vimshottari Maha/Antar start dates (within 1 minute).

Tolerance is widened only when the reference itself is coarser (e.g. a value
given to whole arc-minutes is checked to 60").
"""

from datetime import date, time, timedelta

import pytest

from engine.chart import angular_distance, build_chart
from engine.dasha.vimshottari import sub_periods, vimshottari
from engine.models import Ayanamsa, BirthInput, Chart, ChartSettings, DashaSettings, NodeType
from engine.strength.ashtakavarga import ashtakavarga
from engine.vargas import varga_sign
from tests.golden.schema import GoldenCase, GoldenInput, load_cases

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
    return chart_for_input(case.input)


def chart_for_input(i: GoldenInput) -> Chart:
    """D1 chart for a golden birth input."""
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


# ---------------------------------------------------------------- vargas & dashas

VARGA_CASES = [c for c in CASES if any(b.vargas for b in c.expected.values())]
DASHA_CASES = [c for c in CASES if c.dashas]
DASHA_TOL_SECONDS = 60.0


@pytest.mark.golden
@pytest.mark.parametrize("case", VARGA_CASES, ids=[_case_id(c) for c in VARGA_CASES])
def test_golden_vargas(case: GoldenCase) -> None:
    chart = chart_for(case)
    failures: list[str] = []
    for body, exp in case.expected.items():
        lon = chart.lagna.longitude if body == "lagna" else chart.planet(body).longitude  # type: ignore[arg-type]
        for division, sign in sorted(exp.vargas.items()):
            got = varga_sign(lon, division)
            if got != sign:
                failures.append(f"{body} D{division}: sign {got} != {sign}")
    assert not failures, f"{case.id} ({case.source}):\n  " + "\n  ".join(failures)


@pytest.mark.golden
@pytest.mark.parametrize("case", DASHA_CASES, ids=[_case_id(c) for c in DASHA_CASES])
def test_golden_vimshottari(case: GoldenCase) -> None:
    dasha = vimshottari(chart_for(case), DashaSettings(year_days=case.dasha_year_days))
    failures: list[str] = []
    for exp in case.dashas:
        if exp.level == "maha":
            candidates = [p for p in dasha.periods if p.name == exp.maha]
        else:
            candidates = [
                a
                for m in dasha.periods
                if m.name == exp.maha
                for a in sub_periods(m)
                if a.name == exp.antar
            ]
        label = f"{exp.maha}/{exp.antar}" if exp.antar else exp.maha
        if not candidates:
            failures.append(f"{exp.level} {label}: not found")
            continue
        nearest = min(candidates, key=lambda p: abs((p.start - exp.start).total_seconds()))
        diff = abs((nearest.start - exp.start).total_seconds())
        tol = max(DASHA_TOL_SECONDS, exp.precision_seconds)
        if diff > tol:
            failures.append(f"{exp.level} {label}: start off by {diff:.0f}s (tolerance {tol:g}s)")
    assert not failures, f"{case.id} ({case.source}):\n  " + "\n  ".join(failures)


AV_CASES = [c for c in CASES if c.ashtakavarga]


@pytest.mark.golden
@pytest.mark.parametrize("case", AV_CASES, ids=[_case_id(c) for c in AV_CASES])
def test_golden_ashtakavarga(case: GoldenCase) -> None:
    av = ashtakavarga(chart_for(case))
    got = {p.value: list(v) for p, v in av.bhinnashtakavarga.items()} | {
        "sav": list(av.sarvashtakavarga)
    }
    failures = [
        f"{k}: {got[k]} vs reference {v}" for k, v in case.ashtakavarga.items() if got[k] != v
    ]
    assert not failures, f"{case.id} ({case.source}):\n  " + "\n  ".join(failures)
