"""Liveness and version endpoints."""

from fastapi import APIRouter

from api.deps import Lang, active_ruleset_version, active_template_version, build_meta
from api.schemas.responses import Health, HealthResponse, VersionResponse, Versions
from api.settings import get_settings
from engine import __version__ as engine_version

router = APIRouter(tags=["meta"])


@router.get("/v1/health", response_model=HealthResponse)
def health(lang: Lang) -> HealthResponse:
    """Liveness: the process is up and serving requests."""
    return HealthResponse(data=Health(status="ok"), meta=build_meta(lang))


@router.get("/v1/version", response_model=VersionResponse)
def version(lang: Lang) -> VersionResponse:
    """Engine, ruleset, template and model versions."""
    s = get_settings()
    return VersionResponse(
        data=Versions(
            engine_version=engine_version,
            ruleset_version=active_ruleset_version(),
            template_version=active_template_version(),
            model_version=s.model_version,
        ),
        meta=build_meta(lang),
    )
