"""Fixtures: an isolated copy of content/ so tests can add fake languages."""

from __future__ import annotations

import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest

import content.i18n as i18n_mod
import content.templates as tpl_mod
from content.i18n import Catalog
from content.templates import TemplateStore

CONTENT = Path(__file__).resolve().parents[2] / "content"


@pytest.fixture
def content_copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """A writable copy of content/ installed as the process-wide catalog and
    template store for the duration of the test."""
    root = tmp_path / "content"
    shutil.copytree(CONTENT / "i18n", root / "i18n")
    shutil.copytree(CONTENT / "templates", root / "templates")
    shutil.copytree(CONTENT / "safety", root / "safety")
    cat = Catalog(root / "i18n")
    store = TemplateStore(root / "templates", cat)
    monkeypatch.setattr(i18n_mod, "_DEFAULT", cat)
    monkeypatch.setattr(tpl_mod, "_DEFAULT", store)
    yield root


def install(root: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Catalog, TemplateStore]:
    """Reload catalog and store from ``root`` (after adding files)."""
    cat = Catalog(root / "i18n")
    store = TemplateStore(root / "templates", cat)
    monkeypatch.setattr(i18n_mod, "_DEFAULT", cat)
    monkeypatch.setattr(tpl_mod, "_DEFAULT", store)
    return cat, store
