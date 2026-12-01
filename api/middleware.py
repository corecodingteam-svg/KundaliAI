"""HTTP middleware (pure ASGI): request logs, security headers, body size
limit, per-IP rate limit and gzip/brotli compression.

Order (outermost first): RequestLog -> SecurityHeaders -> CORS ->
BodyLimit -> IpRateLimit -> Compression -> app. See ``install``.
"""

from __future__ import annotations

import gzip
import logging
import time
import uuid
from typing import Any

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from api.settings import get_settings

logger = logging.getLogger("api.request")

COMPRESS_MIN_BYTES = 512
COMPRESSIBLE = ("application/json", "application/problem+json", "image/svg+xml", "text/")


def _header(scope: Scope, name: bytes) -> str | None:
    for k, v in scope.get("headers", []):
        if k == name:
            return str(v.decode("latin-1"))
    return None


async def _send_problem(
    scope: Scope, send: Send, status: int, code: str, headers: dict[str, str] | None = None
) -> None:
    from api.i18n import negotiate_language
    from api.problems import PROBLEM_MEDIA_TYPE, problem

    lang = negotiate_language(_header(scope, b"accept-language"))
    body = (
        problem(status, code, lang, instance=scope.get("path"))
        .model_dump_json(exclude_none=True)
        .encode()
    )
    hdrs = [
        (b"content-type", PROBLEM_MEDIA_TYPE.encode()),
        (b"content-length", str(len(body)).encode()),
        (b"content-language", lang.encode()),
        (b"cache-control", b"no-store"),
    ] + [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()]
    await send({"type": "http.response.start", "status": status, "headers": hdrs})
    await send({"type": "http.response.body", "body": body})


class RequestLog:
    """One JSON log line per request: method, route template, status,
    duration and a request id. Never the raw path, query string, headers
    or bodies. The pseudonymous internal user id is logged when known."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        rid = uuid.uuid4().hex[:16]
        start = time.perf_counter()
        status = 500

        async def wrapped(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                message.setdefault("headers", [])
                message["headers"] = [*message["headers"], (b"x-request-id", rid.encode())]
            await send(message)

        try:
            await self.app(scope, receive, wrapped)
        finally:
            route = scope.get("route")
            template = getattr(route, "path", None) or "unmatched"
            state = scope.get("state") or {}
            caller = state.get("caller") if isinstance(state, dict) else None
            duration_ms = (time.perf_counter() - start) * 1000
            tenant_id = state.get("tenant_id") if isinstance(state, dict) else None
            if tenant_id is not None:
                await _count_tenant_call(
                    tenant_id, scope.get("method") or "", template, status, duration_ms
                )
            logger.info(
                "request",
                extra={
                    "request_id": rid,
                    "method": scope.get("method"),
                    "route": template,
                    "status": status,
                    "duration_ms": round(duration_ms, 1),
                    "role": getattr(caller, "role", None),
                },
            )


async def _count_tenant_call(
    tenant_id: Any, method: str, route: str, status: int, ms: float
) -> None:
    """Count a tenant call (api.tenant_usage); write the buffer off the event loop when due."""
    from api import tenant_usage

    try:
        if tenant_usage.record(tenant_id, method, route, status, ms):
            import anyio

            await anyio.to_thread.run_sync(tenant_usage.flush)
    except Exception:
        logger.warning("tenant usage: count failed", exc_info=True)


class SecurityHeaders:
    """Baseline response headers for an API (no HTML is served)."""

    def __init__(self, app: ASGIApp, hsts: bool) -> None:
        self.app = app
        self.hsts = hsts

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        docs = str(scope.get("path", "")).startswith("/v1/docs")

        async def wrapped(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                names = {k.lower() for k, _ in headers}
                extra = [
                    (b"x-content-type-options", b"nosniff"),
                    (b"referrer-policy", b"no-referrer"),
                    (b"x-frame-options", b"DENY"),
                ]
                if not docs:
                    extra.append(
                        (b"content-security-policy", b"default-src 'none'; frame-ancestors 'none'")
                    )
                if self.hsts:
                    extra.append((b"strict-transport-security", b"max-age=31536000"))
                if b"cache-control" not in names:
                    extra.append((b"cache-control", b"no-store"))
                message["headers"] = headers + [e for e in extra if e[0] not in names]
            await send(message)

        await self.app(scope, receive, wrapped)


class BodyLimit:
    """413 for request bodies over ``max_bytes`` (declared or streamed)."""

    def __init__(self, app: ASGIApp, max_bytes: int) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        declared = _header(scope, b"content-length")
        if declared is not None:
            try:
                too_big = int(declared) > self.max_bytes
            except ValueError:
                too_big = True
            if too_big:
                await _send_problem(scope, send, 413, "payload_too_large")
                return
        seen = 0
        started = False

        async def limited() -> Message:
            nonlocal seen
            message = await receive()
            if message["type"] == "http.request":
                seen += len(message.get("body", b""))
                if seen > self.max_bytes:
                    raise _TooLargeError
            return message

        async def tracking(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, limited, tracking)
        except _TooLargeError:
            if not started:
                await _send_problem(scope, send, 413, "payload_too_large")


class _TooLargeError(Exception):
    pass


class IpRateLimit:
    """Per-IP request limit (abuse protection; see api.ratelimit)."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("path") == "/v1/health":
            await self.app(scope, receive, send)
            return
        from api.problems import ApiError
        from api.ratelimit import limit_ip

        client = scope.get("client")
        ip = client[0] if client else "unknown"
        try:
            limit_ip(ip)
        except ApiError as exc:
            await _send_problem(scope, send, exc.status, exc.code, exc.headers)
            return
        await self.app(scope, receive, send)


class Compression:
    """Brotli (preferred) or gzip for JSON/SVG responses of 512+ bytes.

    Buffers the response (API responses are small) so ETag and
    Content-Length stay correct. ETags are weak (W/...) and computed on the
    uncompressed body, so they match across encodings.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    @staticmethod
    def _choose(accept: str | None) -> str | None:
        """Pick br or gzip from Accept-Encoding (q=0 means "not acceptable")."""
        prefs: dict[str, float] = {}
        for part in (accept or "").split(","):
            name, _, params = part.strip().partition(";")
            q = 1.0
            params = params.strip().replace(" ", "")
            if params.startswith("q="):
                try:
                    q = float(params[2:])
                except ValueError:
                    q = 0.0
            if name:
                prefs[name.lower()] = q
        for enc in ("br", "gzip"):
            if prefs.get(enc, 0.0) > 0:
                return enc
        return None

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        encoding = self._choose(_header(scope, b"accept-encoding"))
        if encoding is None:
            await self.app(scope, receive, self._vary(send))
            return
        start: Message | None = None
        chunks: list[bytes] = []

        async def buffering(message: Message) -> None:
            nonlocal start
            if message["type"] == "http.response.start":
                start = message
                return
            if message["type"] == "http.response.body":
                chunks.append(message.get("body", b""))
                if message.get("more_body"):
                    return
                assert start is not None  # noqa: S101 (ASGI order)
                await self._flush(send, start, b"".join(chunks), encoding)
                return
            await send(message)

        await self.app(scope, receive, buffering)

    @staticmethod
    def _vary(send: Send) -> Send:
        async def wrapped(message: Message) -> None:
            if message["type"] == "http.response.start":
                message["headers"] = [*message.get("headers", []), (b"vary", b"Accept-Encoding")]
            await send(message)

        return wrapped

    @staticmethod
    async def _flush(send: Send, start: Message, body: bytes, encoding: str) -> None:
        headers = [(k, v) for k, v in start.get("headers", [])]
        names = {k.lower(): v for k, v in headers}
        ctype = names.get(b"content-type", b"").decode("latin-1")
        ok = (
            len(body) >= COMPRESS_MIN_BYTES
            and b"content-encoding" not in names
            and ctype.startswith(COMPRESSIBLE)
            and start["status"] not in (204, 304)
        )
        if ok:
            if encoding == "br":
                import brotli

                body = brotli.compress(body, quality=5)
            else:
                body = gzip.compress(body, compresslevel=6, mtime=0)
            headers = [(k, v) for k, v in headers if k.lower() != b"content-length"]
            headers += [
                (b"content-encoding", encoding.encode()),
                (b"content-length", str(len(body)).encode()),
            ]
        headers.append((b"vary", b"Accept-Encoding"))
        await send({**start, "headers": headers})
        await send({"type": "http.response.body", "body": body})


def install(app: FastAPI) -> None:
    """Add the middleware stack (last added = outermost)."""
    s = get_settings()
    app.add_middleware(Compression)
    app.add_middleware(IpRateLimit)
    app.add_middleware(BodyLimit, max_bytes=s.max_body_bytes)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(s.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept-Language", "If-None-Match"],
        expose_headers=[
            "ETag",
            "Retry-After",
            "X-Request-Id",
            "Content-Language",
            "X-Engine-Version",
            "X-Ruleset-Version",
            "X-Template-Version",
            "X-Model-Version",
        ],  # fmt: skip
        max_age=600,
    )
    app.add_middleware(SecurityHeaders, hsts=s.env in ("staging", "prod"))
    app.add_middleware(RequestLog)


def configure(app: FastAPI) -> None:
    """Logging + Sentry for the API process."""
    from api.observability import configure_logging, init_sentry
    from engine import __version__

    s = get_settings()
    configure_logging(s.log_level, s.log_json)
    init_sentry(s.sentry_dsn, s.env, __version__, s.sentry_traces_sample_rate)
