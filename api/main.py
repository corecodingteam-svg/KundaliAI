"""FastAPI application entry point.

Run locally:  ``uvicorn api.main:app --reload``
"""

from fastapi import FastAPI
from fastapi.routing import APIRoute

from api.openapi import API_VERSION, install_openapi
from api.problems import install_handlers
from api.routers import account, charts, learning, meta, places, profiles, public, questions


def _operation_id(route: APIRoute) -> str:
    return route.name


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
    )
    install_handlers(app)
    for router in (
        meta.router,
        places.router,
        charts.router,
        profiles.router,
        public.router,
        account.router,
        account.admin,
        learning.console,
        learning.admin,
        questions.router,
    ):
        app.include_router(router)
    install_openapi(app)
    return app


app = create_app()
