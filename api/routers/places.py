"""Place autocomplete (live)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response

from api.auth import authenticated
from api.deps import Lang, build_meta
from api.pagination import conditional
from api.problems import ApiError
from api.schemas.responses import PlaceList, PlaceListResponse
from engine.geo import search_places as engine_search

router = APIRouter(tags=["places"], dependencies=[Depends(authenticated)])


@router.get("/v1/places/search", response_model=PlaceListResponse)
def search_places(
    accept_lang: Lang,
    request: Request,
    response: Response,
    q: Annotated[
        str, Query(min_length=1, max_length=100, description="Name or prefix, any script")
    ],
    lang: Annotated[
        str | None,
        Query(pattern=r"^[a-z]{2,3}$", description="Display language (default: Accept-Language)"),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> PlaceListResponse:
    """Place autocomplete in English or Hindi (or any indexed language), ranked
    exact match → prefix → word match → population. ``"Lucknow, Uttar"``
    filters by state/country prefix. Signed-in callers only; the query is
    never logged."""
    display = lang or accept_lang
    try:
        items = engine_search(q, lang=display, limit=limit)
    except FileNotFoundError as exc:
        raise ApiError(503, "place_index_unavailable") from exc
    out = PlaceListResponse(data=PlaceList(items=items), meta=build_meta(display))
    conditional(request, response, out, max_age=86400)
    return out
