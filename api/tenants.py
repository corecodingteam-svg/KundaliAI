"""Multi-tenant API keys.

A tenant is a client application (for example the GrahVarta backend) that calls this API
server-to-server. It sends::

    X-Client-Id: kp_<prefix>                  (required, with X-Client-Secret)
    X-Client-Secret: <secret>
    X-Tenant-User: <its own user id>          (optional; default "service")

Internally the pair is one key, ``kp_<prefix>_<secret>``, and only its SHA-256 is stored.

Only the SHA-256 of the key is stored (``tenants.key_hash``). The caller becomes
``tenant:<slug>:<tenant user>``, so every tenant's users, profiles and charts are separate from
other tenants and from the app's own accounts. Tenants are registered, rotated, enabled and disabled
in the console's Tenants page (admin role, ``/v1/admin/tenants``) or with ``scripts/tenant.py``.
"""

from __future__ import annotations

import hashlib
import re
import secrets
import time
import uuid
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

KEY_PREFIX = "kp_"
CLIENT_ID_RE = re.compile(r"^kp_[0-9a-f]{8}$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,38}[a-z0-9]$")
TENANT_USER_RE = re.compile(r"^[A-Za-z0-9_.:@-]{1,64}$")  # i18n: ignore (pattern)
CACHE_SECONDS = 30.0


@dataclass(frozen=True)
class TenantInfo:
    """The parts of a tenant row needed per request (cached)."""

    id: uuid.UUID
    slug: str
    role: str
    rate_limit_per_minute: int


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def new_key() -> tuple[str, str]:
    """A fresh API key and its display prefix (``kp_ab12cd34``)."""
    prefix = secrets.token_hex(4)
    return f"{KEY_PREFIX}{prefix}_{secrets.token_urlsafe(32)}", f"{KEY_PREFIX}{prefix}"


def split_key(key: str) -> tuple[str, str]:
    """A key as the Client ID (``kp_<prefix>``, public) and the Client Secret (shown once)."""
    # kp_<prefix>_<secret>: the secret itself may contain "_" (urlsafe base64), so split after
    # the prefix rather than at the last underscore.
    head, _, rest = key.partition("_")
    prefix, _, secret = rest.partition("_")
    return f"{head}_{prefix}", secret


def join_key(client_id: str, client_secret: str) -> str | None:
    """The API key for a Client ID + Client Secret pair (None when the Client ID is malformed)."""
    client_id, client_secret = client_id.strip(), client_secret.strip()
    if not CLIENT_ID_RE.match(client_id) or not client_secret or len(client_secret) > 120:
        return None
    return f"{client_id}_{client_secret}"


def valid_slug(slug: str) -> bool:
    return bool(SLUG_RE.match(slug))


def tenant_uid(slug: str, tenant_user: str | None) -> str:
    """Internal uid of a tenant's user (``tenant:<slug>:<user>``)."""
    return f"tenant:{slug}:{tenant_user or 'service'}"


_cache: dict[str, tuple[float, TenantInfo | None]] = {}


def clear_cache() -> None:
    _cache.clear()


def _load(key_hash: str) -> TenantInfo | None:
    from sqlalchemy import select

    from api.settings import get_settings
    from db.models import Tenant
    from db.session import session_scope

    with session_scope(get_settings().database_url) as s:
        row = s.scalar(select(Tenant).where(Tenant.key_hash == key_hash, Tenant.is_active))
        if row is None:
            return None
        return TenantInfo(row.id, row.slug, row.role, row.rate_limit_per_minute)


def lookup(key: str) -> TenantInfo | None:
    """The active tenant for an API key (cached ~30 s; a revoked key stops working within that)."""
    if not key.startswith(KEY_PREFIX) or len(key) > 200:
        return None
    h = hash_key(key)
    now = time.monotonic()
    hit = _cache.get(h)
    if hit is not None and now - hit[0] < CACHE_SECONDS:
        return hit[1]
    info = _load(h)
    _cache[h] = (now, info)
    return info


def ensure_user_tenant(session: Session, user_id: uuid.UUID, tenant_id: uuid.UUID) -> None:
    """Stamp a tenant user's row with its tenant (first use)."""
    from sqlalchemy import update

    from db.models import User

    session.execute(
        update(User).where(User.id == user_id, User.tenant_id.is_(None)).values(tenant_id=tenant_id)
    )
