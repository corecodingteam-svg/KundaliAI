"""The app-team artefacts stay in step with the spec (Stage 8): the Bruno
collection covers every app operation in en + hi, and the SDK's 3.0
downgrade has no 3.1-only constructs left."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.generate_sdk import downgrade  # noqa: E402

SPEC: dict[str, Any] = yaml.safe_load((ROOT / "openapi" / "openapi-v1.yaml").read_text("utf-8"))
APP_OPS = [
    op for item in SPEC["paths"].values() for op in item.values() if not op.get("x-internal")
]


def test_bruno_collection_covers_every_app_operation_in_en_and_hi() -> None:
    files = list((ROOT / "clients" / "bruno").rglob("*.bru"))
    requests = [f for f in files if f.parent.name != "environments"]
    assert len(requests) == 2 * len(APP_OPS)
    text = "\n".join(f.read_text("utf-8") for f in requests)
    assert text.count("Accept-Language: hi") == len(APP_OPS) == text.count("Accept-Language: en")
    assert "{{accessToken}}" in text and "X-Dev-User: {{devUser}}" in text
    assert not any("/v1/console/" in t or "/v1/admin/" in t for t in text.splitlines())
    meta = json.loads((ROOT / "clients" / "bruno" / "bruno.json").read_text())
    assert meta["type"] == "collection"


def _walk(node: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    if isinstance(node, dict):
        out.append(node)
        for v in node.values():
            out += _walk(v)
    elif isinstance(node, list):
        for v in node:
            out += _walk(v)
    return out


def test_sdk_downgrade_is_plain_openapi_30() -> None:
    d = downgrade(SPEC)
    assert d["openapi"] == "3.0.3"
    nodes = _walk(d["components"]) + _walk(d["paths"])
    assert not [n for n in nodes if isinstance(n.get("type"), list)]
    assert not [n for n in nodes if {"type": "null"} in (n.get("anyOf") or [])]
    assert not [n for n in nodes if "const" in n or "prefixItems" in n]
    assert not [n for n in nodes if "$ref" in n and len(n) > 1]
    assert all(not op.get("x-internal") for item in d["paths"].values() for op in item.values())
    assert "ProfileIn" in d["components"]["schemas"]
    assert "ConsoleEventIn" not in d["components"]["schemas"]  # internal-only model dropped


def test_generated_dart_sdk_is_committed_and_current() -> None:
    lib = ROOT / "clients" / "dart" / "kundali_api" / "lib"
    apis = {p.stem for p in (lib / "api").glob("*.dart")}
    assert {"profiles_api", "charts_api", "questions_api", "account_api", "devices_api"} <= apis
    assert not {"internal_api", "admin_api"} & apis
    downgraded = yaml.safe_load(
        (ROOT / "clients" / "openapi-v1.client-3.0.yaml").read_text("utf-8")
    )
    assert downgraded == downgrade(SPEC), "run: uv run python scripts/generate_sdk.py"
