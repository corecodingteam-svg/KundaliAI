"""Broken rule files fail with clear messages (file, rule id, field)."""

import subprocess
import sys
from pathlib import Path

import pytest

from rules.dsl import RuleError, load_library

ROOT = Path(__file__).resolve().parents[2]
GOOD = """
rules:
  - id: yoga.test
    family: yoga
    name_key: rule.yoga.test.name
    condition: {planet_in_house: {planet: jupiter, house: [1, 4]}}
    life_areas: [career]
    nature: benefic
    source: {text: BPHS, chapter: test}
    base_weight: 0.5
    version: "1"
"""


def make_lib(tmp_path: Path, body: str, name: str = "bad.yaml") -> Path:
    (tmp_path / "_ruleset.yaml").write_text('version: "0.0.1"\n')
    (tmp_path / name).write_text(body)
    return tmp_path


def test_good_file_loads(tmp_path: Path) -> None:
    lib = load_library(make_lib(tmp_path, GOOD))
    assert [r.spec.id for r in lib.rules] == ["yoga.test"]


@pytest.mark.parametrize(
    ("change", "expect"),
    [
        (("planet_in_house", "planet_in_houze"), "unknown predicate 'planet_in_houze'"),
        (("planet: jupiter", "planet: pluto"), "condition.planet_in_house.planet"),
        (("house: [1, 4]", "house: [1, 13]"), "condition.planet_in_house.house"),
        (("base_weight: 0.5", "base_weight: 1.5"), "field 'base_weight'"),
        (("nature: benefic", "nature: lovely"), "field 'nature'"),
        (("life_areas: [career]", "life_areas: [carreer]"), "field 'life_areas.0'"),
        (("house: [1, 4]}}", "house: [1, 4], colour: red}}"), "unknown argument(s) ['colour']"),
    ],
)
def test_broken_rule_messages(tmp_path: Path, change: tuple[str, str], expect: str) -> None:
    body = GOOD.replace(*change)
    with pytest.raises(RuleError) as exc:
        load_library(make_lib(tmp_path, body))
    msg = str(exc.value)
    assert "bad.yaml" in msg and "yoga.test" in msg and expect in msg, msg


def test_duplicate_ids_and_unknown_remedy(tmp_path: Path) -> None:
    make_lib(tmp_path, GOOD)
    (tmp_path / "second.yaml").write_text(GOOD)
    with pytest.raises(RuleError, match="duplicate id"):
        load_library(tmp_path)
    (tmp_path / "second.yaml").unlink()
    (tmp_path / "bad.yaml").write_text(
        GOOD.replace('version: "1"', 'version: "1"\n    remedies: [remedy.nope]')
    )
    with pytest.raises(RuleError, match=r"field 'remedies': unknown \['remedy.nope'\]"):
        load_library(tmp_path)


def test_invalid_yaml_and_missing_manifest(tmp_path: Path) -> None:
    with pytest.raises(RuleError, match="missing ruleset manifest"):
        load_library(tmp_path)
    with pytest.raises(RuleError, match="invalid YAML"):
        load_library(make_lib(tmp_path, "rules: [unclosed"))


def test_validate_script_fails_ci_on_broken_library(tmp_path: Path) -> None:
    """scripts/validate_rules.py (run in CI) exits non-zero with the message."""
    make_lib(tmp_path, GOOD.replace("planet_in_house", "planet_in_houze"))
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_rules.py"), str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 1
    assert "bad.yaml" in proc.stderr and "yoga.test" in proc.stderr


def test_shipped_library_is_valid_and_generated_files_current() -> None:
    assert len(load_library().rules) > 300
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "generate_rule_library.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
