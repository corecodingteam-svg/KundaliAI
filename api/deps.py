"""Request dependencies: language, meta block, roles."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Any

from fastapi import Depends, Header

from api.i18n import negotiate_language
from api.problems import ApiError
from api.schemas.common import Meta
from api.settings import get_settings
from engine import __version__ as engine_version


def language(
    accept_language: Annotated[str | None, Header(include_in_schema=False)] = None,
) -> str:
    """Response language from Accept-Language (en, hi; fallback en)."""
    return negotiate_language(accept_language)


Lang = Annotated[str, Depends(language)]


def build_meta(lang: str) -> Meta:
    """Meta block for a response generated now."""
    s = get_settings()
    return Meta(
        engine_version=engine_version,
        ruleset_version=s.ruleset_version,
        template_version=s.template_version,
        model_version=s.model_version,
        language=lang,
        generated_at=datetime.now(UTC),
    )


class Role(StrEnum):
    """Caller roles (from Firebase custom claims from Stage 8)."""

    USER = "user"
    TESTER = "tester"
    ADMIN = "admin"


_RANK = {Role.USER: 0, Role.TESTER: 1, Role.ADMIN: 2}


def require_role(minimum: Role) -> Any:
    """Dependency enforcing a minimum role.

    Until Firebase verification lands (Stage 8), roles are accepted ONLY in the
    ``dev`` environment via the ``X-Dev-Role`` header; in any other environment
    internal endpoints are closed (401). This keeps tester/admin endpoints
    unreachable outside local development.
    """

    def check(
        x_dev_role: Annotated[str | None, Header(include_in_schema=False)] = None,
    ) -> Role:
        if get_settings().env != "dev":
            raise ApiError(
                401, "unauthorized", "Internal endpoints require Firebase auth (Stage 8)"
            )
        try:
            role = Role(x_dev_role or "")
        except ValueError as exc:
            raise ApiError(401, "unauthorized", "Send X-Dev-Role: tester|admin (dev only)") from exc
        if _RANK[role] < _RANK[minimum]:
            raise ApiError(403, "forbidden", f"Requires role {minimum.value}")
        return role

    return Depends(check)


def not_implemented(stage: str) -> ApiError:
    """Error for draft endpoints (contract published, implementation pending)."""
    return ApiError(501, "not_implemented", f"Draft endpoint; implemented in {stage}")
