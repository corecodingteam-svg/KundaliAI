"""End to end: the Streamlit console against a live API thread and a throwaway DB.

Uses Streamlit's AppTest (no browser). Covers login, chart in en + hi, place
search, matching, verdict -> dashboard + CSV, golden-suite page and saved
test profiles. Needs PostgreSQL (KUNDALI_TEST_DATABASE_URL) like tests/db.
"""

from __future__ import annotations

import socket
import threading
import time
import uuid
from collections.abc import Iterator
from datetime import date
from functools import partial
from pathlib import Path

import pytest
import uvicorn
from alembic import command
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from streamlit.testing.v1 import AppTest

from api.i18n import t
from api.main import app as api_app
from api.routers import places
from api.settings import Settings, get_settings
from db.crypto import generate_key, get_cipher
from engine.geo import PlaceIndex, search_places
from tests.db.test_database import ADMIN_URL, _alembic, _reachable
from tests.settings_patch import use_settings
from tools.console import store
from tools.console.auth import hash_password

ROOT = Path(__file__).resolve().parents[2]
APP = str(ROOT / "tools" / "console" / "app.py")
FIXTURE = ROOT / "tests" / "fixtures" / "places_sample.jsonl.gz"
TOKEN = "console-test-token"
PASSWORD = "tester-pass-123"
FIELD_KEY = generate_key()  # one key per module so earlier rows stay readable

pytestmark = [
    pytest.mark.db,
    pytest.mark.skipif(
        not _reachable(), reason="PostgreSQL not reachable (KUNDALI_TEST_DATABASE_URL)"
    ),
]


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    name = f"kundali_console_{uuid.uuid4().hex[:10]}"
    admin = create_engine(ADMIN_URL, isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text(f'CREATE DATABASE "{name}"'))
    url = make_url(ADMIN_URL).set(database=name).render_as_string(hide_password=False)
    command.upgrade(_alembic(url), "head")
    try:
        yield url
    finally:
        with admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        admin.dispose()


@pytest.fixture(scope="module")
def api_url(db_url: str) -> Iterator[str]:
    mp = pytest.MonkeyPatch()
    settings = Settings(env="dev", console_api_token=TOKEN, database_url=db_url)
    use_settings(mp, settings)
    mp.setattr(places, "engine_search", partial(search_places, index=PlaceIndex(FIXTURE)))
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = uvicorn.Server(
        uvicorn.Config(api_app, host="127.0.0.1", port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(200):
        if server.started:
            break
        time.sleep(0.05)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(10)
        mp.undo()


@pytest.fixture
def env(monkeypatch: pytest.MonkeyPatch, api_url: str, db_url: str) -> Iterator[str]:
    monkeypatch.setenv("KUNDALI_API_URL", api_url)
    monkeypatch.setenv("KUNDALI_CONSOLE_API_TOKEN", TOKEN)
    monkeypatch.setenv(
        "KUNDALI_CONSOLE_USERS", "tester:" + hash_password(PASSWORD, iterations=1000)
    )
    # env logins + the console token are local-development only (Stage 8)
    monkeypatch.setenv("KUNDALI_ENV", "dev")
    monkeypatch.setenv("KUNDALI_DATABASE_URL", db_url)
    monkeypatch.setenv("KUNDALI_FIELD_ENCRYPTION_KEY", FIELD_KEY)
    get_settings.cache_clear()
    get_cipher.cache_clear()
    yield db_url
    get_settings.cache_clear()
    get_cipher.cache_clear()


def _login(password: str = PASSWORD) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    at.text_input(key="login_user").input("tester")
    at.text_input(key="login_pw").input(password)
    at.button[0].click().run()
    return at


def _ok(at: AppTest) -> None:
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]


def test_console_refuses_env_logins_in_prod(monkeypatch: pytest.MonkeyPatch, env: str) -> None:
    monkeypatch.setenv("KUNDALI_ENV", "prod")
    monkeypatch.setenv("KUNDALI_CONSOLE_AUTH", "env")
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert "runs only in dev, staging" in at.error[0].value
    assert not at.text_input


def test_console_in_prod_asks_for_an_account(monkeypatch: pytest.MonkeyPatch, env: str) -> None:
    monkeypatch.setenv("KUNDALI_ENV", "prod")
    monkeypatch.delenv("KUNDALI_CONSOLE_AUTH", raising=False)  # default outside dev: account
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.error, [e.value for e in at.error]
    assert [w.label for w in at.text_input] == ["Email", "Password"]


def test_env_logins_refused_in_staging(monkeypatch: pytest.MonkeyPatch, env: str) -> None:
    monkeypatch.setenv("KUNDALI_ENV", "staging")
    monkeypatch.setenv("KUNDALI_CONSOLE_AUTH", "env")
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert "only in local development" in at.error[0].value
    assert not at.text_input


def test_wrong_password_is_refused(env: str) -> None:
    at = _login("not-the-password")
    assert "user" not in at.session_state
    assert "Wrong username or password." in [e.value for e in at.error]


@pytest.mark.parametrize(("lang", "lagna"), [("en", "Libra"), ("hi", "तुला")])
def test_login_and_full_kundali(env: str, lang: str, lagna: str) -> None:
    at = _login()
    assert at.session_state["user"] == "tester"
    at.radio(key="lang_pick").set_value(lang).run()
    at.button(key="compute").click().run()
    _ok(at)
    assert at.session_state["resp"]["meta"]["language"] == lang
    summary = at.table[0].value
    assert summary.iloc[0, 0].startswith(lagna)
    assert len(at.tabs) == 19  # 15 tabs + 4 report sub-tabs
    assert any(t("dasha.maha", lang) in e.label for e in at.expander)
    assert len(at.dataframe) > 10
    if lang == "hi":
        # Every label and finding the console showed exists in the Hindi pack.
        from content.i18n import catalog

        assert catalog().missing.report().get("hi", []) == []
        shown = " ".join(str(e.label) for e in at.expander)
        assert t("rule.yoga.sasa.name", "hi").split()[0] in shown or "योग" in shown


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_horoscope_tab_and_production_charts(env: str, lang: str) -> None:
    at = _login()
    at.radio(key="lang_pick").set_value(lang).run()
    at.button(key="compute").click().run()
    _ok(at)
    assert at.get("image") or at.get("imgs")  # chart image (element renamed in Streamlit 1.6x)
    at.button(key="h_go").click().run()
    _ok(at)
    generic, personal = at.session_state["horoscopes"]
    assert generic["data"]["kind"] == "generic" and personal["data"]["kind"] == "personal"
    assert generic["meta"]["language"] == lang == personal["data"]["language"]
    assert any(m.value.endswith("/ 100") for m in at.metric)
    preds = personal["data"]["predictions"]
    if preds:  # a verdict box per prediction
        assert any(preds[0]["prediction_id"] in (f.form_id or "") for f in at.button)
    if lang == "hi":
        from content.i18n import catalog

        assert catalog().missing.report().get("hi", []) == []


def test_place_search_fills_coordinates(env: str) -> None:
    at = _login()
    at.text_input(key="p1_q").input("लखनऊ")
    at.button(key="p1_search").click().run()
    _ok(at)
    assert at.selectbox(key="p1_pick").options
    assert any("Lucknow" in c.value for c in at.caption)
    lat = at.number_input(key="p1_lat").value
    assert lat is not None and abs(lat - 26.85) < 0.1


def test_matching_returns_a_score(env: str) -> None:
    at = _login()
    at.button(key="compute").click().run()
    at.date_input(key="p2_date").set_value(__import__("datetime").date(1992, 3, 4))
    at.button(key="m_go").click().run()
    _ok(at)
    m = at.session_state["match"]["data"]
    assert 0 <= m["total"] <= 36 and len(m["kootas"]) == 8
    assert any(x.value.endswith("/ 36") for x in at.metric)


def test_verdict_saves_and_shows_in_dashboard_and_csv(env: str) -> None:
    at = _login()
    at.button(key="compute").click().run()
    rule = next(
        r["rule_id"]
        for r in at.session_state["resp"]["data"]["findings"]["active"]
        if r["family"] not in ("lordship", "placement")
    )
    # Form values are committed only by that form's submit (Streamlit 1.6x
    # drops pending form values on other reruns): set, then submit, per form.
    at.radio(key="v_summary_tab_r_en").set_value(t("console.incorrect", "en"))
    at.text_input(key="v_summary_tab_c").input("Lagna degree looks off")
    next(b for b in at.button if b.label == "Save verdict").click().run()  # summary tab form
    _ok(at)
    at.radio(key=f"v_findings_{rule}_r_en").set_value(t("console.incorrect", "en"))
    finding_form = next(b for b in at.button if b.label == "Save verdict" and rule in b.form_id)
    finding_form.click().run()
    _ok(at)

    notes = store.notes(env)
    assert {(n["tab"], n["finding_id"], n["verdict"]) for n in notes} >= {
        ("summary", "", "incorrect"),
        ("findings", rule, "incorrect"),
    }
    summary_note = next(n for n in notes if n["tab"] == "summary")
    assert (
        summary_note["tester"] == "tester" and summary_note["comment"] == "Lagna degree looks off"
    )
    assert (
        '"engine_version"' in summary_note["versions"]
        and "1990-08-15" in summary_note["chart_input"]
    )
    csv_text = store.notes_csv(notes)
    assert csv_text.splitlines()[0].startswith("created_at,tester,tab,finding_id,verdict")
    assert rule in csv_text and "Lagna degree looks off" in csv_text

    dash = _page("dashboard_page")
    _ok(dash)
    shown = " ".join(m.value for m in dash.markdown)
    assert f"`{rule}`" in shown  # listed under "Rules marked incorrect"
    assert any("summary" in str(df.value.index.tolist()) for df in dash.dataframe)


def _page(fn: str) -> AppTest:
    """Render one console page directly (already logged in)."""
    script = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from tools.console import app
from tools.console.config import load_config
st.session_state.user = "tester"
st.session_state.setdefault("lang", "en")
app.{fn}(load_config())
"""
    return AppTest.from_string(script, default_timeout=300).run()


def test_golden_page_records_a_run(env: str) -> None:
    at = _page("golden_page")
    at.button(key="run_golden").click().run()
    _ok(at)
    results = at.session_state["golden"]
    assert results and all(r.passed for r in results)
    types = at.dataframe[0].value["Type"].tolist()
    assert types and all(x.startswith("SELF-GENERATED") or x == "reference" for x in types)
    assert types.count("reference") == sum(not r.self_generated for r in results)
    runs = store.runs(env)
    assert runs[0]["total"] == len(results) and runs[0]["pass_rate"] == 100.0
    dash = _page("dashboard_page")
    _ok(dash)
    assert "Self-generated cases" in [m.label for m in dash.metric]


def test_save_and_load_test_profile(env: str) -> None:
    at = _login()
    at.text_input(key="name").input("Console test person")
    at.button(key="save_profile").click().run()
    _ok(at)
    profiles = store.list_profiles(env)
    assert any(p[1] == "Console test person" and p[2] == "tester" for p in profiles)
    pid = next(p[0] for p in profiles if p[1] == "Console test person")
    loaded = store.load_profile(env, pid)
    assert (
        loaded is not None
        and loaded["date"] == "1990-08-15"
        and loaded["name"] == "Console test person"
    )


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_events_and_learning_pages(env: str, lang: str) -> None:
    """Stage 7: enable events for a saved profile, record consent, store a
    horoscope and see the learning summary, in English and Hindi."""
    import datetime as dt

    label = f"Events page {lang}"
    store.save_profile(
        env,
        label,
        {"date": "1990-08-15" if lang == "en" else "1990-08-16",  # one birth per run (no duplicates)
         "time": "10:30:00", "time_accuracy": "exact", "utc_offset": None,
         "name": label, "place": {"name": "Lucknow", "latitude": 26.8467, "longitude": 80.9462,
                                  "timezone": "Asia/Kolkata"}},
        "tester",
    )  # fmt: skip
    script = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from tools.console import app, learning_pages
from tools.console.config import load_config
st.session_state.user = "tester"
st.session_state.lang = {lang!r}
cfg = load_config()
learning_pages.events_page(cfg, app.client(cfg))
"""
    at = AppTest.from_string(script, default_timeout=300).run()
    _ok(at)
    at.button(key="lp_enable").click().run()
    _ok(at)
    at.button(key="lp_consent").click().run()
    _ok(at)
    at.date_input[-1].set_value(dt.date(2026, 9, 1))
    at.button(key="lp_store").click().run()
    _ok(at)
    assert at.session_state["stored_horoscope"]["language"] == lang
    assert at.dataframe  # stored predictions
    if lang == "hi":
        from content.i18n import catalog

        assert catalog().missing.report().get("hi", []) == []
    page = AppTest.from_string(
        script.replace("learning_pages.events_page(cfg, app.client(cfg))",
                       "learning_pages.learning_page(app.client(cfg))"),
        default_timeout=120,
    ).run()  # fmt: skip
    _ok(page)
    assert page.metric[1].value == "none"  # shadow mode: classical weights in force


@pytest.mark.parametrize(
    ("lang", "question"), [("en", "When will I get married?"), ("hi", "मेरी शादी कब होगी?")]
)
def test_ask_question_tab(env: str, lang: str, question: str) -> None:
    """Stage 7A: ask in the Ask a Question tab; windows, reasons, timeline,
    show working and a reviewer verdict saved to review_notes."""
    at = _login()
    at.radio(key="lang_pick").set_value(lang).run()
    at.button(key="compute").click().run()
    _ok(at)
    at.text_input(key="ask_text").input(question)
    submit = next(b for b in at.button if b.form_id == "ask_form")
    submit.click().run()
    _ok(at)
    d = at.session_state["qa"]["data"]
    assert d["intake"]["topic"] == "marriage" and d["windows"] and d["language"] == lang
    shown = " ".join(m.value for m in at.markdown)
    assert d["windows"][0]["reasons"][0]["text"] in shown
    assert at.get("vega_lite_chart") or at.get("arrow_vega_lite_chart"), "timeline chart"
    at.toggle(key="ask_working").set_value(True).run()
    _ok(at)
    assert len(at.dataframe) >= 3  # significators, dasha periods, contributions
    radio = at.radio(key=f"ask_v_{lang}")
    radio.set_value(t("console.ask.verdict.disagree", lang))
    at.text_input(key="ask_v_comment").input("window too early")
    next(b for b in at.button if b.form_id == "ask_verdict").click().run()
    _ok(at)
    notes = [n for n in store.notes(env) if n["tab"] == "question"]
    assert any(n["verdict"] == "disagree" and n["finding_id"] == "question.marriage" for n in notes)
    if lang == "hi":
        from content.i18n import catalog

        assert catalog().missing.report().get("hi", []) == []


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_ask_tab_past_event_blind_check(env: str, lang: str) -> None:
    """Step 1 of the accuracy programme: check a past event blind in the Ask
    tab; the result, the real month on the timeline and the history show."""
    import datetime as dt

    at = _login()
    at.radio(key="lang_pick").set_value(lang).run()
    at.button(key="compute").click().run()  # auto-saves: the birth becomes a saved profile
    _ok(at)
    at.radio(key=f"ask_kind_{lang}").set_value(t("console.ask.mode_past", lang)).run()
    _ok(at)
    assert at.session_state["p1_profile_pick"] not in (None, "—")
    at.selectbox(key=f"past_event_{lang}").set_value(t("life_event.marriage", lang))
    at.date_input(key="past_date").set_value(dt.date(2016, 2, 14))
    at.selectbox(key=f"past_source_{lang}").set_value(
        t("console_learning.time_source_name.birth_certificate", lang)
    )
    next(b for b in at.button if b.form_id == "past_form").click().run()
    _ok(at)
    res = at.session_state["past_result"]["result"]
    assert res["event_month"] == "2016-02-01" and res["group"] == "documented"
    key = "console.ask.past.result_hit" if res["matched_window"] else "console.ask.past.result_miss"
    banner = at.success if res["matched_window"] else at.warning
    assert any(t(key, lang, month="2016-02", n=res["matched_window"], d=res["distance"]) in b.value
               for b in banner)  # fmt: skip
    assert at.get("vega_lite_chart") or at.get("arrow_vega_lite_chart"), "timeline chart"
    assert at.dataframe  # this person's past checks
    assert any(t("console.ask.past.history", lang) in m.value for m in at.markdown)
    if lang == "hi":
        from content.i18n import catalog

        assert catalog().missing.report().get("hi", []) == []


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_backtest_page(env: str, lang: str) -> None:
    script = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from tools.console import app, question_pages
from tools.console.config import load_config
st.session_state.user = "tester"
st.session_state.lang = {lang!r}
cfg = load_config()
question_pages.backtest_page(app.client(cfg))
"""
    at = AppTest.from_string(script, default_timeout=300).run()
    _ok(at)
    at.button(key="bt_run").click().run()
    _ok(at)
    run = at.session_state["bt"]
    assert run["summary"]["overall"]["n"] == 0 and not run["summary"]["overall"]["reliable"]
    assert any(t("console.backtest.not_reliable", lang, min=30) in w.value for w in at.warning)


def test_compute_auto_saves_and_next_sign_in_restores(env: str) -> None:
    """Births you compute are saved to your private list (no Save click);
    the next sign-in brings the last one back; samples are offered."""
    at = _login()
    at.text_input(key="name").input("")  # a new, unnamed person
    at.date_input(key="p1_date").set_value(__import__("datetime").date(1991, 2, 3))
    at.selectbox(key="p1_h12").set_value(9)
    at.selectbox(key="p1_ampm_en").set_value("PM")
    at.button(key="compute").click().run()
    _ok(at)
    mine = [e for e in store.entries(env, "tester") if e["kind"] == "saved"]
    saved = next(e for e in mine if e["birth"]["date"] == "1991-02-03")
    assert saved["birth"]["time"] == "21:30:00" and saved["label"].startswith(
        "03/02/1991 09:30:00 PM"
    )
    # computing the same birth again does not add a copy
    at.button(key="compute").click().run()
    assert sum(e["birth"]["date"] == "1991-02-03" for e in store.entries(env, "tester")) == 1
    # a fresh session (sign in again) restores it
    again = _login()
    _ok(again)
    assert again.selectbox(key="p1_profile_pick_en").value == saved["id"]
    d = again.date_input(key="p1_date").value
    assert isinstance(d, date) and d.isoformat() == "1991-02-03"
    assert again.selectbox(key="p1_ampm_en").value == "PM"
    # samples are in the list and load into the form
    options = again.selectbox(key="p1_profile_pick_en").options
    assert any("Sample A" in o and "(sample)" in o for o in options)
    sample_a = next(e for e in store.entries(env, "tester") if e["label"].startswith("Sample A"))
    again.selectbox(key="p1_profile_pick_en").set_value(sample_a["id"]).run()
    _ok(again)
    d = again.date_input(key="p1_date").value
    assert isinstance(d, date) and d.isoformat() == "1990-05-15"


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_data_collection_page(env: str, api_url: str, lang: str) -> None:
    """Step 2: progress, an invite link a participant fills in (through the
    real page), review and approval, and a quick entry, in English and Hindi."""
    import datetime as dt
    from urllib.parse import urlparse

    import httpx

    script = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from tools.console import app, collect_pages
from tools.console.config import load_config
st.session_state.user = "collector_{lang}"
st.session_state.lang = {lang!r}
st.session_state.setdefault("body", {{"birth": {{
    "date": "1987-0{'4' if lang == 'en' else '5'}-11", "time": "08:15:00", "time_accuracy": "exact",
    "place": {{"name": "Lucknow, Uttar Pradesh, India", "latitude": 26.8467,
               "longitude": 80.9462, "timezone": "Asia/Kolkata"}}, "utc_offset": None}}}})
cfg = load_config()
collect_pages.collection_page(app.client(cfg))
"""
    at = AppTest.from_string(script, default_timeout=300).run()
    _ok(at)
    assert at.metric[0].label == t("console_collect.people", lang)
    # invite link
    at.text_input(key="inv_label").input(f"Cousin {lang}")
    next(b for b in at.button if b.form_id == "inv_form").click().run()
    _ok(at)
    url = at.session_state["inv_new"]["url"]
    assert any(c.value == url for c in at.code)
    # the participant fills in the page (served by the API)
    page = api_url + urlparse(url).path
    fields = {
        "lang": lang, "dob": "1990-05-15", "time_known": "yes", "tob": "10:30:00",
        "time_source": "family_memory", "place": "Lucknow", "gender": "female",
        "ev0_type": "marriage", "ev0_month": "2016-02", "ev0_day": "",
        "step": "confirm", "place_id": "1264733", "privacy": "on", "consent": "on",
    }  # fmt: skip
    r = httpx.post(page, data=fields, timeout=120)
    assert r.status_code == 200 and t("participant.done.title", lang) in r.text
    # review: the submission is listed; approve it
    at.run()
    _ok(at)
    (sub,) = [b for b in at.button if b.key and b.key.startswith("rv_ok_")]
    sub.click().run()
    _ok(at)
    assert any(t("console_collect.approved_msg", lang, n=1) in s.value for s in at.success)
    assert not [b for b in at.button if b.key and b.key.startswith("rv_ok_")]
    # quick entry on the birth from the Kundali page
    at.text_input(key="qe_label").input(f"Q{lang}001")
    at.selectbox(key=f"qe_type0_{lang}").set_value(t("life_event.childbirth", lang))
    at.date_input(key="qe_date0").set_value(dt.date(2015, 8, 1))
    at.checkbox(key="qe_consent").check()
    next(b for b in at.button if b.form_id == "qe_form").click().run()
    _ok(at)
    out = at.session_state["qe_result"]
    assert out["created"] and out["events_added"] == 1
    assert [c["event_type"] for c in out["checks"]] == ["childbirth"]
    assert at.dataframe  # blind-check table
    if lang == "hi":
        from content.i18n import catalog

        assert catalog().missing.report().get("hi", []) == []


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_reports_tab(env: str, lang: str) -> None:
    """Birth-chart report (ADR 0011): doshas, yogas, Sade Sati and key events
    render from the API in the console language."""
    at = _login()
    at.radio(key="lang_pick").set_value(lang).run()
    at.button(key="compute").click().run()
    _ok(at)
    (report,) = at.session_state["report_cache"].values()
    assert report["language"] == lang and len(report["doshas"]) == 12
    text = " ".join(m.value for m in at.markdown)
    assert t("report.dosha.manglik", lang) in text or any(
        t("report.dosha.manglik", lang) in c.value for c in at.caption
    )
    assert any(m.label == t("console.report.doshas_present", lang) for m in at.metric)
    assert at.get("vega_lite_chart") or at.get("arrow_vega_lite_chart"), "Sade Sati timeline"
    if lang == "hi":
        from content.i18n import catalog

        assert catalog().missing.report().get("hi", []) == []
