"""Text as vector outlines, shaped with HarfBuzz (for PNG export).

Cairo (and therefore CairoSVG) draws text glyph by glyph without script
shaping, which misplaces Devanagari vowel signs and loses conjuncts. For
PNG output the chart's labels are instead shaped with HarfBuzz
(``uharfbuzz``, optional extra ``render``) using the committed TTF subsets in
``render/fonts`` and emitted as SVG paths, so the raster is correct in every
script without any system fonts.
"""

from __future__ import annotations

import json
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

FONTS_DIR = Path(__file__).resolve().parent / "fonts"
LATIN = "Noto Sans"  # i18n: ignore (font family name)
SYMBOLS = "Noto Sans (symbols)"  # i18n: ignore (font subset name)


class OutlineUnavailableError(RuntimeError):
    """uharfbuzz or the TTF subsets are missing."""


def _r(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


class _PathPen:
    """fontTools-style pen writing SVG path data, placed and scaled."""

    def __init__(self, x: float, y: float, scale: float) -> None:
        self.x, self.y, self.s = x, y, scale
        self.d: list[str] = []
        self._last: tuple[float, float] = (0.0, 0.0)

    def _pt(self, p: tuple[float, float]) -> str:
        return f"{_r(self.x + p[0] * self.s)} {_r(self.y - p[1] * self.s)}"

    def moveTo(self, p: tuple[float, float]) -> None:  # noqa: N802 (pen protocol)
        self.d.append("M" + self._pt(p))
        self._last = p

    def lineTo(self, p: tuple[float, float]) -> None:  # noqa: N802
        self.d.append("L" + self._pt(p))
        self._last = p

    def qCurveTo(self, *pts: tuple[float, float]) -> None:  # noqa: N802
        *offs, on = pts
        for i, c in enumerate(offs):  # implied on-curve points between off-curves
            end = (
                on
                if i == len(offs) - 1
                else ((c[0] + offs[i + 1][0]) / 2, (c[1] + offs[i + 1][1]) / 2)
            )
            self.d.append("Q" + self._pt(c) + " " + self._pt(end))
        self._last = on

    def curveTo(self, *pts: tuple[float, float]) -> None:  # noqa: N802
        c1, c2, end = pts
        self.d.append("C" + self._pt(c1) + " " + self._pt(c2) + " " + self._pt(end))
        self._last = end

    def closePath(self) -> None:  # noqa: N802
        self.d.append("Z")

    def endPath(self) -> None:  # noqa: N802
        pass


@lru_cache(maxsize=8)
def _font(name: str) -> Any:
    try:
        import uharfbuzz as hb
    except ImportError as exc:
        raise OutlineUnavailableError("uharfbuzz is not installed (extra 'render')") from exc
    manifest = json.loads((FONTS_DIR / "manifest.json").read_text(encoding="utf-8"))
    entry = manifest.get(name)
    if not entry or "ttf" not in entry:
        raise OutlineUnavailableError(f"no TTF subset for {name}")
    blob = hb.Blob((FONTS_DIR / entry["ttf"]).read_bytes())
    font = hb.Font(hb.Face(blob))
    return font


def _is_script(ch: str) -> bool:
    """Characters drawn with the language's script font (non-Latin letters
    and their combining marks / joiners)."""
    if ch in "‌‍":
        return True
    if ch.isascii():
        return False
    cat = unicodedata.category(ch)
    return cat.startswith(("L", "M"))


def _runs(text: str, script_font: str | None) -> list[tuple[str, str]]:
    """Split into (font name, run). Latin-only languages use one font."""
    if script_font is None:
        return [(LATIN, text)] if text else []
    runs: list[tuple[str, str]] = []
    for ch in text:
        name = script_font if _is_script(ch) else SYMBOLS
        if runs and (runs[-1][0] == name or (unicodedata.category(ch).startswith("M") and runs)):
            runs[-1] = (runs[-1][0], runs[-1][1] + ch)
        else:
            runs.append((name, ch))
    return runs


def _shape(name: str, text: str) -> tuple[Any, list[Any], list[Any], float]:
    import uharfbuzz as hb

    font = _font(name)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {})
    advance = sum(p.x_advance for p in buf.glyph_positions)
    return font, buf.glyph_infos, buf.glyph_positions, advance


def text_path(
    x: float,
    y: float,
    text: str,
    size: float,
    fill: str,
    anchor: str = "middle",
    script_font: str | None = None,
) -> str:
    """An SVG ``<path>`` drawing ``text`` with its baseline at ``y``."""
    shaped = [_shape(name, run) for name, run in _runs(text, script_font)]
    upem_scales = [size / f.face.upem for f, _, _, _ in shaped]
    width = sum(adv * s for (_, _, _, adv), s in zip(shaped, upem_scales, strict=True))
    pen_x = x - (width / 2 if anchor == "middle" else width if anchor == "end" else 0.0)
    d: list[str] = []
    for (font, infos, positions, _), s in zip(shaped, upem_scales, strict=True):
        cursor = 0
        for info, pos in zip(infos, positions, strict=True):
            pen = _PathPen(pen_x + (cursor + pos.x_offset) * s, y - pos.y_offset * s, s)
            font.draw_glyph_with_pen(info.codepoint, pen)
            d += pen.d
            cursor += pos.x_advance
        pen_x += cursor * s
    if not d:
        return ""
    return f'<path fill="{fill}" d="{"".join(d)}"/>'


def available() -> bool:
    try:
        _font(LATIN)
    except OutlineUnavailableError:
        return False
    return True
