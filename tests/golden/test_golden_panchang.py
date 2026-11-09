"""Golden panchang: times within 2 minutes of the reference, names exact."""

from datetime import date, datetime, timedelta

import pytest

from engine.models import Ayanamsa, Panchang, PanchangSettings, PanchangSpan
from engine.panchang import panchang
from tests.golden.schema import PanchangCase, load_panchang_cases

TOLERANCE = timedelta(minutes=2)
CASES = load_panchang_cases()


def _id(c: PanchangCase) -> str:
    return f"SELF-GENERATED:{c.id}" if c.self_generated else f"REFERENCE:{c.id}"


def _compute(case: PanchangCase) -> Panchang:
    i = case.input
    return panchang(
        date.fromisoformat(i.date),
        i.lat,
        i.lng,
        i.tz,
        PanchangSettings(ayanamsa=Ayanamsa(i.ayanamsa), sunrise=i.sunrise_definition),
    )


@pytest.mark.golden
@pytest.mark.parametrize("case", CASES, ids=[_id(c) for c in CASES])
def test_golden_panchang(case: PanchangCase) -> None:
    p = _compute(case)
    exp = case.expected
    tol = max(TOLERANCE, timedelta(seconds=exp.precision_seconds))
    failures: list[str] = []

    def near(label: str, got: datetime, want: datetime | None) -> None:
        if want is not None and abs(got - want) > tol:
            failures.append(f"{label}: {got.isoformat()} vs reference {want.isoformat()}")

    near("sunrise", p.sunrise, exp.sunrise)
    near("sunset", p.sunset, exp.sunset)
    near("rahu_kaal start", p.rahu_kaal.start, exp.rahu_kaal_start)
    near("rahu_kaal end", p.rahu_kaal.end, exp.rahu_kaal_end)
    first: dict[str, PanchangSpan] = {
        "tithi": p.tithis[0],
        "nakshatra": p.nakshatras[0],
        "yoga": p.yogas[0],
        "karana": p.karanas[0],
    }
    for name, span in first.items():
        want = getattr(exp, name)
        if want is None:
            continue
        if want.number is not None and span.number != want.number:
            failures.append(f"{name}: {span.key} (#{span.number}) vs reference #{want.number}")
        if want.key is not None and span.key != f"karana.{want.key}":
            failures.append(f"{name}: {span.key} vs reference {want.key}")
        near(f"{name} end", span.end, want.end)
    assert not failures, f"{case.id} ({case.source}):\n  " + "\n  ".join(failures)
