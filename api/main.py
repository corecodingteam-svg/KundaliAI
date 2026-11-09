"""FastAPI application entry point.

Run locally:  ``uvicorn api.main:app --reload``
"""

from fastapi import FastAPI
from pydantic import BaseModel

from api.settings import get_settings
from engine import __version__ as engine_version


class HealthResponse(BaseModel):
    """Liveness probe response."""

    status: str


class VersionResponse(BaseModel):
    """Versions of every component that can change a result."""

    engine_version: str
    ruleset_version: str
    template_version: str
    model_version: str


def create_app() -> FastAPI:
    """Build the FastAPI application."""
    app = FastAPI(
        title="Kundali Engine API",
        version="1",
        docs_url="/v1/docs",
        openapi_url="/v1/openapi.json",
    )

    @app.get("/v1/health", tags=["meta"])
    def health() -> HealthResponse:
        """Liveness: the process is up and serving requests."""
        return HealthResponse(status="ok")

    @app.get("/v1/version", tags=["meta"])
    def version() -> VersionResponse:
        """Engine, ruleset, template and model versions."""
        s = get_settings()
        return VersionResponse(
            engine_version=engine_version,
            ruleset_version=s.ruleset_version,
            template_version=s.template_version,
            model_version=s.model_version,
        )

    return app


app = create_app()
