"""Structured JSON logs and Sentry, with personal data scrubbed (Stage 8).

CLAUDE.md rule 9: never log birth details or names. Defence in depth:

1. Code never passes personal data to a logger (request logs carry the
   route *template*, never the raw path or query string).
2. A structlog processor scrubs every event, including records from the
   standard library (uvicorn, SQLAlchemy, Celery) routed through structlog:
   values under sensitive keys are replaced, and tokens, emails and
   coordinate/date-like values inside free text are masked.
3. Sentry: ``send_default_pii=False``, no local variables, no request
   bodies, and ``before_send`` runs the same scrubber over the whole event.
"""

from __future__ import annotations

import logging
import re
import sys
from collections.abc import Mapping, MutableMapping
from typing import Any

import structlog

REDACTED = "[redacted]"

# Keys whose values are always personal or secret (compared lower-case,
# also as suffixes such as "birth_date" or "x-console-token").
SENSITIVE_KEYS = frozenset(
    {
        "name", "label", "full_name", "first_name", "last_name", "email", "phone",
        "birth", "birth_date", "birth_time", "dob", "date_of_birth", "time_of_birth",
        "place", "place_name", "birth_place", "latitude", "longitude", "lat", "lng", "lon",
        "note", "notes", "comment", "text", "question", "inputs", "chart_input",
        "token", "id_token", "idtoken", "refresh_token", "access_token", "authorization",
        "cookie", "set-cookie", "password", "secret", "api_key", "x-client-secret", "x-console-token",
        "query_string", "query", "body", "data", "request_body", "uid", "password_hash", "email_index",
        "ip", "client_ip", "remote_addr", "x-forwarded-for",
    }
)  # fmt: skip
_SUFFIXES = ("_name", "_date", "_time", "_token", "_secret", "_password", "_note")

_PATTERNS = [
    (
        re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]*"),
        "[jwt]",
    ),  # i18n: ignore (regex)
    (re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/=-]{8,}"), "Bearer [token]"),  # i18n: ignore (regex)
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    # dates (2026-11-10, 10/11/1990) and times (10:30, 10:30:00)
    (re.compile(r"\b\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?)?\b"), "[date]"),
    (re.compile(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b"), "[date]"),
    (re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?\b"), "[time]"),
    # decimal coordinates (26.8467)
    (re.compile(r"(?<![\w.])-?\d{1,3}\.\d{3,}\b"), "[number]"),
]
# Keys that are safe to log as-is even though they look like the above.
SAFE_KEYS = frozenset(
    {"timestamp", "level", "logger", "duration_ms", "status", "method", "route",
     "request_id", "user", "code", "exc_type", "count", "version", "env", "role"}
)  # fmt: skip
# Our own packages never pass personal data as log arguments (reviewed; the
# PII-in-logs test exercises them). For every other logger only the message
# template is kept: library arguments can contain anything.
OWN_LOGGERS = ("api", "db", "engine", "rules", "content", "horoscope", "learning", "workers",
               "render", "admin", "tools", "scripts")  # fmt: skip


# Participant links carry a secret token in the path (/p/<token>).
_PARTICIPANT_PATH = re.compile(r"(/p/)[^/?#]+")


def _sensitive(key: str) -> bool:
    k = key.lower()
    return k in SENSITIVE_KEYS or k.endswith(_SUFFIXES)


def scrub_text(text: str) -> str:
    """Mask tokens, emails, dates, times and coordinates inside free text."""
    for pattern, repl in _PATTERNS:
        text = pattern.sub(repl, text)
    return text


def scrub(value: Any, key: str | None = None, depth: int = 0) -> Any:
    """Recursively scrub a log/Sentry value."""
    if depth > 12:
        return REDACTED
    if key is not None and _sensitive(key):
        return REDACTED
    if isinstance(value, Mapping):
        return {k: scrub(v, str(k), depth + 1) for k, v in value.items()}
    if isinstance(value, list | tuple | set):
        return [scrub(v, None, depth + 1) for v in value]
    if isinstance(value, str):
        return value if key in SAFE_KEYS else scrub_text(value)
    return value


def scrub_processor(_: Any, __: str, event: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    """structlog processor: scrub every field (the message too)."""
    for k in list(event.keys()):
        if k in ("timestamp", "level", "logger"):
            continue
        if (k == "event" and isinstance(event[k], str)) or (
            k == "exception" and isinstance(event[k], str)
        ):
            event[k] = scrub_text(event[k])
        else:
            event[k] = scrub(event[k], k)
    return event


def safe_exc_info(_: Any, __: str, event: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    """Exceptions as type names and frames only. Exception *messages* are
    dropped: database errors quote key values, library errors quote input."""
    import sys
    import traceback

    exc_info = event.pop("exc_info", None)
    if not exc_info:
        return event
    if exc_info is True:
        exc_info = sys.exc_info()
    elif isinstance(exc_info, BaseException):
        exc_info = (type(exc_info), exc_info, exc_info.__traceback__)
    lines: list[str] = []
    exc: BaseException | None = exc_info[1] if isinstance(exc_info, tuple) else None
    seen = 0
    while exc is not None and seen < 5:
        lines.append(f"{type(exc).__module__}.{type(exc).__qualname__}")
        for fr in traceback.extract_tb(exc.__traceback__)[-12:]:
            lines.append(f"  {fr.filename}:{fr.lineno} in {fr.name}")
        exc = exc.__cause__ or exc.__context__
        seen += 1
    event["exception"] = "\n".join(lines)
    event["exc_type"] = lines[0] if lines else None
    return event


def _drop_positional(_: Any, __: str, event: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    event.pop("positional_args", None)
    event.pop("message", None)
    return event


def _template_only(_: Any, __: str, event: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    """Standard-library records from other packages: keep the template,
    drop the arguments (counted in ``args_dropped``)."""
    record = event.get("_record")
    if record is None or event.get("_from_structlog"):
        return event
    args = event.get("positional_args")
    if str(record.name).split(".")[0] not in OWN_LOGGERS and args:
        event["event"] = str(record.msg)
        event["args_dropped"] = len(args) if isinstance(args, tuple) else 1
    return event


_configured = False


def configure_logging(level: str = "INFO", json_logs: bool = True, stream: Any = None) -> None:
    """Route structlog and the standard library through one scrubbing JSON
    renderer (idempotent; call again to change the stream in tests)."""
    global _configured  # noqa: PLW0603
    shared: list[Any] = [
        _template_only,
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.stdlib.ExtraAdder(),
        safe_exc_info,
        _drop_positional,
        scrub_processor,
    ]
    renderer: Any = (
        structlog.processors.JSONRenderer(ensure_ascii=False)
        if json_logs
        else structlog.dev.ConsoleRenderer(colors=False)
    )
    structlog.configure(
        processors=[structlog.stdlib.filter_by_level, *shared[1:-1], scrub_processor,
                    structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=False,
    )  # fmt: skip
    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared,
        pass_foreign_args=True,
        processors=[structlog.stdlib.ProcessorFormatter.remove_processors_meta, renderer],
    )
    handler = logging.StreamHandler(stream or sys.stdout)
    handler.setFormatter(formatter)
    root = logging.getLogger()
    for h in list(root.handlers):
        if getattr(h, "_kundali", False):
            root.removeHandler(h)
    handler._kundali = True  # type: ignore[attr-defined]
    root.addHandler(handler)
    root.setLevel(level.upper())
    # uvicorn's access log prints raw paths with query strings: replaced by
    # api.middleware.RequestLog (route templates only).
    logging.getLogger("uvicorn.access").disabled = True
    # SQLAlchemy logs statements *and bound values* at INFO: never enable it.
    for name in ("sqlalchemy", "sqlalchemy.engine", "sqlalchemy.pool"):
        logging.getLogger(name).setLevel(logging.WARNING)
    for name in ("uvicorn", "uvicorn.error"):
        lg = logging.getLogger(name)
        lg.handlers.clear()
        lg.propagate = True
    _configured = True


def get_logger(name: str) -> Any:
    return structlog.get_logger(name)


# ---------------------------------------------------------------- Sentry


def sentry_before_send(event: dict[str, Any], hint: Any = None) -> dict[str, Any] | None:
    """Scrub a Sentry event: no request body, cookies, query string, user
    details or headers beyond a safe list; everything else scrubbed."""
    req = event.get("request")
    if isinstance(req, dict):
        req.pop("data", None)
        req.pop("cookies", None)
        req.pop("query_string", None)
        req.pop("env", None)
        headers = req.get("headers") or {}
        keep = {"content-type", "accept-language", "user-agent", "content-length"}
        req["headers"] = {k: v for k, v in headers.items() if k.lower() in keep}
        if isinstance(req.get("url"), str):
            req["url"] = _PARTICIPANT_PATH.sub(r"\1{token}", req["url"].split("?", 1)[0])
    if "user" in event:
        event["user"] = {}
    for frame_holder in _frames(event):
        frame_holder.pop("vars", None)
    for crumb in (event.get("breadcrumbs") or {}).get("values", []) or []:
        if isinstance(crumb, dict):
            crumb.pop("data", None)
            if isinstance(crumb.get("message"), str):
                crumb["message"] = scrub_text(crumb["message"])
    out = scrub(
        {k: v for k, v in event.items() if k not in ("request", "breadcrumbs", "exception")}
    )
    out["request"] = event.get("request")
    out["breadcrumbs"] = event.get("breadcrumbs")
    if "exception" in event:
        exc = event["exception"]
        for v in exc.get("values", []) if isinstance(exc, dict) else []:
            if isinstance(v.get("value"), str):
                v["value"] = scrub_text(v["value"])
        out["exception"] = exc
    return dict(out)


def _frames(event: dict[str, Any]) -> list[dict[str, Any]]:
    frames: list[dict[str, Any]] = []
    exc = event.get("exception")
    for v in exc.get("values", []) if isinstance(exc, dict) else []:
        st = v.get("stacktrace") or {}
        frames.extend(f for f in st.get("frames", []) if isinstance(f, dict))
    for th in (event.get("threads") or {}).get("values", []) or []:
        st = th.get("stacktrace") or {}
        frames.extend(f for f in st.get("frames", []) if isinstance(f, dict))
    return frames


def init_sentry(dsn: str | None, env: str, release: str, traces: float = 0.0) -> bool:
    """Start Sentry when a DSN is configured; returns whether it started."""
    if not dsn:
        return False
    import sentry_sdk

    sentry_sdk.init(
        dsn=dsn,
        environment=env,
        release=release,
        send_default_pii=False,
        include_local_variables=False,
        max_request_body_size="never",
        traces_sample_rate=traces,
        before_send=sentry_before_send,  # type: ignore[arg-type]
        before_send_transaction=sentry_before_send,  # type: ignore[arg-type]
    )
    return True
