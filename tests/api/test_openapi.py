"""The OpenAPI contract: complete, current, and every example matches its schema."""

import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from fastapi.routing import APIRoute
from pydantic import BaseModel

from api.main import api_routes, app
from api.openapi import PUBLIC_OPERATIONS

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.export_openapi import OUT, equivalent, is_current  # noqa: E402

SPEC: dict[str, Any] = app.openapi()
OPS = {
    o["operationId"]: (method, path, o)
    for path, item in SPEC["paths"].items()
    for method, o in item.items()
}
ROUTES = {r.name: r for r in api_routes(app)}

# Every endpoint in BUILD_PROMPT.md Part 8, Step 14.
REQUIRED = {
    ("get", "/v1/health"),
    ("get", "/v1/version"),
    ("get", "/v1/places/search"),
    ("post", "/v1/profiles"),
    ("get", "/v1/profiles"),
    ("get", "/v1/profiles/{profile_id}"),
    ("put", "/v1/profiles/{profile_id}"),
    ("delete", "/v1/profiles/{profile_id}"),
    ("get", "/v1/profiles/{profile_id}/kundali"),
    ("get", "/v1/profiles/{profile_id}/charts/{varga}"),
    ("get", "/v1/profiles/{profile_id}/charts/{varga}/image"),
    ("get", "/v1/profiles/{profile_id}/dasha"),
    ("get", "/v1/profiles/{profile_id}/dasha/current"),
    ("get", "/v1/profiles/{profile_id}/findings"),
    ("get", "/v1/profiles/{profile_id}/yogas"),
    ("get", "/v1/profiles/{profile_id}/doshas"),
    ("get", "/v1/profiles/{profile_id}/ashtakavarga"),
    ("get", "/v1/profiles/{profile_id}/transits"),
    ("get", "/v1/horoscope/{moon_sign}"),
    ("get", "/v1/profiles/{profile_id}/horoscope"),
    ("post", "/v1/profiles/{profile_id}/questions"),
    ("get", "/v1/profiles/{profile_id}/questions"),
    ("get", "/v1/panchang"),
    ("post", "/v1/matching"),
    ("post", "/v1/profiles/{profile_id}/events"),
    ("get", "/v1/profiles/{profile_id}/events"),
    ("delete", "/v1/profiles/{profile_id}/events/{event_id}"),
    ("post", "/v1/predictions/{prediction_id}/feedback"),
    ("get", "/v1/feedback/pending"),
    ("put", "/v1/me/consent"),
    ("get", "/v1/me/export"),
    ("delete", "/v1/me"),
    ("post", "/v1/devices"),
    # Stage 8 additions
    ("get", "/v1/me"),
    ("get", "/v1/me/consent"),
    ("put", "/v1/me/privacy"),
    ("get", "/v1/notices"),
    ("get", "/v1/devices"),
    ("delete", "/v1/devices/{device_id}"),
    ("post", "/v1/profiles/{profile_id}/events/batch"),
    ("post", "/v1/charts/preview"),
    ("post", "/v1/questions/preview"),
    ("post", "/v1/matching/preview"),
}


def test_committed_yaml_is_current() -> None:
    assert is_current(), "run: uv run python scripts/export_openapi.py"


def test_equivalent_tolerates_only_tiny_float_noise() -> None:
    assert equivalent({"a": [1.0, "x"]}, {"a": [1.0 + 1e-12, "x"]})
    assert not equivalent({"a": 1.0}, {"a": 1.001})
    assert not equivalent({"a": "x"}, {"a": "y"})
    assert not equivalent({"a": 1}, {"b": 1})
    assert equivalent("2049-05-06T08:22:44.09Z", "2049-05-06T08:22:43.59Z")
    assert not equivalent("2049-05-06T08:22:44Z", "2049-05-06T08:23:44Z")
    assert not equivalent("2049-05-06T08:22:44Z", "not a date")


def test_committed_yaml_parses_as_openapi_31() -> None:
    doc = yaml.safe_load(OUT.read_text(encoding="utf-8"))
    assert doc["openapi"] == "3.1.0" and doc["paths"]


def test_all_step14_endpoints_present() -> None:
    present = {(m, p) for _oid, (m, p, _o) in OPS.items()}
    assert present >= REQUIRED, sorted(REQUIRED - present)
    assert any(p.startswith("/v1/admin/") for _m, p in present)


def test_every_operation_is_live() -> None:
    assert {op["x-status"] for _m, _p, op in OPS.values()} == {"live"}
    assert '"draft"' not in OUT.read_text(encoding="utf-8").replace("x-status: live", "")
    assert OPS["preview_chart"][2]["x-internal"] is True
    assert all(
        op.get("x-internal") for oid, (_m, _p, op) in OPS.items() if oid.startswith("admin_")
    )


@pytest.mark.parametrize("oid", sorted(OPS))
def test_operation_has_en_and_hi_examples_and_problems(oid: str) -> None:
    _method, path, op = OPS[oid]
    ok = next(code for code in op["responses"] if code.startswith("2"))
    content = op["responses"][ok].get("content", {})
    if ok != "204":
        if "application/json" in content:
            assert set(content["application/json"]["examples"]) == {"en", "hi"}
            for ex in content["application/json"]["examples"].values():
                assert set(ex["value"]) == {"data", "meta"}
        else:
            assert all(
                set(v["examples"]) == {"en", "hi"} for v in content.values() if "examples" in v
            )
            assert any("examples" in v for v in content.values())
    if "requestBody" in op:
        assert set(op["requestBody"]["content"]["application/json"]["examples"]) == {"en", "hi"}
    assert "500" in op["responses"]
    if oid in PUBLIC_OPERATIONS:
        assert op["security"] == [] and "401" not in op["responses"]
    elif oid.startswith("tenant_"):  # Client ID + Client Secret, or an admin's token
        assert op["security"] == [{"clientId": [], "clientSecret": []}, {"bearer": []}]
        assert "401" in op["responses"]
    else:
        assert op["security"] == [{"bearer": []}] and "401" in op["responses"]
    if "requestBody" in op:
        assert "413" in op["responses"]
    for p in op["parameters"]:
        if p.get("in") == "path":
            assert "example" in p, f"{oid}: path param {p['name']} needs an example (mock)"


def _model(route: APIRoute) -> type[BaseModel] | None:
    m = route.response_model
    return m if isinstance(m, type) and issubclass(m, BaseModel) else None


@pytest.mark.parametrize("oid", sorted(OPS))
def test_examples_validate_against_models(oid: str) -> None:
    route = ROUTES[oid]
    _method, _path, op = OPS[oid]
    model = _model(route)
    for code, resp in op["responses"].items():
        examples = resp.get("content", {}).get("application/json", {}).get("examples", {})
        if code.startswith("2") and model is not None:
            for lang, ex in examples.items():
                model.model_validate(ex["value"])
                assert ex["value"]["meta"]["language"] == lang, f"{oid} {lang}"
    if "requestBody" in op and route.body_field is not None:
        body_model = route.body_field.field_info.annotation
        assert body_model is not None
        for ex in op["requestBody"]["content"]["application/json"]["examples"].values():
            body_model.model_validate(ex["value"])


def test_problem_schema_and_examples() -> None:
    problems = SPEC["components"]["responses"]
    assert set(problems) >= {"Problem401", "Problem404", "Problem422", "Problem500"}
    hi = problems["Problem422"]["content"]["application/problem+json"]["examples"]["hi"]["value"]
    assert hi["code"] == "validation_error" and hi["title"] != "validation_error"
    assert "HTTPValidationError" not in SPEC["components"]["schemas"]
