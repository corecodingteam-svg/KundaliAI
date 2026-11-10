"""Pure transformations of API responses into table rows for the console tabs.

No Streamlit and no engine imports: input is the JSON returned by the API.
``tr`` is a translator ``(key, lang, **args) -> text`` (api.i18n.t, English
fallback). Every label and value shown to testers goes through ``tr``;
findings text arrives already localised from the API.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import datetime
from typing import Any

Tr = Callable[..., str]
SIGN_KEYS = (
    "aries", "taurus", "gemini", "cancer", "leo", "virgo",
    "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces",
)  # fmt: skip
NAKSHATRA_KEYS = (
    "ashwini", "bharani", "krittika", "rohini", "mrigashira", "ardra", "punarvasu",
    "pushya", "ashlesha", "magha", "purva_phalguni", "uttara_phalguni", "hasta",
    "chitra", "swati", "vishakha", "anuradha", "jyeshtha", "mula", "purva_ashadha",
    "uttara_ashadha", "shravana", "dhanishta", "shatabhisha", "purva_bhadrapada",
    "uttara_bhadrapada", "revati",
)  # fmt: skip
DASHA_LEVELS = ("maha", "antar", "pratyantar", "sookshma", "prana")
TIME_FLAGS = (
    "dst_ambiguous",
    "dst_nonexistent",
    "historical_offset_used",
    "manual_offset_used",
    "india_local_time_warning",
)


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


def nakshatra_name(n: int, tr: Tr, lang: str) -> str:
    return tr(f"nakshatra.{NAKSHATRA_KEYS[n - 1]}", lang)


def yes_no(value: bool, tr: Tr, lang: str) -> str:
    return tr("common.yes" if value else "common.no", lang)


def col(key: str, tr: Tr, lang: str) -> str:
    """Column header ``console.col.<key>``."""
    return tr(f"console.col.{key}", lang)


def _short(iso: str) -> str:
    return iso.replace("T", " ")[:16]


def dasha_path(names: list[str], tr: Tr, lang: str) -> str:
    """Dasha lords (Vimshottari planets or Yogini names) joined with ' > '."""

    def one(n: str) -> str:
        key = f"planet.{n}" if n in _PLANETS else f"yogini.{n}"
        return tr(key, lang)

    return " > ".join(one(n) for n in names) or "-"


_PLANETS = {"sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"}


def current_dasha(data: dict[str, Any], tr: Tr, lang: str, levels: int = 3) -> str:
    periods = data["dasha"]["vimshottari_current"]["periods"][:levels]
    return dasha_path([p["name"] for p in periods], tr, lang)


def time_flags(moment: dict[str, Any], tr: Tr, lang: str) -> str:
    flags = [tr(f"console.flag.{k}", lang) for k in TIME_FLAGS if moment[k]]
    return ", ".join(flags) or tr("common.none", lang)


def summary_rows(resp: dict[str, Any], tr: Tr, lang: str) -> list[tuple[str, str]]:
    """(label, value) pairs for the Summary tab."""
    data, meta = resp["data"], resp["meta"]
    chart = data["chart"]
    moon = next(p for p in chart["planets"] if p["planet"] == "moon")
    sun = next(p for p in chart["planets"] if p["planet"] == "sun")
    lagna = chart["lagna"]
    sat = data["transits"]["saturn"]
    if sat["sade_sati_active"]:
        sade = tr("console.sade_sati_active", lang, phase=str(sat["sade_sati_phase"] or "-"))
    elif sat["sade_sati"]:
        sade = tr("console.sade_sati_next", lang, date=_short(sat["sade_sati"]["start"])[:10])
    else:
        sade = tr("common.not_active", lang)
    moment = chart["moment"]
    return [
        (
            tr("console.lagna", lang),
            f"{sign_name(lagna['sign'], tr, lang)} {dms(lagna['degree_in_sign'])}",
        ),
        (tr("console.moon_sign", lang), sign_name(moon["sign"], tr, lang)),
        (tr("console.sun_sign", lang), sign_name(sun["sign"], tr, lang)),
        (
            tr("console.nakshatra", lang),
            tr(
                "console.nakshatra_pada",
                lang,
                nakshatra=nakshatra_name(moon["nakshatra"], tr, lang),
                pada=moon["pada"],
            ),
        ),
        (tr("console.current_dasha", lang), current_dasha(data, tr, lang)),
        (tr("console.sade_sati", lang), sade),
        (
            tr("console.ayanamsa", lang),
            f"{tr('ayanamsa.' + chart['settings']['ayanamsa'], lang)} {dms(chart['ayanamsa_degrees'])}",
        ),
        (
            tr("console.utc_used", lang),
            tr(
                "console.utc_used_value",
                lang,
                utc=_short(moment["utc_datetime"]),
                offset=offset_text(moment["utc_offset"]),
            ),
        ),
        (tr("console.time_flags", lang), time_flags(moment, tr, lang)),
        *(
            (tr(f"console.version.{k}", lang), str(v))
            for k, v in meta.items()
            if k.endswith("_version")
        ),
        (tr("console.version.findings_ruleset", lang), data["findings"]["ruleset_version"]),
    ]


def planet_rows(chart: dict[str, Any], tr: Tr, lang: str) -> list[dict[str, Any]]:
    """Planets tab: Lagna first, then every planet."""

    def c(key: str) -> str:
        return col(key, tr, lang)

    rows = []
    lg = chart["lagna"]
    rows.append({
        c("body"): tr("planet.lagna", lang), c("sign"): sign_name(lg["sign"], tr, lang),
        c("degree"): dms(lg["degree_in_sign"]), c("nakshatra"): nakshatra_name(lg["nakshatra"], tr, lang),
        c("pada"): lg["pada"], c("nak_lord"): planet_name(lg["nakshatra_lord"], tr, lang),
        c("house"): 1, c("dignity"): "", c("retro"): "", c("combust"): "", c("speed"): None,
    })  # fmt: skip
    for p in chart["planets"]:
        rows.append({
            c("body"): planet_name(p["planet"], tr, lang), c("sign"): sign_name(p["sign"], tr, lang),
            c("degree"): dms(p["degree_in_sign"]), c("nakshatra"): nakshatra_name(p["nakshatra"], tr, lang),
            c("pada"): p["pada"], c("nak_lord"): planet_name(p["nakshatra_lord"], tr, lang),
            c("house"): p["house"],
            c("dignity"): tr(f"dignity.{p['dignity']}", lang) if p["dignity"] else "",
            c("retro"): tr("console.mark.retro", lang) if p["retrograde"] else "",
            c("combust"): tr("console.mark.combust", lang) if p["combust"] else "",
            c("speed"): round(p["speed"], 4),
        })  # fmt: skip
    return rows


def house_rows(chart: dict[str, Any], tr: Tr, lang: str) -> list[dict[str, Any]]:
    """Houses tab: sign, lord and its placement, occupants, aspects received."""

    def c(key: str) -> str:
        return col(key, tr, lang)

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
            c("house"): h["number"], c("sign"): sign_name(h["sign"], tr, lang),
            c("lord"): planet_name(h["lord"], tr, lang),
            c("lord_placed"): (
                tr("console.house_in_sign", lang, house=lord["house"], sign=sign_name(lord["sign"], tr, lang))
                if lord else "-"
            ),
            c("occupants"): ", ".join(planet_name(o, tr, lang) for o in h["occupants"]) or "-",
            c("aspected_by"): ", ".join(aspecting) or "-",
        })  # fmt: skip
    return rows


def ashtakavarga_rows(av: dict[str, Any], tr: Tr, lang: str) -> tuple[list[dict[str, Any]], bool]:
    """BAV grid (7 planets) + SAV row, and whether the total is 337."""
    total = col("total", tr, lang)
    rows = []
    for planet, bindus in av["bhinnashtakavarga"].items():
        row: dict[str, Any] = {"": planet_name(planet, tr, lang)}
        row.update({sign_name(i + 1, tr, lang): b for i, b in enumerate(bindus)})
        row[total] = sum(bindus)
        rows.append(row)
    sav: dict[str, Any] = {"": tr("console.sav", lang)}
    sav.update({sign_name(i + 1, tr, lang): b for i, b in enumerate(av["sarvashtakavarga"])})
    sav[total] = av["total"]
    rows.append(sav)
    return rows, av["total"] == 337 and sum(av["sarvashtakavarga"]) == 337


def dasha_tree_rows(
    tree: list[dict[str, Any]], at: datetime | None, tr: Tr, lang: str
) -> list[dict[str, Any]]:
    """Flatten a dasha tree; ``current`` marks periods containing ``at``."""
    rows: list[dict[str, Any]] = []

    def walk(nodes: list[dict[str, Any]], path: list[str]) -> None:
        for n in nodes:
            start, end = datetime.fromisoformat(n["start"]), datetime.fromisoformat(n["end"])
            current = at is not None and start <= at < end
            rows.append({
                col("level", tr, lang): tr(f"dasha.{DASHA_LEVELS[n['level'] - 1]}", lang),
                col("period", tr, lang): dasha_path([*path, n["name"]], tr, lang),
                col("start_utc", tr, lang): _short(n["start"]),
                col("end_utc", tr, lang): _short(n["end"]),
                "current": current,
            })  # fmt: skip
            walk(n["children"], [*path, n["name"]])

    walk(tree, [])
    return rows


def status_text(r: dict[str, Any], tr: Tr, lang: str) -> str:
    return tr("common.cancelled" if r["cancelled"] else "common.present", lang)


def finding_rows(
    findings: dict[str, Any], tr: Tr, lang: str, families: set[str] | None = None
) -> list[dict[str, Any]]:
    """Yogas & doshas (or any families) as rows, using the API's localised text."""

    def c(key: str) -> str:
        return col(key, tr, lang)

    rows = []
    for r in findings["active"]:
        if families is not None and r["family"] not in families:
            continue
        rows.append({
            c("rule"): r["name"], c("id"): r["rule_id"], c("family"): r["family_name"],
            c("status"): status_text(r, tr, lang), c("strength"): r["strength"],
            c("why"): "; ".join(r["reason_texts"]),
            c("cancelled_by"): "; ".join(r["cancellation_texts"]),
            c("interpretation"): r["interpretation"],
            c("windows"): len(r["activation"]),
            c("source"): f"{r['source']['text']} ({r['source']['chapter']})",
            c("verified"): tr("console.verified" if r["source"]["verified"] else "console.unverified", lang),
        })  # fmt: skip
    return rows


def matching_rows(m: dict[str, Any], tr: Tr, lang: str) -> list[dict[str, Any]]:
    text = {k["koota"]: k for k in m["text"]["kootas"]}

    def c(key: str) -> str:
        return col(key, tr, lang)

    return [
        {
            c("koota"): text[k["koota"]]["name"],
            c("score"): k["points"],
            c("raw"): k["raw_score"],
            c("after_cancellation"): k["score_after_cancellation"],
            c("max"): k["max_points"],
            c("dosha"): yes_no(k["dosha"], tr, lang) if k["dosha"] else "",
            c("cancelled"): yes_no(k["cancelled"], tr, lang) if k["cancelled"] else "",
            c("explanation"): text[k["koota"]]["explanation"],
        }  # fmt: skip
        for k in m["kootas"]
    ]
