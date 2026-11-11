"""The console's golden runner (through the API) agrees with the pytest golden suite."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from tests.golden.schema import load_cases, load_panchang_cases, save_cases
from tests.settings_patch import use_settings
from tools.console.accuracy import run_golden_suite, summarise
from tools.console.api_client import ApiClient

GOLDEN = Path(__file__).resolve().parents[1] / "golden"


@pytest.fixture
def api(monkeypatch: pytest.MonkeyPatch) -> ApiClient:
    from api.settings import Settings

    use_settings(monkeypatch, Settings(env="dev", console_api_token="t"))
    return ApiClient(token="t", http=TestClient(app))


def test_golden_runner_matches_pytest_golden(api: ApiClient) -> None:
    results = run_golden_suite(api, GOLDEN)
    charts, panchangs = load_cases(GOLDEN / "charts_d1.json"), load_panchang_cases(
        GOLDEN / "panchang.json"
    )
    assert sorted(r.id for r in results if r.kind == "chart") == sorted(c.id for c in charts)
    assert sorted(r.id for r in results if r.kind == "panchang") == sorted(c.id for c in panchangs)
    # tests/golden/test_golden_*.py pass on this ruleset, so every case must pass here too
    assert [r.id for r in results if not r.passed] == []
    sm = summarise(results)
    assert sm["self_generated"] + sm["independent"] == sm["total"] == len(results)
    assert sm["self_generated"] == sum(c.self_generated for c in charts) + sum(
        c.self_generated for c in panchangs
    )


def test_golden_runner_detects_a_wrong_reference(api: ApiClient, tmp_path: Path) -> None:
    case = load_cases(GOLDEN / "charts_d1.json")[0]
    body = next(iter(case.expected))
    bad = case.model_copy(deep=True)
    bad.expected[body].longitude = (bad.expected[body].longitude + 0.1) % 360  # 6 arcmin off
    save_cases([bad], tmp_path / "charts_d1.json")
    (r,) = run_golden_suite(api, tmp_path)
    assert not r.passed and r.worst is not None and r.worst.item.startswith(body)
