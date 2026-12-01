"""OpenAPI 3.1 document for API v1, generated from the FastAPI routes.

The committed ``openapi/openapi-v1.yaml`` is produced by
``scripts/export_openapi.py`` from this function, and a test fails if they
drift. On top of FastAPI's output this adds: bearer token security,
Accept-Language, RFC 9457 problem responses, English + Hindi examples for
every operation, path-parameter examples (for the Prism mock) and
``x-status: live`` / ``x-internal`` markers.
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from api.deps import active_ruleset_version, active_template_version
from api.examples import GENERATED_AT, PARAM_EXAMPLES, QUERY_EXAMPLES, operation_examples
from api.i18n import t
from api.problems import PROBLEM_MEDIA_TYPE, PROBLEM_TYPE_BASE
from api.schemas.common import Problem
from api.settings import get_settings
from engine import __version__ as engine_version

API_VERSION = "1.0.0"
# Operations without authentication (non-personal, CDN-cacheable or shown
# before sign-up, or signing in). Everything else needs an access token.
PUBLIC_OPERATIONS = frozenset(
    {
        "health", "version", "get_notices", "get_generic_horoscope", "get_panchang",
        "register", "login", "refresh",
    }
)  # fmt: skip
# Operations that answer 409 (duplicate event, check-in before the window
# ends, flag on without a live model, promoting a non-promotable model).
CONFLICT_OPERATIONS = frozenset(
    {
        "create_profile",
        "update_profile",
        "create_life_event",
        "create_life_event_batch",
        "submit_prediction_feedback",
        "create_console_event",
        "create_console_event_batch",
        "submit_console_feedback",
        "admin_set_learning_flag",
        "admin_promote_model",
    }
)
# Operations whose body names profiles (404 when they are not the caller's).
BODY_ID_OPERATIONS = frozenset({"match_profiles", "submit_horoscope_reaction"})
INTERNAL_OPERATIONS = frozenset(
    {
        "preview_chart",
        "preview_matching",
        "preview_question",
        "preview_generic_horoscope",
        "preview_personal_horoscope",
        "preview_chart_image",
        "preview_birth_report",
    }
)

DESCRIPTION = """\
Private REST API for the Astro app (Android, iOS, web).

* **Envelope:** every JSON success response is `{"data": ..., "meta": {...}}`;
  `meta` carries engine/ruleset/template/model versions, language and timestamp.
* **Errors:** RFC 9457 `application/problem+json` with a stable `code` and a
  localised `title`.
* **Language:** send `Accept-Language: hi` or `en` (fallback `en`). In the mock
  server, add `Prefer: example=hi` to get the Hindi example.
* **Auth:** email + password accounts. `POST /v1/auth/register` or `/login`
  returns an access token (15 minutes) and a refresh token (30 days); send the
  access token as `Authorization: Bearer <token>` on every operation except
  health, version, notices, generic horoscope, panchang and the auth
  operations, and renew the pair with `POST /v1/auth/refresh`. Roles (`user`,
  `tester`, `admin`) are stored on the account. Tester endpoints (`x-internal`)
  exist in dev and staging only.
* **Ownership:** a profile, event, question or prediction of another user
  answers 404, never 403.
* **Caching:** cacheable GETs send `ETag` and `Cache-Control`; send
  `If-None-Match` to get `304 Not Modified`. Responses are gzip/brotli
  compressed when you send `Accept-Encoding`.
* **Pagination:** list responses carry `next_cursor`; pass it as `?cursor=`.
* **Limits:** generous per-user and per-IP rate limits (429 with
  `Retry-After`); request bodies up to 64 KB (413).
* All engine identifiers (planets, signs 1-12, nakshatras 1-27) are
  language-neutral keys; display names come from the app's i18n packs.
"""

TAGS = [
    {"name": "meta", "description": "Liveness and versions"},
    {"name": "places", "description": "Place autocomplete (English, Hindi, any indexed language)"},
    {"name": "profiles", "description": "Birth profiles (self + family, max 20)"},
    {"name": "charts", "description": "D1 and divisional charts, chart images"},
    {"name": "dasha", "description": "Vimshottari (5 levels) and Yogini dashas"},
    {"name": "interpretation", "description": "Yogas, doshas, findings, Ashtakavarga"},
    {"name": "transits", "description": "Gochar, Sade Sati, Dhaiya"},
    {"name": "horoscope", "description": "Generic and personal horoscopes"},
    {"name": "questions", "description": "Timing questions"},
    {"name": "events", "description": "Life events"},
    {"name": "feedback", "description": "Prediction check-ins"},
    {"name": "panchang", "description": "Daily panchang"},
    {"name": "matching", "description": "Guna Milan"},
    {"name": "account", "description": "Consent, data export, deletion"},
    {"name": "devices", "description": "Push notification tokens"},
    {"name": "internal", "description": "Test & Validation Console only (tester role)"},
    {"name": "admin", "description": "Rule, template and learning administration (admin role)"},
]

SERVERS = [
    {
        "url": "http://127.0.0.1:4010",
        "description": "Mock server (Prism, docker compose service `mock`)",
    },
    {"url": "http://127.0.0.1:8000", "description": "Local API (docker compose service `api`)"},
]

_ERRORS: dict[int, str] = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    409: "conflict",
    413: "payload_too_large",
    422: "validation_error",
    429: "rate_limited",
    500: "internal_error",
    503: "ephemeris_unavailable",
}


def _meta(lang: str) -> dict[str, Any]:
    s = get_settings()
    return {
        "engine_version": engine_version,
        "ruleset_version": active_ruleset_version(),
        "template_version": active_template_version(),
        "model_version": s.model_version,
        "language": lang,
        "generated_at": GENERATED_AT,
    }


def _labelled(values: dict[str, Any], wrap: bool) -> dict[str, Any]:
    labels = {"en": "English", "hi": "Hindi (हिन्दी)"}
    return {
        lang: {
            "summary": labels.get(lang, lang),
            "value": {"data": value, "meta": _meta(lang)} if wrap else value,
        }
        for lang, value in values.items()
    }


def _problem_example(status: int, code: str, lang: str, instance: str) -> dict[str, Any]:
    body: dict[str, Any] = {
        "type": PROBLEM_TYPE_BASE + code,
        "title": t(f"errors.{code}", lang),
        "status": status,
        "code": code,
        "instance": instance,
    }
    if code == "validation_error":
        body["errors"] = [{"loc": "query.q", "msg": "String should have at least 1 character"}]
    return body


NAIVE_DATETIME = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?$"
# ISO 8601 durations as Pydantic writes them, including negative UTC offsets
# ("-PT4H"), which the JSON Schema "duration" format does not allow.
SIGNED_DURATION = r"^-?P(\d+D)?(T(\d+H)?(\d+M)?(\d+(\.\d+)?S)?)?$"


def _naive_formats(node: Any, key: str | None = None) -> None:
    """Local wall-clock values carry no UTC offset, so they are RFC 3339
    ``partial-time`` (not ``time``, which requires an offset) and naive
    date-times get a pattern instead of ``date-time``."""
    if isinstance(node, dict):
        if node.get("format") == "time":
            node["format"] = "partial-time"
        if node.get("format") == "duration":
            node.pop("format")
            node["pattern"] = SIGNED_DURATION
        if key == "local_datetime" and node.get("format") == "date-time":
            node.pop("format")
            node["pattern"] = NAIVE_DATETIME
        for k, v in node.items():
            _naive_formats(v, k)
    elif isinstance(node, list):
        for v in node:
            _naive_formats(v)


def _components(spec: dict[str, Any]) -> None:
    comps = spec.setdefault("components", {})
    schemas = comps.setdefault("schemas", {})
    for name in ("HTTPValidationError", "ValidationError"):
        schemas.pop(name, None)
    problem = Problem.model_json_schema(ref_template="#/components/schemas/{model}")
    schemas.update(problem.pop("$defs", {}))
    schemas["Problem"] = problem

    comps["securitySchemes"] = {
        "bearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Access token from POST /v1/auth/login, /register or /refresh",
        },
        "clientId": {
            "type": "apiKey",
            "in": "header",
            "name": "X-Client-Id",
            "description": "Tenant Client ID (kp_<prefix>), from the console's Tenants page",
        },
        "clientSecret": {
            "type": "apiKey",
            "in": "header",
            "name": "X-Client-Secret",
            "description": "Tenant Client Secret (shown once when the tenant is registered or "
            "rotated). Server-side only: never ship it in a browser or mobile app",
        },
    }
    comps["parameters"] = {
        "AcceptLanguage": {
            "name": "Accept-Language",
            "in": "header",
            "required": False,
            "description": "Response language: en or hi (fallback en)",
            "schema": {"type": "string", "default": "en"},
            "example": "hi",
        }
    }
    comps["responses"] = {
        f"Problem{status}": {
            "description": t(f"errors.{code}", "en"),
            "content": {
                PROBLEM_MEDIA_TYPE: {
                    "schema": {"$ref": "#/components/schemas/Problem"},
                    "examples": _labelled(
                        {
                            lang: _problem_example(status, code, lang, "/v1/...")
                            for lang in ("en", "hi")
                        },
                        wrap=False,
                    ),
                }
            },
        }
        for status, code in _ERRORS.items()
    }


def _error_codes(path: str, op: dict[str, Any], *, has_inputs: bool) -> list[int]:
    """Problem responses that apply to an operation."""
    oid = op["operationId"]
    codes = {429, 500, 503}  # 503: ephemeris, place index or auth keys unavailable
    if oid not in PUBLIC_OPERATIONS:
        codes.add(401)
    if op.get("x-internal") or oid.startswith("admin_"):
        codes.add(403)
    if "{" in path or op.get("x-internal") or oid == "get_panchang" or oid in BODY_ID_OPERATIONS:
        codes.add(404)  # unknown/foreign ids; internal endpoints outside dev/staging
    if has_inputs:
        codes.add(422)
    if "requestBody" in op:
        codes.update({400, 413})  # 400: body is not valid JSON
    if oid in CONFLICT_OPERATIONS:
        codes.add(409)
    return sorted(codes)


def _operation(path: str, op: dict[str, Any], examples: dict[str, Any]) -> None:
    oid = op["operationId"]
    params = op.setdefault("parameters", [])
    for p in params:
        if p.get("in") == "path" and p["name"] in PARAM_EXAMPLES:
            p["example"] = PARAM_EXAMPLES[p["name"]]
        elif p.get("in") == "query" and p.get("required") and p["name"] in QUERY_EXAMPLES:
            p["example"] = QUERY_EXAMPLES[p["name"]]  # the mock server needs a value
    params.append({"$ref": "#/components/parameters/AcceptLanguage"})

    if oid in PUBLIC_OPERATIONS:
        op["security"] = []
    elif path.startswith("/v1/tenant/"):  # tenants; an admin may also try them with a token
        op["security"] = [{"clientId": [], "clientSecret": []}, {"bearer": []}]
    else:
        op["security"] = [{"bearer": []}]
    op["x-status"] = "live"
    if oid in INTERNAL_OPERATIONS or oid.startswith("admin_") or path.startswith("/v1/console/"):
        op["x-internal"] = True

    responses: dict[str, Any] = op["responses"]
    responses.pop("422", None)
    for code in _error_codes(path, op, has_inputs=bool(params[:-1]) or "requestBody" in op):
        responses[str(code)] = {"$ref": f"#/components/responses/Problem{code}"}

    ex = examples.get(oid)
    if ex is None:
        raise KeyError(f"no examples for operation {oid}")
    ok = responses[str(ex.status)]
    if ex.response is not None:
        ok["content"]["application/json"]["examples"] = _labelled(ex.response, wrap=True)
    for media, values in ex.media.items():
        ok["content"][media]["examples"] = _labelled(values, wrap=False)
    if ex.request is not None:
        op["requestBody"]["content"]["application/json"]["examples"] = _labelled(
            ex.request, wrap=False
        )


def build_openapi(app: FastAPI) -> dict[str, Any]:
    """Full OpenAPI document with examples (deterministic: classical weights,
    never the learning flag or admin rule edits of whatever database is
    configured)."""
    from learning.live import CLASSICAL_STATE, STATE_CACHE

    with STATE_CACHE.forced(CLASSICAL_STATE):
        return _build(app)


def _build(app: FastAPI) -> dict[str, Any]:
    spec = get_openapi(
        title="Kundali Engine API",
        version=API_VERSION,
        openapi_version="3.1.0",
        description=DESCRIPTION,
        routes=app.routes,
        tags=TAGS,
        servers=SERVERS,
        license_info={"name": "Proprietary", "identifier": "LicenseRef-Proprietary"},
        separate_input_output_schemas=False,
    )
    spec["info"]["contact"] = {"name": "Kundali Engine team"}
    _components(spec)
    _naive_formats(spec["components"]["schemas"])
    examples = operation_examples()
    for path, item in spec["paths"].items():
        for op in item.values():
            _operation(path, op, examples)
    return spec


def install_openapi(app: FastAPI) -> None:
    """Serve the enriched document at /v1/openapi.json."""

    def custom() -> dict[str, Any]:
        if app.openapi_schema is None:
            app.openapi_schema = build_openapi(app)
        return app.openapi_schema

    app.openapi = custom  # type: ignore[method-assign]
