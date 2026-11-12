"""Browser smoke test of the running console (docker compose up -d console).

Logs in, enters Lucknow 15-08-1990 10:30 and checks that the Lagna, charts,
planets and yogas render with no errors, in English and Hindi (every label switches language). Skipped when
nothing listens on KUNDALI_CONSOLE_URL (default http://127.0.0.1:8501).
"""

from __future__ import annotations

import os
import socket
from collections.abc import Iterator
from urllib.parse import urlparse

import pytest

from api.i18n import t

URL = os.environ.get("KUNDALI_CONSOLE_URL", "http://127.0.0.1:8501")
USER = os.environ.get("KUNDALI_CONSOLE_TEST_USER", "tester")
PASSWORD = os.environ.get("KUNDALI_CONSOLE_TEST_PASSWORD", "kundali-tester-dev")  # dev-only login


def _up() -> bool:
    u = urlparse(URL)
    try:
        with socket.create_connection((u.hostname or "127.0.0.1", u.port or 80), timeout=1):
            return True
    except OSError:
        return False


pytestmark = [
    pytest.mark.console,
    pytest.mark.skipif(not _up(), reason=f"console not running at {URL}"),
]
playwright = pytest.importorskip("playwright.sync_api")


@pytest.fixture(scope="module")
def browser() -> Iterator[object]:
    with playwright.sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-dev-shm-usage"])  # small /dev/shm in containers
        yield b
        b.close()


def _no_errors(page: object) -> None:
    assert page.locator('[data-testid="stException"]').count() == 0  # type: ignore[attr-defined]
    errors = page.locator('[data-testid="stAlertContentError"]')  # type: ignore[attr-defined]
    assert errors.count() == 0, errors.all_inner_texts()


def _idle(page: object, timeout: int = 60_000) -> None:
    """Wait until Streamlit has finished the current script run."""
    page.wait_for_timeout(300)  # type: ignore[attr-defined]
    status = page.locator('[data-testid="stStatusWidget"]')  # type: ignore[attr-defined]
    try:
        status.wait_for(state="hidden", timeout=timeout)
    except playwright.TimeoutError:
        shots = os.environ.get("KUNDALI_CONSOLE_SHOTS")
        if shots:
            page.screenshot(path=os.path.join(shots, "console_smoke_failure.png"))  # type: ignore[attr-defined]
        raise AssertionError(f"console still busy: {status.inner_text()!r}") from None


def _type_date(page: object, sb: object, label: str, value: str, timeout: int = 60_000) -> None:
    """Type DD/MM/YYYY into the date field: day, month and year segments
    (Streamlit 1.6x) that advance on their own, as a user types them."""
    field = sb.locator('[data-testid="stDateInput"]').filter(has_text=label)  # type: ignore[attr-defined]
    segments = field.get_by_role("spinbutton")
    segments.first.click()
    page.keyboard.type(value.replace("/", ""))  # type: ignore[attr-defined]
    page.keyboard.press("Enter")  # type: ignore[attr-defined]
    _idle(page, timeout)


def _tab(page: object, key: str, lang: str) -> None:
    _idle(page)
    tab = page.get_by_role("tab", name=t(f"console.tab.{key}", lang), exact=True)  # type: ignore[attr-defined]
    try:
        tab.click()
    except playwright.TimeoutError:
        shots = os.environ.get("KUNDALI_CONSOLE_SHOTS")
        if shots:
            page.screenshot(path=os.path.join(shots, f"tab_{key}_{lang}.png"))  # type: ignore[attr-defined]
        raise
    page.wait_for_function(  # type: ignore[attr-defined]
        "id => document.getElementById(id)?.getAttribute('aria-selected') === 'true'",
        arg=tab.get_attribute("id"),
    )


def test_login_lucknow_chart_en_and_hi(browser: object) -> None:  # noqa: PLR0915 (one flow)
    page = browser.new_page(viewport={"width": 1600, "height": 1000})  # type: ignore[attr-defined]
    page.set_default_timeout(90_000)
    page.goto(URL)
    page.get_by_role("textbox", name=t("console.username", "en")).fill(USER)
    page.get_by_role("textbox", name=t("console.password", "en")).fill(PASSWORD)
    page.get_by_role("button", name=t("console.login", "en")).click()
    page.get_by_text(f"Signed in as {USER}").wait_for()

    sb = page.locator('[data-testid="stSidebar"]')

    def enter(key: str, value: str, lang: str = "en") -> None:
        box = sb.get_by_label(t(key, lang))
        box.fill(value)
        box.press("Enter")  # commit the value, then let Streamlit finish the rerun
        _idle(page)

    enter("console.place", "Lucknow")
    sb.get_by_role("button", name=t("console.search_place", "en")).click()
    sb.get_by_text("Lucknow, Uttar Pradesh").first.wait_for()
    _idle(page)
    _type_date(page, sb, t("console.date_of_birth", "en"), "15/08/1990")  # default time 10:30 AM
    assert "10:30:00 AM" in sb.inner_text() and "10:30:00 (24-hour)" in sb.inner_text()

    for lang, lagna in (("en", "Libra"), ("hi", "तुला")):
        if lang == "hi":
            sb.get_by_text("हिन्दी", exact=True).click()
            _idle(page)
            # the whole sidebar switched language
            sb.get_by_text(t("console.place", "hi")).wait_for()
            assert t("console.time_of_birth", "hi") in sb.inner_text()
        sb.get_by_role("button", name=t("console.compute", lang)).click()
        _idle(page)
        summary = page.locator('[data-testid="stTable"]').first
        summary.get_by_text(t("console.lagna", lang)).wait_for()
        assert lagna in summary.inner_text()
        offset_label = t("console.utc_offset_used", lang, offset="+05:30", utc="x").split(":")[0]
        assert offset_label.replace("*", "") in sb.inner_text()
        _no_errors(page)

        _tab(page, "charts", lang)
        images = page.locator('[data-testid="stImage"] img')
        images.first.wait_for()
        assert images.count() >= 3  # D1, D9 and the selected varga
        widths = images.evaluate_all("els => els.map(e => e.naturalWidth)")
        assert all(w > 0 for w in widths), widths  # every SVG decoded and drew
        _tab(page, "planets", lang)
        page.locator('[data-testid="stDataFrame"]').first.wait_for()
        _tab(page, "findings", lang)
        page.get_by_text(t("console.life_area_scores", lang)).first.wait_for()
        page.get_by_text(t("console.every_finding", lang)).first.wait_for()
        if lang == "hi":
            # findings, life areas and remedies are Hindi text from the API
            body = page.locator('[data-testid="stMain"]').inner_text()
            for word in (t("life_area.career", "hi"), t("console.remedies", "hi"), "योग"):
                assert word in body, word
            assert "Remedies" not in body and "Life-area scores" not in body
        _no_errors(page)
        _tab(page, "horoscope", lang)
        page.get_by_role("button", name=t("console.horoscope_go", lang)).click()
        _idle(page)
        page.get_by_text(t("horoscope.kind.generic", lang)).first.wait_for()
        page.get_by_text(t("horoscope.kind.personal", lang)).first.wait_for()
        page.get_by_text(t("horoscope.label.predictions", lang)).first.wait_for()
        body = page.locator('[data-testid="stMain"]').inner_text()
        assert "/ 100" in body
        if lang == "hi":
            assert t("horoscope.label.lucky", "hi") in body and "Lucky" not in body
        _no_errors(page)
        _tab(page, "summary", lang)
    page.close()


def test_ask_question_for_saved_profile_en_and_hi(  # noqa: PLR0915 (one flow)
    browser: object,
) -> None:
    """Stage 7A: save a test profile, load it, ask "When will I get married?"
    and "मेरी शादी कब होगी?"; windows, reasons and the timeline chart show."""
    import time as _time

    page = browser.new_page(viewport={"width": 1600, "height": 1100})  # type: ignore[attr-defined]
    # Generous timeouts: in a full run the console container is busy
    # (owner request 2026-11-11); a slow step must not fail the test.
    slow = 240_000
    page.set_default_timeout(slow)
    page.goto(URL)
    page.get_by_role("textbox", name=t("console.username", "en")).fill(USER)
    page.get_by_role("textbox", name=t("console.password", "en")).fill(PASSWORD)
    page.get_by_role("button", name=t("console.login", "en")).click()
    page.get_by_text(f"Signed in as {USER}").wait_for()
    sb = page.locator('[data-testid="stSidebar"]')

    def enter(label: str, value: str) -> None:
        box = sb.get_by_label(label)
        box.fill(value)
        box.press("Enter")
        _idle(page, slow)

    enter(t("console.place", "en"), "Lucknow")
    sb.get_by_role("button", name=t("console.search_place", "en")).click()
    sb.get_by_text("Lucknow, Uttar Pradesh").first.wait_for()
    _idle(page, slow)
    _type_date(page, sb, t("console.date_of_birth", "en"), "15/06/1995", slow)  # 10:30 AM
    name = f"Playwright Q {int(_time.time())}"
    enter(t("console.name_optional", "en"), name)
    sb.get_by_role("button", name=t("console.save_profile", "en")).click()
    _idle(page, slow)
    sb.get_by_role("button", name=t("console.compute", "en")).click()  # rerun: list refreshes
    _idle(page, slow)
    # load it back from the saved-profile list
    picker = sb.locator('[data-testid="stSelectbox"]').filter(
        has_text=t("console.load_profile", "en")
    )
    option = page.get_by_role("option", name=name).first
    try:
        # A rerun can close the open list (Streamlit 1.6x): reopen until the
        # saved profile is offered, within the generous overall timeout.
        deadline = _time.monotonic() + slow / 1000
        while True:
            picker.click()
            try:
                option.wait_for(state="visible", timeout=15_000)
                break
            except playwright.TimeoutError:
                if _time.monotonic() > deadline:
                    raise
                page.keyboard.press("Escape")
                _idle(page, slow)
        option.click(timeout=slow)
    except playwright.TimeoutError:
        shots = os.environ.get("KUNDALI_CONSOLE_SHOTS")
        if shots:
            page.screenshot(path=os.path.join(shots, "ask_profile_pick.png"))
        raise
    _idle(page, slow)
    # Streamlit 1.6x shows the chosen value in the combobox input.
    shown = picker.inner_text() + " ".join(i.input_value() for i in picker.locator("input").all())
    assert name in shown

    for lang, question in (("en", "When will I get married?"), ("hi", "मेरी शादी कब होगी?")):
        if lang == "hi":
            sb.get_by_text("हिन्दी", exact=True).click()
            _idle(page, slow)
        sb.get_by_role("button", name=t("console.compute", lang)).click()
        _idle(page, slow)
        _tab(page, "question", lang)
        main = page.locator('[data-testid="stMain"]')
        box = main.get_by_label(t("console.ask.text", lang))
        box.fill(question)
        box.press("Tab")
        main.get_by_role("button", name=t("console.ask.submit", lang)).click()
        _idle(page, slow)
        main.get_by_text(t("console.ask.windows", lang)).first.wait_for()
        panel = main.locator('[role="tabpanel"]').filter(has_text=t("console.ask.windows", lang))
        panel.locator('[data-testid="stVegaLiteChart"], .vega-embed').first.wait_for()
        body = panel.inner_text()
        assert t("question.topic.marriage", lang) in body
        assert t("console.ask.timeline", lang) in body and "#1" in body
        assert t("console.ask.delays", lang) in body
        if lang == "hi":
            assert "दशा" in body or "गोचर" in body  # Hindi reasons from the API
            assert "Top windows" not in body
        _no_errors(page)
    # Clean up: this test's profile must not stay in the tester's own list.
    sb.get_by_text(t("console.manage_profiles", "hi"), exact=True).click()
    sb.get_by_role("button", name=t("console.delete_profile", "hi"), exact=True).click()
    _idle(page, slow)
    picker_hi = sb.locator('[data-testid="stSelectbox"]').filter(
        has_text=t("console.load_profile", "hi")
    )
    picker_hi.click()
    assert page.get_by_role("option", name=name).count() == 0
    page.keyboard.press("Escape")
    page.close()
