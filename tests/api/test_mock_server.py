"""The Prism mock serves the example for every operation.

Runs only when the mock is reachable (``docker compose up -d mock``);
override the URL with KUNDALI_MOCK_URL.
"""

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import pytest
import yaml

SPEC_PATH = Path(__file__).resolve().parents[2] / "openapi" / "openapi-v1.yaml"
MOCK_URL = os.environ.get("KUNDALI_MOCK_URL", "http://127.0.0.1:4010")


def _reachable() -> bool:
    try:
        with urllib.request.urlopen(f"{MOCK_URL}/v1/health", timeout=2):
            return True
    except (urllib.error.URLError, OSError):
        return False


pytestmark = [
    pytest.mark.mock,
    pytest.mark.skipif(not _reachable(), reason=f"mock server not running at {MOCK_URL}"),
]

SPEC = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
OPS = [(method, path, op) for path, item in SPEC["paths"].items() for method, op in item.items()]


def _call(method: str, path: str, op: dict[str, Any], lang: str) -> tuple[int, str, bytes]:
    url = MOCK_URL + path
    for p in op.get("parameters", []):
        if p.get("in") == "path":
            url = url.replace("{" + p["name"] + "}", str(p["example"]))
    query = [
        f"{p['name']}={urllib.parse.quote(str(p['example']))}"
        for p in op.get("parameters", [])
        if p.get("in") == "query" and p.get("required")
    ]
    if query:
        url += "?" + "&".join(query)
    data = None
    headers = {"Authorization": "Bearer mock-token", "Prefer": f"example={lang}"}
    if "requestBody" in op:
        body = op["requestBody"]["content"]["application/json"]["examples"][lang]["value"]
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method.upper(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.headers.get("content-type", ""), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("content-type", ""), exc.read()


@pytest.mark.parametrize(("method", "path", "op"), OPS, ids=[o["operationId"] for _m, _p, o in OPS])
@pytest.mark.parametrize("lang", ["en", "hi"])
def test_mock_returns_example(method: str, path: str, op: dict[str, Any], lang: str) -> None:
    status, ctype, body = _call(method, path, op, lang)
    expected = next(code for code in op["responses"] if code.startswith("2"))
    assert str(status) == expected, body[:300]
    content = op["responses"][expected].get("content", {})
    if "application/json" in content:
        example = content["application/json"]["examples"][lang]["value"]
        assert json.loads(body) == example
    elif content:
        media = ctype.split(";")[0]
        assert media in content
        assert body.decode() == content[media]["examples"][lang]["value"]


def test_mock_requires_auth() -> None:
    req = urllib.request.Request(f"{MOCK_URL}/v1/profiles")
    with pytest.raises(urllib.error.HTTPError) as exc:
        urllib.request.urlopen(req, timeout=5)
    assert exc.value.code == 401
