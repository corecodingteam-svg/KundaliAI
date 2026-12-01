"""Schemas for tenant applications (api.tenants)."""

from __future__ import annotations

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
