"""The Project info page renders the overview in en and hi, and falls back
to English for a language without its own page."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]
INFO = ROOT / "tools" / "console" / "info"


def _render(lang: str) -> AppTest:
    script = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from tools.console import app
st.session_state.lang = {lang!r}
app.info_page()
"""
    return AppTest.from_string(script, default_timeout=60).run()


@pytest.mark.parametrize(
    ("lang", "heading"),
    [("en", "Kundali Engine: project overview"), ("hi", "कुंडली इंजन: परियोजना का सार")],
)
def test_info_page_in_language(lang: str, heading: str) -> None:
    at = _render(lang)
    assert not at.exception
    text = " ".join(m.value for m in at.markdown)
    assert heading in text and "78" in text and "321" in text
    assert not at.caption  # no fallback note


def test_info_page_falls_back_to_english() -> None:
    at = _render("ta")
    assert not at.exception
    assert "Kundali Engine: project overview" in " ".join(m.value for m in at.markdown)
    assert at.caption  # "not translated yet" note


def test_both_pages_have_the_same_sections() -> None:
    en = [ln for ln in (INFO / "en.md").read_text("utf-8").splitlines() if ln.startswith("#")]
    hi = [ln for ln in (INFO / "hi.md").read_text("utf-8").splitlines() if ln.startswith("#")]
    assert len(en) == len(hi) >= 15
