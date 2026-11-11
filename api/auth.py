"""Authentication and roles (Stage 8).

Every non-public endpoint needs a caller:

* **Firebase ID token** (all environments): ``Authorization: Bearer <token>``,
  verified with firebase-admin against project ``KUNDALI_FIREBASE_PROJECT_ID``
  (signature from Google's public keys, expiry, audience, issuer). The role
  comes from the ``role`` custom claim (``tester`` | ``admin``; set with
  ``scripts/set_role.py``); anything else is a plain user.
* **Firebase Auth Emulator** (local only): with ``FIREBASE_AUTH_EMULATOR_HOST``
  set, firebase-admin accepts the emulator's unsigned tokens. Outside dev
  that variable makes every token fail (503), never pass.
* **Local development only** (``KUNDALI_ENV=dev``):
  ``X-Console-Token`` (the console's shared secret, tester role) and
  ``X-Dev-User`` / ``X-Dev-Role`` (any uid and role, no token). They are
  ignored in staging and prod.

Tester endpoints (console, previews) exist only in dev and staging; in prod
they answer 404. Admin endpoints work everywhere with the admin claim.

The internal user row is created on the first authenticated call. The
Firebase uid is stored; no email, name or phone number is ever read or kept.
"""

from __future__ import annotations

import contextlib
import hmac
import logging
import os
from dataclasses import dataclass, field
from enum import StrEnum
from functools import lru_cache
from typing import TYPE_CHECKING, Annotated, Any, Literal

from fastapi import Depends, Request

from api.problems import ApiError
from api.settings import get_settings

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from db.models import User

logger = logging.getLogger(__name__)

INTERNAL_ENVS = ("dev", "staging")
BEARER = "bearer"
CLOCK_SKEW_SECONDS = 10
UID_MAX = 128
# Internal (non-Firebase) users: console subjects, imported cases, dev callers.
RESERVED_UIDS = ("console:", "import:", "dev:")
DEV_HEADERS = ("x-console-token", "x-dev-user", "x-dev-role")


class Role(StrEnum):
    """Caller roles (Firebase custom claim ``role``)."""

    USER = "user"
    TESTER = "tester"
    ADMIN = "admin"


RANK = {Role.USER: 0, Role.TESTER: 1, Role.ADMIN: 2}


@dataclass(frozen=True)
class Caller:
    """The authenticated caller of one request."""

    uid: str
    role: Role
    via: Literal["firebase", "console", "dev"]
    claims: dict[str, Any] = field(default_factory=dict, repr=False)


def role_from_claims(claims: dict[str, Any]) -> Role:
    """``role`` custom claim -> Role (unknown values are plain users)."""
    value = claims.get("role")
    if value in (Role.TESTER.value, Role.ADMIN.value):
        return Role(value)
    return Role.USER


# ---------------------------------------------------------------- Firebase


@lru_cache(maxsize=1)
def firebase_app() -> Any:
    """The firebase-admin app for this process (named, so tests can reset it).

    The service account (``KUNDALI_FIREBASE_CREDENTIALS``) is optional: ID
    token verification needs only the project id and Google's public keys.
    """
    import firebase_admin
    from firebase_admin import credentials

    class _Anonymous(credentials.Base):
        """No service account: enough for ID token verification (public keys)."""

        def get_credential(self) -> Any:
            from google.auth.credentials import AnonymousCredentials

            return AnonymousCredentials()

    s = get_settings()
    cred = (
        credentials.Certificate(s.firebase_credentials) if s.firebase_credentials else _Anonymous()
    )
    return firebase_admin.initialize_app(
        cred, options={"projectId": s.firebase_project_id}, name="kundali"
    )


def reset_firebase_app() -> None:
    """Drop the cached app (tests and settings changes)."""
    import firebase_admin

    if firebase_app.cache_info().currsize:
        with contextlib.suppress(ValueError):
            firebase_admin.delete_app(firebase_app())
    firebase_app.cache_clear()


def _unauthorized(code: str) -> ApiError:
    return ApiError(401, code, headers={"WWW-Authenticate": 'Bearer realm="kundali"'})


def verify_firebase_token(token: str) -> dict[str, Any]:
    """Verified claims of a Firebase ID token, or a 401/503 problem.

    Error messages from the library are never echoed: they may contain the
    token or its claims.
    """
    from firebase_admin import auth

    s = get_settings()
    if os.environ.get("FIREBASE_AUTH_EMULATOR_HOST") and s.env != "dev":
        # firebase-admin accepts unsigned emulator tokens when this is set.
        logger.error("FIREBASE_AUTH_EMULATOR_HOST is set outside dev: refusing all tokens")
        raise ApiError(503, "auth_unavailable")
    try:
        claims: dict[str, Any] = auth.verify_id_token(
            token,
            app=firebase_app(),
            check_revoked=s.firebase_check_revoked,
            clock_skew_seconds=CLOCK_SKEW_SECONDS,
        )
    except auth.ExpiredIdTokenError as exc:
        raise _unauthorized("token_expired") from exc
    except auth.RevokedIdTokenError as exc:
        raise _unauthorized("token_revoked") from exc
    except auth.UserDisabledError as exc:
        raise _unauthorized("user_disabled") from exc
    except auth.CertificateFetchError as exc:
        logger.warning("firebase public keys unavailable")
        raise ApiError(503, "auth_unavailable") from exc
    except (auth.InvalidIdTokenError, ValueError) as exc:
        raise _unauthorized("invalid_token") from exc
    uid = claims.get("uid") or claims.get("sub")
    if (
        not isinstance(uid, str)
        or not 0 < len(uid) <= UID_MAX
        or uid == "console"
        or uid.startswith(RESERVED_UIDS)
    ):
        raise _unauthorized("invalid_token")
    return claims


# ---------------------------------------------------------------- resolution


def _dev_caller(request: Request) -> Caller | None:
    """Local-development shortcuts (never outside env=dev)."""
    s = get_settings()
    token = request.headers.get("x-console-token")
    if token is not None:
        if not s.console_api_token or not hmac.compare_digest(
            token.encode(), s.console_api_token.encode()
        ):
            raise _unauthorized("invalid_token")
        return Caller(uid="console", role=Role.TESTER, via="console")
    user, role = request.headers.get("x-dev-user"), request.headers.get("x-dev-role")
    if not user and not role:
        return None
    try:
        r = Role(role) if role else Role.USER
    except ValueError as exc:
        raise _unauthorized("invalid_token") from exc
    name = (user or r.value).strip()[:64]
    return Caller(uid=f"dev:{name}", role=r, via="dev")


def resolve_caller(request: Request) -> Caller:
    """The caller of this request (cached on ``request.state``), or 401."""
    cached = getattr(request.state, "caller", None)
    if isinstance(cached, Caller):
        return cached
    header = request.headers.get("authorization")
    caller: Caller | None = None
    dev = get_settings().env == "dev"
    if dev and any(request.headers.get(h) for h in DEV_HEADERS):
        caller = _dev_caller(request)  # explicit dev headers win locally (contract tests)
    elif header:
        scheme, _, token = header.partition(" ")
        if scheme.lower() != BEARER or not token.strip():
            raise _unauthorized("invalid_token")
        claims = verify_firebase_token(token.strip())
        caller = Caller(
            uid=str(claims.get("uid") or claims["sub"]),
            role=role_from_claims(claims),
            via="firebase",
            claims=claims,
        )
    elif dev:
        caller = _dev_caller(request)
    if caller is None:
        raise _unauthorized("unauthorized")
    from api.ratelimit import limit_user

    limit_user(caller.uid)
    request.state.caller = caller
    return caller


def authenticated(request: Request) -> Caller:
    """Dependency: any signed-in caller."""
    return resolve_caller(request)


AuthCaller = Annotated[Caller, Depends(authenticated)]


def require_role(minimum: Role, *, internal: bool = False) -> Any:
    """Dependency enforcing a minimum role. ``internal`` endpoints (console,
    previews) exist only in dev and staging: 404 elsewhere, before auth."""

    def check(request: Request) -> Role:
        if internal and get_settings().env not in INTERNAL_ENVS:
            raise ApiError(404, "not_found")
        caller = resolve_caller(request)
        if RANK[caller.role] < RANK[minimum]:
            raise ApiError(403, "forbidden")
        return caller.role

    return Depends(check)


def heavy(request: Request) -> None:
    """Dependency for expensive operations: a tighter per-user limit."""
    from api.ratelimit import limit_heavy

    limit_heavy(resolve_caller(request).uid)


# ---------------------------------------------------------------- users


def user_for(session: Session, caller: Caller, language: str) -> User:
    """The internal user for a caller, created on the first call. The role
    column mirrors the custom claim (the claim stays the source of truth)."""
    from db.repositories import UserRepo

    user = UserRepo(session).get_or_create(caller.uid, language)
    if user.roles != [caller.role.value]:
        user.roles = [caller.role.value]
        session.flush()
    return user
