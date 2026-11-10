"""Production chart images: North Indian (houses fixed) and South Indian
(signs fixed) SVG for any varga, in any language, light or dark.

* Planet abbreviations, sign abbreviations, varga names and markers come
  from the i18n packs (``planet_abbr``, ``sign_abbr``, ``chart.*``).
* Markers: retrograde, combust, exalted (+), debilitated (−); optional
  degrees; the Lagna is marked in its own colour (and a corner diagonal in
  the South Indian style).
* Fonts: the language's Noto family (``languages.yaml`` ``font``) is
  embedded as a WOFF subset from ``render/fonts`` when one exists (built by
  ``scripts/build_font_subsets.py``), with a digits-and-symbols subset of
  Noto Sans; other scripts fall back to installed fonts by family name.
* Deterministic: same input → byte-identical SVG. No external resources.
"""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal
from xml.sax.saxutils import escape, quoteattr

from content import i18n
from content.i18n import catalog, t
from content.text import nfc
from engine.constants import EXALTATION
from engine.models import Chart, Dignity, Planet, VargaChart

FONTS_DIR = Path(__file__).resolve().parent / "fonts"
LATIN_FAMILY = "Noto Sans"  # i18n: ignore (font family name)
Style = Literal["north", "south"]
Theme = Literal["light", "dark"]
SIZE = 400  # chart square (user units)
TOP = 30  # title band
BOTTOM = 22  # legend band
PLANET_ORDER = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")

THEMES: dict[str, dict[str, str]] = {
    "light": {"bg": "#fffdf7", "line": "#8a5a12", "text": "#2b2118", "muted": "#9a7a4a", "lagna": "#b3261e", "mark": "#1f6f43"},
    "dark": {"bg": "#1d1b20", "line": "#d6b37a", "text": "#f3eee6", "muted": "#b9a07a", "lagna": "#ff8a80", "mark": "#7fd6a3"},
}  # fmt: skip

# North Indian: label centres (fractions of SIZE) per house; anticlockwise from the top.
NORTH_TEXT = {
    1: (0.5, 0.25), 2: (0.25, 0.085), 3: (0.085, 0.25), 4: (0.25, 0.5), 5: (0.085, 0.75), 6: (0.25, 0.915),
    7: (0.5, 0.75), 8: (0.75, 0.915), 9: (0.915, 0.75), 10: (0.75, 0.5), 11: (0.915, 0.25), 12: (0.75, 0.085),
}  # fmt: skip
NORTH_SIGN = {
    1: (0.5, 0.43), 2: (0.25, 0.2), 3: (0.2, 0.25), 4: (0.43, 0.5), 5: (0.2, 0.75), 6: (0.25, 0.8),
    7: (0.5, 0.57), 8: (0.75, 0.8), 9: (0.8, 0.75), 10: (0.57, 0.5), 11: (0.8, 0.25), 12: (0.75, 0.2),
}  # fmt: skip
# South Indian: (column, row) of each sign in the 4×4 grid.
SOUTH_CELL = {
    12: (0, 0), 1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (3, 1), 5: (3, 2),
    6: (3, 3), 7: (2, 3), 8: (1, 3), 9: (0, 3), 10: (0, 2), 11: (0, 1),
}  # fmt: skip


@dataclass(frozen=True)
class Body:
    """A body to draw."""

    planet: str
    sign: int
    degree: float | None = None
    retrograde: bool = False
    combust: bool = False
    dignity: str | None = None  # "exalted" | "debilitated" | None


def _varga_dignity(planet: Planet, sign: int) -> str | None:
    ex = EXALTATION.get(planet)
    if ex is None:
        return None
    if sign == ex[0]:
        return "exalted"
    if sign == (ex[0] + 5) % 12 + 1:
        return "debilitated"
    return None


def bodies_from_chart(chart: Chart) -> tuple[int, list[Body]]:
    """(Lagna sign, bodies) of a D1 chart."""
    out = []
    for p in chart.planets:
        if p.planet.value not in PLANET_ORDER:
            continue
        dig = None
        if p.dignity is Dignity.EXALTED:
            dig = "exalted"
        elif p.dignity is Dignity.DEBILITATED:
            dig = "debilitated"
        out.append(Body(p.planet.value, p.sign, p.degree_in_sign, p.retrograde, p.combust, dig))
    return chart.lagna.sign, out


def bodies_from_varga(varga: VargaChart, natal: Chart | None = None) -> tuple[int, list[Body]]:
    """(Lagna sign, bodies) of a divisional chart; retrograde/combust come
    from the natal chart when given (they are D1 conditions)."""
    out = []
    for vp in varga.planets:
        if vp.planet.value not in PLANET_ORDER:
            continue
        retro = combust = False
        if natal is not None:
            n = natal.planet(vp.planet)
            retro, combust = n.retrograde, n.combust
        out.append(
            Body(vp.planet.value, vp.sign, None, retro, combust, _varga_dignity(vp.planet, vp.sign))
        )
    return varga.lagna.sign, out


# ---------------------------------------------------------------- fonts


@lru_cache(maxsize=1)
def _manifest() -> dict[str, dict[str, str]]:
    path = FONTS_DIR / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


@lru_cache(maxsize=8)
def _font_face(family: str, entry: str) -> str:
    m = _manifest().get(entry)
    if not m:
        return ""
    data = base64.b64encode((FONTS_DIR / m["file"]).read_bytes()).decode("ascii")
    return f"@font-face{{font-family:'{family}';src:url(data:font/woff;base64,{data}) format('woff')}}"  # i18n: ignore (CSS)


def font_css(lang: str) -> tuple[str, str]:
    """(@font-face CSS, font-family list) for a language."""
    family = catalog().info(lang).font
    if family == "Noto Sans":  # i18n: ignore (font family)
        return (
            _font_face("Noto Sans", "Noto Sans"),
            "'Noto Sans',sans-serif",
        )  # i18n: ignore (font family)
    faces = _font_face(family, family) + _font_face(
        "Noto Sans", "Noto Sans (symbols)"
    )  # i18n: ignore (font family)
    return faces, f"'{family}','Noto Sans',sans-serif"  # i18n: ignore (font family)


# ---------------------------------------------------------------- labels


def _fmt_degree(d: float) -> str:
    total = int(d * 60)
    return f"{total // 60}°{total % 60:02d}'"


def degree_text(b: Body, lang: str) -> str:
    return i18n.digits(_fmt_degree(b.degree), lang) if b.degree is not None else ""


def label(b: Body, lang: str, degrees: bool) -> str:
    text = t(f"planet_abbr.{b.planet}", lang)
    marks = ""
    if b.retrograde and b.planet not in ("rahu", "ketu"):
        marks += t("chart.marker.retrograde", lang)
    if b.combust:
        marks += t("chart.marker.combust", lang)
    if b.dignity:
        marks += t(f"chart.marker.{b.dignity}", lang)
    if marks:
        text += f"({marks})"
    if degrees and b.degree is not None:
        text += " " + i18n.digits(_fmt_degree(b.degree), lang)
    return nfc(text)


TextMode = Literal["text", "paths"]


class _Painter:
    """Draws labels as SVG text (default; fonts embedded) or as HarfBuzz-
    shaped outlines (``paths``; for PNG export, where Cairo cannot shape)."""

    def __init__(self, mode: TextMode, lang: str) -> None:
        self.mode = mode
        family = catalog().info(lang).font
        self.script_font = None if family == LATIN_FAMILY else family

    def text(self, x: float, y: float, s: str, size: int, fill: str, anchor: str = "middle") -> str:
        if self.mode == "paths":
            from render.outline import text_path

            return text_path(x, y, s, size, fill, anchor, self.script_font)
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}">{escape(s)}</text>'
        )

    def stack(self, cx: float, cy: float, lines: list[tuple[str, str]], size: int) -> list[str]:
        """Lines (text, colour) centred vertically on (cx, cy)."""
        lh = size + 2
        y0 = cy - lh * (len(lines) - 1) / 2 + size * 0.35
        return [self.text(cx, y0 + i * lh, s, size, c) for i, (s, c) in enumerate(lines)]


def _group(bodies: list[Body], sign: int) -> list[Body]:
    return sorted((b for b in bodies if b.sign == sign), key=lambda b: PLANET_ORDER.index(b.planet))


# ---------------------------------------------------------------- styles


def _north(
    lagna: int, bodies: list[Body], lang: str, col: dict[str, str], degrees: bool, pt: _Painter
) -> list[str]:
    s, y0 = SIZE, TOP
    out = [
        f'<g stroke="{col["line"]}" stroke-width="1.5" fill="none">'
        f'<rect x="1" y="{y0 + 1}" width="{s - 2}" height="{s - 2}"/>'
        f'<path d="M1 {y0 + 1}L{s - 1} {y0 + s - 1}M{s - 1} {y0 + 1}L1 {y0 + s - 1}'
        f'M{s / 2} {y0 + 1}L{s - 1} {y0 + s / 2}L{s / 2} {y0 + s - 1}L1 {y0 + s / 2}Z"/></g>'
    ]
    for h in range(1, 13):
        sign = (lagna + h - 2) % 12 + 1
        sx, sy = NORTH_SIGN[h]
        out.append(pt.text(sx * s, y0 + sy * s + 4, i18n.digits(str(sign), lang), 11, col["muted"]))
        lines: list[tuple[str, str]] = []
        for b in _group(bodies, sign):
            lines.append((label(b, lang, False), col["text"]))
            if degrees and b.degree is not None:  # own line: side houses are narrow
                lines.append((degree_text(b, lang), col["muted"]))
        if h == 1:
            lines.insert(0, (t("planet_abbr.lagna", lang), col["lagna"]))
        if lines:
            tx, ty = NORTH_TEXT[h]
            size = 13 if len(lines) <= 3 else (11 if len(lines) <= 6 else 9)
            out += pt.stack(tx * s, y0 + ty * s, lines, size)
    return out


def _south(
    lagna: int, bodies: list[Body], lang: str, col: dict[str, str], degrees: bool, pt: _Painter
) -> list[str]:
    c, y0 = SIZE / 4, TOP
    out = [
        f'<g stroke="{col["line"]}" stroke-width="1.5" fill="none">'
        f'<rect x="1" y="{y0 + 1}" width="{SIZE - 2}" height="{SIZE - 2}"/>'
        f'<path d="M{c} {y0}V{y0 + SIZE}M{3 * c} {y0}V{y0 + SIZE}M0 {y0 + c}H{SIZE}M0 {y0 + 3 * c}H{SIZE}'
        f"M{2 * c} {y0}V{y0 + c}M{2 * c} {y0 + 3 * c}V{y0 + SIZE}"
        f'M0 {y0 + 2 * c}H{c}M{3 * c} {y0 + 2 * c}H{SIZE}"/>'
        f'<rect x="{c}" y="{y0 + c}" width="{2 * c}" height="{2 * c}" fill="{col["bg"]}" stroke="none"/>'
        f'<path d="M{c} {y0 + c}H{3 * c}V{y0 + 3 * c}H{c}Z"/></g>'
    ]
    for sign in range(1, 13):
        cx, cy = SOUTH_CELL[sign]
        x, y = cx * c, y0 + cy * c
        out.append(
            pt.text(x + c - 5, y + 13, t(f"sign_abbr.{sign}", lang), 10, col["muted"], "end")
        )
        lines = [(label(b, lang, degrees), col["text"]) for b in _group(bodies, sign)]
        if sign == lagna:
            out.append(
                f'<path d="M{x + 1} {y + 22}L{x + 22} {y + 1}" stroke="{col["lagna"]}" stroke-width="1.5"/>'
            )
            lines.insert(0, (t("planet_abbr.lagna", lang), col["lagna"]))
        if lines:
            size = 13 if len(lines) <= 4 else 11
            out += pt.stack(x + c / 2, y + c / 2 + 6, lines, size)
    return out


def chart_svg(
    lagna_sign: int,
    bodies: list[Body],
    *,
    division: int = 1,
    style: Style = "north",
    lang: str = "en",
    theme: Theme = "light",
    degrees: bool = False,
    text_mode: TextMode = "text",
) -> str:
    """Render one chart as a standalone SVG string. ``text_mode="paths"``
    draws labels as shaped outlines (used for PNG export)."""
    col = THEMES[theme]
    pt = _Painter(text_mode, lang)
    faces, families = font_css(lang) if text_mode == "text" else ("", "sans-serif")
    name = t(f"chart.varga.{division}", lang)
    title = t("chart.title", lang, division=f"D{i18n.digits(str(division), lang)}", name=name)
    aria = t(
        "chart.aria",
        lang,
        name=title,
        style=t(f"chart.style.{style}", lang),
        lagna=i18n.sign(lagna_sign, lang),
    )
    w, h = SIZE, TOP + SIZE + BOTTOM
    draw = (_north if style == "north" else _south)(lagna_sign, bodies, lang, col, degrees, pt)
    rtl = ' direction="rtl"' if catalog().info(lang).rtl else ""
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label={quoteattr(aria)} lang="{lang}"{rtl}>',
        f"<title>{escape(aria)}</title>",
        f"<style>{faces}text{{font-family:{families}}}</style>" if text_mode == "text" else "",
        f'<rect width="{w}" height="{h}" fill="{col["bg"]}"/>',
        pt.text(w / 2, 20, title, 15, col["text"]),
        *draw,
        pt.text(w / 2, TOP + SIZE + 15, t("chart.legend", lang), 10, col["muted"]),
        "</svg>",
    ]
    return nfc("".join(parts))


def render_chart(
    chart: Chart,
    varga: VargaChart | None = None,
    **kwargs: object,
) -> str:
    """SVG for the D1 chart, or a varga of it (retrograde/combust from D1)."""
    if varga is None or varga.division == 1:
        lagna, bodies = bodies_from_chart(chart)
        return chart_svg(lagna, bodies, division=1, **kwargs)  # type: ignore[arg-type]
    lagna, bodies = bodies_from_varga(varga, chart)
    return chart_svg(lagna, bodies, division=varga.division, **kwargs)  # type: ignore[arg-type]
