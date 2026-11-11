"""Training pipeline, features, Model A, factor weights, Model B and the
promotion gate on synthetic data with a planted signal (and on null data).

Needs the ``ml`` extra; Model B tests also need LightGBM's OpenMP runtime
(libgomp on Linux, ``brew install libomp`` on macOS) and skip without it.
"""

from __future__ import annotations

import json
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

pl = pytest.importorskip("polars")
np = pytest.importorskip("numpy")

from learning import synthetic as syn  # noqa: E402
from learning.config import load_learning_config  # noqa: E402
from learning.evaluation import auc, bootstrap_auc_diff, precision_at_k  # noqa: E402
from learning.features import CATEGORICAL, build_features  # noqa: E402
from learning.models import factor_weights, rule_weights  # noqa: E402
from learning.pipeline import build_snapshot, load_snapshot, write_snapshot  # noqa: E402
from learning.retrain import cutoff_for, run  # noqa: E402
from rules.findings import default_library  # noqa: E402

AS_OF = date(2026, 11, 1)
FAMILY = "career_rise"


def _lightgbm() -> bool:
    try:
        import lightgbm  # noqa: F401
        import sklearn.linear_model  # noqa: F401
    except (ImportError, OSError):
        return False
    return True


needs_lgbm = pytest.mark.skipif(
    not _lightgbm(), reason="LightGBM (libomp) or scikit-learn runtime not available"
)


@pytest.fixture(scope="module")
def world() -> dict[str, Any]:
    cfg = load_learning_config()
    lib = default_library()
    charts = syn.people(300, 1)
    rid = syn.pick_rule(charts, FAMILY, lib, cfg)
    planted = syn.plant_events(charts, FAMILY, rid, AS_OF, base_rate=0.004, lift=6.0, seed=1)
    null = syn.plant_events(charts, FAMILY, rid, AS_OF, base_rate=0.004, lift=1.0, seed=1)
    return {"cfg": cfg, "lib": lib, "charts": charts, "rule": rid, "planted": planted, "null": null}


# ---------------------------------------------------------------- export


def _person(
    name: str,
    *,
    rodden: str | None = "AA",
    source: str | None = None,
    birth_time: str | None = "06:30:00",
    events: list[Any] | None = None,
    feedback: list[Any] | None = None,
) -> Any:
    profile = SimpleNamespace(
        name=name, birth_date="1985-04-10", birth_time=birth_time, tz_name="Asia/Kolkata",
        utc_offset_override=None, latitude=26.8467, longitude=80.9462, gender="female",
        time_accuracy="exact" if birth_time else "unknown", birth_time_source=source,
        rodden_rating=rodden, settings={"origin": "beta_user"}, place_name="Lucknow",
    )  # fmt: skip
    return SimpleNamespace(profile=profile, user=None, events=events or [], feedback=feedback or [])


def _ev(t: str, d: date, prec: str = "day") -> Any:
    return SimpleNamespace(type=t, event_date=d, date_precision=prec, source="user", verified=False)


def test_export_pseudonymises_validates_and_hashes(tmp_path: Path) -> None:
    pred = SimpleNamespace(
        period="weekly", life_area="career", kind="positive", window_start=date(2026, 1, 4),
        window_end=date(2026, 1, 10), score=70, contributions={"dasha.1.sun": 0.3},
        model_version="none", scoring_version="scoring-1",
    )  # fmt: skip
    people = [
        _person(
            "Asha Verma",
            events=[
                _ev("marriage", date(2012, 2, 1)),
                _ev("marriage", date(2012, 2, 1)),  # duplicate
                _ev("first_job", date(1980, 1, 1)),  # before birth
                _ev("relocation", date(2030, 1, 1)),  # after the snapshot
                _ev("job_change", date(2015, 1, 1), "year"),
                _ev("other", date(2016, 5, 1), "month"),
            ],
            feedback=[
                (pred, SimpleNamespace(outcome="happened")),
                (pred, SimpleNamespace(outcome="not_sure")),
            ],
        ),
        _person("Ravi", rodden="B", source="family_memory"),  # time not documented
        _person("Mina", rodden=None, source="hospital_record"),
        _person("Dev", birth_time=None),
    ]
    ids = iter(["aaaa", "bbbb", "cccc", "dddd"])
    snap = build_snapshot(people, AS_OF, new_id=lambda: next(ids))
    rep = snap.report
    assert snap.persons.height == 2
    assert rep["excluded"] == {"no_birth_time": 1, "time_accuracy_too_low": 1}
    assert rep["events"] == {
        "total": 6, "exported": 3, "duplicates_removed": 1, "impossible_dates_removed": 2,
        "year_precision_excluded_from_monthly_models": 1, "type_other_not_used": 1,
    }  # fmt: skip
    assert rep["feedback"]["exported"] == 1 and rep["feedback"]["not_sure_excluded"] == 1
    # pseudonymised: no names, district/grid-rounded place, birth time kept (UTC)
    text = json.dumps(snap.persons.to_dicts(), default=str) + json.dumps(snap.events.to_dicts(), default=str)  # fmt: skip
    for name in ("Asha", "Verma", "Lucknow", "Mina"):
        assert name not in text
    row = snap.persons.row(0, named=True)
    assert row["birth_utc"] == datetime(1985, 4, 10, 1, 0, tzinfo=UTC)
    assert (row["lat"], row["lng"]) != (26.8467, 80.9462)
    assert abs(row["lat"] - 26.8467) < 0.3 and abs(row["lng"] - 80.9462) < 0.3
    assert snap.events.filter(pl.col("precision") == "year")["monthly_ok"].to_list() == [False]
    # snapshot round trip with content hash; tampering is detected
    path = write_snapshot(snap, tmp_path)
    assert path.name == f"20261101-{snap.content_hash[:12]}"
    again = load_snapshot(path)
    assert again.content_hash == snap.content_hash and again.events.height == 3
    snap.persons.with_columns(pl.lit(0.0).alias("lat")).write_parquet(path / "persons.parquet")
    with pytest.raises(ValueError, match="content hash"):
        load_snapshot(path)


def test_training_ids_are_random_per_run() -> None:
    people = [_person("A"), _person("B")]
    a = build_snapshot(people, AS_OF)["training_id"] if False else build_snapshot(people, AS_OF)
    b = build_snapshot(people, AS_OF)
    assert set(a.persons["training_id"]).isdisjoint(set(b.persons["training_id"]))


# ---------------------------------------------------------------- features


def test_feature_rows(world: dict[str, Any]) -> None:
    charts = world["charts"][:3]
    ev = world["planted"].filter(pl.col("training_id").is_in([c.training_id for c in charts]))
    df = build_features(charts, ev, AS_OF)
    first = charts[0]
    rows = df.filter(pl.col("training_id") == first.training_id)
    months = (AS_OF.year * 12 + AS_OF.month - 1) - 1 - first.birth_month
    assert rows.height == months  # birth month + 1 .. month before the snapshot
    for col in ("maha_lord", "antar_lord", "pratyantar_lord", "maha_rules_h10", "jupiter_from_moon",
                "saturn_from_lagna", "rahu_sav", "ketu_bav", "mars_bav", "active_rules",
                "lagna_lord_strength", f"label_{FAMILY}", f"mask_{FAMILY}", "age", "gender"):  # fmt: skip
        assert col in df.columns
    assert set(df["ketu_bav"].unique()) == {-1}  # nodes have no BAV
    assert (
        df[f"label_{FAMILY}"].sum()
        == ev.select(
            pl.struct(pl.col("training_id"), pl.col("event_date").dt.strftime("%Y-%m"))
        ).n_unique()
    )
    assert "age" not in CATEGORICAL and "gender" not in CATEGORICAL


# ---------------------------------------------------------------- metrics


def _pairwise_auc(y: Any, s: Any) -> float:
    pos, neg = s[y == 1], s[y == 0]
    wins = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(wins / (len(pos) * len(neg)))


def test_metrics_and_bootstrap() -> None:
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 500).astype(float)
    s = np.round(y * 0.8 + rng.normal(0, 1, 500), 1)  # with ties
    assert auc(y, s) == pytest.approx(_pairwise_auc(y, s))
    assert precision_at_k(np.array([1.0, 0, 1, 0]), np.array([0.9, 0.8, 0.7, 0.1]), 2) == 0.5
    person = np.arange(500) // 5
    same = bootstrap_auc_diff(y, s, s, person, name="x", n=200, seed=1, confidence=0.95)
    assert same.diff == 0 and not same.beats
    noise = rng.normal(0, 1, 500)
    better = bootstrap_auc_diff(y, s, noise, person, name="x", n=200, seed=1, confidence=0.95)
    assert better.beats and better.ci_low > 0


# ---------------------------------------------------------------- Model A


def test_model_a_recovers_planted_rule(world: dict[str, Any]) -> None:
    cut = cutoff_for(AS_OF, 3)
    res = rule_weights.fit(world["charts"], world["planted"], cut, world["lib"], world["cfg"])
    rid, base = world["rule"], world["lib"].by_id()[world["rule"]].spec.base_weight
    assert res.weights[rid] == pytest.approx(min(1.0, base * 1.3))  # up to the +30% bound
    top = max(m["change"] / m["base"] for m in res.moves)
    planted = next(m for m in res.moves if m["rule_id"] == rid)
    assert planted["change"] / planted["base"] == pytest.approx(
        top
    )  # the largest increase (ties: rules
    # sharing the planted rule's dasha planets share its activation windows)
    for m in res.moves:  # every learned weight within +/-30% of base
        assert m["base"] * 0.7 - 1e-9 <= m["weight"] <= min(1.0, m["base"] * 1.3) + 1e-9
        assert m["observations"] >= 50


def test_model_a_null_data_moves_little(world: dict[str, Any]) -> None:
    cut = cutoff_for(AS_OF, 3)
    res = rule_weights.fit(world["charts"], world["null"], cut, world["lib"], world["cfg"])
    base = world["lib"].by_id()[world["rule"]].spec.base_weight
    assert res.weights.get(world["rule"], base) < base * 1.2


def test_model_a_literal_mode_floors_every_weight(world: dict[str, Any]) -> None:
    """Why lift mode is the default (ADR 0008 §5): read literally, the
    posterior mean of a ~10-30% hit rate pins every weight to -30%."""
    cfg = world["cfg"]
    literal = cfg.model_copy(
        update={
            "rule_weights": cfg.rule_weights.model_copy(update={"calibrate_to_base_rate": False})
        }
    )
    res = rule_weights.fit(
        world["charts"], world["planted"], cutoff_for(AS_OF, 3), world["lib"], literal
    )
    assert res.moves and all(m["change"] < 0 for m in res.moves)


def test_model_a_needs_minimum_observations(world: dict[str, Any]) -> None:
    few = world["charts"][:20]
    res = rule_weights.fit(few, world["planted"], cutoff_for(AS_OF, 3), world["lib"], world["cfg"])
    for (rid, fam), st in res.stats.items():
        if st.n < 50:
            assert (rid, fam) not in res.per_family


# ---------------------------------------------------------------- factor weights


def test_factor_weights_follow_check_ins() -> None:
    from horoscope.config import load_config

    classical = load_config()
    fb = syn.plant_feedback(600, 3, signal="dasha", strength=6.0)
    fw = factor_weights.fit(fb, classical)
    weekly, base = fw.factor_weight["weekly"], classical.factor_weight["weekly"]
    assert weekly["dasha"] > base["dasha"]
    assert weekly["transit_moon"] < base["transit_moon"]
    for f, w in weekly.items():
        assert base[f] * 0.7 - 1e-9 <= w <= base[f] * 1.3 + 1e-9
    assert fw.factor_weight["daily"] == classical.factor_weight["daily"]  # no daily data
    few = factor_weights.fit(fb.head(10), classical)
    assert not few.changed  # below 50 observations nothing applies


# ---------------------------------------------------------------- Model B and the gate


@needs_lgbm
def test_timing_model_beats_baselines_on_planted_signal(world: dict[str, Any]) -> None:
    snap = syn.snapshot(world["charts"], world["planted"], AS_OF)
    res = run(snap, charts=world["charts"])
    fam = next(t for t in res.timing if t.family == FAMILY)
    assert fam.status == "ok", fam.metrics
    assert fam.beats_both, [c.as_dict() for c in fam.comparisons]
    m = fam.metrics
    assert 0 <= m["brier"] < 0.05 and m["calibration"] and 0 <= m["precision_at_k"] <= 1
    assert res.timing_promotable and res.recommendation == "promote"
    # deterministic: same snapshot, same report
    again = run(snap, charts=world["charts"])
    assert json.dumps(again.report, sort_keys=True, default=str) == json.dumps(
        res.report, sort_keys=True, default=str
    )


@needs_lgbm
def test_null_data_is_not_promotable(world: dict[str, Any]) -> None:
    res = run(syn.snapshot(world["charts"], world["null"], AS_OF), charts=world["charts"])
    assert not res.timing_promotable
    assert not res.weights_promotable
    assert res.recommendation in ("keep_shadow", "insufficient_data")


def test_report_without_timing(world: dict[str, Any]) -> None:
    res = run(syn.snapshot(world["charts"], world["planted"], AS_OF), charts=world["charts"],
              with_timing=False)  # fmt: skip
    rep = res.report
    for key in ("data_volume", "data_quality", "metrics", "baselines", "rule_weights",
                "factor_weights", "timing", "recommendation", "promotable"):  # fmt: skip
        assert key in rep
    assert rep["rule_weights"]["top_moves"][0]["change"] != 0
    ev = rep["rule_weights"]["evaluation"][FAMILY]
    assert ev["status"] == "ok" and {c["baseline"] for c in ev["comparisons"]} == {
        "unweighted_rules", "age_gender",
    }  # fmt: skip
