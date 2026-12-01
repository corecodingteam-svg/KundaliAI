"""Endpoints for tenant applications calling with their Client ID + Client Secret (multi-tenant
mode, api.tenants), and the admin endpoints that manage tenants (api.tenant_admin).

Nothing here stores birth details: a tenant keeps its own users' data and sends it per request.
Tenants that want stored profiles use the normal ``/v1/profiles`` endpoints with ``X-Tenant-User``;
those profiles belong to that tenant only.
"""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from api import tenant_admin
from api.auth import AuthCaller, Caller, require_tenant
from api.deps import DbSession, Lang, Role, build_meta, require_role, version_headers
from api.schemas.insights import MatchingPreviewIn
from api.schemas.profiles import ChartImagePreviewIn, ChartPreviewIn
from api.schemas.responses import MatchingResponse
from api.schemas.tenant import (
    TenantCreateIn,
    TenantCredentialsResponse,
    TenantKundli,
    TenantKundliResponse,
    TenantList,
    TenantListResponse,
    TenantMe,
    TenantMeResponse,
    TenantPatch,
    TenantResponse,
    TenantUsageDetailResponse,
    TenantUsageOverviewResponse,
)
from api.services import chart_image_preview, chart_preview, matching_preview, report_preview

router = APIRouter(tags=["tenant"])

TenantDep = Annotated[Caller, Depends(require_tenant)]


@router.get("/v1/tenant/me", response_model=TenantMeResponse)
def tenant_me(caller: TenantDep, lang: Lang) -> TenantMeResponse:
    """Which tenant the Client ID + Client Secret belong to (a connection check)."""
    return TenantMeResponse(
        data=TenantMe(slug=caller.tenant_slug or "", uid=caller.uid, role=caller.role.value),
        meta=build_meta(lang),
    )


@router.post("/v1/tenant/kundli", response_model=TenantKundliResponse)
def tenant_kundli(body: ChartPreviewIn, caller: TenantDep, lang: Lang) -> TenantKundliResponse:
    """The complete kundli for birth details in one call: D1 chart, all 16 vargas, Vimshottari and
    Yogini dashas, panchang at birth, transits (Sade Sati / Dhaiya), Ashtakavarga, rule findings
    with remedies, and the birth report (doshas, yogas, key events). **Nothing is stored.**"""
    from api.ratelimit import limit_heavy

    limit_heavy(caller.uid)
    at = body.at or datetime.now(UTC)
    return TenantKundliResponse(
        data=TenantKundli(
            chart=chart_preview(body, at, lang), report=report_preview(body, at, lang)
        ),
        meta=build_meta(lang),
    )


@router.post(
    "/v1/tenant/kundli/image",
    response_class=Response,
    responses={
        200: {
            "description": "Chart image",  # i18n: ignore (OpenAPI doc)
            "content": {
                "image/svg+xml": {"schema": {"type": "string"}},
                "image/png": {"schema": {"type": "string", "format": "binary"}},
            },
        }
    },
)
def tenant_kundli_image(body: ChartImagePreviewIn, caller: TenantDep, lang: Lang) -> Response:
    """North/South Indian chart image for any varga. **Nothing is stored.**"""
    content, media = chart_image_preview(body, lang)
    return Response(content=content, media_type=media, headers=version_headers(lang))


@router.post("/v1/tenant/matching", response_model=MatchingResponse)
def tenant_matching(body: MatchingPreviewIn, caller: TenantDep, lang: Lang) -> MatchingResponse:
    """Kundli matching for two births: Ashtakoota Guna Milan (36 points, eight kootas with
    explanations), the verdict, dosha flags and the Manglik check. **Nothing is stored.**"""
    from api.ratelimit import limit_heavy

    limit_heavy(caller.uid)
    return MatchingResponse(data=matching_preview(body, lang), meta=build_meta(lang))


# ---------------------------------------------------------------- admin: manage tenants

admin = APIRouter(tags=["admin"], dependencies=[require_role(Role.ADMIN)])


@admin.get("/v1/admin/tenants", response_model=TenantListResponse)
def admin_list_tenants(session: DbSession, lang: Lang) -> TenantListResponse:
    """Every tenant with its Client ID, state, rate limit and user count (no secrets)."""
    return TenantListResponse(
        data=TenantList(items=tenant_admin.list_tenants(session)), meta=build_meta(lang)
    )


UsageDays = Annotated[
    int, Query(ge=1, le=366, description="Last N India-time days, today included")
]


@admin.get("/v1/admin/tenants/usage", response_model=TenantUsageOverviewResponse)
def admin_tenant_usage_overview(
    session: DbSession, lang: Lang, days: UsageDays = 30
) -> TenantUsageOverviewResponse:
    """API usage of every tenant: calls, successful, errors, rate-limited, response times and the
    last call. Busiest first."""
    return TenantUsageOverviewResponse(
        data=tenant_admin.usage_overview(session, days), meta=build_meta(lang)
    )


@admin.get("/v1/admin/tenants/{slug}/usage", response_model=TenantUsageDetailResponse)
def admin_tenant_usage(
    slug: str, session: DbSession, lang: Lang, days: UsageDays = 30
) -> TenantUsageDetailResponse:
    """One tenant's usage: totals, calls per day, per endpoint and per status code."""
    return TenantUsageDetailResponse(
        data=tenant_admin.usage_detail(session, slug, days), meta=build_meta(lang)
    )


@admin.post(
    "/v1/admin/tenants",
    response_model=TenantCredentialsResponse,
    status_code=status.HTTP_201_CREATED,
)
def admin_register_tenant(
    body: TenantCreateIn, caller: AuthCaller, session: DbSession, lang: Lang
) -> TenantCredentialsResponse:
    """Register a tenant. Returns its Client ID and Client Secret; **the secret is shown only
    once**. 409 ``tenant_exists`` for a used slug."""
    return TenantCredentialsResponse(
        data=tenant_admin.create(session, body, caller.uid), meta=build_meta(lang)
    )


@admin.post("/v1/admin/tenants/{slug}/rotate", response_model=TenantCredentialsResponse)
def admin_rotate_tenant_secret(
    slug: str, caller: AuthCaller, session: DbSession, lang: Lang
) -> TenantCredentialsResponse:
    """New Client ID and Client Secret; the old ones stop working within about 30 seconds."""
    return TenantCredentialsResponse(
        data=tenant_admin.rotate(session, slug, caller.uid), meta=build_meta(lang)
    )


@admin.patch("/v1/admin/tenants/{slug}", response_model=TenantResponse)
def admin_update_tenant(
    slug: str, body: TenantPatch, caller: AuthCaller, session: DbSession, lang: Lang
) -> TenantResponse:
    """Enable or disable API access (``is_active``), or change the name, role or rate limit.
    A disabled tenant's calls get 401 within about 30 seconds."""
    return TenantResponse(
        data=tenant_admin.update(session, slug, body, caller.uid), meta=build_meta(lang)
    )
