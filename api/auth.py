"""Authentication and roles.

Every non-public endpoint needs a caller:

* **Access token** (all environments): ``Authorization: Bearer <token>``, issued by
  ``POST /v1/auth/login`` / ``register`` / ``refresh`` (api.accounts: HS256, 15 minutes). The role
  (``user`` | ``tester`` | ``admin``) is in the token; it is stored on the account and changed with
  ``scripts/set_role.py``, taking effect at the next refresh.
* **Local development only** (``KUNDALI_ENV=dev``):
  ``X-Console-Token`` (the console's shared secret, tester role) and
  ``X-Dev-User`` / ``X-Dev-Role`` (any uid and role, no token). They are
  ignored in staging and prod.

Tester endpoints marked ``internal`` exist only in dev and staging; in prod
they answer 404 unless ``KUNDALI_INTERNAL_ENDPOINTS_IN_PROD`` is set. Admin
endpoints work everywhere with the admin role.
"""

from __future__ import annotations

import hmac
import logging
from dataclasses import dataclass, field
from enum import StrEnum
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
DEV_HEADERS = ("x-console-token", "x-dev-user", "x-dev-role")


class Role(StrEnum):
    """Caller roles (stored on the account, carried in the access token)."""

    USER = "user"
    TESTER = "tester"
    ADMIN = "admin"


RANK = {Role.USER: 0, Role.TESTER: 1, Role.ADMIN: 2}


@dataclass(frozen=True)
class Caller:
    """The authenticated caller of one request."""

    uid: str
    role: Role
    via: Literal["account", "console", "dev", "tenant"]
    claims: dict[str, Any] = field(default_factory=dict, repr=False)
    tenant_id: Any = None  # uuid.UUID for tenant callers (api.tenants)
    tenant_slug: str | None = None


def role_from_claims(claims: dict[str, Any]) -> Role:
    """``role`` claim -> Role (unknown values are plain users)."""
    value = claims.get("role")
    if value in (Role.TESTER.value, Role.ADMIN.value):
        return Role(value)
    return Role.USER


def _unauthorized(code: str) -> ApiError:
    return ApiError(401, code, headers={"WWW-Authenticate": 'Bearer realm="kundali"'})


def verify_access_token(token: str) -> dict[str, Any]:
    """Verified claims of an access token, or a 401/503 problem."""
    from api.accounts import AuthConfigError, InvalidTokenError, verify_token

    try:
        return verify_token(token, "access")
    except InvalidTokenError as exc:
        raise _unauthorized(exc.code) from exc
    except AuthConfigError as exc:
        logger.error("auth keys not configured: %s", exc)
        raise ApiError(503, "auth_unavailable") from exc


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


def _tenant_caller(request: Request, api_key: str) -> Caller:
    """A tenant application calling with its Client ID + Client Secret (joined into ``api_key``,
    api.tenants), acting for one of its users
    (``X-Tenant-User``) or for itself."""
    from api import tenants
    from api.ratelimit import hit

    info = tenants.lookup(api_key.strip())
    if info is None:
        raise _unauthorized("invalid_api_key")
    tenant_user = request.headers.get("x-tenant-user")
    if tenant_user is not None and not tenants.TENANT_USER_RE.match(tenant_user):
        raise ApiError(400, "invalid_tenant_user")
    request.state.tenant_id = info.id  # usage is counted even when the rate limit refuses it
    hit("tenant", info.slug, info.rate_limit_per_minute)
    try:
        role = Role(info.role)
    except ValueError:
        role = Role.USER
    if role is Role.ADMIN:  # a tenant key never carries admin rights
        role = Role.TESTER
    return Caller(
        uid=tenants.tenant_uid(info.slug, tenant_user),
        role=role,
        via="tenant",
        tenant_id=info.id,
        tenant_slug=info.slug,
    )


def resolve_caller(request: Request) -> Caller:
    """The caller of this request (cached on ``request.state``), or 401."""
    cached = getattr(request.state, "caller", None)
    if isinstance(cached, Caller):
        return cached
    header = request.headers.get("authorization")
    client_id, client_secret = (
        request.headers.get("x-client-id"),
        request.headers.get("x-client-secret"),
    )
    api_key: str | None = None
    if client_id or client_secret:
        from api.tenants import join_key

        api_key = join_key(client_id or "", client_secret or "")
        if api_key is None:
            raise _unauthorized("invalid_api_key")
    caller: Caller | None = None
    dev = get_settings().env == "dev"
    if api_key:
        caller = _tenant_caller(request, api_key)
    elif dev and any(request.headers.get(h) for h in DEV_HEADERS):
        caller = _dev_caller(request)  # explicit dev headers win locally (contract tests)
    elif header:
        scheme, _, token = header.partition(" ")
        if scheme.lower() != BEARER or not token.strip():
            raise _unauthorized("invalid_token")
        claims = verify_access_token(token.strip())
        caller = Caller(
            uid=str(claims["sub"]), role=role_from_claims(claims), via="account", claims=claims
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


def require_tenant(request: Request) -> Caller:
    """Dependency: a tenant application (API key), or an admin trying the endpoint out."""
    caller = resolve_caller(request)
    if caller.via != "tenant" and caller.role is not Role.ADMIN:
        raise ApiError(403, "tenant_key_required")
    return caller


def require_role(minimum: Role, *, internal: bool = False) -> Any:
    """Dependency enforcing a minimum role. ``internal`` endpoints (console,
    previews) exist only in dev and staging: 404 elsewhere, before auth."""

    def check(request: Request) -> Role:
        s = get_settings()
        if internal and s.env not in INTERNAL_ENVS and not s.internal_endpoints_in_prod:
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
    """The internal user for a caller. Accounts exist already (registered); console and dev
    callers get an internal user on first use. For accounts the stored role is the source of
    truth (the token's copy can be up to 15 minutes old); dev/console callers set theirs."""
    from sqlalchemy import select

    from db.models import User as UserModel
    from db.repositories import UserRepo

    if caller.via == "account":
        # Never re-create an account from a token: a deleted account stays deleted.
        found = session.scalar(select(UserModel).where(UserModel.uid == caller.uid))
        if found is None:
            raise _unauthorized("invalid_token")
        return found
    user = UserRepo(session).get_or_create(caller.uid, language)
    if caller.via == "tenant" and user.tenant_id is None:
        from api.tenants import ensure_user_tenant

        ensure_user_tenant(session, user.id, caller.tenant_id)
        session.refresh(user)
    if user.roles != [caller.role.value]:
        user.roles = [caller.role.value]
        session.flush()
    return user
