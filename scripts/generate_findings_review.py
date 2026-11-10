#!/usr/bin/env python3
"""Write docs/review/findings_review.md for the astrologer.

    uv run python scripts/generate_findings_review.py [--out PATH]

For every golden chart (self-generated samples and any reference charts you
added) it lists the key placements and every yoga and dosha the rule engine
found, with the plain-English reason it triggered, so each can be marked
correct or incorrect. House-lord and planet-in-house placements (always 21
per chart) are summarised rather than listed one by one.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from api.i18n import t  # noqa: E402
from content.i18n import planet as planet_name  # noqa: E402
from content.i18n import sign as sign_name  # noqa: E402
from content.messages import render_all  # noqa: E402
from engine.chart import build_chart  # noqa: E402
from engine.models import Ayanamsa, BirthInput, Chart, ChartSettings, NodeType  # noqa: E402
from rules.findings import build_findings, default_library  # noqa: E402
from rules.models import ActiveRule, ChartFindings  # noqa: E402
from tests.golden.schema import GoldenCase, load_cases  # noqa: E402

OUT = ROOT / "docs" / "review" / "findings_review.md"
NAKSHATRAS = [
    "Ashwini",
    "Bharani",
    "Krittika",
    "Rohini",
    "Mrigashira",
    "Ardra",
    "Punarvasu",
    "Pushya",
    "Ashlesha",
    "Magha",
    "Purva-Phalguni",
    "Uttara-Phalguni",
    "Hasta",
    "Chitra",
    "Swati",
    "Vishakha",
    "Anuradha",
    "Jyeshtha",
    "Mula",
    "Purva-Ashadha",
    "Uttara-Ashadha",
    "Shravana",
    "Dhanishta",
    "Shatabhisha",
    "Purva-Bhadrapada",
    "Uttara-Bhadrapada",
    "Revati",
]


def _offset(text: str | None) -> timedelta | None:
    if not text:
        return None
    sign = -1 if text[0] == "-" else 1
    parts = [int(x) for x in text[1:].split(":")] + [0]
    return sign * timedelta(hours=parts[0], minutes=parts[1], seconds=parts[2])


def chart_for(case: GoldenCase) -> Chart:
    i = case.input
    birth = BirthInput(
        local_date=date.fromisoformat(i.date),
        local_time=time.fromisoformat(i.time),
        tz_name=i.tz,
        latitude=i.lat,
        longitude=i.lng,
        manual_utc_offset=_offset(i.utc_offset),
    )
    return build_chart(
        birth, ChartSettings(ayanamsa=Ayanamsa(i.ayanamsa), node_type=NodeType(i.node_type))
    )


def _dms(deg: float) -> str:
    d = int(deg)
    m = int((deg - d) * 60)
    return f"{d}°{m:02d}'"


def placements_table(chart: Chart) -> list[str]:
    rows = [
        "| Body | Sign | Degree | House | Nakshatra (pada) | Dignity | Notes |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    lg = chart.lagna
    rows.append(
        f"| Lagna | {sign_name(lg.sign, 'en')} | {_dms(lg.degree_in_sign)} | 1 | "
        f"{NAKSHATRAS[lg.nakshatra - 1]} ({lg.pada}) | | |"
    )
    for p in chart.planets:
        house = (p.sign - chart.lagna.sign) % 12 + 1
        notes = ", ".join(
            n for n, on in (("retrograde", p.retrograde), ("combust", p.combust)) if on
        )
        dignity = p.dignity.value.replace("_", " ") if p.dignity else ""
        rows.append(
            f"| {planet_name(p.planet.value, 'en')} | {sign_name(p.sign, 'en')} | {_dms(p.degree_in_sign)} | "
            f"{house} | {NAKSHATRAS[p.nakshatra - 1]} ({p.pada}) | {dignity} | {notes} |"
        )
    return rows


TABLE_HEAD = [
    "| # | Yoga / dosha | Status | Why it triggered | Strength | Source (unverified) "
    "| Source confirmed? | Verdict | Comment |",
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
]


def _cell(text: str) -> str:
    return text.replace("|", "/").replace("\n", " ")


def _rule_row(n: int, r: ActiveRule) -> str:
    status = "present"
    if r.cancelled:
        why = "; ".join(render_all(r.cancellation_reasons, "en")) or ", ".join(
            k.split(".")[-1].replace("_", " ") for k in r.cancellation_keys
        )
        status = f"**cancelled** ({why})"
    source = f"{r.source.text}, {r.source.chapter}" + (
        f" v. {r.source.verse}" if r.source.verse else ""
    )
    return (
        f"| {n} | {_cell(t(r.name_key))} (`{r.rule_id}`) | {_cell(status)} | "
        f"{_cell('; '.join(render_all(r.reasons, 'en')))} | {r.strength:.2f} | {_cell(source)} | "
        "[ ] yes  [ ] no | [ ] correct  [ ] incorrect  [ ] unsure | |"
    )


def _table(rules: list[ActiveRule]) -> list[str]:
    if not rules:
        return ["None.", ""]
    return [*TABLE_HEAD, *(_rule_row(i, r) for i, r in enumerate(rules, 1)), ""]


def chart_section(case: GoldenCase, chart: Chart, findings: ChartFindings) -> list[str]:
    i = case.input
    kind = (
        "SELF-GENERATED sample (not a real person)"
        if case.self_generated
        else f"Reference: {case.source}"
    )
    lines = [
        f"## {case.id}: {case.name or case.place or 'chart'}",
        "",
        f"- {kind}",
        f"- Birth: {i.date} {i.time} ({i.tz}), lat {i.lat}, lng {i.lng}; ayanamsa {i.ayanamsa}, "
        f"{i.node_type} node; houses whole-sign from the Lagna.",
        "",
        "### Key placements",
        "",
        *placements_table(chart),
        "",
    ]
    special = [r for r in findings.active if r.family not in ("lordship", "placement")]
    yogas = [r for r in special if r.family != "dosha"]
    doshas = [r for r in special if r.family == "dosha"]
    lines += ["### Yogas found", "", *_table(yogas), "### Doshas found", "", *_table(doshas)]
    lordships = [render_all(r.reasons, "en")[0] for r in findings.active if r.family == "lordship"]
    lines += [
        "### House lords (summary)",
        "",
        *(f"- {x[0].upper() + x[1:]}." for x in lordships),
        "",
    ]
    return lines


def render() -> str:
    lib = default_library()
    cases = [c for c in load_cases() if c.expected or c.ashtakavarga]
    out = [
        "# Findings review for the astrologer",
        "",
        f"Generated by `scripts/generate_findings_review.py` with rule library {lib.version} "
        f"({len(lib.rules)} rules). For each yoga and dosha: tick **Source confirmed?** once the "
        "cited text/chapter (and verse, if you add it) is checked; every source stays "
        "*unverified* until then. Mark the finding correct, incorrect or unsure and add a "
        "comment where the definition or the reason is wrong. Cancelled findings are shown, "
        "with the cancelling factor. Definitions are in "
        "`docs/adr/0005-rule-engine-and-launch-rules.md`.",
        "",
        "Conventions: sidereal Lahiri unless stated; houses are whole-sign from the Lagna; "
        "aspects are Parashari sign aspects (Mars 4/8, Jupiter 5/9, Saturn 3/10, Rahu/Ketu 5/7/9).",
        "",
    ]
    for case in cases:
        chart = chart_for(case)
        out += chart_section(case, chart, build_findings(chart, library=lib, with_activation=False))
    return "\n".join(out).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(), encoding="utf-8")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
