"""Console persistence via the repository layer (test profiles, review notes,
golden runs). Errors are returned as messages so the UI can show them."""

from __future__ import annotations

import csv
import io
import json
import uuid
from typing import Any

from sqlalchemy.exc import SQLAlchemyError

from db.crypto import DecryptionError
from db.repositories import ConsoleRepo
from db.session import session_scope


class StoreError(RuntimeError):
    """Database unavailable or rejected the operation."""


def _run(url: str | None, fn: Any) -> Any:
    try:
        with session_scope(url) as s:
            return fn(ConsoleRepo(s))
    except SQLAlchemyError as exc:
        cause = getattr(exc, "orig", None)
        detail = type(cause).__name__ if cause is not None else ""
        raise StoreError(f"database error: {type(exc).__name__} {detail}".strip()) from exc
    except DecryptionError as exc:
        raise StoreError("stored data cannot be decrypted with the configured key") from exc


def save_profile(url: str | None, label: str, inputs: dict[str, Any], user: str) -> str:
    return str(_run(url, lambda r: r.save_profile(label, inputs, user).id))


def list_profiles(url: str | None) -> list[tuple[str, str, str]]:
    """(id, label, created_by) newest first."""
    return list(
        _run(url, lambda r: [(str(p.id), p.label, p.created_by) for p in r.list_profiles()])
    )


def load_profile(url: str | None, profile_id: str) -> dict[str, Any] | None:
    result: dict[str, Any] | None = _run(url, lambda r: r.load_profile(uuid.UUID(profile_id)))
    return result


def add_note(url: str | None, **fields: Any) -> str:
    return str(_run(url, lambda r: r.add_note(**fields).id))


def notes(url: str | None) -> list[dict[str, Any]]:
    def collect(r: ConsoleRepo) -> list[dict[str, Any]]:
        return [
            {
                "created_at": n.created_at.isoformat(timespec="seconds"),
                "tester": n.tester_name or "",
                "tab": n.tab or "",
                "finding_id": n.finding_id or "",
                "verdict": n.verdict,
                "comment": n.comment,
                "versions": json.dumps(n.versions, sort_keys=True),
                "chart_input": n.chart_input or "",
            }
            for n in r.notes()
        ]

    return list(_run(url, collect))


def notes_csv(rows: list[dict[str, Any]]) -> str:
    """CSV export (includes chart inputs: treat as personal data)."""
    buf = io.StringIO()
    fields = [
        "created_at",
        "tester",
        "tab",
        "finding_id",
        "verdict",
        "comment",
        "versions",
        "chart_input",
    ]
    w = csv.DictWriter(buf, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def record_run(url: str | None, **fields: Any) -> None:
    _run(url, lambda r: r.record_golden_run(**fields))


def runs(url: str | None) -> list[dict[str, Any]]:
    return list(
        _run(
            url,
            lambda r: [
                {
                    "created_at": g.created_at.isoformat(timespec="seconds"),
                    "engine_version": g.engine_version,
                    "ruleset_version": g.ruleset_version,
                    "run_by": g.run_by,
                    "total": g.total,
                    "passed": g.passed,
                    "pass_rate": round(100 * g.passed / g.total, 1) if g.total else 0.0,
                    "independent": g.independent,
                    "self_generated": g.self_generated,
                }
                for g in r.golden_runs()
            ],
        )
    )
