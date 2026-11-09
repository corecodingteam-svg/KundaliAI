"""Golden Guna Milan: total and per-koota scores match the reference exactly."""

import pytest

from engine.matching import match
from tests.golden.schema import MatchingCase, load_matching_cases
from tests.golden.test_golden_d1 import chart_for_input

CASES = load_matching_cases()


def _id(c: MatchingCase) -> str:
    return f"SELF-GENERATED:{c.id}" if c.self_generated else f"REFERENCE:{c.id}"


@pytest.mark.golden
@pytest.mark.parametrize("case", CASES, ids=[_id(c) for c in CASES])
def test_golden_matching(case: MatchingCase) -> None:
    result = match(chart_for_input(case.bride), chart_for_input(case.groom))
    got: dict[str, float] = {k.koota: k.points for k in result.kootas}
    exp = case.expected
    failures = [
        f"{name}: {got[name]} vs reference {points}"
        for name, points in exp.kootas.items()
        if got[name] != points
    ]
    if exp.total is not None and result.total != exp.total:
        failures.append(f"total: {result.total} vs reference {exp.total}")
    if exp.bride_manglik is not None and result.bride_manglik.manglik != exp.bride_manglik:
        failures.append(f"bride manglik: {result.bride_manglik.manglik} vs {exp.bride_manglik}")
    if exp.groom_manglik is not None and result.groom_manglik.manglik != exp.groom_manglik:
        failures.append(f"groom manglik: {result.groom_manglik.manglik} vs {exp.groom_manglik}")
    assert not failures, f"{case.id} ({case.source}):\n  " + "\n  ".join(failures)


def test_matching_reference_count_is_reported() -> None:
    """No independent matching references yet; this documents the gap."""
    assert all(not c.self_generated for c in CASES)
