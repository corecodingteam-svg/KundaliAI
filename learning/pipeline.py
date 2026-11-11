"""Nightly training export (Celery: workers.tasks.training_export).

Only people whose user has training consent **at run time** are exported,
and only birth times good enough for training (learning.config eligibility).
Every exported person gets a fresh random training id (no mapping is kept),
no name, and the birth place rounded to the district centroid; the birth
time is kept (as UTC). Output: a Parquet snapshot directory

    data/training/snapshots/<YYYYMMDD>-<hash12>/
        persons.parquet  events.parquet  feedback.parquet
        manifest.json    validation_report.json

``content_hash`` is the SHA-256 of the canonical (sorted, JSON) rows of the
three tables. In production the directory is uploaded to S3 (Stage 9).

Thumbs up/down (horoscope_reactions) are engagement only and are never
exported.
"""

from __future__ import annotations

import hashlib
import json
import secrets
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any

import polars as pl

from learning.config import LearningConfig, load_learning_config, training_eligible
from learning.geo_round import DistrictIndex, load_rounder, round_place

PERSON_SCHEMA: dict[str, Any] = {
    "training_id": pl.Utf8,
    "birth_utc": pl.Datetime("us", "UTC"),
    "lat": pl.Float64,
    "lng": pl.Float64,
    "place_rounding": pl.Utf8,
    "gender": pl.Utf8,
    "time_accuracy": pl.Utf8,
    "time_source": pl.Utf8,
    "rodden_rating": pl.Utf8,
    "eligibility": pl.Utf8,
    "origin": pl.Utf8,
}
EVENT_SCHEMA: dict[str, Any] = {
    "training_id": pl.Utf8,
    "event_type": pl.Utf8,
    "family": pl.Utf8,
    "event_date": pl.Date,
    "precision": pl.Utf8,
    "source": pl.Utf8,
    "verified": pl.Boolean,
    "monthly_ok": pl.Boolean,
}
FEEDBACK_SCHEMA: dict[str, Any] = {
    "training_id": pl.Utf8,
    "period": pl.Utf8,
    "area": pl.Utf8,
    "kind": pl.Utf8,
    "window_start": pl.Date,
    "window_end": pl.Date,
    "score": pl.Int64,
    "contributions": pl.Utf8,  # JSON: factor id -> contribution
    "outcome": pl.Utf8,
    "model_version": pl.Utf8,
    "scoring_version": pl.Utf8,
}
# Stage 7A: check-ins on question windows (timing factors, not horoscope
# factors: kept apart so horoscope factor tuning never sees them) and
# backtest results (labelled: where the real event month fell).
QUESTION_FEEDBACK_SCHEMA: dict[str, Any] = {
    "training_id": pl.Utf8,
    "topic": pl.Utf8,
    "window_start": pl.Date,
    "window_end": pl.Date,
    "score": pl.Int64,
    "contributions": pl.Utf8,  # JSON: timing.<factor> -> contribution
    "outcome": pl.Utf8,
    "timing_version": pl.Utf8,
    "model_version": pl.Utf8,
}
BACKTEST_SCHEMA: dict[str, Any] = {
    "training_id": pl.Utf8,
    "topic": pl.Utf8,
    "event_type": pl.Utf8,
    "event_month": pl.Date,
    "as_of": pl.Date,
    "years_before": pl.Int64,
    "range_months": pl.Int64,
    "rank": pl.Int64,
    "in_top1": pl.Boolean,
    "in_top3": pl.Boolean,
    "distance": pl.Int64,
    "window_months": pl.Int64,
    "random_hit": pl.Float64,
    "age_hit": pl.Boolean,
    "engine_version": pl.Utf8,
    "timing_version": pl.Utf8,
    "model_version": pl.Utf8,
}


@dataclass
class Snapshot:
    """A written (or in-memory) training snapshot."""

    persons: pl.DataFrame
    events: pl.DataFrame
    feedback: pl.DataFrame
    as_of: date
    question_feedback: pl.DataFrame = field(
        default_factory=lambda: pl.DataFrame(schema=QUESTION_FEEDBACK_SCHEMA)
    )
    backtests: pl.DataFrame = field(default_factory=lambda: pl.DataFrame(schema=BACKTEST_SCHEMA))
    content_hash: str = ""
    path: Path | None = None
    report: dict[str, Any] = field(default_factory=dict)

    @property
    def snapshot_id(self) -> str:
        return f"{self.as_of.strftime('%Y%m%d')}-{self.content_hash[:12]}"


def birth_utc(birth_date: str, birth_time: str | None, tz: str, offset: str | None) -> datetime:
    """Birth instant in UTC (historical offsets via the engine's resolver)."""
    from api.schemas.profiles import parse_offset
    from engine.geo import resolve_birth_moment

    t = time.fromisoformat(birth_time) if birth_time else time(12, 0)
    m = resolve_birth_moment(
        date.fromisoformat(birth_date), t, tz, parse_offset(offset) if offset else None
    )
    return m.utc_datetime.astimezone(UTC)


def _key(d: date, precision: str) -> tuple[int, ...]:
    """Compare dates at an event's precision (a local birth date can be the
    previous UTC day, hence the one-day margin at the call site)."""
    return {"day": (d.year, d.month, d.day), "month": (d.year, d.month)}.get(precision, (d.year,))


def snapshot_hash(snap: Snapshot) -> str:
    """Content hash of a snapshot. The Stage 7A tables join the hash only
    when they have rows, so older snapshots keep their hashes."""
    extra = [f for f in (snap.question_feedback, snap.backtests) if f.height]
    return content_hash(snap.persons, snap.events, snap.feedback, *extra)


def content_hash(*frames: pl.DataFrame) -> str:
    h = hashlib.sha256()
    for df in frames:
        cols = sorted(df.columns)
        rows = df.select(cols).sort(cols).to_dicts() if df.height else []
        for r in rows:
            h.update(json.dumps(r, sort_keys=True, default=str, separators=(",", ":")).encode())
            h.update(b"\n")
        h.update(b"\x00")
    return h.hexdigest()


def build_snapshot(  # noqa: PLR0912, PLR0915 (one validation step per block)
    people: list[Any],
    as_of: date,
    *,
    cfg: LearningConfig | None = None,
    rounder: DistrictIndex | None = None,
    new_id: Callable[[], str] = lambda: secrets.token_hex(8),
) -> Snapshot:
    """Pseudonymise and validate ``db.repositories.ExportPerson`` records."""
    cfg = cfg or load_learning_config()
    excluded: Counter[str] = Counter()
    ev_stats: Counter[str] = Counter()
    fb_stats: Counter[str] = Counter()
    persons: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    feedback: list[dict[str, Any]] = []
    qfeedback: list[dict[str, Any]] = []
    backtests: list[dict[str, Any]] = []
    methods: Counter[str] = Counter()
    for person in people:
        p = person.profile
        ok, reason = training_eligible(
            rodden_rating=p.rodden_rating,
            birth_time_source=p.birth_time_source,
            time_accuracy=p.time_accuracy,
            has_time=p.birth_time is not None,
            cfg=cfg,
        )
        if not ok:
            excluded[reason] += 1
            continue
        try:
            born = birth_utc(p.birth_date, p.birth_time, p.tz_name, p.utc_offset_override)
        except (ValueError, KeyError):
            excluded["invalid_birth_data"] += 1
            continue
        if born.date() > as_of:
            excluded["birth_after_snapshot"] += 1
            continue
        tid = new_id()
        place = round_place(p.latitude, p.longitude, rounder)
        methods[place.method] += 1
        persons.append(
            {
                "training_id": tid,
                "birth_utc": born,
                "lat": place.lat,
                "lng": place.lng,
                "place_rounding": place.method,
                "gender": p.gender or "undisclosed",
                "time_accuracy": p.time_accuracy,
                "time_source": p.birth_time_source,
                "rodden_rating": p.rodden_rating,
                "eligibility": reason,
                "origin": (p.settings or {}).get("origin") or "app",
            }
        )
        birth_day = born.date()
        seen: set[tuple[str, date, str]] = set()
        for e in person.events:
            ev_stats["total"] += 1
            key = (e.type, e.event_date, e.date_precision)
            if key in seen:
                ev_stats["duplicates"] += 1
                continue
            seen.add(key)
            if _key(e.event_date, e.date_precision) > _key(as_of, e.date_precision) or _key(
                e.event_date, e.date_precision
            ) < _key(birth_day - timedelta(days=1), e.date_precision):
                ev_stats["impossible_dates"] += 1
                continue
            family = cfg.family_of(e.type)
            if family is None:
                ev_stats["no_family"] += 1
            monthly_ok = e.date_precision != "year"
            if not monthly_ok:
                ev_stats["year_precision"] += 1
            ev_stats["exported"] += 1
            events.append(
                {
                    "training_id": tid,
                    "event_type": e.type,
                    "family": family,
                    "event_date": e.event_date,
                    "precision": e.date_precision,
                    "source": e.source,
                    "verified": e.verified,
                    "monthly_ok": monthly_ok,
                }
            )
        for b in getattr(person, "backtests", []):
            backtests.append(
                {
                    "training_id": tid,
                    "topic": b.topic,
                    "event_type": b.event_type,
                    "event_month": b.event_month,
                    "as_of": b.as_of,
                    "years_before": b.years_before,
                    "range_months": b.range_months,
                    "rank": b.rank,
                    "in_top1": b.in_top1,
                    "in_top3": b.in_top3,
                    "distance": b.distance,
                    "window_months": b.window_months,
                    "random_hit": b.random_hit,
                    "age_hit": b.age_hit,
                    "engine_version": b.engine_version,
                    "timing_version": b.timing_version,
                    "model_version": b.model_version,
                }
            )
        for pred, fb in person.feedback:
            fb_stats["total"] += 1
            if fb.outcome == "not_sure":
                fb_stats["not_sure"] += 1
                continue
            if getattr(pred, "source", "horoscope") == "question":
                fb_stats["question"] += 1
                qfeedback.append(
                    {
                        "training_id": tid,
                        "topic": pred.topic,
                        "window_start": pred.window_start,
                        "window_end": pred.window_end,
                        "score": pred.score,
                        "contributions": json.dumps(pred.contributions or {}, sort_keys=True),
                        "outcome": fb.outcome,
                        "timing_version": pred.scoring_version,
                        "model_version": pred.model_version,
                    }
                )
                continue
            if not pred.contributions:
                fb_stats["no_contributions"] += 1
                continue
            fb_stats["exported"] += 1
            feedback.append(
                {
                    "training_id": tid,
                    "period": pred.period,
                    "area": pred.life_area,
                    "kind": pred.kind,
                    "window_start": pred.window_start,
                    "window_end": pred.window_end,
                    "score": pred.score,
                    "contributions": json.dumps(pred.contributions, sort_keys=True),
                    "outcome": fb.outcome,
                    "model_version": pred.model_version,
                    "scoring_version": pred.scoring_version,
                }
            )
    snap = Snapshot(
        persons=pl.DataFrame(persons, schema=PERSON_SCHEMA),
        events=pl.DataFrame(events, schema=EVENT_SCHEMA),
        feedback=pl.DataFrame(feedback, schema=FEEDBACK_SCHEMA),
        as_of=as_of,
        question_feedback=pl.DataFrame(qfeedback, schema=QUESTION_FEEDBACK_SCHEMA),
        backtests=pl.DataFrame(backtests, schema=BACKTEST_SCHEMA),
    )
    snap.content_hash = snapshot_hash(snap)
    snap.report = {
        "as_of": as_of.isoformat(),
        "config_version": cfg.version,
        "people_consented": len(people),
        "people": snap.persons.height,
        "excluded": dict(sorted(excluded.items())),
        "events": {
            "total": ev_stats["total"],
            "exported": ev_stats["exported"],
            "duplicates_removed": ev_stats["duplicates"],
            "impossible_dates_removed": ev_stats["impossible_dates"],
            "year_precision_excluded_from_monthly_models": ev_stats["year_precision"],
            "type_other_not_used": ev_stats["no_family"],
        },
        "feedback": {
            "total": fb_stats["total"],
            "exported": fb_stats["exported"],
            "not_sure_excluded": fb_stats["not_sure"],
            "without_contributions": fb_stats["no_contributions"],
            "question_checkins": fb_stats["question"],
        },
        "backtests": len(backtests),
        "place_rounding": dict(sorted(methods.items())),
        "content_hash": snap.content_hash,
        "note": "thumbs up/down reactions are engagement only and never exported",
    }
    return snap


def write_snapshot(snap: Snapshot, root: Path) -> Path:
    out = root / "snapshots" / snap.snapshot_id
    out.mkdir(parents=True, exist_ok=True)
    snap.persons.write_parquet(out / "persons.parquet")
    snap.events.write_parquet(out / "events.parquet")
    snap.feedback.write_parquet(out / "feedback.parquet")
    if snap.question_feedback.height:
        snap.question_feedback.write_parquet(out / "question_feedback.parquet")
    if snap.backtests.height:
        snap.backtests.write_parquet(out / "backtests.parquet")
    manifest = {
        "snapshot_id": snap.snapshot_id,
        "content_hash": snap.content_hash,
        "as_of": snap.as_of.isoformat(),
        "rows": {
            "persons": snap.persons.height,
            "events": snap.events.height,
            "feedback": snap.feedback.height,
            "question_feedback": snap.question_feedback.height,
            "backtests": snap.backtests.height,
        },
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (out / "validation_report.json").write_text(json.dumps(snap.report, indent=2), encoding="utf-8")
    snap.path = out
    return out


def prune_snapshots(root: Path, today: date, keep_days: int = 30) -> list[str]:
    """Delete snapshots older than ``keep_days`` (privacy: a deleted account
    or withdrawn consent must leave every copy of the training data within
    that time; models keep only aggregate weights and the snapshot hash).
    Returns the removed snapshot ids."""
    import shutil

    removed: list[str] = []
    base = root / "snapshots"
    if not base.is_dir():
        return removed
    for d in sorted(base.iterdir()):
        manifest = d / "manifest.json"
        if not manifest.is_file():
            continue
        as_of = date.fromisoformat(json.loads(manifest.read_text(encoding="utf-8"))["as_of"])
        if (today - as_of).days > keep_days:
            shutil.rmtree(d)
            removed.append(d.name)
    return removed


def load_snapshot(path: Path) -> Snapshot:
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    snap = Snapshot(
        persons=pl.read_parquet(path / "persons.parquet"),
        events=pl.read_parquet(path / "events.parquet"),
        feedback=pl.read_parquet(path / "feedback.parquet"),
        as_of=date.fromisoformat(manifest["as_of"]),
        content_hash=manifest["content_hash"],
        path=path,
        report=json.loads((path / "validation_report.json").read_text(encoding="utf-8")),
    )
    if (path / "question_feedback.parquet").is_file():
        snap.question_feedback = pl.read_parquet(path / "question_feedback.parquet")
    if (path / "backtests.parquet").is_file():
        snap.backtests = pl.read_parquet(path / "backtests.parquet")
    if snapshot_hash(snap) != snap.content_hash:
        raise ValueError(f"snapshot {path.name} does not match its content hash")
    return snap


def export(session: Any, root: Path, as_of: date) -> Snapshot:
    """Run the export against the database and record a training run."""
    from db.repositories import LearningRepo, TrainingRepo

    snap = build_snapshot(TrainingRepo(session).consented(), as_of, rounder=load_rounder())
    write_snapshot(snap, root)
    LearningRepo(session).add_run(
        kind="export",
        status="ok",
        snapshot_hash=snap.content_hash,
        snapshot_uri=str(snap.path),
        report=snap.report | {"rows": snap.report["people"]},
        finished_at=datetime.now(UTC),
    )
    return snap
