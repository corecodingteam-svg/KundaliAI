#!/usr/bin/env python3
"""Generate the typed client SDK(s) for the app team from the OpenAPI spec.

    uv run python scripts/generate_sdk.py            # Dart (Flutter) -> clients/dart/kundali_api
    uv run python scripts/generate_sdk.py --check    # also `dart analyze` the result

The committed spec (openapi/openapi-v1.yaml) is OpenAPI 3.1. Code generators
handle 3.0 far better, so this script first writes a mechanically
downgraded 3.0.3 copy (``anyOf [X, null]`` -> ``nullable``, ``$ref`` with
siblings -> ``allOf``, ``const`` -> one-value ``enum``, JSON-Schema
``examples`` -> ``example``). Internal (``x-internal``: console, previews,
admin) operations are left out of the app SDK.

Runs the pinned generator image with Docker (no host install):
openapitools/openapi-generator-cli:v7.10.0; ``--check`` uses dart:3.5.4.
"""

from __future__ import annotations

import argparse
import copy
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "openapi" / "openapi-v1.yaml"
OUT = ROOT / "clients" / "dart" / "kundali_api"
DOWNGRADED = ROOT / "clients" / "openapi-v1.client-3.0.yaml"
GENERATOR = "openapitools/openapi-generator-cli:v7.10.0"
DART = "dart:3.5.4"
NULL = {"type": "null"}


def _schema(node: Any) -> Any:  # noqa: PLR0912 (one branch per construct)
    """Downgrade one JSON Schema (3.1) node to OpenAPI 3.0 schema."""
    if isinstance(node, list):
        return [_schema(v) for v in node]
    if not isinstance(node, dict):
        return node
    n = {k: _schema(v) for k, v in node.items()}
    for key in ("anyOf", "oneOf"):
        alts = n.get(key)
        if isinstance(alts, list) and NULL in alts:
            rest = [a for a in alts if a != NULL]
            n.pop(key)
            if len(rest) == 1:
                only = rest[0]
                if "$ref" in only:
                    n["allOf"] = [only]
                else:
                    n.update({k: v for k, v in only.items() if k not in n})
            elif rest:
                n[key] = rest
            n["nullable"] = True
    t = n.get("type")
    if isinstance(t, list):
        types = [x for x in t if x != "null"]
        if "null" in t:
            n["nullable"] = True
        n["type"] = types[0] if len(types) == 1 else "string"
    if "$ref" in n and len(n) > 1:
        ref = n.pop("$ref")
        n.pop("default", None)  # defaults of referenced enums are applied by the server
        n["allOf"] = [{"$ref": ref}]
    if "const" in n:
        n["enum"] = [n.pop("const")]
    if "examples" in n and isinstance(n["examples"], list):
        ex = n.pop("examples")
        if ex:
            n["example"] = ex[0]
    if "prefixItems" in n:
        items = n.pop("prefixItems")
        n["items"] = items[0] if len({repr(i) for i in items}) == 1 else {}
    for bound in ("exclusiveMinimum", "exclusiveMaximum"):
        if isinstance(n.get(bound), int | float) and not isinstance(n.get(bound), bool):
            n[bound.replace("exclusive", "").lower()] = n[bound]
            n[bound] = True
    n.pop("contentMediaType", None)
    n.pop("propertyNames", None)  # dict key enums: 3.0 has no equivalent
    if "enum" in n:
        n.pop("default", None)  # the dart generator mistypes enum defaults; the server applies them
    extra = n.get("additionalProperties")
    if isinstance(extra, dict) and extra.get("type") == "array":
        n["additionalProperties"] = {}  # dart generator cannot type maps of lists
    if "default" in n and n["default"] is None:
        n.pop("default")  # null defaults are implied by nullable
    return n


def _refs(node: Any) -> set[str]:
    if isinstance(node, dict):
        out = {node["$ref"].rsplit("/", 1)[-1]} if isinstance(node.get("$ref"), str) else set()
        for v in node.values():
            out |= _refs(v)
        return out
    if isinstance(node, list):
        return set().union(*(_refs(v) for v in node)) if node else set()
    return set()


def _reachable(paths: dict[str, Any], schemas: dict[str, Any]) -> set[str]:
    """Schemas used by the app operations (internal-only models dropped)."""
    seen: set[str] = set()
    todo = _refs(paths) | {"Problem"}
    while todo:
        name = todo.pop()
        if name in seen or name not in schemas:
            continue
        seen.add(name)
        todo |= _refs(schemas[name]) - seen
    return seen


def downgrade(spec: dict[str, Any]) -> dict[str, Any]:
    """OpenAPI 3.1 -> 3.0.3 for code generators (app operations only)."""
    out = copy.deepcopy(spec)
    out["openapi"] = "3.0.3"
    out["info"].get("license", {}).pop("identifier", None)
    out["info"]["license"] = {"name": "Proprietary"}
    paths: dict[str, Any] = {}
    for path, item in out["paths"].items():
        ops = {m: op for m, op in item.items() if not op.get("x-internal")}
        if ops:
            paths[path] = ops
    out["paths"] = _schema(paths)
    comps = out["components"]
    used = _reachable(paths, comps["schemas"])
    comps["schemas"] = {k: _schema(v) for k, v in comps["schemas"].items() if k in used}
    for p in comps.get("parameters", {}).values():
        if "schema" in p:
            p["schema"] = _schema(p["schema"])
    return out


def _docker(args: list[str]) -> None:
    subprocess.run(["docker", "run", "--rm", *args], check=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--check", action="store_true", help="run dart analyze on the result")
    args = ap.parse_args(argv)

    spec = yaml.safe_load(SPEC.read_text(encoding="utf-8"))
    DOWNGRADED.parent.mkdir(parents=True, exist_ok=True)
    DOWNGRADED.write_text(
        yaml.safe_dump(downgrade(spec), allow_unicode=True, sort_keys=False, width=100),
        encoding="utf-8",
    )
    if OUT.exists():
        shutil.rmtree(OUT)
    rel = DOWNGRADED.relative_to(ROOT)
    _docker([
        "-v", f"{ROOT}:/local", GENERATOR, "generate",
        "-i", f"/local/{rel}", "-g", "dart", "-o", f"/local/{OUT.relative_to(ROOT)}",
        "--additional-properties=pubName=kundali_api,pubVersion=1.0.0,"
        "pubDescription=Kundali Engine API v1 client (generated; do not edit)",
    ])  # fmt: skip
    for junk in ("git_push.sh", ".travis.yml"):
        (OUT / junk).unlink(missing_ok=True)
    print(f"wrote {OUT.relative_to(ROOT)}")
    if args.check:
        _docker([
            "-v", f"{OUT}:/src", "-w", "/src", DART, "sh", "-c",
            "dart pub get >/dev/null && dart analyze --no-fatal-warnings lib",
        ])  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
