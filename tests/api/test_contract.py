"""Schemathesis contract tests against a running API (Stage 8).

    KUNDALI_CONTRACT_URL=http://127.0.0.1:8000 uv run pytest -m contract tests/api/test_contract.py

Every operation in the live OpenAPI document is exercised with examples,
coverage cases and fuzzed inputs (also malformed bodies and headers).
Checks: no 5xx, every status code documented, responses match their
schemas and content types. The API must run with KUNDALI_ENV=dev (the dev
headers act as an admin, so admin endpoints are exercised too) against a
throwaway database: the run creates and deletes data and edits rule weights.
"""

from __future__ import annotations

import os
import subprocess
import sys
import urllib.request
from pathlib import Path

import pytest

URL = os.environ.get("KUNDALI_CONTRACT_URL", "")
CHECKS = "not_a_server_error,response_schema_conformance,status_code_conformance,content_type_conformance"


def _up() -> bool:
    if not URL:
        return False
    try:
        with urllib.request.urlopen(f"{URL}/v1/health", timeout=3) as r:
            return bool(r.status == 200)
    except OSError:
        return False


pytestmark = [
    pytest.mark.contract,
    pytest.mark.skipif(not _up(), reason="set KUNDALI_CONTRACT_URL to a running dev API"),
]


def test_schemathesis_contract(tmp_path: Path) -> None:
    # Warm-up: the first request builds the document (engine-computed examples).
    with urllib.request.urlopen(f"{URL}/v1/openapi.json", timeout=300) as r:
        assert r.status == 200
    exe = Path(sys.executable).with_name("schemathesis")
    cmd = [
        str(exe), "run", f"{URL}/v1/openapi.json",
        "-H", "X-Dev-User: contract", "-H", "X-Dev-Role: admin",
        "-c", CHECKS,
        "-n", os.environ.get("KUNDALI_CONTRACT_EXAMPLES", "20"),
        "-w", "4",
        "--request-timeout", "60",
        "--phases", "examples,coverage,fuzzing",
        "--seed", os.environ.get("KUNDALI_CONTRACT_SEED", "20261210"),
        "--report", "junit", "--report-dir", str(tmp_path),
    ]  # fmt: skip
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, check=False)
    tail = "\n".join(r.stdout.splitlines()[-40:])
    assert r.returncode == 0, tail
