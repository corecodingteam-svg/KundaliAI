"""Health and version endpoints."""

from fastapi.testclient import TestClient

from api.main import app
from engine import __version__ as engine_version

client = TestClient(app)


def test_health_ok() -> None:
    resp = client.get("/v1/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_version_fields() -> None:
    body = client.get("/v1/version").json()
    assert body["engine_version"] == engine_version
    assert set(body) == {"engine_version", "ruleset_version", "template_version", "model_version"}


def test_openapi_served_under_v1() -> None:
    assert client.get("/v1/openapi.json").status_code == 200
