"""Cursor pagination and conditional requests (ETag / Cache-Control).

Cursors are opaque base64url strings holding the sort key of the last item
returned (keyset pagination over a stable order), so items added or removed
between pages are neither skipped nor repeated. A cursor that cannot be
decoded is a 422 ``invalid_cursor``.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
from collections.abc import Callable, Sequence
from typing import Any, TypeVar

from fastapi import Request, Response

from api.problems import ApiError

T = TypeVar("T")
Key = tuple[str, ...]


def encode_cursor(key: Key) -> str:
    raw = json.dumps(list(key), separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode_cursor(cursor: str) -> Key:
    try:
        raw = base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4))
        value = json.loads(raw)
    except (binascii.Error, ValueError, UnicodeDecodeError) as exc:
        raise ApiError(422, "invalid_cursor") from exc
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ApiError(422, "invalid_cursor")
    return tuple(value)


def paginate(
    items: Sequence[T],
    key: Callable[[T], Key],
    cursor: str | None,
    limit: int,
    *,
    descending: bool = False,
) -> tuple[list[T], str | None]:
    """One page of ``items`` (already sorted by ``key``, ascending or
    descending) after ``cursor``; returns (page, next cursor or None)."""
    start = 0
    if cursor is not None:
        after = decode_cursor(cursor)
        start = len(items)
        for i, item in enumerate(items):
            k = key(item)
            if (k < after) if descending else (k > after):
                start = i
                break
    page = list(items[start : start + limit])
    more = start + limit < len(items)
    return page, encode_cursor(key(page[-1])) if more and page else None


def index_key(i: int) -> Key:
    """Sort key for positional pagination over a deterministic list."""
    return (f"{i:09d}",)


# ---------------------------------------------------------------- conditional requests


class NotModifiedError(Exception):
    """Raised to answer 304 Not Modified (handled in api.problems)."""

    def __init__(self, headers: dict[str, str]) -> None:
        super().__init__("not modified")  # i18n: ignore (exception id)
        self.headers = headers


def _etag(payload: bytes) -> str:
    return 'W/"' + hashlib.sha256(payload).hexdigest()[:32] + '"'


def _matches(request: Request, etag: str) -> bool:
    inm = request.headers.get("if-none-match")
    if not inm:
        return False
    tags = {t.strip() for t in inm.split(",")}
    return "*" in tags or etag in tags or etag.removeprefix("W/") in tags


def cache_control(*, max_age: int, public: bool = False) -> str:
    scope = "public" if public else "private"
    return f"{scope}, max-age={max(0, max_age)}, must-revalidate"  # i18n: ignore (HTTP header)


def conditional(
    request: Request,
    response: Response,
    envelope: Any,
    *,
    max_age: int,
    public: bool = False,
) -> None:
    """Set ETag + Cache-Control for an enveloped JSON response and raise
    NotModifiedError when the client already has it. The ETag covers the
    data, language and versions but not ``meta.generated_at``."""
    meta = envelope.meta.model_dump(mode="json", exclude={"generated_at"})
    body = envelope.data.model_dump_json().encode() + json.dumps(meta, sort_keys=True).encode()
    conditional_bytes(request, response, body, max_age=max_age, public=public)


def conditional_bytes(
    request: Request, response: Response, body: bytes, *, max_age: int, public: bool = False
) -> None:
    etag = _etag(body)
    headers = {"ETag": etag, "Cache-Control": cache_control(max_age=max_age, public=public)}
    if _matches(request, etag):
        raise NotModifiedError(headers)
    response.headers.update(headers)
