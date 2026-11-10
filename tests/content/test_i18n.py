"""i18n layer: fallback, ICU, script safety, numerals, dates, negotiation."""

from __future__ import annotations

import logging
import unicodedata
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from content.i18n import (
    Catalog,
    catalog,
    digits,
    format_date,
    format_list,
    format_number,
    hindu_date,
    negotiate_language,
    t,
)
from content.icu import MessageSyntaxError, argument_names, format_message, parse
from content.text import grapheme_len, graphemes, is_rtl_text, nfc, to_digits, truncate

# ---------------------------------------------------------------- fallback


def test_hindi_and_english_lookup() -> None:
    assert t("sign.libra", "en") == "Libra"
    assert t("sign.libra", "hi") == "तुला"
    assert t("planet.jupiter", "hi") == "गुरु"


def test_fallback_chain_locale_base_english() -> None:
    assert Catalog.chain("hi-IN") == ["hi-IN", "hi", "en"]
    assert Catalog.chain("en") == ["en"]
    assert t("sign.libra", "hi-IN") == "तुला"  # base language
    assert t("sign.libra", "xx") == "Libra"  # unknown → English


def test_missing_key_never_raises_and_logs_once(
    content_copy: Path, caplog: pytest.LogCaptureFixture
) -> None:
    cat = catalog()
    with caplog.at_level(logging.WARNING):
        assert t("sign.libra", "zz") == "Libra"
        assert t("sign.libra", "zz") == "Libra"
        assert t("no.such.key", "hi") == "no.such.key"
    warnings = [r for r in caplog.records if "sign.libra" in r.getMessage()]
    assert len(warnings) == 1
    report = cat.missing.report()
    assert "sign.libra" in report["zz"] and "no.such.key" in report["hi"]


def test_missing_report_written(content_copy: Path, tmp_path: Path) -> None:
    t("console.title", "zz")
    out = tmp_path / "missing.json"
    catalog().missing.write(out)
    assert "console.title" in out.read_text(encoding="utf-8")


def test_broken_pack_file_is_skipped(content_copy: Path) -> None:
    (content_copy / "i18n" / "hi" / "zz_broken.yaml").write_text("a: [unclosed", encoding="utf-8")
    cat = Catalog(content_copy / "i18n")
    assert cat.t("sign.libra", "hi") == "तुला"


def test_broken_icu_translation_returns_pattern(content_copy: Path) -> None:
    (content_copy / "i18n" / "hi" / "zz.yaml").write_text(
        "console:\n  coming: 'चरण {stage'\n", encoding="utf-8"
    )
    cat = Catalog(content_copy / "i18n")
    assert cat.t("console.coming", "hi", stage="6")  # no exception


# ---------------------------------------------------------------- ICU


def test_icu_plural_select_number() -> None:
    pat = "{n, plural, one {# bindu} other {# bindus}}"
    assert format_message(pat, {"n": 1}) == "1 bindu"
    assert format_message(pat, {"n": 5}) == "5 bindus"
    assert format_message("{n, plural, =0 {none} other {#}}", {"n": 0}) == "none"
    sel = "{g, select, male {he} female {she} other {they}}"
    assert format_message(sel, {"g": "female"}) == "she"
    assert format_message(sel, {"g": "x"}) == "they"
    assert format_message("{v, number}", {"v": 1234567.5}, "en") == "1234567.5"
    assert format_message("'{literal}' it''s", {}) == "{literal} it's"
    assert (
        format_message("{n, selectordinal, one {#st} two {#nd} few {#rd} other {#th}}", {"n": 22})
        == "22nd"
    )


def test_icu_hindi_plural_rules() -> None:
    # CLDR Hindi: 0 and 1 are "one".
    pat = "{n, plural, one {# दिन (एक)} other {# दिन}}"
    assert format_message(pat, {"n": 0}, "hi") == "0 दिन (एक)"
    assert format_message(pat, {"n": 3}, "hi") == "3 दिन"


def test_icu_errors() -> None:
    with pytest.raises(MessageSyntaxError):
        parse("{n, plural, one {x}}")  # no other
    assert format_message("{missing}", {}) == "{missing}"
    assert format_message("{oops", {}) == "{oops"
    assert argument_names("{a} {n, plural, one {{b}} other {#}}") == {"a", "n", "b"}


# ---------------------------------------------------------------- script safety


def test_nfc_everywhere() -> None:
    # U+0958 (क़) is a composition exclusion: NFC is ka + nukta, from either form.
    assert nfc("\u0958") == nfc("\u0915\u093c") == "\u0915\u093c"
    assert nfc("e\u0301") == "\u00e9"
    for lang in ("en", "hi"):
        for value in catalog().pack(lang).values():
            assert unicodedata.is_normalized("NFC", value)


@pytest.mark.parametrize(
    ("text", "clusters"),
    [
        ("क्षत्रिय", ["क्ष", "त्रि", "य"]),
        ("नमस्ते", ["न", "म", "स्ते"]),
        ("स्वास्थ्य", ["स्वा", "स्थ्य"]),
        ("👨‍👩‍👧", ["👨‍👩‍👧"]),
        ("🇮🇳🇳🇵", ["🇮🇳", "🇳🇵"]),
        ("اُردُو", ["اُ", "ر", "دُ", "و"]),
        ("a\r\nb", ["a", "\r\n", "b"]),
    ],
)
def test_graphemes(text: str, clusters: list[str]) -> None:
    assert list(graphemes(text)) == clusters


def test_truncate_never_splits_clusters() -> None:
    text = "स्वास्थ्य का ध्यान रखें और नियमित जाँच कराएँ"
    for limit in range(1, grapheme_len(text) + 2):
        out = truncate(text, limit)
        assert grapheme_len(out) <= limit
        body = out.removesuffix("…")
        assert text.startswith(body)
        # cutting never leaves a dangling virama or vowel sign at the end
        if body:
            assert unicodedata.combining(body[-1]) != 9
    assert truncate("short", 10) == "short"
    assert truncate("abc", 0) == ""


def test_numerals_and_rtl() -> None:
    assert to_digits("2026-11-10", "deva") == "२०२६-११-१०"
    assert to_digits("123", "arabext") == "۱۲۳"
    assert to_digits("123", "unknown") == "123"
    assert digits("12", "hi") == "12"  # launch default: Latin digits
    assert digits("12", "hi", native=True) == "१२"
    assert format_number(1234.5, "hi", native=True) == "१२३४.५"
    assert is_rtl_text("اردو") and not is_rtl_text("हिन्दी")
    assert catalog().info("ur").rtl and catalog().info("ks").rtl and catalog().info("sd").rtl
    assert not catalog().info("hi").rtl


def test_dates_lists_and_hindu_calendar() -> None:
    assert format_date(date(1990, 8, 15), "en") == "15 August 1990"
    assert format_date(date(1990, 8, 15), "hi") == "15 अगस्त 1990"
    assert format_date(date(1990, 8, 15), "hi", native=True) == "१५ अगस्त १९९०"
    assert format_list(["सूर्य", "चंद्र", "मंगल"], "hi") == "सूर्य, चंद्र और मंगल"
    assert format_list(["a", "b"], "hi", "or") == "a या b"
    assert format_list(["Sun", "Moon", "Mars"], "en") == "Sun, Moon and Mars"
    p: dict[str, Any] = {
        "month": {"key": "masa.kartika", "adhika": False},
        "tithis": [{"key": "tithi.shukla_pratipada"}],
    }
    assert hindu_date(p, "en") == "Kartika Shukla Pratipada"
    assert hindu_date(p, "hi") == "कार्तिक शुक्ल प्रतिपदा"
    p["month"]["adhika"] = True
    assert hindu_date(p, "hi") == "अधिक कार्तिक शुक्ल प्रतिपदा"


def test_negotiation() -> None:
    served = ["en", "hi"]
    assert negotiate_language("hi-IN,hi;q=0.9,en;q=0.8", served) == "hi"
    assert negotiate_language("ta, en;q=0.5", served) == "en"
    assert negotiate_language("fr", served) == "en"
    assert negotiate_language(None, served) == "en"
    assert negotiate_language("en;q=0.2, hi;q=0.9", served) == "hi"
    assert set(catalog().served()) == {"en", "hi"}


def test_language_metadata_covers_22_scheduled_languages() -> None:
    langs = catalog().languages()
    scheduled = {
        "as", "bn", "brx", "doi", "gu", "hi", "kn", "ks", "kok", "mai", "ml",
        "mni", "mr", "ne", "or", "pa", "sa", "sat", "sd", "ta", "te", "ur",
    }  # fmt: skip
    assert scheduled <= set(langs)
    for info in langs.values():
        assert info.font.startswith("Noto") and info.direction in ("ltr", "rtl")
        assert info.native_name and info.script
