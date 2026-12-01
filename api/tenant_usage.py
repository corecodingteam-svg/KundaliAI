"""Tenant API usage: counted per call, stored per hour, shown in the console (Tenants > Usage).

Every call made with a tenant's Client ID + Client Secret (including ones refused by its rate
limit) is counted by the request-log middleware under (tenant, hour in India time, method, route
template, status code), with the total and the slowest duration. Counts collect in memory and
are written in one upsert every ``FLUSH_SECONDS`` by a timer thread in each API process (and
sooner when ``FLUSH_ROWS`` buckets collect), off the event loop, so a call never waits for the
database. Several API processes add to the same rows.
Nothing personal is stored: no tenant user ids, paths, query strings or bodies.

A crash loses at most the last few seconds of counts. Recording never fails a request: database
errors are logged and the counts dropped.
"""

from __future__ import annotations

import logging
import threading
import time
import uuid
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

logger = logging.getLogger("kundali.tenant_usage")

IST = ZoneInfo("Asia/Kolkata")
FLUSH_SECONDS = 10.0
FLUSH_ROWS = 500

Key = tuple[uuid.UUID, datetime, str, str, int]  # tenant, hour, method, route, status

_lock = threading.Lock()
_buffer: dict[Key, list[float]] = {}  # key -> [calls, total_ms, max_ms]
_last_flush = time.monotonic()


def hour_bucket(at: datetime) -> datetime:
    """Start of the India-time hour containing ``at`` (so days split at IST midnight)."""
    return at.astimezone(IST).replace(minute=0, second=0, microsecond=0)


def record(
    tenant_id: uuid.UUID, method: str, route: str, status: int, ms: float,
    at: datetime | None = None,
) -> bool:  # fmt: skip
    """Count one call. True when the buffer is due to be written (call ``flush``)."""
    key = (tenant_id, hour_bucket(at or datetime.now(UTC)), method[:8], route[:120], int(status))
    with _lock:
        row = _buffer.get(key)
        if row is None:
            _buffer[key] = [1.0, ms, ms]
        else:
            row[0] += 1
            row[1] += ms
            row[2] = max(row[2], ms)
        return len(_buffer) >= FLUSH_ROWS or time.monotonic() - _last_flush >= FLUSH_SECONDS


def _take() -> dict[Key, list[float]]:
    global _buffer, _last_flush
    with _lock:
        out, _buffer, _last_flush = _buffer, {}, time.monotonic()
    return out


def flush(database_url: str | None = None) -> int:
    """Write the buffered counts (one upsert). Returns the number of rows written."""
    rows = _take()
    if not rows:
        return 0
    from sqlalchemy import func
    from sqlalchemy.dialects.postgresql import insert

    from api.settings import get_settings
    from db.models import TenantUsage
    from db.session import session_scope

    values = [
        {
            "tenant_id": k[0],
            "hour": k[1],
            "method": k[2],
            "route": k[3],
            "status": k[4],
            "calls": int(v[0]),
            "total_ms": v[1],
            "max_ms": v[2],
        }
        for k, v in rows.items()
    ]
    stmt = insert(TenantUsage).values(values)
    t = TenantUsage.__table__
    stmt = stmt.on_conflict_do_update(
        index_elements=["tenant_id", "hour", "method", "route", "status"],
        set_={
            "calls": t.c.calls + stmt.excluded.calls,
            "total_ms": t.c.total_ms + stmt.excluded.total_ms,
            "max_ms": func.greatest(t.c.max_ms, stmt.excluded.max_ms),
        },
    )
    try:
        with session_scope(database_url or get_settings().database_url) as s:
            s.execute(stmt)
    except Exception:
        logger.warning("tenant usage: could not write %d rows", len(values), exc_info=True)
        return 0
    return len(values)


_stop = threading.Event()
_flusher: threading.Thread | None = None


def _run_flusher(interval: float) -> None:
    while not _stop.wait(interval):
        with _lock:
            pending = bool(_buffer)
        if pending:
            flush()


def start_flusher(interval: float = FLUSH_SECONDS) -> None:
    """Write buffered counts every ``interval`` seconds in this process (API start-up). Without
    it, counts of a quiet worker would wait for its next tenant call."""
    global _flusher  # noqa: PLW0603 (one flusher per process)
    if _flusher is not None and _flusher.is_alive():
        return
    _stop.clear()
    _flusher = threading.Thread(
        target=_run_flusher, args=(interval,), name="tenant-usage", daemon=True
    )
    _flusher.start()


def stop_flusher() -> None:
    """Stop the timer and write what is left (API shutdown)."""
    global _flusher  # noqa: PLW0603
    _stop.set()
    if _flusher is not None:
        _flusher.join(timeout=5)
        _flusher = None
    flush()


def clear() -> None:
    """Drop buffered counts (tests)."""
    _take()


# ---------------------------------------------------------------- reports (admin)


@dataclass(frozen=True)
class Window:
    start: datetime  # inclusive, India-time midnight
    days: int


def window(days: int, today: date | None = None) -> Window:
    """The last ``days`` India-time days, today included."""
    d = today or datetime.now(IST).date()
    first = d - timedelta(days=days - 1)
    return Window(datetime(first.year, first.month, first.day, tzinfo=IST), days)


def _ok(status: int) -> bool:
    return status < 400


def summary(s: Session, w: Window) -> dict[uuid.UUID, dict[str, Any]]:
    """Per tenant: calls, successful, client errors, server errors, rate limited, average and
    slowest ms in the window, and the last call ever."""
    from sqlalchemy import case, func, select

    from db.models import TenantUsage as U

    q = (
        select(
            U.tenant_id,
            func.sum(U.calls),
            func.sum(case((U.status < 400, U.calls), else_=0)),
            func.sum(
                case(((U.status >= 400) & (U.status < 500) & (U.status != 429), U.calls), else_=0)
            ),
            func.sum(case((U.status >= 500, U.calls), else_=0)),
            func.sum(case((U.status == 429, U.calls), else_=0)),
            func.sum(U.total_ms),
            func.max(U.max_ms),
        )
        .where(U.hour >= w.start)
        .group_by(U.tenant_id)
    )
    out: dict[uuid.UUID, dict[str, Any]] = {}
    for tid, calls, ok, client_err, server_err, limited, total_ms, max_ms in s.execute(q):
        out[tid] = {
            "calls": int(calls or 0),
            "successful": int(ok or 0),
            "client_errors": int(client_err or 0),
            "server_errors": int(server_err or 0),
            "rate_limited": int(limited or 0),
            "avg_ms": round(float(total_ms or 0) / int(calls), 1) if calls else 0.0,
            "max_ms": round(float(max_ms or 0), 1),
        }
    last = select(U.tenant_id, func.max(U.hour)).group_by(U.tenant_id)
    for tid, hour in s.execute(last):
        out.setdefault(tid, _empty())["last_used_hour"] = hour
    return out


def _empty() -> dict[str, Any]:
    return {
        "calls": 0,
        "successful": 0,
        "client_errors": 0,
        "server_errors": 0,
        "rate_limited": 0,
        "avg_ms": 0.0,
        "max_ms": 0.0,
    }


def detail(s: Session, tenant_id: uuid.UUID, w: Window) -> dict[str, Any]:
    """One tenant: totals, calls per day (successful / errors), per endpoint and per status."""
    from sqlalchemy import select

    from db.models import TenantUsage as U

    rows = s.execute(
        select(U.hour, U.method, U.route, U.status, U.calls, U.total_ms, U.max_ms).where(
            U.tenant_id == tenant_id, U.hour >= w.start
        )
    ).all()
    days = {w.start.date() + timedelta(days=i): [0, 0] for i in range(w.days)}
    endpoints: dict[tuple[str, str], list[float]] = {}
    statuses: dict[int, int] = {}
    totals = _empty()
    total_ms = 0.0
    for hour, method, route, status, calls, ms, max_ms in rows:
        d = hour.astimezone(IST).date()
        if d in days:
            days[d][0 if _ok(status) else 1] += calls
        e = endpoints.setdefault((method, route), [0, 0, 0.0, 0.0])
        e[0] += calls
        e[1] += 0 if _ok(status) else calls
        e[2] += ms
        e[3] = max(e[3], max_ms)
        statuses[status] = statuses.get(status, 0) + calls
        totals["calls"] += calls
        total_ms += ms
        totals["max_ms"] = max(totals["max_ms"], round(max_ms, 1))
        if _ok(status):
            totals["successful"] += calls
        elif status == 429:
            totals["rate_limited"] += calls
        elif status >= 500:
            totals["server_errors"] += calls
        else:
            totals["client_errors"] += calls
    totals["avg_ms"] = round(total_ms / totals["calls"], 1) if totals["calls"] else 0.0
    return {
        "totals": totals,
        "daily": [{"day": d, "successful": v[0], "errors": v[1]} for d, v in days.items()],
        "endpoints": sorted(
            (
                {
                    "method": m,
                    "route": r,
                    "calls": int(v[0]),
                    "errors": int(v[1]),
                    "avg_ms": round(v[2] / v[0], 1) if v[0] else 0.0,
                    "max_ms": round(v[3], 1),
                }
                for (m, r), v in endpoints.items()
            ),
            key=lambda x: -x["calls"],
        ),
        "statuses": [{"status": k, "calls": v} for k, v in sorted(statuses.items())],
    }
