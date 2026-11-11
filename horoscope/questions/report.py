"""Backtest HTML report (scripts/run_backtest.py). Self-contained: inline
CSS and an inline SVG chart, no external assets, no personal data (only
aggregate numbers and per-topic rows)."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

from content.i18n import t

_CSS = (Path(__file__).with_name("report.css")).read_text(encoding="utf-8")


def _pct(x: float | None) -> str:
    return "–" if x is None else f"{100 * x:.1f}%"


def _ci(ci: list[float] | None, pct: bool = True) -> str:
    if not ci:
        return "–"
    a, b = ci
    return f"{_pct(a)} – {_pct(b)}" if pct else f"{a:g} – {b:g}"


def _row(name: str, g: dict[str, Any], lang: str) -> str:
    cells = [
        html.escape(name), str(g["n"]), _pct(g["hit3"]), _ci(g["hit3_ci"]), _pct(g["hit1"]),
        "–" if g["median_distance"] is None else f"{g['median_distance']:g}",
        _ci(g["median_distance_ci"], pct=False), _pct(g["random_hit3"]), _pct(g["age_hit3"]),
        f"{_pct(g['lift_random'])} ({_ci(g['lift_random_ci'])})",
        f"{_pct(g['lift_age'])} ({_ci(g['lift_age_ci'])})",
        t("common.yes" if g["reliable"] else "common.no", lang),
    ]  # fmt: skip
    return "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"


def _chart(groups: dict[str, dict[str, Any]], lang: str) -> str:
    """Grouped bars: engine / random / age top-3 hit rate per topic."""
    names = list(groups)
    if not names:
        return ""
    bw, gap, h = 14, 22, 160
    width = 60 + len(names) * (3 * bw + gap)
    parts = [f'<svg viewBox="0 0 {width} {h + 40}" width="100%" role="img">']
    for i, name in enumerate(names):
        g = groups[name]
        x0 = 50 + i * (3 * bw + gap)
        for j, (key, colour) in enumerate(
            (("hit3", "eng"), ("random_hit3", "rnd"), ("age_hit3", "age"))
        ):
            v = g.get(key) or 0.0
            bh = max(1.0, v * h)
            parts.append(
                f'<rect x="{x0 + j * bw}" y="{h - bh + 10:.1f}" width="{bw - 2}" height="{bh:.1f}" '
                f'fill="var(--{colour})"><title>{_pct(v)}</title></rect>'
            )
        label = html.escape(t(f"question.topic.{name}", lang))[:14]
        parts.append(f'<text x="{x0}" y="{h + 28}">{label}</text>')
    for k in (0, 0.5, 1.0):
        y = h - k * h + 10
        parts.append(f'<text x="4" y="{y + 4:.0f}">{int(k * 100)}%</text>')
        parts.append(f'<line x1="44" x2="{width}" y1="{y:.0f}" y2="{y:.0f}" stroke="var(--line)"/>')
    parts.append("</svg>")
    return "".join(parts)


def render(summary: dict[str, Any], params: dict[str, Any], versions: dict[str, str],
           skipped: dict[str, int], lang: str = "en") -> str:  # fmt: skip
    """The report as one HTML page."""
    c = "console.backtest.col."
    head = ["topic", "n", "hit3", "hit3_ci", "hit1", "median_distance", "median_ci", "random",
            "age", "lift_random", "lift_age", "reliable"]  # fmt: skip
    th = "<tr>" + "".join(f"<th>{html.escape(t(c + k, lang))}</th>" for k in head) + "</tr>"
    ov = summary["overall"]
    flags = []
    if not ov["reliable"]:
        flags.append(
            f'<div class="flag">{html.escape(t("console.backtest.not_reliable", lang, min=summary["min_reliable"]))}</div>'
        )
    verdict = (
        "console.backtest.better" if ov["better_than_baselines"] else "console.backtest.not_better"
    )
    flags.append(
        f'<div class="flag{" good" if ov["better_than_baselines"] else ""}">{html.escape(t(verdict, lang))}</div>'
    )
    rows_topic = "".join(
        _row(t(f"question.topic.{k}", lang), g, lang) for k, g in summary["by_topic"].items()
    )
    rows_version = "".join(_row(k, g, lang) for k, g in summary["by_version"].items())
    meta = ", ".join(f"{k}={html.escape(str(v))}" for k, v in sorted(params.items()))
    vers = ", ".join(f"{k}={html.escape(str(v))}" for k, v in sorted(versions.items()))
    skip = ", ".join(f"{html.escape(k)}: {v}" for k, v in sorted(skipped.items())) or "–"
    legend = (
        f'<div class="leg mut"><span style="background:var(--eng)"></span>engine'
        f'<span style="background:var(--rnd)"></span>{html.escape(t(c + "random", lang))}'
        f'<span style="background:var(--age)"></span>{html.escape(t(c + "age", lang))}</div>'
    )
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Backtest report</title>
<style>{_CSS}</style></head><body>
<h1>{html.escape(t("console.backtest.title", lang))}</h1>
<p class="mut">{html.escape(t("console.backtest.help", lang))}</p>
<p class="mut">{meta}<br>{vers}<br>{html.escape(t("console.backtest.cases", lang))}: {ov["n"]} · skipped: {skip}</p>
{"".join(flags)}
<h2>{html.escape(t("console.backtest.dashboard", lang))}</h2>
<table>{th}{_row("all", ov, lang)}</table>
<h2>{html.escape(t("console.backtest.by_topic", lang))}</h2>
{legend}{_chart(summary["by_topic"], lang)}
<table>{th}{rows_topic}</table>
<h2>{html.escape(t("console.backtest.by_version", lang))}</h2>
<table>{th}{rows_version}</table>
</body></html>
"""
