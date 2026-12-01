"""FastAPI application entry point.

Run locally:  ``uvicorn api.main:app --reload``
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.routing import APIRoute

from api import middleware
from api.openapi import API_VERSION, install_openapi
from api.output_guard import OutputGuard
from api.problems import install_handlers
from api.routers import (
    account,
    auth,
    charts,
    collect,
    learning,
    meta,
    participant,
    places,
    profiles,
    public,
    questions,
    tenant,
)


def _operation_id(route: APIRoute) -> str:
    return route.name


def api_routes(app: FastAPI) -> list[APIRoute]:
    """Every APIRoute of the app, flattening included routers (FastAPI 0.16x
    wraps them; our routers have no prefixes, so paths are complete)."""
    out: list[APIRoute] = []

    def walk(routes: list[Any]) -> None:
        for r in routes:
            if isinstance(r, APIRoute):
                out.append(r)
            elif hasattr(r, "original_router"):
                walk(list(r.original_router.routes))

    walk(list(app.routes))
    return out


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    import anyio

    middleware.configure(app)  # JSON logs with PII scrubbing; Sentry when configured
    # Build the OpenAPI document (engine-computed examples) once, off the
    # event loop, before taking traffic: building it on the first request
    # blocked the loop long enough for gunicorn to kill the worker.
    await anyio.to_thread.run_sync(app.openapi)
    from api import tenant_usage

    tenant_usage.start_flusher()  # writes tenant-usage counts every 10 s in this worker
    yield
    await anyio.to_thread.run_sync(tenant_usage.stop_flusher)  # and the last ones


def create_app() -> FastAPI:
    """Build the FastAPI application."""
    app = FastAPI(
        title="Kundali Engine API",
        version=API_VERSION,
        docs_url="/v1/docs",
        redoc_url=None,
        openapi_url="/v1/openapi.json",
        generate_unique_id_function=_operation_id,
        separate_input_output_schemas=False,
        lifespan=_lifespan,
    )
    install_handlers(app)
    for router in (
        meta.router,
        auth.router,
        places.router,
        charts.router,
        profiles.router,
        public.router,
        account.router,
        account.admin,
        learning.console,
        learning.admin,
        questions.router,
        collect.router,
        participant.router,
        tenant.router,
        tenant.admin,
    ):
        app.include_router(router)
    app.add_middleware(OutputGuard)  # innermost: sees the uncompressed JSON
    middleware.install(app)
    install_openapi(app)
    return app


app = create_app()
