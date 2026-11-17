"""Banned-phrase and health-wording check on API output (Stage 8).

Templates and i18n strings are checked in CI (scripts/i18n_check.py). This
middleware checks again at runtime, on every JSON response of a
prediction route (horoscopes, findings, yogas, doshas, questions,
matching, previews), so text from the optional LLM rephraser or a future
template edit can never reach a user with certainty, death/lifespan or
alarming health wording (content/safety/banned_phrases.yaml).

A string with a banned phrase is replaced by a neutral localised message,
the response gets ``X-Content-Guard: replaced=<n>`` and a warning is
logged with the route and the JSON path only (never the text). Text the
user typed is skipped: the echoed question (``text`` next to ``intake``),
matched keywords, profile names and notes.
"""

from __future__ import annotations

import json
import logging
from functools import lru_cache
from typing import Any

from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger(__name__)

GUARDED_PREFIXES = (
    "/v1/horoscope",
    "/v1/profiles/{profile_id}/horoscope",
    "/v1/profiles/{profile_id}/findings",
    "/v1/profiles/{profile_id}/yogas",
    "/v1/profiles/{profile_id}/doshas",
    "/v1/profiles/{profile_id}/report",
    "/v1/profiles/{profile_id}/questions",
    "/v1/matching",
    "/v1/charts/preview",
    "/v1/questions/preview",
    "/v1/console/profiles/{profile_id}/horoscope",
    "/v1/console/profiles/{profile_id}/questions",
)
# Keys whose values the user typed (never rewritten).
USER_KEYS = frozenset({"matched", "name", "note", "comment", "label", "place"})


@lru_cache(maxsize=1)
def _lists() -> dict[str, dict[str, list[str]]]:
    from content.checks import load_banned

    return load_banned()[0]


def check(data: Any, lang: str) -> tuple[Any, list[str]]:
    """(data with offending strings replaced, JSON paths replaced)."""
    from api.i18n import t
    from content.checks import banned_hits

    lists = _lists()
    replaced: list[str] = []
    withheld = t("guard.withheld", lang)

    def walk(value: Any, path: str, skip_text: bool) -> Any:
        if isinstance(value, dict):
            user_text = "intake" in value  # an Answer: its "text" is the user's question
            return {
                k: (
                    v
                    if k in USER_KEYS or (k == "text" and user_text)
                    else walk(v, f"{path}.{k}", skip_text)
                )
                for k, v in value.items()
            }
        if isinstance(value, list):
            return [walk(v, f"{path}[{i}]", skip_text) for i, v in enumerate(value)]
        if isinstance(value, str) and len(value) > 3 and banned_hits(value, lang, lists):
            replaced.append(path)
            return withheld
        return value

    return walk(data, "data", False), replaced


def _guarded(scope: Scope) -> bool:
    route = getattr(scope.get("route"), "path", "")
    return bool(route) and route.startswith(GUARDED_PREFIXES)


class OutputGuard:
    """ASGI middleware applying :func:`check` to guarded JSON responses."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        start: Message | None = None
        chunks: list[bytes] = []
        passthrough = False

        async def wrapped(message: Message) -> None:
            nonlocal start, passthrough
            if message["type"] == "http.response.start":
                headers = dict(message.get("headers", []))
                ctype = headers.get(b"content-type", b"")
                if (
                    not _guarded(scope)
                    or message["status"] >= 300
                    or not ctype.startswith(b"application/json")
                ):
                    passthrough = True
                    await send(message)
                    return
                start = message
                return
            if passthrough or message["type"] != "http.response.body":
                await send(message)
                return
            chunks.append(message.get("body", b""))
            if message.get("more_body"):
                return
            assert start is not None  # noqa: S101 (ASGI order)
            await self._flush(send, start, b"".join(chunks))

        await self.app(scope, receive, wrapped)

    @staticmethod
    async def _flush(send: Send, start: Message, body: bytes) -> None:
        headers = list(start.get("headers", []))
        try:
            doc = json.loads(body)
            lang = (doc.get("meta") or {}).get("language", "en")
            data, replaced = check(doc.get("data"), lang)
        except (ValueError, AttributeError):
            replaced = []
        if replaced:
            doc["data"] = data
            body = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
            headers = [(k, v) for k, v in headers if k.lower() != b"content-length"]
            headers += [
                (b"content-length", str(len(body)).encode()),
                (b"x-content-guard", f"replaced={len(replaced)}".encode()),
            ]
            logger.warning(
                "content guard replaced text",
                extra={"count": len(replaced), "paths": replaced[:10]},
            )
        await send({**start, "headers": headers})
        await send({"type": "http.response.body", "body": body})
