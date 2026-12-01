"""Schemas for tenant applications (api.tenants)."""

from __future__ import annotations

from datetime import date, datetime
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


# ---------------------------------------------------------------- admin: usage (api.tenant_usage)


class UsageTotals(ApiModel):
    calls: int
    successful: int = Field(description="Status below 400")
    client_errors: int = Field(description="4xx other than 429 (bad input, not found, ...)")
    server_errors: int = Field(description="5xx")
    rate_limited: int = Field(description="429: over the tenant's requests-per-minute limit")
    avg_ms: float = Field(description="Average response time, milliseconds")
    max_ms: float = Field(description="Slowest call, milliseconds")


class TenantUsageSummary(UsageTotals):
    slug: str
    name: str
    client_id: str
    is_active: bool
    last_used_at: datetime | None = Field(
        default=None, description="Start of the India-time hour of the latest call (any time)"
    )


class TenantUsageOverview(ApiModel):
    days: int
    since: datetime = Field(description="India-time midnight the window starts at")
    items: list[TenantUsageSummary]


class UsageDay(ApiModel):
    day: date = Field(description="India-time date")
    successful: int
    errors: int


class UsageEndpoint(ApiModel):
    method: str
    route: str = Field(description="Route template, e.g. /v1/tenant/kundli")
    calls: int
    errors: int
    avg_ms: float
    max_ms: float


class UsageStatus(ApiModel):
    status: int
    calls: int


class TenantUsageDetail(ApiModel):
    slug: str
    name: str
    days: int
    since: datetime
    totals: UsageTotals
    daily: list[UsageDay]
    endpoints: list[UsageEndpoint]
    statuses: list[UsageStatus]


class TenantUsageOverviewResponse(Envelope):
    data: TenantUsageOverview


class TenantUsageDetailResponse(Envelope):
    data: TenantUsageDetail
