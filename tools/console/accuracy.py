"""Accuracy tools: compare API output with reference values and run the
golden suite through the API.

Tolerances match the pytest golden tests: planets 1 arc-second, Lagna 1
arc-minute, dasha starts 1 minute, panchang times 2 minutes (each widened
only when the reference itself is coarser).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from tests.golden.schema import (
    GoldenCase,
    GoldenInput,
    MatchingCase,
    PanchangCase,
    load_cases,
    load_matching_cases,
    load_panchang_cases,
)
from tools.console.api_client import ApiClient, ApiError

PLANET_TOL_ARCSEC = 1.0
LAGNA_TOL_ARCSEC = 60.0
DASHA_TOL_S = 60.0
PANCHANG_TOL_S = 120.0
FIXED_AT = "2026-01-01T00:00:00Z"  # transit instant for golden runs (does not affect checks)


@dataclass(frozen=True)
class Diff:
    """One compared value."""

    item: str
    engine: str
    reference: str
    difference: str
    tolerance: str
    ok: bool
    ratio: float = 0.0  # |difference| / tolerance (0 for exact matches)


@dataclass
class CaseResult:
    """Outcome of one golden case."""

    kind: str  # chart | panchang | matching
    id: str
    source: str
    self_generated: bool
    diffs: list[Diff] = field(default_factory=list)
    error: str | None = None

    @property
    def passed(self) -> bool:
        return self.error is None and all(d.ok for d in self.diffs)

    @property
    def worst(self) -> Diff | None:
        if not self.diffs:
            return None
        return max(self.diffs, key=lambda d: (not d.ok, d.ratio))


def _angle(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def _exact(item: str, engine: object, reference: object) -> Diff:
    ok = engine == reference
    return Diff(item, str(engine), str(reference), "" if ok else "differs", "exact", ok)


def preview_body(i: GoldenInput, year_days: float = 365.25) -> dict[str, Any]:
    """Preview request for a golden birth input."""
    time = i.time if len(i.time) == 8 else f"{i.time}:00"
    birth: dict[str, Any] = {
        "date": i.date,
        "time": time,
        "place": {"name": "golden", "latitude": i.lat, "longitude": i.lng, "timezone": i.tz},
    }
    if i.utc_offset:
        birth["utc_offset"] = i.utc_offset
    return {
        "birth": birth,
        "settings": {"ayanamsa": i.ayanamsa, "node_type": i.node_type},
        "dasha_settings": {"year_days": year_days},
        "include_dasha_tree": True,
        "at": FIXED_AT,
    }


# ---------------------------------------------------------------- chart comparison


def compare_chart(case: GoldenCase, data: dict[str, Any]) -> list[Diff]:
    """Diffs between a golden/reference case and a preview ``data`` block."""
    chart = data["chart"]
    planets = {p["planet"]: p for p in chart["planets"]}
    out: list[Diff] = []
    for body, exp in case.expected.items():
        got = chart["lagna"] if body == "lagna" else planets[body]
        base = LAGNA_TOL_ARCSEC if body == "lagna" else PLANET_TOL_ARCSEC
        tol = max(base, exp.precision_arcsec)
        diff = _angle(got["longitude"], exp.longitude) * 3600
        out.append(
            Diff(
                f"{body} longitude", f"{got['longitude']:.6f}°", f"{exp.longitude:.6f}°",
                f'{diff:.2f}"', f'{tol:g}"', diff <= tol, diff / tol,
            )  # fmt: skip
        )
        out.append(_exact(f"{body} sign", got["sign"], exp.sign))
        if exp.nakshatra is not None:
            out.append(_exact(f"{body} nakshatra", got["nakshatra"], exp.nakshatra))
        if exp.pada is not None:
            out.append(_exact(f"{body} pada", got["pada"], exp.pada))
        for division, sign in sorted(exp.vargas.items()):
            vc = next(v for v in data["vargas"] if v["division"] == division)
            vsign = (
                vc["lagna"]["sign"]
                if body == "lagna"
                else next(p["sign"] for p in vc["planets"] if p["planet"] == body)
            )
            out.append(_exact(f"{body} D{division} sign", vsign, sign))
    av = data.get("ashtakavarga") or {}
    for key, bindus in case.ashtakavarga.items():
        got_av = (
            av.get("sarvashtakavarga") if key == "sav" else av.get("bhinnashtakavarga", {}).get(key)
        )
        out.append(_exact(f"Ashtakavarga {key}", list(got_av or []), bindus))
    tree = data["dasha"].get("vimshottari_tree") or []
    for exp_d in case.dashas:
        if exp_d.level == "maha":
            cands = [n for n in tree if n["name"] == exp_d.maha]
            label = exp_d.maha
        else:
            cands = [
                a
                for m in tree
                if m["name"] == exp_d.maha
                for a in m["children"]
                if a["name"] == exp_d.antar
            ]
            label = f"{exp_d.maha}/{exp_d.antar}"
        if not cands:
            out.append(
                Diff(f"dasha {label}", "missing", exp_d.start.isoformat(), "", "", False, 99.0)
            )
            continue
        near = min(
            cands,
            key=lambda n: abs((datetime.fromisoformat(n["start"]) - exp_d.start).total_seconds()),
        )
        secs = abs((datetime.fromisoformat(near["start"]) - exp_d.start).total_seconds())
        tol = max(DASHA_TOL_S, exp_d.precision_seconds)
        out.append(
            Diff(
                f"dasha {exp_d.level} {label} start", near["start"][:19], exp_d.start.isoformat()[:19],  # i18n: ignore (technical diff id, matches reference CSV fields)
                f"{secs:.0f}s", f"{tol:g}s", secs <= tol, secs / tol,
            )  # fmt: skip
        )
    return out


# ---------------------------------------------------------------- panchang & matching


def panchang_body(case: PanchangCase) -> dict[str, Any]:
    """Preview request whose panchang_at_birth is the case's Hindu day (noon birth)."""
    i = case.input
    return {
        "birth": {
            "date": i.date,
            "time": "12:00:00",
            "place": {
                "name": i.city or "golden",
                "latitude": i.lat,
                "longitude": i.lng,
                "timezone": i.tz,
            },
        },
        "settings": {"ayanamsa": i.ayanamsa},
        "panchang_settings": {"sunrise": i.sunrise_definition},
        "at": FIXED_AT,
    }


def compare_panchang(case: PanchangCase, panchang: dict[str, Any]) -> list[Diff]:
    exp = case.expected
    tol = max(PANCHANG_TOL_S, exp.precision_seconds)
    out: list[Diff] = []

    def times(item: str, got: str, want: datetime | None) -> None:
        if want is None:
            return
        g = datetime.fromisoformat(got)
        secs = abs((g - want).total_seconds())
        out.append(
            Diff(
                item,
                got[11:19],
                want.isoformat()[11:19],
                f"{secs:.0f}s",
                f"{tol:g}s",
                secs <= tol,
                secs / tol,
            )
        )

    times("sunrise", panchang["sunrise"], exp.sunrise)
    times("sunset", panchang["sunset"], exp.sunset)
    times(
        "rahu kaal start", panchang["rahu_kaal"]["start"], exp.rahu_kaal_start
    )  # i18n: ignore (technical diff id, matches reference CSV fields)
    times(
        "rahu kaal end", panchang["rahu_kaal"]["end"], exp.rahu_kaal_end
    )  # i18n: ignore (technical diff id, matches reference CSV fields)
    for name, spans in (
        ("tithi", "tithis"),
        ("nakshatra", "nakshatras"),
        ("yoga", "yogas"),
        ("karana", "karanas"),
    ):
        want = getattr(exp, name)
        if want is None:
            continue
        first = panchang[spans][0]
        if want.number is not None:
            out.append(
                _exact(f"{name} at sunrise", first["number"], want.number)
            )  # i18n: ignore (technical diff id, matches reference CSV fields)
        if want.key is not None:
            out.append(
                _exact(f"{name} at sunrise", first["key"], f"karana.{want.key}")
            )  # i18n: ignore (technical diff id, matches reference CSV fields)
        times(f"{name} end", first["end"], want.end)
    return out


def matching_body(case: MatchingCase) -> dict[str, Any]:
    def person(i: GoldenInput) -> dict[str, Any]:
        return preview_body(i)["birth"]

    return {
        "bride": person(case.bride),
        "groom": person(case.groom),
        "settings": {"ayanamsa": case.bride.ayanamsa},
    }


def compare_matching(case: MatchingCase, m: dict[str, Any]) -> list[Diff]:
    got = {k["koota"]: k["points"] for k in m["kootas"]}
    out = [_exact(f"koota {k}", got[k], v) for k, v in case.expected.kootas.items()]
    if case.expected.total is not None:
        out.append(_exact("total", m["total"], case.expected.total))
    for who in ("bride", "groom"):
        want = getattr(case.expected, f"{who}_manglik")
        if want is not None:
            out.append(_exact(f"{who} manglik", m[f"{who}_manglik"]["manglik"], want))
    return out


# ---------------------------------------------------------------- suite runner


def run_golden_suite(client: ApiClient, golden_dir: Path) -> list[CaseResult]:
    """Run every golden case in ``golden_dir`` through the API."""
    results: list[CaseResult] = []
    for case in load_cases(golden_dir / "charts_d1.json"):
        r = CaseResult("chart", case.id, case.source, case.self_generated)
        try:
            data = client.chart_preview(preview_body(case.input, case.dasha_year_days))["data"]
            r.diffs = compare_chart(case, data)
        except ApiError as exc:
            r.error = str(exc)
        results.append(r)
    for pc in load_panchang_cases(golden_dir / "panchang.json"):
        r = CaseResult("panchang", pc.id, pc.source, pc.self_generated)
        try:
            data = client.chart_preview(panchang_body(pc))["data"]
            if data["panchang_at_birth"] is None:
                r.error = "no panchang (no sunrise at this place/date)"  # i18n: ignore (technical diff id, matches reference CSV fields)
            else:
                r.diffs = compare_panchang(pc, data["panchang_at_birth"])
        except ApiError as exc:
            r.error = str(exc)
        results.append(r)
    for mc in load_matching_cases(golden_dir / "matching.json"):
        r = CaseResult("matching", mc.id, mc.source, mc.self_generated)
        try:
            r.diffs = compare_matching(mc, client.matching_preview(matching_body(mc))["data"])
        except ApiError as exc:
            r.error = str(exc)
        results.append(r)
    return results


def summarise(results: list[CaseResult]) -> dict[str, int]:
    """Counts for the dashboard."""
    return {
        "total": len(results),
        "passed": sum(r.passed for r in results),
        "independent": sum(not r.self_generated for r in results),
        "self_generated": sum(r.self_generated for r in results),
    }
