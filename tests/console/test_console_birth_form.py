"""Birth details form (console): 12/24-hour time with seconds, AM/PM,
"time unknown", DD/MM/YYYY date, fixed UTC offset, saved-profile loading."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from tools.console import app
from tools.console.config import ConsoleConfig
st.session_state.setdefault("lang", "en")
seed = st.session_state.pop("seed", None)
if seed:
    app.seed_birth("p1", seed)
st.session_state["out"] = app.birth_inputs(ConsoleConfig(api_url="", api_token=None), "p1")
"""


def _app() -> AppTest:
    return AppTest.from_string(SCRIPT, default_timeout=60).run()


def test_defaults_and_12_hour_pm() -> None:
    at = _app()
    assert not at.exception
    out = at.session_state["out"]
    assert out["date"] == "1990-08-15" and out["time"] == "10:30:00"
    at.selectbox(key="p1_h12").set_value(10)
    at.selectbox(key="p1_min").set_value(45)
    at.selectbox(key="p1_sec").set_value(20)
    at.selectbox(key="p1_ampm_en").set_value("PM").run()
    assert at.session_state["out"]["time"] == "22:45:20"
    assert any("10:45:20 PM" in m.value and "22:45:20" in m.value for m in at.markdown)


def test_12_am_is_midnight_and_12_pm_is_noon() -> None:
    at = _app()
    at.selectbox(key="p1_h12").set_value(12)
    at.selectbox(key="p1_ampm_en").set_value("AM").run()
    assert at.session_state["out"]["time"] == "00:30:00"
    at.selectbox(key="p1_ampm_en").set_value("PM").run()
    assert at.session_state["out"]["time"] == "12:30:00"


def test_switch_to_24_hour_keeps_the_time() -> None:
    at = _app()
    at.selectbox(key="p1_ampm_en").set_value("PM").run()  # 22:30
    at.radio(key="p1_tfmt_en").set_value("24-hour").run()
    assert at.selectbox(key="p1_h24").value == 22
    assert at.session_state["out"]["time"] == "22:30:00"
    at.selectbox(key="p1_h24").set_value(7).run()
    at.radio(key="p1_tfmt_en").set_value("12-hour (AM/PM)").run()
    assert at.selectbox(key="p1_h12").value == 7
    assert at.selectbox(key="p1_ampm_en").value == "AM"


def test_time_unknown() -> None:
    at = _app()
    at.checkbox(key="p1_tunk").check().run()
    out = at.session_state["out"]
    assert out["time"] is None and out["time_accuracy"] == "unknown"
    assert any("noon" in c.value for c in at.caption)


def test_fixed_utc_offset_with_seconds() -> None:
    at = _app()
    at.checkbox(key="p1_offon").check().run()
    at.selectbox(key="p1_offh").set_value(5)
    at.selectbox(key="p1_offm").set_value(53)
    at.selectbox(key="p1_offs").set_value(20).run()
    assert at.session_state["out"]["utc_offset"] == "+05:53:20"
    at.selectbox(key="p1_offs").set_value(0)
    at.selectbox(key="p1_offh").set_value(4)
    at.selectbox(key="p1_offm").set_value(51).run()
    assert at.session_state["out"]["utc_offset"] == "+04:51"


def test_saved_profile_fills_the_form() -> None:
    at = AppTest.from_string(SCRIPT, default_timeout=60)
    at.session_state["seed"] = {
        "date": "1987-03-21",
        "time": "22:30:15",
        "time_accuracy": "approx_15min",
        "place": {"name": "Mumbai", "latitude": 19.076, "longitude": 72.8777,
                  "timezone": "Asia/Kolkata"},
        "utc_offset": "+04:51",
    }  # fmt: skip
    at.run()
    assert not at.exception
    out = at.session_state["out"]
    assert out["date"] == "1987-03-21" and out["time"] == "22:30:15"
    assert out["time_accuracy"] == "approx_15min" and out["utc_offset"] == "+04:51"
    assert at.selectbox(key="p1_h12").value == 10 and at.selectbox(key="p1_ampm_en").value == "PM"
    assert abs(out["place"]["latitude"] - 19.076) < 1e-6
    d = at.date_input(key="p1_date").value
    assert isinstance(d, date) and d.isoformat() == "1987-03-21"


def test_hindi_labels() -> None:
    at = AppTest.from_string(SCRIPT, default_timeout=60)
    at.session_state["lang"] = "hi"
    at.run()
    assert not at.exception
    assert at.selectbox(key="p1_ampm_hi").options == ["AM (पूर्वाह्न)", "PM (अपराह्न)"]
    assert any("जन्म तिथि" in d.label for d in at.date_input)
