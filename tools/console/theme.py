"""Console look: accent colours (presets + any brand hex), fonts, banner and
login header. Light/dark colours live in .streamlit/config.toml; the mode is
switched with Streamlit's own menu (⋮ → Settings), which every element
follows and the browser remembers. Text comes from the caller (i18n)."""

from __future__ import annotations

import html
import re
from pathlib import Path

import streamlit as st

CSS = (Path(__file__).resolve().parent / "theme.css").read_text(encoding="utf-8")
# accent -> (light-mode shade, dark-mode shade)
ACCENTS: dict[str, tuple[str, str]] = {
    "saffron": ("#D9661F", "#F28C38"),
    "indigo": ("#4F46E5", "#8B8CF8"),
    "teal": ("#0E8F7E", "#2DD4BF"),
    "maroon": ("#8E2A3A", "#E0707F"),
}
DEFAULT_ACCENT = "saffron"
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")

MARK = (
    '<svg class="kx-mark" viewBox="0 0 64 64" aria-hidden="true">'
    '<circle cx="32" cy="32" r="29" fill="none" stroke="currentColor" stroke-width="3"/>'
    '<circle cx="32" cy="32" r="17" fill="none" stroke="currentColor" stroke-width="2" opacity=".7"/>'
    + "".join(
        f'<line x1="32" y1="3" x2="32" y2="15" stroke="currentColor" stroke-width="2" '
        f'transform="rotate({i * 30} 32 32)" opacity=".85"/>'
        for i in range(12)
    )
    + '<circle cx="32" cy="32" r="5" fill="currentColor"/></svg>'
)  # i18n: ignore (SVG markup)


def is_dark() -> bool:
    """Whether the browser currently shows the dark theme."""
    try:
        return st.context.theme.type == "dark"
    except AttributeError:
        return False


def valid_hex(value: str | None) -> bool:
    return bool(value and HEX.match(value))


def accent_hex(name: str, custom: str | None = None, dark: bool | None = None) -> str:
    """Hex of the chosen accent for the current mode (custom brand hex wins)."""
    if name == "custom" and valid_hex(custom):
        return str(custom)
    light, dark_shade = ACCENTS.get(name, ACCENTS[DEFAULT_ACCENT])
    return dark_shade if (is_dark() if dark is None else dark) else light


def _rgba(hex_value: str, alpha: float) -> str:
    r, g, b = (int(hex_value[i : i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r}, {g}, {b}, {alpha})"


def _ink(hex_value: str) -> str:
    """Readable text colour on the accent (black or white)."""
    r, g, b = (int(hex_value[i : i + 2], 16) / 255 for i in (1, 3, 5))
    return "#1a1a1a" if 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.62 else "#ffffff"


def inject(accent: str) -> None:
    """Apply fonts, polish and the accent colour to this page."""
    soft = _rgba(accent, 0.22 if is_dark() else 0.12)
    st.markdown(
        f"<style>{CSS}\n:root{{--kx-accent:{accent};--kx-accent-soft:{soft};"
        f"--kx-accent-ink:{_ink(accent)};}}</style>",
        unsafe_allow_html=True,
    )


def banner(title: str, subtitle: str, badges: list[str]) -> None:
    pills = "".join(f'<span class="kx-badge">{html.escape(b)}</span>' for b in badges if b)
    st.markdown(
        f'<div class="kx-banner">{MARK}<div><div class="kx-title">{html.escape(title)}</div>'
        f'<div class="kx-sub">{html.escape(subtitle)}</div></div>'
        f'<div class="kx-badges">{pills}</div></div>',
        unsafe_allow_html=True,
    )


def login_header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="kx-login" style="color:var(--kx-accent)">{MARK}</div>'
        f'<div class="kx-login" style="margin-top:0"><div class="kx-title">{html.escape(title)}</div>'
        f'<div class="kx-sub">{html.escape(subtitle)}</div></div>',
        unsafe_allow_html=True,
    )


def swatches() -> None:
    dots = "".join(
        f'<span class="kx-swatch" title="{name}" style="background:{accent_hex(name)}"></span>'
        for name in ACCENTS
    )
    st.markdown(f'<div class="kx-swatches">{dots}</div>', unsafe_allow_html=True)


# Row highlights for tables: (background, text) per mode, both readable.
_ROWS: dict[str, dict[bool, tuple[str, str]]] = {
    "current": {False: ("#FFF1C2", "#2B2010"), True: ("#4A3B12", "#FFF3D1")},
    "pass": {False: ("#DDF3E2", "#14361F"), True: ("#173A26", "#D7F5E1")},
    "fail": {False: ("#FADADD", "#4A1219"), True: ("#4A1A21", "#FFDDE2")},
}


def row_css(kind: str) -> str:
    """CSS for a highlighted table row that stays readable in light and dark."""
    bg, fg = _ROWS[kind][is_dark()]
    return f"background-color:{bg};color:{fg};font-weight:600"  # i18n: ignore (CSS)
