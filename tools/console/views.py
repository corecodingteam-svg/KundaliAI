"""Pure transformations of API responses into table rows for the console tabs.

No Streamlit and no engine imports: input is the JSON returned by the API.
``tr`` is a translator ``(key, lang) -> text`` (api.i18n.t, English fallback).
"""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import datetime
from typing import Any

Tr = Callable[[str, str], str]
SIGN_KEYS = (
    "aries", "taurus", "gemini", "cancer", "leo", "virgo",
    "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces",
)  # fmt: skip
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
SIGN_LORDS = ("mars", "venus", "mercury", "moon", "sun", "mercury",
              "venus", "mars", "jupiter", "saturn", "saturn", "jupiter")  # fmt: skip


def dms(deg: float) -> str:
    """15.396 -> 15°23'45\" (truncated to whole seconds)."""
    total = int(round(deg * 3600, 6))
    d, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{d}°{m:02d}'{s:02d}\""


_DURATION = re.compile(r"^(-)?P(?:T)?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?$")


def offset_text(iso: str) -> str:
    """ISO-8601 duration from the API ('PT5H30M', '-PT4H') -> '+05:30' / '-04:00'.
    Seconds are kept when present (old local mean times, e.g. '+05:21:10')."""
    m = _DURATION.match(iso)
    if not m:
        return iso
    sign, h, mi, sec = m.groups()
    out = f"{'-' if sign else '+'}{int(h or 0):02d}:{int(mi or 0):02d}"
    if sec and float(sec):
        out += f":{round(float(sec)):02d}"
    return out


def sign_name(n: int, tr: Tr, lang: str) -> str:
    return tr(f"sign.{SIGN_KEYS[n - 1]}", lang)


def planet_name(key: str, tr: Tr, lang: str) -> str:
    return tr(f"planet.{key}", lang)


def _short(iso: str) -> str:
    return iso.replace("T", " ")[:16]


def current_dasha(data: dict[str, Any], levels: int = 3) -> str:
    periods = data["dasha"]["vimshottari_current"]["periods"][:levels]
    return " > ".join(p["name"].capitalize() for p in periods) or "-"


def summary_rows(resp: dict[str, Any], tr: Tr, lang: str) -> list[tuple[str, str]]:
    """(label, value) pairs for the Summary tab."""
    data, meta = resp["data"], resp["meta"]
    chart = data["chart"]
    moon = next(p for p in chart["planets"] if p["planet"] == "moon")
    sun = next(p for p in chart["planets"] if p["planet"] == "sun")
    lagna = chart["lagna"]
    sat = data["transits"]["saturn"]
    if sat["sade_sati_active"]:
        sade = f"active, phase {sat['sade_sati_phase'] or '-'}"
    elif sat["sade_sati"]:
        sade = f"not active (next from {_short(sat['sade_sati']['start'])[:10]})"
    else:
        sade = "not active"
    moment = chart["moment"]
    return [
        (
            tr("console.lagna", lang),
            f"{sign_name(lagna['sign'], tr, lang)} {dms(lagna['degree_in_sign'])}",
        ),
        (tr("console.moon_sign", lang), sign_name(moon["sign"], tr, lang)),
        (tr("console.sun_sign", lang), sign_name(sun["sign"], tr, lang)),
        (tr("console.nakshatra", lang), f"{NAKSHATRAS[moon['nakshatra'] - 1]} pada {moon['pada']}"),
        (tr("console.current_dasha", lang), current_dasha(data)),
        (tr("console.sade_sati", lang), sade),
        ("Ayanamsa", f"{chart['settings']['ayanamsa']} {dms(chart['ayanamsa_degrees'])}"),
        (
            "UTC used",
            f"{_short(moment['utc_datetime'])} (offset {offset_text(moment['utc_offset'])})",
        ),
        (
            "Time flags",
            ", ".join(
                k
                for k in (
                    "dst_ambiguous",
                    "dst_nonexistent",
                    "historical_offset_used",
                    "manual_offset_used",
                    "india_local_time_warning",
                )
                if moment[k]
            )
            or "none",
        ),  # fmt: skip
        *((k, str(v)) for k, v in meta.items() if k.endswith("_version")),
        ("Ruleset (findings)", data["findings"]["ruleset_version"]),
    ]


def planet_rows(chart: dict[str, Any], tr: Tr, lang: str) -> list[dict[str, Any]]:
    """Planets tab: Lagna first, then every planet."""
    rows = []
    lg = chart["lagna"]
    rows.append({
        "Body": tr("planet.lagna", lang), "Sign": sign_name(lg["sign"], tr, lang),
        "Degree": dms(lg["degree_in_sign"]), "Nakshatra": NAKSHATRAS[lg["nakshatra"] - 1],
        "Pada": lg["pada"], "Nak. lord": planet_name(lg["nakshatra_lord"], tr, lang),
        "House": 1, "Dignity": "", "Retro": "", "Combust": "", "Speed °/day": None,
    })  # fmt: skip
    for p in chart["planets"]:
        rows.append({
            "Body": planet_name(p["planet"], tr, lang), "Sign": sign_name(p["sign"], tr, lang),
            "Degree": dms(p["degree_in_sign"]), "Nakshatra": NAKSHATRAS[p["nakshatra"] - 1],
            "Pada": p["pada"], "Nak. lord": planet_name(p["nakshatra_lord"], tr, lang),
            "House": p["house"], "Dignity": (p["dignity"] or "").replace("_", " "),
            "Retro": "R" if p["retrograde"] else "", "Combust": "c" if p["combust"] else "",
            "Speed °/day": round(p["speed"], 4),
        })  # fmt: skip
    return rows


def house_rows(chart: dict[str, Any], tr: Tr, lang: str) -> list[dict[str, Any]]:
    """Houses tab: sign, lord and its placement, occupants, aspects received."""
    by_planet = {p["planet"]: p for p in chart["planets"]}
    rows = []
    for h in chart["houses"]:
        lord = by_planet.get(h["lord"])
        aspecting = [
            planet_name(p["planet"], tr, lang)
            for p in chart["planets"]
            if h["sign"] in p["aspected_signs"]
        ]
        rows.append({
            "House": h["number"], "Sign": sign_name(h["sign"], tr, lang),
            "Lord": planet_name(h["lord"], tr, lang),
            "Lord placed": (
                f"house {lord['house']} ({sign_name(lord['sign'], tr, lang)})" if lord else "-"
            ),
            "Occupants": ", ".join(planet_name(o, tr, lang) for o in h["occupants"]) or "-",
            "Aspected by": ", ".join(aspecting) or "-",
        })  # fmt: skip
    return rows


def ashtakavarga_rows(av: dict[str, Any], tr: Tr, lang: str) -> tuple[list[dict[str, Any]], bool]:
    """BAV grid (7 planets) + SAV row, and whether the total is 337."""
    rows = []
    for planet, bindus in av["bhinnashtakavarga"].items():
        row: dict[str, Any] = {"": planet_name(planet, tr, lang)}
        row.update({sign_name(i + 1, tr, lang): b for i, b in enumerate(bindus)})
        row["Total"] = sum(bindus)
        rows.append(row)
    sav: dict[str, Any] = {"": "SAV"}
    sav.update({sign_name(i + 1, tr, lang): b for i, b in enumerate(av["sarvashtakavarga"])})
    sav["Total"] = av["total"]
    rows.append(sav)
    return rows, av["total"] == 337 and sum(av["sarvashtakavarga"]) == 337


def dasha_tree_rows(tree: list[dict[str, Any]], at: datetime | None) -> list[dict[str, Any]]:
    """Flatten a dasha tree; ``current`` marks periods containing ``at``."""
    rows: list[dict[str, Any]] = []

    def walk(nodes: list[dict[str, Any]], path: list[str]) -> None:
        for n in nodes:
            start, end = datetime.fromisoformat(n["start"]), datetime.fromisoformat(n["end"])
            current = at is not None and start <= at < end
            rows.append({
                "Level": n["level"], "Period": " > ".join([*path, n["name"].capitalize()]),
                "Start (UTC)": _short(n["start"]), "End (UTC)": _short(n["end"]),
                "current": current,
            })  # fmt: skip
            walk(n["children"], [*path, n["name"].capitalize()])

    walk(tree, [])
    return rows


def finding_rows(
    findings: dict[str, Any], tr: Tr, lang: str, families: set[str] | None = None
) -> list[dict[str, Any]]:
    """Yogas & doshas (or any families) as rows."""
    rows = []
    for r in findings["active"]:
        if families is not None and r["family"] not in families:
            continue
        status = "present but cancelled" if r["cancelled"] else "present"
        rows.append({
            "Rule": tr(r["name_key"], lang), "id": r["rule_id"], "Family": r["family"],
            "Status": status, "Strength": r["strength"], "Why": "; ".join(r["reasons"]),
            "Cancelled by": "; ".join(r.get("cancellation_reasons", [])),
            "Windows": len(r["activation"]),
            "Source": f"{r['source']['text']} ({r['source']['chapter']})",
            "Verified": "yes" if r["source"]["verified"] else "unverified",
        })  # fmt: skip
    return rows


def matching_rows(m: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "Koota": k["koota"],
            "Score": k["points"],
            "Raw": k["raw_score"],
            "After cancellation": k["score_after_cancellation"],
            "Max": k["max_points"],
            "Dosha": "yes" if k["dosha"] else "",
            "Cancelled": "yes" if k["cancelled"] else "",
            "Explanation key": k["explanation_key"],
        }  # fmt: skip
        for k in m["kootas"]
    ]
