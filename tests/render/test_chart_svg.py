"""Production chart images: snapshots, size, fonts, Hindi, PNG.

Update snapshots after an intended change:
    KUNDALI_UPDATE_SNAPSHOTS=1 uv run pytest tests/render
"""

from __future__ import annotations

import io
import json
import os
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from content.i18n import t
from engine.vargas import varga_chart
from render.chart_svg import FONTS_DIR, render_chart
from render.png import PngUnavailableError, available, svg_to_png
from tests.rules.helpers import BASE

SNAP = Path(__file__).resolve().parent / "snapshots"
UPDATE = os.environ.get("KUNDALI_UPDATE_SNAPSHOTS") == "1"
MAX_BYTES = 30 * 1024
CASES = [
    (style, lang, theme)
    for style in ("north", "south")
    for lang in ("en", "hi")
    for theme in ("light", "dark")
]
NS = "{http://www.w3.org/2000/svg}"


def _svg(style: str, lang: str, theme: str, division: int = 1, degrees: bool = False) -> str:
    varga = None if division == 1 else varga_chart(BASE, division)
    return render_chart(BASE, varga, style=style, lang=lang, theme=theme, degrees=degrees)


@pytest.mark.parametrize(("style", "lang", "theme"), CASES)
def test_snapshot(style: str, lang: str, theme: str) -> None:
    svg = _svg(style, lang, theme, division=9)
    path = SNAP / f"d9_{style}_{lang}_{theme}.svg"
    if UPDATE or not path.exists():
        SNAP.mkdir(exist_ok=True)
        path.write_text(svg, encoding="utf-8")
    assert svg == path.read_text(
        encoding="utf-8"
    ), f"{path.name} changed (KUNDALI_UPDATE_SNAPSHOTS=1)"


@pytest.mark.parametrize(("style", "lang", "theme"), CASES)
@pytest.mark.parametrize("division", [1, 9, 60])
def test_size_and_structure(style: str, lang: str, theme: str, division: int) -> None:
    svg = _svg(style, lang, theme, division, degrees=division == 1)
    assert len(svg.encode("utf-8")) < MAX_BYTES
    root = ET.fromstring(svg)  # well-formed XML
    assert root.tag == f"{NS}svg" and root.get("role") == "img" and root.get("lang") == lang
    texts = [e.text or "" for e in root.iter(f"{NS}text")]
    for p in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"):
        abbr = t(f"planet_abbr.{p}", lang)
        assert any(x.startswith(abbr) for x in texts), (p, abbr)
    assert t("planet_abbr.lagna", lang) in texts
    assert t(f"chart.varga.{division}", lang) in " ".join(texts)
    assert "@font-face" in svg and "data:font/woff;base64," in svg
    assert "http" not in svg.replace("http://www.w3.org/2000/svg", "")  # no external resources


def test_markers_and_degrees() -> None:
    svg = _svg("north", "en", "light", 1, degrees=True)
    assert "Me(R)" in svg and "Ve(+)" in svg  # retrograde Mercury, exalted Venus in BASE
    assert re.search(r"\d+°\d\d'", svg)
    hi = _svg("north", "hi", "light", 1)
    assert "बु(व)" in hi and "शु(+)" in hi


def test_themes_differ_only_in_colours() -> None:
    light, dark = _svg("south", "hi", "light"), _svg("south", "hi", "dark")
    strip = re.compile(r"#[0-9a-f]{6}")
    assert light != dark and strip.sub("", light) == strip.sub("", dark)


def _cmap(woff: bytes) -> set[int]:
    from fontTools.ttLib import TTFont

    return set(TTFont(io.BytesIO(woff)).getBestCmap())


def test_hindi_text_is_covered_by_embedded_fonts() -> None:
    """Every character drawn in a Hindi chart exists in the embedded subsets
    (so it renders without system fonts)."""
    manifest = json.loads((FONTS_DIR / "manifest.json").read_text(encoding="utf-8"))
    deva = _cmap((FONTS_DIR / manifest["Noto Sans Devanagari"]["file"]).read_bytes())
    sym = _cmap((FONTS_DIR / manifest["Noto Sans (symbols)"]["file"]).read_bytes())
    for division in (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60):
        for style in ("north", "south"):
            svg = _svg(style, "hi", "light", division, degrees=True)
            root = ET.fromstring(svg)
            for e in root.iter(f"{NS}text"):
                for ch in e.text or "":
                    if not ch.isspace():
                        assert ord(ch) in deva | sym, (division, style, ch, e.text)


def test_font_subsets_are_current() -> None:
    from scripts.build_font_subsets import stale

    assert stale() == [], "run scripts/build_font_subsets.py"


def test_deterministic() -> None:
    assert _svg("north", "hi", "dark", 9) == _svg("north", "hi", "dark", 9)


@pytest.mark.skipif(
    not available(), reason="CairoSVG / libcairo not installed (Docker images have it)"
)
@pytest.mark.parametrize("scale", [1, 2, 3])
def test_png_scales(scale: int) -> None:
    png = svg_to_png(_svg("north", "en", "light"), scale)
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", png[16:24])
    assert (width, height) == (400 * scale, 452 * scale)


def test_png_rejects_bad_scale_or_reports_unavailable() -> None:
    with pytest.raises((ValueError, PngUnavailableError)):
        svg_to_png("<svg/>", 4)


def test_outline_mode_shapes_devanagari() -> None:
    hb = pytest.importorskip("uharfbuzz")
    from render.outline import _font, _shape

    font, infos, _, _ = _shape("Noto Sans Devanagari", "शि")
    assert infos[0].codepoint != font.get_nominal_glyph(ord("श"))  # i-matra reordered first
    _, conj, _, _ = _shape("Noto Sans Devanagari", "च्च")
    assert len(conj) < 3  # conjunct: fewer glyphs than characters (no visible virama)
    svg = render_chart(BASE, None, style="north", lang="hi", text_mode="paths")
    root = ET.fromstring(svg)
    assert not list(root.iter(f"{NS}text"))  # every label is an outline
    assert len(list(root.iter(f"{NS}path"))) > 20 and "@font-face" not in svg
    assert isinstance(_font("Noto Sans"), hb.Font)


@pytest.mark.skipif(
    not available(), reason="CairoSVG / libcairo not installed (Docker images have it)"
)
def test_chart_png_uses_outlines() -> None:
    from render.png import chart_png

    png = chart_png(BASE, None, 2, style="south", lang="hi", theme="dark")
    assert png[:4] == b"\x89PNG" and struct.unpack(">II", png[16:24]) == (800, 904)
