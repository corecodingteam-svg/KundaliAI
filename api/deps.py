"""Request dependencies: language, meta block, roles."""

from __future__ import annotations

import hmac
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
    """Response language from Accept-Language: any served language pack
    (exact tag, then base language), else English."""
    return negotiate_language(accept_language)


Lang = Annotated[str, Depends(language)]


def active_ruleset_version() -> str:
    """Ruleset in force: an explicit KUNDALI_RULESET_VERSION, else the loaded library's."""
    from rules.findings import default_library

    return get_settings().ruleset_version or default_library().version


def active_template_version() -> str:
    """Template set in force: an explicit KUNDALI_TEMPLATE_VERSION, else content/templates."""
    from content.templates import template_version

    return get_settings().template_version or template_version()


def horoscope_versions() -> Any:
    """All version fields for horoscopes (horoscope.models.Versions)."""
    from horoscope.service import versions

    return versions(
        active_ruleset_version(), active_template_version(), get_settings().model_version
    )


def version_headers(lang: str) -> dict[str, str]:
    """Version and language headers for non-JSON responses (images)."""
    m = build_meta(lang)
    return {
        "X-Engine-Version": m.engine_version,
        "X-Ruleset-Version": m.ruleset_version,
        "X-Template-Version": m.template_version,
        "X-Model-Version": m.model_version,
        "Content-Language": lang,
    }


def build_meta(lang: str) -> Meta:
    """Meta block for a response generated now."""
    s = get_settings()
    return Meta(
        engine_version=engine_version,
        ruleset_version=active_ruleset_version(),
        template_version=active_template_version(),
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


INTERNAL_ENVS = ("dev", "staging")


def require_role(minimum: Role) -> Any:
    """Dependency enforcing a minimum role for internal endpoints.

    Until Firebase verification lands (Stage 8):

    * internal endpoints exist only in ``dev`` and ``staging``; any other
      environment (prod) answers 401;
    * the Test & Validation Console authenticates with ``X-Console-Token``
      (``KUNDALI_CONSOLE_API_TOKEN``, constant-time compare) as tester;
    * in ``dev`` only, ``X-Dev-Role: tester|admin`` is also accepted.
    """

    def check(
        x_dev_role: Annotated[str | None, Header(include_in_schema=False)] = None,
        x_console_token: Annotated[str | None, Header(include_in_schema=False)] = None,
    ) -> Role:
        s = get_settings()
        if s.env not in INTERNAL_ENVS:
            raise ApiError(
                401, "unauthorized", "Internal endpoints require Firebase auth (Stage 8)"
            )
        role: Role | None = None
        if x_console_token is not None:
            if not s.console_api_token or not hmac.compare_digest(
                x_console_token.encode(), s.console_api_token.encode()
            ):
                raise ApiError(401, "unauthorized", "Invalid console token")
            role = Role.TESTER
        elif s.env == "dev" and x_dev_role:
            try:
                role = Role(x_dev_role)
            except ValueError as exc:
                raise ApiError(401, "unauthorized", "X-Dev-Role must be tester or admin") from exc
        if role is None:
            raise ApiError(401, "unauthorized", "Tester credentials required")
        if _RANK[role] < _RANK[minimum]:
            raise ApiError(403, "forbidden", f"Requires role {minimum.value}")
        return role

    return Depends(check)


def not_implemented(stage: str) -> ApiError:
    """Error for draft endpoints (contract published, implementation pending)."""
    return ApiError(501, "not_implemented", f"Draft endpoint; implemented in {stage}")
