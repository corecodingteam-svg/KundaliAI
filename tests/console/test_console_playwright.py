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


def _idle(page: object) -> None:
    """Wait until Streamlit has finished the current script run."""
    page.wait_for_timeout(300)  # type: ignore[attr-defined]
    status = page.locator('[data-testid="stStatusWidget"]')  # type: ignore[attr-defined]
    try:
        status.wait_for(state="hidden", timeout=60_000)
    except playwright.TimeoutError:
        shots = os.environ.get("KUNDALI_CONSOLE_SHOTS")
        if shots:
            page.screenshot(path=os.path.join(shots, "console_smoke_failure.png"))  # type: ignore[attr-defined]
        raise AssertionError(f"console still busy: {status.inner_text()!r}") from None


def _tab(page: object, key: str, lang: str) -> None:
    _idle(page)
    tab = page.get_by_role("tab", name=t(f"console.tab.{key}", lang), exact=True)  # type: ignore[attr-defined]
    tab.click()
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
    enter("console.date_typed", "15-08-1990")
    enter("console.time_of_birth", "10:30")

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
