"""Every rule has at least one real chart that triggers it and one that does not.

The pool is 3,000 real charts with deterministic pseudo-random births
(1900-2100, latitudes -50..55). Each rule records its first triggering and
first non-triggering chart, so a failure names concrete inputs.
"""

import random
from datetime import date, time, timedelta

import pytest

from engine.chart import build_chart
from engine.models import BirthInput
from rules.context import Context
from rules.dsl import load_library
from rules.models import RuleSettings

LIB = load_library()
POOL_SIZE = 3000


def _pool() -> list[BirthInput]:
    rng = random.Random(20261110)  # fixed seed: deterministic test
    out = []
    for _ in range(POOL_SIZE):
        d = date(1900, 1, 1) + timedelta(days=rng.randrange(0, 200 * 365))
        out.append(
            BirthInput(
                local_date=d,
                local_time=time(rng.randrange(24), rng.randrange(60)),
                tz_name="UTC",
                latitude=rng.uniform(-50, 55),
                longitude=rng.uniform(-180, 180),
            )
        )
    return out


def _witnesses() -> dict[str, tuple[BirthInput | None, BirthInput | None]]:
    found: dict[str, list[BirthInput | None]] = {r.spec.id: [None, None] for r in LIB.rules}
    for birth in _pool():
        ctx = Context(build_chart(birth), RuleSettings())
        for r in LIB.rules:
            slot = 0 if r.condition.evaluate(ctx).ok else 1
            if found[r.spec.id][slot] is None:
                found[r.spec.id][slot] = birth
        if all(a and b for a, b in found.values()):
            break
    return {k: (v[0], v[1]) for k, v in found.items()}


WITNESSES = _witnesses()


def test_library_size() -> None:
    families = [r.spec.family for r in LIB.rules]
    assert families.count("lordship") == 144
    assert families.count("placement") == 108
    assert sum(r.spec.id.startswith("dosha.kaal_sarp.") for r in LIB.rules) == 12
    assert 300 <= len(LIB.rules) <= 330


@pytest.mark.parametrize("rule_id", sorted(WITNESSES))
def test_rule_has_positive_and_negative_chart(rule_id: str) -> None:
    yes, no = WITNESSES[rule_id]
    assert yes is not None, f"{rule_id}: no chart in the pool triggers it"
    assert no is not None, f"{rule_id}: every chart in the pool triggers it"
