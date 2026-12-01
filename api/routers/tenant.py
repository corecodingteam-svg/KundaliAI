"""Endpoints for tenant applications calling with an API key (multi-tenant mode, api.tenants).

Nothing here stores birth details: a tenant keeps its own users' data and sends it per request.
Tenants that want stored profiles use the normal ``/v1/profiles`` endpoints with ``X-Tenant-User``;
those profiles belong to that tenant only.
"""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Response

from api.auth import Caller, require_tenant
from api.deps import Lang, build_meta, version_headers
from api.schemas.profiles import ChartImagePreviewIn, ChartPreviewIn
from api.schemas.tenant import TenantKundli, TenantKundliResponse, TenantMe, TenantMeResponse
from api.services import chart_image_preview, chart_preview, report_preview

router = APIRouter(tags=["tenant"])

TenantDep = Annotated[Caller, Depends(require_tenant)]


@router.get("/v1/tenant/me", response_model=TenantMeResponse)
def tenant_me(caller: TenantDep, lang: Lang) -> TenantMeResponse:
    """Which tenant the API key belongs to (a connection check)."""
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
