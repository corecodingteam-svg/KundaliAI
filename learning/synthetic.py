"""Synthetic training data with a planted signal (tests, demos and the
acceptance check that the pipeline recovers a known effect).

People get random births (1955-1995, places in India). Events of one family
are drawn month by month with a small base rate inside the family's age
range, multiplied by ``lift`` during the Antar-level activation windows of
one planted rule. With ``lift = 1`` the data carries no astrological signal
(the null case: nothing should be promotable).
"""

from __future__ import annotations

import json
import random
from collections import Counter
from datetime import UTC, date, datetime, timedelta

import polars as pl

from learning.config import LearningConfig, load_learning_config
from learning.features import PersonChart, month_index, month_start, person_chart
from learning.pipeline import EVENT_SCHEMA, FEEDBACK_SCHEMA, PERSON_SCHEMA, Snapshot, content_hash


def people(n: int, seed: int) -> list[PersonChart]:
    rng = random.Random(seed)  # noqa: S311 (seeded test data)
    out = []
    for i in range(n):
        born = datetime(1955, 1, 1, tzinfo=UTC) + timedelta(
            minutes=rng.randrange(0, 40 * 365 * 24 * 60)
        )
        out.append(
            person_chart(
                f"s{seed}-{i:05d}",
                born,
                round(rng.uniform(10, 30), 4),
                round(rng.uniform(72, 88), 4),
                rng.choice(["male", "female"]),
            )
        )
    return out


def pick_rule(charts: list[PersonChart], family: str, library: object, cfg: LearningConfig) -> str:
    """Most common rule (with Antar windows) bearing on the family's areas."""
    areas = set(cfg.event_families[family].life_areas)
    ok = {r.spec.id for r in library.rules if set(r.spec.life_areas) & areas}  # type: ignore[attr-defined]
    c: Counter[str] = Counter(
        rid
        for pc in charts
        for rid, ws in pc.windows.items()
        if rid in ok and any(lvl == "antar" for *_, lvl in ws)
    )
    return sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def plant_events(
    charts: list[PersonChart],
    family: str,
    rule_id: str | None,
    as_of: date,
    *,
    base_rate: float,
    lift: float,
    seed: int,
    cfg: LearningConfig | None = None,
) -> pl.DataFrame:
    cfg = cfg or load_learning_config()
    fam = cfg.event_families[family]
    rng = random.Random(seed + 1)  # noqa: S311 (seeded test data)
    etype = fam.types[0]
    rows = []
    for pc in charts:
        windows = [(a, b) for a, b, lvl in pc.windows.get(rule_id or "", []) if lvl == "antar"]
        for idx in range(pc.birth_month + 1, month_index(as_of)):
            age = (idx - pc.birth_month) / 12
            if not fam.min_age <= age <= fam.max_age:
                continue
            p = base_rate * (lift if any(a <= idx <= b for a, b in windows) else 1.0)
            if rng.random() < p:
                rows.append(
                    {
                        "training_id": pc.training_id,
                        "event_type": etype,
                        "family": family,
                        "event_date": month_start(idx) + timedelta(days=rng.randrange(0, 28)),
                        "precision": "day",
                        "source": "import",
                        "verified": False,
                        "monthly_ok": True,
                    }
                )
    return pl.DataFrame(rows, schema=EVENT_SCHEMA)


def plant_feedback(
    n: int, seed: int, *, signal: str = "dasha", strength: float = 3.0, ids: list[str] | None = None,
    start: date = date(2025, 1, 1),
) -> pl.DataFrame:  # fmt: skip
    """Weekly check-ins whose outcome follows the ``signal`` factor's push."""
    import math

    rng = random.Random(seed + 2)  # noqa: S311 (seeded test data)
    groups = ["gochar", "dasha", "bindus", "event"]
    rows = []
    for i in range(n):
        c = {f"{g}.x": round(rng.uniform(-0.6, 0.6), 4) for g in groups}
        raw = sum(c.values())
        kind = "positive" if raw >= 0 else "caution"
        d = 1 if kind == "positive" else -1
        p = 1 / (1 + math.exp(-strength * d * c[f"{signal}.x"]))
        ws = start + timedelta(days=7 * (i % 80))
        rows.append(
            {
                "training_id": (ids or ["x"])[i % len(ids or ["x"])],
                "period": "weekly",
                "area": "career",
                "kind": kind,
                "window_start": ws,
                "window_end": ws + timedelta(days=6),
                "score": round(50 + 50 * math.tanh(raw)),
                "contributions": json.dumps(c, sort_keys=True),
                "outcome": "happened" if rng.random() < p else "did_not_happen",
                "model_version": "none",
                "scoring_version": "scoring-1",
            }
        )
    return pl.DataFrame(rows, schema=FEEDBACK_SCHEMA)


def snapshot(
    charts: list[PersonChart],
    events: pl.DataFrame,
    as_of: date,
    feedback: pl.DataFrame | None = None,
) -> Snapshot:
    persons = pl.DataFrame(
        [
            {
                "training_id": pc.training_id,
                "birth_utc": pc.birth,
                "lat": pc.chart.birth.latitude,
                "lng": pc.chart.birth.longitude,
                "place_rounding": "synthetic",
                "gender": pc.gender,
                "time_accuracy": "exact",
                "time_source": "birth_certificate",
                "rodden_rating": "AA",
                "eligibility": "rodden",
                "origin": "synthetic",
            }
            for pc in charts
        ],
        schema=PERSON_SCHEMA,
    )
    fb = feedback if feedback is not None else pl.DataFrame([], schema=FEEDBACK_SCHEMA)
    snap = Snapshot(persons=persons, events=events, feedback=fb, as_of=as_of)
    snap.content_hash = content_hash(persons, events, fb)
    snap.report = {"synthetic": True, "people": persons.height}
    return snap
