"""Weekly retraining (Celery: workers.tasks.weekly_retrain) and its report.

1. fresh export (learning.pipeline) -> snapshot with content hash
2. monthly features (learning.features) from the snapshot only
3. time-based split: months from ``as_of - test_years`` are held out
4. Model A rule weights + horoscope factor weights (from check-ins) and
   Model B event timing (LightGBM)
5. held-out comparison with both baselines (person bootstrap 95% CI)
6. MLflow run, model registry rows (status ``shadow``), shadow scores for
   stored predictions, report (JSON in training_runs + Markdown file)

Promotion is never automatic: an admin promotes a promotable model and
switches ``learning.live`` on.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import polars as pl

from horoscope.config import ScoringConfig, load_config
from learning.config import LearningConfig, load_learning_config
from learning.evaluation import Comparison, auc, bootstrap_auc_diff
from learning.features import PersonChart, build_features, charts_from_snapshot
from learning.live import TIMING_MODEL, WEIGHTS_MODEL
from learning.models import factor_weights, rule_weights, timing
from learning.models.baselines import (
    base_rate_model,
    base_rate_predict,
    rule_scores,
    rule_table,
)
from learning.pipeline import Snapshot
from learning.registry import flat_metrics, log_run, model_id
from learning.shadow import ShadowScorer, Weights, squash

logger = logging.getLogger(__name__)


@dataclass
class RetrainResult:
    as_of: date
    cutoff: date
    snapshot_hash: str
    rules: rule_weights.RuleWeights
    factors: factor_weights.FactorWeights
    rule_eval: dict[str, dict[str, Any]]
    factor_eval: dict[str, Any]
    timing: list[timing.FamilyResult]
    weights_promotable: bool
    timing_promotable: bool
    recommendation: str
    data_volume: dict[str, int]
    report: dict[str, Any] = field(default_factory=dict)

    @property
    def weights_params(self) -> dict[str, Any]:
        return {"factor_weight": self.factors.factor_weight, "rule_weights": self.rules.weights}


def cutoff_for(as_of: date, years: int) -> date:
    return date(as_of.year - years, as_of.month, 1)


def _compare(
    y: np.ndarray, model: np.ndarray, bases: dict[str, np.ndarray], person: np.ndarray,
    cfg: LearningConfig,
) -> list[Comparison]:  # fmt: skip
    ev = cfg.evaluation
    return [
        bootstrap_auc_diff(y, model, b, person, name=name, n=ev.bootstrap, seed=ev.seed,
                           confidence=ev.confidence)
        for name, b in bases.items()
    ]  # fmt: skip


def evaluate_rule_weights(
    features: pl.DataFrame,
    cutoff: date,
    table: pl.DataFrame,
    weights: dict[str, float],
    cfg: LearningConfig,
) -> dict[str, dict[str, Any]]:
    """Held-out AUC of the learned-weight rule score per family vs the
    unweighted-rules and age/gender baselines (and the classical score)."""
    out: dict[str, dict[str, Any]] = {}
    for fam in cfg.event_families:
        train, test = timing.split(features, cutoff, fam)
        train, test = train.sort("row_id"), test.sort("row_id")
        label = f"label_{fam}"
        pos = int(test[label].sum()) if test.height else 0
        if test.height == 0 or pos < cfg.timing.min_positive_test or train.height == 0:
            out[fam] = {"status": "insufficient_data", "test_positives": pos}
            continue
        y = test[label].to_numpy().astype(np.float64)
        rs = rule_scores(test, table, fam, weights)
        learned = rs["learned"].to_numpy()
        comps = _compare(
            y,
            learned,
            {
                "unweighted_rules": rs["unweighted"].to_numpy(),
                "age_gender": base_rate_predict(base_rate_model(train, fam), test),
            },
            timing.person_index(test),
            cfg,
        )
        out[fam] = {
            "status": "ok",
            "test_positives": pos,
            "auc": round(auc(y, learned), 6),
            "classical_auc": round(auc(y, rs["classical"].to_numpy()), 6),
            "comparisons": [c.as_dict() for c in comps],
            "beats_both": all(c.beats for c in comps),
        }
    return out


def _directional(score: float, kind: str) -> float:
    return score - 50 if kind == "positive" else 50 - score


def evaluate_factor_weights(
    feedback: pl.DataFrame,
    persons: pl.DataFrame,
    fw: factor_weights.FactorWeights,
    classical: ScoringConfig,
    cfg: LearningConfig,
    split_at: date | None,
) -> dict[str, Any]:
    """Held-out check-ins (latest 25% by window end): does the tuned score
    separate happened from did_not_happen better than the live score and
    than an age/gender base rate?"""
    if not fw.changed or split_at is None:
        return {"status": "unchanged" if not fw.changed else "insufficient_data"}
    test = feedback.filter(
        (pl.col("window_end") >= split_at) & pl.col("outcome").is_in(["happened", "did_not_happen"])
    )
    train = feedback.filter(pl.col("window_end") < split_at)
    if test.height < cfg.factor_weights.min_observations // 2 or train.height == 0:
        return {"status": "insufficient_data", "test_rows": test.height}
    scorer = ShadowScorer(Weights("candidate", fw.factor_weight), classical, {})
    y, tuned, live, ages, gens = [], [], [], [], []
    born = dict(zip(persons["training_id"], persons["birth_utc"], strict=True))
    gender = dict(zip(persons["training_id"], persons["gender"], strict=True))
    for r in test.iter_rows(named=True):
        c = json.loads(r["contributions"])
        y.append(1.0 if r["outcome"] == "happened" else 0.0)
        tuned.append(_directional(scorer.score(r["period"], c), r["kind"]))
        live.append(_directional(r["score"] if r["score"] is not None else squash(sum(c.values()), classical.scale), r["kind"]))  # fmt: skip
        ages.append((r["window_start"] - born[r["training_id"]].date()).days / 365.25)
        gens.append(gender[r["training_id"]])
    tr = train.filter(pl.col("outcome").is_in(["happened", "did_not_happen"]))
    rate_rows = tr.join(persons.select("training_id", "birth_utc", "gender"), on="training_id").with_columns(
        ((pl.col("window_start") - pl.col("birth_utc").dt.date()).dt.total_days() / 365.25).alias("age"),
        (pl.col("outcome") == "happened").cast(pl.Int64).alias("label_fb"),
        pl.int_range(pl.len()).alias("row_id"),
    )  # fmt: skip
    test_rows = pl.DataFrame({"row_id": list(range(len(y))), "age": ages, "gender": gens})
    base = base_rate_predict(base_rate_model(rate_rows, "fb"), test_rows)
    ids = test["training_id"].to_list()
    lookup = {t: i for i, t in enumerate(sorted(set(ids)))}
    person = np.asarray([lookup[t] for t in ids], dtype=np.int64)
    ya = np.asarray(y)
    comps = _compare(
        ya, np.asarray(tuned), {"live_scores": np.asarray(live), "age_gender": base}, person, cfg
    )
    return {
        "status": "ok",
        "test_rows": len(y),
        "comparisons": [c.as_dict() for c in comps],
        "beats_both": all(c.beats for c in comps),
    }


def run(
    snap: Snapshot,
    *,
    library: Any = None,
    classical: ScoringConfig | None = None,
    cfg: LearningConfig | None = None,
    charts: list[PersonChart] | None = None,
    with_timing: bool = True,
) -> RetrainResult:
    """Train and evaluate everything on one snapshot (no database)."""
    from rules.findings import default_library

    cfg = cfg or load_learning_config()
    library = library or default_library()
    classical = classical or load_config()
    as_of = snap.as_of
    cutoff = cutoff_for(as_of, cfg.timing.test_years)
    charts = charts if charts is not None else charts_from_snapshot(snap.persons)
    features = build_features(charts, snap.events, as_of, cfg)
    if features.height:
        features = features.with_row_index("row_id").with_columns(pl.col("row_id").cast(pl.Int64))
    table = rule_table(cfg, library)
    rw = rule_weights.fit(charts, snap.events, cutoff, library, cfg)
    # check-ins: earliest 75% (by window end) train, latest 25% test
    fb = snap.feedback.sort("window_end")
    split_at = fb["window_end"][int(fb.height * 0.75)] if fb.height >= 4 else None
    fw = factor_weights.fit(
        fb.filter(pl.col("window_end") < split_at) if split_at else fb, classical, cfg
    )
    rule_eval = (
        evaluate_rule_weights(features, cutoff, table, rw.weights, cfg) if features.height else {}
    )
    factor_eval = evaluate_factor_weights(fb, snap.persons, fw, classical, cfg, split_at)
    tim = timing.fit_all(features, cutoff, table, cfg) if with_timing and features.height else []

    evaluated = [v for v in rule_eval.values() if v["status"] == "ok"]
    rules_ok = bool(rw.weights) and bool(evaluated) and all(v["beats_both"] for v in evaluated)
    factors_ok = factor_eval.get("status") == "ok" and bool(factor_eval.get("beats_both"))
    changed = bool(rw.weights) or fw.changed
    weights_promotable = changed and (not rw.weights or rules_ok) and (not fw.changed or factors_ok)
    tim_ok = [t for t in tim if t.status == "ok"]
    timing_promotable = bool(tim_ok) and all(t.beats_both for t in tim_ok)
    if not evaluated and not tim_ok and factor_eval.get("status") != "ok":
        rec = "insufficient_data"
    elif weights_promotable or timing_promotable:
        rec = "promote"
    else:
        rec = "keep_shadow"
    volume = {
        "people": snap.persons.height,
        "events": snap.events.height,
        "feedback": snap.feedback.height,
        "feature_rows": features.height,
    }
    res = RetrainResult(
        as_of=as_of,
        cutoff=cutoff,
        snapshot_hash=snap.content_hash,
        rules=rw,
        factors=fw,
        rule_eval=rule_eval,
        factor_eval=factor_eval,
        timing=tim,
        weights_promotable=weights_promotable,
        timing_promotable=timing_promotable,
        recommendation=rec,
        data_volume=volume,
    )
    res.report = build_report(res, snap)
    return res


def _headline(res: RetrainResult) -> tuple[dict[str, float], dict[str, float]]:
    metrics: dict[str, float] = {}
    baselines: dict[str, float] = {}
    for fam, v in res.rule_eval.items():
        if v["status"] != "ok":
            continue
        metrics[f"rules.{fam}.auc"] = v["auc"]
        for c in v["comparisons"]:
            baselines[f"{c['baseline']}.{fam}.auc"] = c["baseline_auc"]
    for t in res.timing:
        if t.status == "ok":
            metrics[f"timing.{t.family}.auc"] = t.metrics["auc"]
            metrics[f"timing.{t.family}.brier"] = t.metrics["brier"]
    return metrics, baselines


def build_report(res: RetrainResult, snap: Snapshot) -> dict[str, Any]:
    metrics, baselines = _headline(res)
    return {
        "as_of": res.as_of.isoformat(),
        "cutoff": res.cutoff.isoformat(),
        "snapshot_hash": res.snapshot_hash,
        "data_volume": res.data_volume,
        "data_quality": snap.report,
        "metrics": metrics,
        "baselines": baselines,
        "rule_weights": {
            "observations": res.rules.observations,
            "family_hit_rate": res.rules.family_rate,
            "changed": len(res.rules.weights),
            "top_moves": res.rules.moves[:15],
            "evaluation": res.rule_eval,
        },
        "factor_weights": {
            "observations": res.factors.observations,
            "changed": res.factors.changed,
            "moves": res.factors.moves[:15],
            "evaluation": res.factor_eval,
        },
        "timing": [t.as_dict() for t in res.timing],
        "weights_promotable": res.weights_promotable,
        "timing_promotable": res.timing_promotable,
        "promotable": res.weights_promotable or res.timing_promotable,
        "recommendation": res.recommendation,
    }


def markdown(report: dict[str, Any], model_versions: dict[str, str]) -> str:
    """Human-readable weekly report (no personal data)."""
    lines = [
        f"# Learning report {report['as_of']}",
        "",
        f"Snapshot `{report['snapshot_hash'][:16]}` · held out from {report['cutoff']} · "
        f"recommendation: **{report['recommendation']}**",
        "",
        "Models (status shadow): " + ", ".join(f"{k} `{v}`" for k, v in model_versions.items()),
        "",
        "## Data volume",
        "",
        *[f"- {k}: {v}" for k, v in report["data_volume"].items()],
        "",
        "## Data quality",
        "",
        f"- excluded people: {report['data_quality'].get('excluded', {})}",
        f"- events: {report['data_quality'].get('events', {})}",
        f"- check-ins: {report['data_quality'].get('feedback', {})}",
        f"- place rounding: {report['data_quality'].get('place_rounding', {})}",
        "",
        "## Rule weights (Model A) vs baselines, held out",
        "",
        "| family | status | AUC learned | AUC classical | vs unweighted (95% CI) | vs age/gender (95% CI) |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for fam, v in report["rule_weights"]["evaluation"].items():
        if v["status"] != "ok":
            lines.append(f"| {fam} | {v['status']} ({v.get('test_positives', 0)} events) | | | | |")
            continue
        cs = {c["baseline"]: c for c in v["comparisons"]}
        cell = [f"{cs[b]['diff']:+.3f} [{cs[b]['ci_low']:+.3f}, {cs[b]['ci_high']:+.3f}]" for b in ("unweighted_rules", "age_gender")]  # fmt: skip
        lines.append(
            f"| {fam} | ok | {v['auc']:.3f} | {v['classical_auc']:.3f} | {cell[0]} | {cell[1]} |"
        )
    lines += ["", "Rules whose weights moved most:", ""]
    lines += [
        f"- `{m['rule_id']}` {m['base']:.3f} → {m['weight']:.3f} ({m['observations']} windows)"
        for m in report["rule_weights"]["top_moves"]
    ] or ["- none (no rule reached the minimum observations)"]
    lines += ["", "## Horoscope factor weights", ""]
    lines += [
        f"- {m['period']}.{m['factor']}: {m['base']} → {m['weight']}"
        for m in report["factor_weights"]["moves"]
    ] or ["- unchanged"]
    lines.append(f"- evaluation: {report['factor_weights']['evaluation']}")
    lines += ["", "## Event timing (Model B, LightGBM)", ""]
    lines += [
        "| family | status | AUC | precision@k | Brier | beats both |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for t in report["timing"]:
        m = t["metrics"]
        if t["status"] != "ok":
            lines.append(f"| {t['family']} | {t['status']} | | | | |")
        else:
            lines.append(f"| {t['family']} | ok | {m['auc']:.3f} | {m['precision_at_k']:.3f} | {m['brier']:.4f} | {t['beats_both']} |")  # fmt: skip
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- database job


def rescore_predictions(session: Any, weights: Weights, since: date) -> int:
    """Store the shadow model's score next to recent classical predictions."""
    from sqlalchemy import select

    from db.models import Prediction
    from rules.findings import default_library

    base = {r.spec.id: r.spec.base_weight for r in default_library().rules}
    scorer = ShadowScorer(weights, load_config(), base)
    n = 0
    q = select(Prediction).where(Prediction.window_end >= since, Prediction.model_version == "none")
    for p in session.scalars(q):
        if (
            p.source == "horoscope"
            and p.contributions
            and p.period
            and (p.shadow or {}).get("model_version") != weights.model_version
        ):
            p.shadow = scorer.record(p.period, p.contributions)
            n += 1
    session.flush()
    return n


def run_weekly(
    session: Any,
    root: Path,
    as_of: date,
    tracking_uri: str | None,
    *,
    snap: Snapshot | None = None,
    with_timing: bool = True,
) -> dict[str, Any]:
    """Export, retrain, log to MLflow, register shadow models, rescore
    predictions, store and write the report."""
    from db.repositories import LearningRepo
    from learning.discovery import NoDiscovery, submit
    from learning.pipeline import export

    snap = snap or export(session, root, as_of)
    res = run(snap, with_timing=with_timing)
    repo = LearningRepo(session)
    wid = model_id(
        WEIGHTS_MODEL, res.as_of.isoformat(), {"p": res.weights_params, "s": res.snapshot_hash}
    )
    metrics = flat_metrics("", res.report["metrics"]) | flat_metrics(
        "baseline", res.report["baselines"]
    )
    run_id = log_run(
        tracking_uri,
        wid,
        params={
            "snapshot_hash": res.snapshot_hash,
            "as_of": res.as_of.isoformat(),
            "cutoff": res.cutoff.isoformat(),
            "config_version": load_learning_config().version,
            "scoring_version": load_config().version,
            "rules_changed": len(res.rules.weights),
            "factor_weights_changed": res.factors.changed,
        },
        metrics=metrics,
        tags={"status": "shadow", "promotable": str(res.report["promotable"])},
        artifacts={
            "report.json": res.report,
            "weights.json": res.weights_params,
        },
    )
    versions: dict[str, str] = {}
    changed = bool(res.rules.weights) or res.factors.changed
    if changed and repo.model(wid) is None:  # identical-to-classical weights are not registered
        repo.add_model(
            id=wid,
            name=WEIGHTS_MODEL,
            status="shadow",
            mlflow_run_id=run_id,
            metrics=res.report["metrics"],
            params=res.weights_params,
            snapshot_hash=res.snapshot_hash,
            promotable=res.weights_promotable,
        )
    if changed:
        versions[WEIGHTS_MODEL] = wid
    ok = [t for t in res.timing if t.status == "ok"]
    if ok:
        tid = model_id(
            TIMING_MODEL,
            res.as_of.isoformat(),
            {"s": res.snapshot_hash, "f": [t.family for t in ok]},
        )
        out = root / "models" / tid
        out.mkdir(parents=True, exist_ok=True)
        for t in ok:
            (out / f"{t.family}.txt").write_text(t.model_text or "", encoding="utf-8")
        if repo.model(tid) is None:
            repo.add_model(
                id=tid,
                name=TIMING_MODEL,
                status="shadow",
                mlflow_run_id=run_id,
                metrics={f"{t.family}.auc": t.metrics["auc"] for t in ok},
                params={
                    "families": {t.family: {"features": t.features} for t in ok},
                    "path": str(out),
                },
                snapshot_hash=res.snapshot_hash,
                promotable=res.timing_promotable,
            )
        versions[TIMING_MODEL] = tid
    rescored = (
        rescore_predictions(
            session, Weights.from_params(wid, res.weights_params), as_of - timedelta(days=400)
        )
        if changed
        else 0
    )
    queued = submit(session, NoDiscovery().propose(snap))
    report = res.report | {"model_versions": versions, "rescored_predictions": rescored, "rule_candidates_queued": queued}  # fmt: skip
    md = markdown(report, versions)
    reports = root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / f"{as_of.isoformat()}.md").write_text(md, encoding="utf-8")
    repo.add_run(
        kind="retrain",
        status="ok",
        snapshot_hash=res.snapshot_hash,
        snapshot_uri=str(snap.path) if snap.path else None,
        model_version=versions.get(WEIGHTS_MODEL),
        mlflow_run_id=run_id,
        report=json.loads(json.dumps(report, default=str)),
        finished_at=datetime.now(UTC),
    )
    logger.info(
        "weekly retrain as_of=%s model=%s recommendation=%s", as_of, wid, res.recommendation
    )
    return report
