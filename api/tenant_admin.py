"""Tenant administration for admins (console Tenants page, ``/v1/admin/tenants``).

Register a tenant, list them, issue new credentials (rotate), enable or disable API access and
change the name, rate limit or role. A Client Secret is returned only when it is created or
rotated; only its hash is stored. Every change is written to the audit log with the admin's uid.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api import tenant_usage as usage
from api import tenants as t
from api.problems import ApiError
from api.schemas.tenant import (
    TenantAdmin,
    TenantCreateIn,
    TenantCredentials,
    TenantPatch,
    TenantUsageDetail,
    TenantUsageOverview,
    TenantUsageSummary,
    UsageTotals,
)
from db.models import Tenant, User
from db.repositories import AuditRepo


def _out(s: Session, row: Tenant) -> TenantAdmin:
    users = s.scalar(select(func.count()).select_from(User).where(User.tenant_id == row.id))
    return TenantAdmin(
        slug=row.slug,
        name=row.name,
        client_id=row.key_prefix,
        role=row.role,
        rate_limit_per_minute=row.rate_limit_per_minute,
        is_active=row.is_active,
        users=int(users or 0),
        created_at=row.created_at,
        key_rotated_at=row.key_rotated_at,
    )


def _get(s: Session, slug: str) -> Tenant:
    row = s.scalar(select(Tenant).where(Tenant.slug == slug))
    if row is None:
        raise ApiError(404, "tenant_not_found")
    return row


def _credentials(s: Session, row: Tenant, key: str) -> TenantCredentials:
    client_id, secret = t.split_key(key)
    return TenantCredentials(tenant=_out(s, row), client_id=client_id, client_secret=secret)


def list_tenants(s: Session) -> list[TenantAdmin]:
    return [_out(s, r) for r in s.scalars(select(Tenant).order_by(Tenant.slug))]


def create(s: Session, body: TenantCreateIn, actor: str) -> TenantCredentials:
    if not t.valid_slug(body.slug):
        raise ApiError(422, "invalid_tenant_slug")
    if s.scalar(select(Tenant).where(Tenant.slug == body.slug)) is not None:
        raise ApiError(409, "tenant_exists")
    key, prefix = t.new_key()
    row = Tenant(
        slug=body.slug,
        name=body.name.strip(),
        key_hash=t.hash_key(key),
        key_prefix=prefix,
        role=body.role,
        rate_limit_per_minute=body.rate_limit_per_minute,
    )
    s.add(row)
    s.flush()
    AuditRepo(s).record(actor, "tenant_create", "tenant", str(row.id), {"slug": row.slug})
    return _credentials(s, row, key)


def rotate(s: Session, slug: str, actor: str) -> TenantCredentials:
    row = _get(s, slug)
    key, prefix = t.new_key()
    row.key_hash, row.key_prefix, row.key_rotated_at = t.hash_key(key), prefix, datetime.now(UTC)
    s.flush()
    t.clear_cache()
    AuditRepo(s).record(actor, "tenant_rotate", "tenant", str(row.id), {"slug": row.slug})
    return _credentials(s, row, key)


def update(s: Session, slug: str, body: TenantPatch, actor: str) -> TenantAdmin:
    row = _get(s, slug)
    changes = body.model_dump(exclude_none=True)
    if "name" in changes:
        changes["name"] = changes["name"].strip()
    for field, value in changes.items():
        setattr(row, field, value)
    s.flush()
    t.clear_cache()
    if "is_active" in changes:
        action = "tenant_enable" if changes["is_active"] else "tenant_disable"
    else:
        action = "tenant_update"
    AuditRepo(s).record(
        actor, action, "tenant", str(row.id), {"slug": row.slug, "fields": sorted(changes)}
    )
    return _out(s, row)


def usage_overview(s: Session, days: int) -> TenantUsageOverview:
    """Calls, errors and response times of every tenant over the last ``days`` days."""
    usage.flush()  # this process's latest counts
    w = usage.window(days)
    stats = usage.summary(s, w)
    items = []
    for row in s.scalars(select(Tenant).order_by(Tenant.slug)):
        st = dict(stats.get(row.id) or usage._empty())
        last = st.pop("last_used_hour", None)
        items.append(
            TenantUsageSummary(
                slug=row.slug,
                name=row.name,
                client_id=row.key_prefix,
                is_active=row.is_active,
                last_used_at=last,
                **st,
            )
        )
    items.sort(key=lambda x: -x.calls)
    return TenantUsageOverview(days=days, since=w.start, items=items)


def usage_detail(s: Session, slug: str, days: int) -> TenantUsageDetail:
    """One tenant: totals, calls per day, per endpoint and per status code."""
    usage.flush()
    row = _get(s, slug)
    w = usage.window(days)
    d = usage.detail(s, row.id, w)
    return TenantUsageDetail(
        slug=row.slug,
        name=row.name,
        days=days,
        since=w.start,
        totals=UsageTotals(**d["totals"]),
        daily=d["daily"],
        endpoints=d["endpoints"],
        statuses=d["statuses"],
    )
