"""Training snapshots are pruned after the deletion window (Stage 8)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from learning.pipeline import prune_snapshots


def _snap(root: Path, sid: str, as_of: str) -> None:
    d = root / "snapshots" / sid
    d.mkdir(parents=True)
    (d / "manifest.json").write_text(json.dumps({"snapshot_id": sid, "as_of": as_of}))
    (d / "persons.parquet").write_bytes(b"x")


def test_prune_keeps_recent_and_removes_old(tmp_path: Path) -> None:
    _snap(tmp_path, "20261001-aaaa", "2026-10-01")
    _snap(tmp_path, "20261020-bbbb", "2026-10-20")
    _snap(tmp_path, "20261110-cccc", "2026-11-10")
    (tmp_path / "snapshots" / "stray").mkdir()  # no manifest: left alone
    removed = prune_snapshots(tmp_path, date(2026, 11, 11), keep_days=30)
    assert removed == ["20261001-aaaa"]
    left = sorted(p.name for p in (tmp_path / "snapshots").iterdir())
    assert left == ["20261020-bbbb", "20261110-cccc", "stray"]
    assert prune_snapshots(tmp_path / "missing", date(2026, 11, 11)) == []
