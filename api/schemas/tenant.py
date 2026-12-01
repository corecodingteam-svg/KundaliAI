"""Schemas for tenant applications (api.tenants)."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field

from api.schemas.common import ApiModel, Envelope
from api.schemas.profiles import ChartPreview
from content.reports.birth import BirthReport


class TenantKundli(ApiModel):
    """The full kundli for unsaved birth details: D1 chart, all vargas, dashas, panchang at birth,
    transits, Ashtakavarga, findings and the birth-chart report."""

    chart: ChartPreview
    report: BirthReport


class TenantKundliResponse(Envelope):
    data: TenantKundli


class TenantMe(ApiModel):
    """The calling tenant."""

    slug: str
    uid: str = Field(description="Internal uid of the acting tenant user")
    role: str


class TenantMeResponse(Envelope):
    data: TenantMe


# ---------------------------------------------------------------- admin (api.tenant_admin)

TenantRole = Literal["user", "tester"]


class TenantAdmin(ApiModel):
    """A tenant as admins see it. The Client Secret is never included."""

    slug: str
    name: str
    client_id: str = Field(description="Public Client ID (kp_<prefix>), sent as X-Client-Id")
    role: str
    rate_limit_per_minute: int
    is_active: bool = Field(description="False: every call with its credentials gets 401")
    users: int = Field(description="Tenant users seen so far (X-Tenant-User values)")
    created_at: datetime
    key_rotated_at: datetime | None = None


class TenantList(ApiModel):
    items: list[TenantAdmin]


class TenantCredentials(ApiModel):
    """New credentials. **The Client Secret is shown only in this response**; only its hash is
    stored, so a lost secret cannot be recovered, only rotated."""

    tenant: TenantAdmin
    client_id: str
    client_secret: str


class TenantCreateIn(ApiModel):
    slug: str = Field(
        min_length=3, max_length=40, description="3-40 lowercase letters, digits and dashes"
    )
    name: str = Field(min_length=1, max_length=120)
    role: TenantRole = "user"
    rate_limit_per_minute: int = Field(default=600, ge=1, le=100_000)


class TenantPatch(ApiModel):
    """Only the fields sent are changed. ``is_active`` enables or disables API access."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    role: TenantRole | None = None
    rate_limit_per_minute: int | None = Field(default=None, ge=1, le=100_000)
    is_active: bool | None = None


class TenantResponse(Envelope):
    data: TenantAdmin


class TenantListResponse(Envelope):
    data: TenantList


class TenantCredentialsResponse(Envelope):
    data: TenantCredentials
