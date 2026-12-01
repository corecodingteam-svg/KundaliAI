#!/usr/bin/env python3
"""Export a Bruno collection (clients/bruno/) from the OpenAPI spec.

    uv run python scripts/export_bruno.py

One folder per tag; every app operation (internal console/admin operations
excluded) as two requests, English and Hindi, with ``Accept-Language`` and
the request body example of that language from the spec. Environments:
``local`` (docker compose; dev headers instead of a token) and ``staging``
(paste the access token from POST /v1/auth/login into ``accessToken``). Path ids come from
environment variables (``profileId``, ``eventId``, ...).
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "openapi" / "openapi-v1.yaml"
OUT = ROOT / "clients" / "bruno"
PATH_VARS = {
    "profile_id": "profileId",
    "event_id": "eventId",
    "prediction_id": "predictionId",
    "device_id": "deviceId",
}
QUERY_EXAMPLES = {
    "search_places": {"q": "Lucknow"},
    "get_panchang": {"lat": "26.8467", "lng": "80.9462", "date": "2026-11-10"},
    "get_personal_horoscope": {"period": "daily"},
    "get_generic_horoscope": {"period": "daily"},
    "get_dasha_timeline": {"levels": "2", "limit": "50"},
    "get_transits": {"date": "2026-11-10"},
    "get_varga_chart_image": {"style": "north", "theme": "light", "format": "svg"},
}
LANG_NAMES = {"en": "English", "hi": "Hindi"}


def _title(op: dict[str, Any]) -> str:
    return str(op.get("summary") or op["operationId"].replace("_", " ").capitalize())


def _url(path: str, op: dict[str, Any]) -> str:
    def sub(m: re.Match[str]) -> str:
        name = m.group(1)
        if name in PATH_VARS:
            return "{{" + PATH_VARS[name] + "}}"
        for p in op.get("parameters", []):
            if p.get("name") == name and "example" in p:
                return str(p["example"])
        return name

    url = "{{baseUrl}}" + re.sub(r"\{(\w+)\}", sub, path)
    query = QUERY_EXAMPLES.get(op["operationId"], {})
    if query:
        url += "?" + "&".join(f"{k}={v}" for k, v in query.items())
    return url


def _bru(method: str, path: str, op: dict[str, Any], lang: str, seq: int) -> str:
    public = op.get("security") == []
    body = None
    rb = op.get("requestBody", {}).get("content", {}).get("application/json", {})
    if rb:
        ex = rb.get("examples", {}).get(lang) or next(iter(rb.get("examples", {}).values()), None)
        body = ex["value"] if ex else {}
    tenant = path.startswith("/v1/tenant/")  # Client ID + Client Secret, no token
    lines = [
        "meta {",
        f"  name: {_title(op)} ({LANG_NAMES[lang]})",
        "  type: http",
        f"  seq: {seq}",
        "}",
        "",
        f"{method} {{",
        f"  url: {_url(path, op)}",
        f"  body: {'json' if body is not None else 'none'}",
        f"  auth: {'none' if public or tenant else 'bearer'}",
        "}",
        "",
    ]
    query = QUERY_EXAMPLES.get(op["operationId"], {})
    if query:
        lines += ["params:query {", *[f"  {k}: {v}" for k, v in query.items()], "}", ""]
    lines += ["headers {", f"  Accept-Language: {lang}", "  Accept-Encoding: gzip, br"]
    if tenant:
        lines += ["  X-Client-Id: {{clientId}}", "  X-Client-Secret: {{clientSecret}}"]
    elif not public:
        lines += ["  X-Dev-User: {{devUser}}"]
    lines += ["}", ""]
    if not public and not tenant:
        lines += ["auth:bearer {", "  token: {{accessToken}}", "}", ""]
    if body is not None:
        text = json.dumps(body, ensure_ascii=False, indent=2)
        lines += ["body:json {", *["  " + ln for ln in text.splitlines()], "}", ""]
    doc = (op.get("description") or "").strip().splitlines()
    if doc:
        lines += ["docs {", *["  " + ln for ln in doc], "}", ""]
    return "\n".join(lines)


def _safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9 ()_-]+", "", name).strip()


def main() -> int:
    spec = yaml.safe_load(SPEC.read_text(encoding="utf-8"))
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "environments").mkdir(parents=True)
    (OUT / "bruno.json").write_text(
        json.dumps(
            {"version": "1", "name": "Kundali API v1", "type": "collection",
             "ignore": ["node_modules", ".git"]},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )  # fmt: skip
    ids = {
        "profileId": "<id from POST /v1/profiles>",
        "eventId": "<id from POST /v1/profiles/{profileId}/events>",
        "predictionId": "<id from a horoscope or question answer>",
        "deviceId": "<id from POST /v1/devices>",
        "clientId": "<tenant Client ID from the console's Tenants page>",
        "clientSecret": "<tenant Client Secret (shown once)>",
    }
    envs = {
        "local": {"baseUrl": "http://127.0.0.1:8000", "accessToken": "", "devUser": "bruno-dev", **ids},
        "staging": {"baseUrl": "https://api.staging.example", "accessToken": "<access token from /v1/auth/login>",
                    "devUser": "", **ids},  # fmt: skip
    }
    for name, values in envs.items():
        body = "vars {\n" + "".join(f"  {k}: {v}\n" for k, v in values.items()) + "}\n"
        (OUT / "environments" / f"{name}.bru").write_text(body, encoding="utf-8")
    count = 0
    seqs: dict[str, int] = {}
    for path, item in spec["paths"].items():
        for method, op in item.items():
            if op.get("x-internal"):
                continue
            tag = (op.get("tags") or ["misc"])[0]
            folder = OUT / tag
            folder.mkdir(exist_ok=True)
            for lang in ("en", "hi"):
                seqs[tag] = seqs.get(tag, 0) + 1
                fname = _safe(f"{_title(op)} ({LANG_NAMES[lang]})") + ".bru"
                (folder / fname).write_text(
                    _bru(method, path, op, lang, seqs[tag]), encoding="utf-8"
                )
                count += 1
    print(f"wrote {count} requests to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
