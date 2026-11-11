"""Pure learning-layer pieces (no database, no numpy needed): config,
training eligibility, shadow re-scoring, the live-state cache, importer
validation, and the guarantee that the API never imports ML libraries."""

from __future__ import annotations

import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from horoscope.config import load_config
from horoscope.periods import period_for
from horoscope.scoring import Subject, score_period
from learning.config import EVENT_TYPES, load_learning_config, training_eligible
from learning.importer import COLUMNS, parse
from learning.live import CLASSICAL_STATE, LearningState, StateCache
from learning.shadow import ShadowScorer, Weights, factor_group, prediction_kind, squash

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "tests" / "golden" / "training_import_template.csv"
TODAY = date(2026, 11, 11)


# ---------------------------------------------------------------- config


def test_config_covers_taxonomy() -> None:
    cfg = load_learning_config()
    mapped = {t for f in cfg.event_families.values() for t in f.types}
    assert mapped == set(EVENT_TYPES) - {"other"}
    assert cfg.family_of("other") is None
    assert cfg.family_of("engagement") == "marriage"
    assert not cfg.event_families["health"].surface
    assert cfg.rule_weights.prior_strength == 20
    assert cfg.rule_weights.bound == 0.30
    assert cfg.rule_weights.min_observations == 50


@pytest.mark.parametrize(
    ("rodden", "source", "acc", "has_time", "ok", "reason"),
    [
        ("AA", None, "exact", True, True, "rodden"),
        ("A", "family_memory", "approx_15min", True, True, "rodden"),
        (None, "birth_certificate", "exact", True, True, "documented_time"),
        (None, "hospital_record", "exact", True, True, "documented_time"),
        ("B", "family_memory", "approx_15min", True, False, "time_accuracy_too_low"),
        (None, "estimate", "approx_1hr", True, False, "time_accuracy_too_low"),
        ("DD", "birth_certificate", "exact", True, False, "rodden_low"),
        (None, None, "exact", True, False, "time_accuracy_too_low"),  # self-reported, off
        ("AA", None, "unknown", False, False, "no_birth_time"),
    ],
)
def test_training_eligibility(
    rodden: str | None, source: str | None, acc: str, has_time: bool, ok: bool, reason: str
) -> None:
    assert training_eligible(
        rodden_rating=rodden, birth_time_source=source, time_accuracy=acc, has_time=has_time
    ) == (ok, reason)


# ---------------------------------------------------------------- shadow scoring


def _period_score() -> object:
    return score_period(Subject.generic(5), period_for("weekly", date(2026, 11, 10)))


def test_identity_weights_reproduce_live_scores() -> None:
    cfg = load_config()
    ps = _period_score()
    scorer = ShadowScorer(Weights("m", cfg.factor_weight), cfg, {})
    for area in ps.areas.values():  # type: ignore[attr-defined]
        assert scorer.score("weekly", area.contributions) == area.score


def test_rescaling_matches_recomputation_with_tuned_config() -> None:
    """Re-scoring stored contributions = recomputing with the tuned config,
    i.e. learning changes weights only, never the astronomy."""
    cfg = load_config()
    tuned = {p: dict(fw) for p, fw in cfg.factor_weight.items()}
    tuned["weekly"]["transit_moon"] = round(cfg.factor_weight["weekly"]["transit_moon"] * 1.3, 6)
    tuned["weekly"]["events"] = round(cfg.factor_weight["weekly"]["events"] * 0.7, 6)
    w = Weights("m", tuned)
    period = period_for("weekly", date(2026, 11, 10))
    live = score_period(Subject.generic(5), period)
    again = score_period(Subject.generic(5), period, w.scoring_config(cfg))
    scorer = ShadowScorer(w, cfg, {})
    for a, r in live.areas.items():
        assert scorer.score("weekly", r.contributions) == again.areas[a].score
    assert live.events == again.events  # same sky
    assert live.best_day == again.best_day


def test_shadow_record_and_helpers() -> None:
    cfg = load_config()
    w = Weights("weights-x", cfg.factor_weight, {"yoga.gaja_kesari": 0.5})
    rec = ShadowScorer(w, cfg, {"yoga.gaja_kesari": 0.25}).record(
        "daily", {"rule.yoga.gaja_kesari": 0.2, "gochar.moon": 0.1}
    )
    # rule contribution doubles (0.5 / 0.25)
    assert rec["score"] == squash(0.5, cfg.scale)
    assert rec["model_version"] == "weights-x" and len(rec["weights_hash"]) == 16
    assert factor_group("gochar_lagna.sun") == "transit_lagna"
    assert factor_group("varshphal.gochar.sun") == "varshphal"
    assert prediction_kind(70, cfg.prediction_thresholds) == "positive"
    assert prediction_kind(50, cfg.prediction_thresholds) is None
    assert Weights.from_params("a", {"rule_weights": {"x": 1}}).rule_overrides()["x"].weight == 1.0


# ---------------------------------------------------------------- live state cache


def test_state_cache_falls_back_to_classical_and_caches() -> None:
    now = [0.0]
    cache = StateCache(ttl=30, clock=lambda: now[0])
    calls = []

    def broken() -> LearningState:
        calls.append(1)
        raise ConnectionError("db down")

    assert cache.get(broken) is CLASSICAL_STATE
    assert cache.get(broken) is CLASSICAL_STATE and len(calls) == 1  # cached
    now[0] = 31
    live = LearningState(True, Weights("m1", {}), None)
    assert cache.get(lambda: live).model_version == "m1"
    with cache.forced(CLASSICAL_STATE):
        assert cache.get(lambda: live).model_version == "none"
    cache.invalidate()
    assert cache.get(lambda: live) is live


# ---------------------------------------------------------------- importer validation


def test_template_is_valid() -> None:
    text = TEMPLATE.read_text(encoding="utf-8")
    assert text.splitlines()[0].split(",") == list(COLUMNS)
    plan = parse(text, TODAY)
    assert plan.errors == []
    assert set(plan.persons) == {"P0001", "P0002"}
    assert plan.persons["P0001"].eligible == (True, "rodden")
    assert plan.persons["P0002"].eligible == (False, "time_accuracy_too_low")
    assert [e.precision for e in plan.persons["P0002"].events] == ["year", "month"]


def _sheet(*rows: str) -> str:
    return ",".join(COLUMNS) + "\n" + "\n".join(rows) + "\n"


GOOD = "P0009,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,marriage,2015-02-02,day,yes,beta_user"


def test_row_errors_name_row_column_problem() -> None:
    bad = [
        "Asha Verma,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,marriage,2015-02-02,day,yes,beta_user",
        "P0010,1990-13-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,marriage,2015-02-02,day,yes,beta_user",
        "P0011,1990-01-01,25:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,marriage,2015-02-02,day,yes,beta_user",
        "P0012,1990-01-01,10:00,Pune,18.52,73.85,Mars/Base,hospital_record,,male,marriage,2015-02-02,day,yes,beta_user",
        "P0013,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,guess,,male,marriage,2015-02-02,day,yes,beta_user",
        "P0014,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,ZZ,male,marriage,2015-02-02,day,yes,beta_user",
        "P0015,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,wedding,2015-02-02,day,yes,beta_user",
        "P0016,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,marriage,2030-02-02,day,yes,beta_user",
        "P0017,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,marriage,1985-02-02,day,yes,beta_user",
        "P0018,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,marriage,2015/02,month,yes,beta_user",
        "P0019,1990-01-01,10:00,Pune,18.52,73.85,Asia/Kolkata,hospital_record,,male,marriage,2015-02-02,day,maybe,beta_user",
        "P0020,1990-01-01,10:00,Pune,18.52,,Asia/Kolkata,hospital_record,,male,marriage,2015-02-02,day,yes,beta_user",
    ]
    plan = parse(_sheet(GOOD, *bad), TODAY)
    got = {(e.row, e.column) for e in plan.errors}
    assert got == {
        (3, "person_ref"),
        (4, "date_of_birth"),
        (5, "time_of_birth"),
        (6, "tz"),
        (7, "time_accuracy"),
        (8, "rodden_rating"),
        (9, "event_type"),
        (10, "event_date"),
        (11, "event_date"),
        (12, "event_date"),
        (13, "consent_training"),
        (14, "lat"),
    }
    assert all(str(e).startswith(f"row {e.row}, column {e.column}: ") for e in plan.errors)
    assert set(plan.persons) == {"P0009"}  # only the clean person survives


def test_consent_duplicates_and_conflicts() -> None:
    no = GOOD.replace("P0009", "P0030").replace(",yes,", ",no,")
    dup = GOOD
    conflict = GOOD.replace("10:00", "11:00").replace("marriage", "promotion")
    plan = parse(_sheet(GOOD, dup, no, conflict), TODAY)
    assert plan.duplicate_rows == 1 and plan.rows_without_consent == 1
    assert [(e.row, e.column) for e in plan.errors] == [(5, "time_of_birth")]
    assert "P0009" not in plan.persons  # any invalid row drops the person
    assert [p.ref for p in plan.withdrawn()] == ["P0030"]


def test_missing_columns_and_place_resolution() -> None:
    plan = parse("person_ref,date_of_birth\nP1,1990-01-01\n", TODAY)
    assert {e.column for e in plan.errors} >= {"place", "event_type", "consent_training"}
    row = GOOD.replace("18.52,73.85,Asia/Kolkata", ",,")
    assert parse(_sheet(row), TODAY).errors[0].column == "place"
    resolved = parse(_sheet(row), TODAY, lambda name: (18.5, 73.9, "Asia/Kolkata"))
    assert resolved.errors == [] and resolved.persons["P0009"].lat == 18.5


def test_import_cli_dry_run_on_template() -> None:
    out = subprocess.run(
        [sys.executable, "scripts/import_training_data.py", str(TEMPLATE), "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert out.returncode == 0, out.stderr
    assert "training-eligible birth times (AA/A or documented): 1/2" in out.stdout
    assert "dry run: nothing written" in out.stdout


# ---------------------------------------------------------------- API stays lean


def test_api_never_imports_ml_libraries() -> None:
    """The API image has no ML extra: importing the app must not pull them in."""
    code = (
        "import sys; import api.main, api.learning_services, learning.live, learning.shadow;"
        "bad=[m for m in ('numpy','polars','sklearn','lightgbm','mlflow','pandas') if m in sys.modules];"
        "print(','.join(bad))"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True
    )
    assert out.stdout.strip() == ""
