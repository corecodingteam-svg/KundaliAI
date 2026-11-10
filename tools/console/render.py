"""Simple North/South Indian chart SVGs for the console (Stage 6 brings the
production renderer). Inputs come from API JSON: the Lagna sign and each
body's sign, plus retrograde/combust markers."""

from __future__ import annotations

from html import escape

SIZE = 360
# North Indian: house n -> label anchor (x, y) inside the diamond layout.
NORTH_ANCHORS = {
    1: (180, 95), 2: (90, 45), 3: (45, 95), 4: (95, 180), 5: (45, 265), 6: (90, 318),
    7: (180, 268), 8: (270, 318), 9: (318, 265), 10: (268, 180), 11: (318, 95), 12: (270, 45),
}  # fmt: skip
NORTH_SIGN_POS = {
    1: (180, 155), 2: (90, 80), 3: (75, 95), 4: (155, 180), 5: (75, 265), 6: (90, 285),
    7: (180, 210), 8: (270, 285), 9: (285, 265), 10: (205, 180), 11: (285, 95), 12: (270, 80),
}  # fmt: skip
# South Indian: fixed sign -> grid cell (col, row) in a 4x4 grid.
SOUTH_CELLS = {
    12: (0, 0), 1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (3, 1), 5: (3, 2),
    6: (3, 3), 7: (2, 3), 8: (1, 3), 9: (0, 3), 10: (0, 2), 11: (0, 1),
}  # fmt: skip


def _labels(lines: list[str], x: float, y: float, size: int = 12) -> str:
    out = []
    start = y - (len(lines) - 1) * (size + 2) / 2
    for i, line in enumerate(lines):
        out.append(
            f'<text x="{x:.0f}" y="{start + i * (size + 2):.0f}" font-size="{size}" '
            f'text-anchor="middle" dominant-baseline="middle">{escape(line)}</text>'
        )
    return "".join(out)


def _group(bodies: list[tuple[str, int]]) -> dict[int, list[str]]:
    by_sign: dict[int, list[str]] = {}
    for label, sign in bodies:
        by_sign.setdefault(sign, []).append(label)
    return by_sign


def north(lagna_sign: int, bodies: list[tuple[str, int]], title: str = "") -> str:
    """North Indian diamond: houses fixed, signs rotate with the Lagna."""
    s = SIZE
    by_sign = _group(bodies)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s + 24}" width="{s}" role="img">',
        f"<title>{escape(title)}</title>",
        f'<rect x="1" y="1" width="{s - 2}" height="{s - 2}" fill="#fffdf6" stroke="#7a4b00"/>',
        f'<path d="M0 0L{s} {s}M{s} 0L0 {s}M{s / 2} 0L{s} {s / 2}L{s / 2} {s}L0 {s / 2}Z" '
        'fill="none" stroke="#7a4b00"/>',
    ]
    for house in range(1, 13):
        sign = (lagna_sign + house - 2) % 12 + 1
        sx, sy = NORTH_SIGN_POS[house]
        parts.append(
            f'<text x="{sx}" y="{sy}" font-size="10" fill="#9a6a20" text-anchor="middle">{sign}</text>'
        )
        x, y = NORTH_ANCHORS[house]
        parts.append(_labels(by_sign.get(sign, []), x, y))
    parts.append(_labels([title], s / 2, s + 14, 12))
    parts.append("</svg>")
    return "".join(parts)


def south(
    lagna_sign: int, bodies: list[tuple[str, int]], title: str = "", lagna_label: str = "Asc"
) -> str:
    """South Indian grid: signs fixed, the Lagna marked."""
    s = SIZE
    c = s / 4
    by_sign = _group(bodies)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s + 24}" width="{s}" role="img">',
        f"<title>{escape(title)}</title>",
        f'<rect x="1" y="1" width="{s - 2}" height="{s - 2}" fill="#fffdf6" stroke="#7a4b00"/>',
    ]
    for sign, (col, row) in SOUTH_CELLS.items():
        x, y = col * c, row * c
        parts.append(
            f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="none" stroke="#7a4b00"/>'
        )
        parts.append(f'<text x="{x + 6}" y="{y + 13}" font-size="10" fill="#9a6a20">{sign}</text>')
        labels = ([lagna_label] if sign == lagna_sign else []) + by_sign.get(sign, [])
        parts.append(_labels(labels, x + c / 2, y + c / 2 + 4))
    parts.append(_labels([title], s / 2, s + 14, 12))
    parts.append("</svg>")
    return "".join(parts)


def body_labels(planets: list[dict[str, object]], abbr: dict[str, str]) -> list[tuple[str, int]]:
    """(label, sign) with (R) for retrograde and 'c' for combust."""
    out = []
    for p in planets:
        key = str(p["planet"])
        label = abbr.get(key, key[:2])
        if p.get("retrograde") and key not in ("rahu", "ketu"):
            label += "(R)"
        if p.get("combust"):
            label += "c"
        out.append((label, int(str(p["sign"]))))
    return out


def chart_svg(
    style: str, lagna_sign: int, planets: list[dict[str, object]], abbr: dict[str, str], title: str
) -> str:
    """North or South chart for a D1 or varga (lagna sign + planet signs)."""
    bodies = body_labels(planets, abbr)
    if style == "south":
        return south(lagna_sign, bodies, title, abbr.get("lagna", "Asc"))
    return north(lagna_sign, [(abbr.get("lagna", "Asc"), lagna_sign), *bodies], title)
