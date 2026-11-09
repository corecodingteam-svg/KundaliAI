"""Offline tests for scripts/fetch_data.py helpers (no network)."""

import importlib.util
import json
import sys
import zipfile
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "fetch_data.py"


@pytest.fixture(scope="module")
def fd() -> ModuleType:
    spec = importlib.util.spec_from_file_location("fetch_data", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["fetch_data"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_sources_cover_1800_to_2400(fd: ModuleType) -> None:
    names = {s.name for s in fd.SOURCES}
    assert {"sepl_18.se1", "semo_18.se1"} <= names
    assert {"cities500.zip", "alternateNamesV2.zip"} <= names
    assert all(u.startswith("https://") for s in fd.SOURCES for u in s.urls)


def test_extract_only_named_members(fd: ModuleType, tmp_path: Path) -> None:
    archive = tmp_path / "a.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("cities500.txt", "x\ty\n")
        zf.writestr("../evil.txt", "nope")
    out = tmp_path / "out"
    out.mkdir()
    fd.extract_members(archive, ("cities500.txt",), out)
    assert (out / "cities500.txt").read_text() == "x\ty\n"
    assert not (tmp_path / "evil.txt").exists()


def test_extract_missing_member_raises(fd: ModuleType, tmp_path: Path) -> None:
    archive = tmp_path / "a.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("other.txt", "")
    with pytest.raises(RuntimeError, match="not found"):
        fd.extract_members(archive, ("cities500.txt",), tmp_path)


def test_manifest_roundtrip_and_verify(fd: ModuleType, tmp_path: Path) -> None:
    ephe = tmp_path / "ephe"
    ephe.mkdir()
    f = ephe / "sepl_18.se1"
    f.write_bytes(b"abc")
    manifest = {"ephe/sepl_18.se1": {"sha256": fd.sha256_of(f)}}
    fd.save_manifest(tmp_path / "MANIFEST.json", manifest)
    assert fd.load_manifest(tmp_path / "MANIFEST.json") == manifest
    assert json.loads((tmp_path / "MANIFEST.json").read_text()) == manifest
    # Other ephe files are missing, so verify must fail.
    assert fd.verify(tmp_path, manifest, {"ephe"}) == 1
