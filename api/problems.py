"""RFC 9457 problem+json errors with stable codes and localised titles."""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from api.i18n import negotiate_language, t
from api.schemas.common import FieldError, Problem

PROBLEM_MEDIA_TYPE = "application/problem+json"
PROBLEM_TYPE_BASE = "urn:kundali:problem:"

logger = logging.getLogger(__name__)

_STATUS_CODES = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    413: "payload_too_large",
    422: "validation_error",
    429: "rate_limited",
    501: "not_implemented",
    503: "ephemeris_unavailable",
}


class ApiError(Exception):
    """Raise from endpoints to return a problem response."""

    def __init__(
        self,
        status: int,
        code: str,
        detail: str | None = None,
        errors: list[FieldError] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(code)
        self.status = status
        self.code = code
        self.detail = detail
        self.errors = errors
        self.headers = headers or {}


def problem(
    status: int,
    code: str,
    lang: str,
    *,
    detail: str | None = None,
    instance: str | None = None,
    errors: list[FieldError] | None = None,
) -> Problem:
    """Build a Problem with a localised title."""
    return Problem(
        type=PROBLEM_TYPE_BASE + code,
        title=t(f"errors.{code}", lang),
        status=status,
        code=code,
        detail=detail,
        instance=instance,
        errors=errors,
    )


def _response(request: Request, p: Problem, headers: dict[str, str] | None = None) -> JSONResponse:
    return JSONResponse(
        p.model_dump(exclude_none=True),
        status_code=p.status,
        media_type=PROBLEM_MEDIA_TYPE,
        headers={
            "Content-Language": negotiate_language(request.headers.get("accept-language")),
            "Cache-Control": "no-store",
            **(headers or {}),
        },
    )


def _lang(request: Request) -> str:
    return negotiate_language(request.headers.get("accept-language"))


def install_handlers(app: FastAPI) -> None:
    """Register problem+json handlers on the app."""
    from fastapi.responses import Response

    from api.pagination import NotModifiedError

    @app.exception_handler(NotModifiedError)
    async def _not_modified(request: Request, exc: NotModifiedError) -> Response:
        return Response(status_code=304, headers=exc.headers)

    @app.exception_handler(ApiError)
    async def _api_error(request: Request, exc: ApiError) -> JSONResponse:
        return _response(
            request,
            problem(
                exc.status,
                exc.code,
                _lang(request),
                detail=exc.detail,
                instance=request.url.path,
                errors=exc.errors,
            ),
            exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def _validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [
            FieldError(loc=".".join(str(x) for x in e.get("loc", ())), msg=str(e.get("msg", "")))
            for e in exc.errors()
        ]
        return _response(
            request,
            problem(
                422, "validation_error", _lang(request), instance=request.url.path, errors=errors
            ),
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        code = _STATUS_CODES.get(exc.status_code, "bad_request")
        return _response(
            request, problem(exc.status_code, code, _lang(request), instance=request.url.path)
        )

    from sqlalchemy.exc import OperationalError
    from sqlalchemy.exc import TimeoutError as PoolTimeoutError

    @app.exception_handler(OperationalError)
    @app.exception_handler(PoolTimeoutError)
    async def _database(request: Request, exc: Exception) -> JSONResponse:
        # Database down or connection pool exhausted: temporary, retryable.
        logger.error("database unavailable on %s: %s", request.url.path, type(exc).__name__)
        return _response(
            request,
            problem(503, "database_unavailable", _lang(request), instance=request.url.path),
            {"Retry-After": "5"},
        )

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
        # Never echo internals (or birth data) to the client; log type only.
        logger.error("unhandled error on %s: %s", request.url.path, type(exc).__name__)
        return _response(
            request, problem(500, "internal_error", _lang(request), instance=request.url.path)
        )
