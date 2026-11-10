"""Kundali Test & Validation Console (internal only, never public).

    streamlit run tools/console/app.py

Everything is computed through the API (POST /v1/charts/preview,
POST /v1/matching/preview, GET /v1/places/search) with the console token.
See docs/CONSOLE.md.
"""

from __future__ import annotations

import json
import sys
import tempfile
from datetime import UTC, date, datetime, time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # type: ignore[import-untyped]  # noqa: E402
import streamlit as st  # noqa: E402

from api.i18n import t  # noqa: E402
from tests.golden.schema import (  # noqa: E402
    load_cases,
    load_panchang_cases,
    save_cases,
    save_panchang_cases,
)
from tools.console import store, views  # noqa: E402
from tools.console.accuracy import (  # noqa: E402
    Diff,
    compare_chart,
    compare_panchang,
    panchang_body,
    preview_body,
    run_golden_suite,
    summarise,
)
from tools.console.api_client import ApiClient, ApiError  # noqa: E402
from tools.console.auth import authenticate  # noqa: E402
from tools.console.config import ALLOWED_ENVS, ConsoleConfig, load_config  # noqa: E402
from tools.console.render import chart_svg  # noqa: E402

DIVISIONS = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)
ACCURACY = {
    "exact": "exact",
    "±15 min": "approx_15min",
    "±1 hr": "approx_1hr",
    "unknown": "unknown",
}
MAX_LOGIN_FAILURES = 5


def L(key: str) -> str:  # noqa: N802 (short i18n helper)
    return t(key, st.session_state.get("lang", "en"))


def client(cfg: ConsoleConfig) -> ApiClient:
    return ApiClient(cfg.api_url, cfg.api_token, st.session_state.get("lang", "en"))


def abbr() -> dict[str, str]:
    keys = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu", "lagna")
    return {k: L(f"planet_abbr.{k}") for k in keys}


# ---------------------------------------------------------------- login


def login(cfg: ConsoleConfig) -> bool:
    """Login gate. The form lives in a placeholder that is cleared on success."""
    if st.session_state.get("user"):
        return True
    box = st.empty()
    with box.container():
        st.title(L("console.title"))
        st.caption("Internal tool. Sign in with your tester account.")
        if st.session_state.get("failures", 0) >= MAX_LOGIN_FAILURES:
            st.error("Too many failed attempts. Restart the console session to try again.")
            return False
        with st.form("login"):
            name = st.text_input(L("console.username"), key="login_user")
            password = st.text_input(L("console.password"), type="password", key="login_pw")
            submitted = st.form_submit_button(L("console.login"))
        if not submitted:
            return False
        if not authenticate(cfg.users, name, password):
            st.session_state.failures = st.session_state.get("failures", 0) + 1
            st.error("Wrong username or password.")
            return False
    st.session_state.user = name.strip()
    box.empty()
    return True


# ---------------------------------------------------------------- inputs


def _parse_date(text: str) -> date | None:
    try:
        return datetime.strptime(text.strip(), "%d-%m-%Y").date()  # noqa: DTZ007
    except ValueError:
        return None


def _parse_time(text: str) -> str | None:
    text = text.strip()
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(text, fmt).time().isoformat()  # noqa: DTZ007
        except ValueError:
            continue
    return None


def place_picker(cfg: ConsoleConfig, prefix: str, defaults: dict[str, Any]) -> dict[str, Any]:
    """Search + choose a place; returns place dict (name, lat, lng, tz, region)."""
    q = st.text_input(
        "Place of birth (English or Hindi)", value=defaults.get("name", ""), key=f"{prefix}_q"
    )
    if st.button("Search place", key=f"{prefix}_search") and q.strip():
        try:
            st.session_state[f"{prefix}_results"] = client(cfg).search_places(q)
        except ApiError as exc:
            st.error(str(exc))
    results = st.session_state.get(f"{prefix}_results", [])
    place = dict(defaults)
    if results:
        labels = [
            f"{r['name']}, {r.get('admin1') or ''}, {r['country']} ({r['timezone']})"
            for r in results
        ]
        i = st.selectbox(
            "Matches", range(len(results)), format_func=lambda k: labels[k], key=f"{prefix}_pick"
        )
        r = results[i]
        place = {
            "name": f"{r['name']}, {r.get('admin1') or ''}, {r['country']}",
            "latitude": r["latitude"],
            "longitude": r["longitude"],
            "timezone": r["timezone"],
            "region": r.get("region"),
        }
    with st.expander("Manual override (lat / lng / time zone / UTC offset)"):
        place["latitude"] = st.number_input(
            "Latitude", -90.0, 90.0, float(place["latitude"]), format="%.4f", key=f"{prefix}_lat"
        )
        place["longitude"] = st.number_input(
            "Longitude",
            -180.0,
            180.0,
            float(place["longitude"]),
            format="%.4f",
            key=f"{prefix}_lng",
        )
        place["timezone"] = st.text_input("IANA time zone", place["timezone"], key=f"{prefix}_tz")
        place["utc_offset"] = st.text_input(
            "UTC offset override (e.g. +04:51), blank = time-zone rules",
            place.get("utc_offset") or "",
            key=f"{prefix}_off",
        )
    st.caption(
        f"{place['name']} · lat {place['latitude']:.4f}, lng {place['longitude']:.4f}, "
        f"{place['timezone']}"
    )
    return place


DEFAULT_PLACE = {
    "name": "Lucknow, Uttar Pradesh, India",
    "latitude": 26.8467,
    "longitude": 80.9462,
    "timezone": "Asia/Kolkata",
    "region": "IN.36",
}


def birth_inputs(
    cfg: ConsoleConfig, prefix: str, saved: dict[str, Any] | None = None
) -> dict[str, Any] | None:
    """Date/time/accuracy/place widgets -> API BirthDetails dict (None if invalid)."""
    saved = saved or {}
    d0 = date.fromisoformat(saved["date"]) if saved.get("date") else date(1990, 8, 15)
    picked = st.date_input(
        "Date of birth",
        d0,
        min_value=date(1800, 1, 2),
        max_value=date(2100, 12, 31),
        key=f"{prefix}_date",
    )
    typed = st.text_input("…or type DD-MM-YYYY", "", key=f"{prefix}_date_typed")
    if typed.strip():
        parsed = _parse_date(typed)
        if parsed is None:
            st.error("Date must be DD-MM-YYYY")
            return None
        picked = parsed
    tm = st.text_input(
        "Time of birth (HH:MM or HH:MM:SS)", saved.get("time", "10:30"), key=f"{prefix}_time"
    )
    acc_label = st.selectbox("Birth-time accuracy", list(ACCURACY), key=f"{prefix}_acc")
    accuracy = ACCURACY[acc_label]
    time_iso = _parse_time(tm) if tm.strip() else None
    if tm.strip() and time_iso is None:
        st.error("Time must be HH:MM or HH:MM:SS")
        return None
    place = place_picker(cfg, prefix, saved.get("place", DEFAULT_PLACE))
    offset = place.pop("utc_offset", "") or None
    birth: dict[str, Any] = {
        "date": picked.isoformat(),
        "time": time_iso,
        "time_accuracy": accuracy if time_iso else "unknown",
        "place": {k: v for k, v in place.items() if v is not None},
    }
    if offset:
        birth["utc_offset"] = offset
    return birth


def sidebar(cfg: ConsoleConfig) -> dict[str, Any] | None:
    with st.sidebar:
        st.write(f"Signed in as **{st.session_state.user}**")
        if st.button(L("console.logout")):
            for k in list(st.session_state):
                del st.session_state[k]
            st.rerun()
        st.session_state.lang = st.radio(
            "Language / भाषा", ["en", "hi"], horizontal=True, key="lang_pick"
        )
        st.divider()
        saved = profile_loader(cfg)
        name = st.text_input("Name (optional)", saved.get("name", "") if saved else "", key="name")
        birth = birth_inputs(cfg, "p1", saved)
        st.subheader("Settings")
        ayanamsa = st.selectbox("Ayanamsa", ["lahiri", "raman", "kp", "true_chitra"], key="ayan")
        house = st.selectbox("House system", ["whole_sign", "equal", "sripati"], key="house")
        node = st.selectbox("Node", ["mean", "true"], key="node")
        st.session_state.style = st.selectbox("Chart style", ["north", "south"], key="style_pick")
        month = st.selectbox(
            "Month system",
            ["auto", "amanta", "purnimanta"],
            format_func=lambda m: "by region" if m == "auto" else m,
            key="month",
        )
        transit = st.date_input("Transit date", date.today(), key="transit")  # noqa: DTZ011
        if birth is None:
            return None
        body = {
            "birth": birth,
            "settings": {"ayanamsa": ayanamsa, "house_system": house, "node_type": node},
            "panchang_settings": {"month_system": month},
            "include_dasha_tree": True,
            "at": datetime.combine(transit, time(6, 30), tzinfo=UTC).isoformat(),
        }
        c1, c2 = st.columns(2)
        if c1.button(L("console.compute"), type="primary", key="compute"):
            compute(cfg, body)
        if st.session_state.get("resp"):
            m = st.session_state.resp["data"]["chart"]["moment"]
            flags = [k for k in ("historical_offset_used", "manual_offset_used",
                                 "dst_ambiguous", "dst_nonexistent", "india_local_time_warning") if m[k]]  # fmt: skip
            st.caption(
                f"UTC offset used: **{views.offset_text(m['utc_offset'])}** → {m['utc_datetime'][:19]} UTC"
                + (f" ({', '.join(flags)})" if flags else "")
            )
        if c2.button("Save test profile", key="save_profile"):
            try:
                store.save_profile(
                    cfg.database_url,
                    name or birth["place"]["name"],
                    {**birth, "name": name},
                    st.session_state.user,
                )
                st.success("Saved")
            except store.StoreError as exc:
                st.error(str(exc))
        return body


def profile_loader(cfg: ConsoleConfig) -> dict[str, Any] | None:
    try:
        profiles = store.list_profiles(cfg.database_url)
    except store.StoreError as exc:
        st.caption(f"Saved profiles unavailable ({exc})")
        return None
    if not profiles:
        return None
    options = ["—"] + [p[0] for p in profiles]
    labels = {p[0]: f"{p[1]} (by {p[2]})" for p in profiles}
    pick = st.selectbox(
        "Load test profile", options, format_func=lambda k: labels.get(k, "—"), key="profile_pick"
    )
    if pick == "—":
        return None
    return store.load_profile(cfg.database_url, pick)


def compute(cfg: ConsoleConfig, body: dict[str, Any]) -> None:
    try:
        st.session_state.resp = client(cfg).chart_preview(body)
        st.session_state.body = body
    except ApiError as exc:
        st.session_state.resp = None
        st.error(f"API error: {exc}")


# ---------------------------------------------------------------- verdicts


def verdict_box(cfg: ConsoleConfig, tab: str, finding_id: str | None = None) -> None:
    key = f"v_{tab}_{finding_id or 'tab'}"
    with st.form(key):
        st.caption(L("console.verdict") + (f" — `{finding_id}`" if finding_id else f" — {tab}"))
        choice = st.radio(
            L("console.verdict"),
            ["correct", "incorrect", "unsure"],
            format_func=lambda v: L(f"console.{v}"),
            horizontal=True,
            label_visibility="collapsed",
            key=f"{key}_r",
        )
        comment = st.text_input(L("console.comment"), key=f"{key}_c")
        if st.form_submit_button(L("console.save_verdict")):
            try:
                store.add_note(
                    cfg.database_url,
                    tester_name=st.session_state.user,
                    tab=tab,
                    verdict=choice,
                    comment=comment,
                    chart_input=st.session_state.get("body", {}),
                    versions=st.session_state.resp["meta"],
                    finding_id=finding_id,
                )
                st.success("Verdict saved")
            except store.StoreError as exc:
                st.error(str(exc))


# ---------------------------------------------------------------- tabs


def tab_summary(resp: dict[str, Any]) -> None:
    rows = views.summary_rows(resp, t, st.session_state.lang)
    st.table(pd.DataFrame(rows, columns=["", "Value"]).set_index(""))


def tab_charts(resp: dict[str, Any]) -> None:
    data, style, a = resp["data"], st.session_state.style, abbr()
    chart = data["chart"]
    vargas = {v["division"]: v for v in data["vargas"]}
    c1, c2 = st.columns(2)
    c1.image(chart_svg(style, chart["lagna"]["sign"], chart["planets"], a, "D1 Rashi"))
    d9 = vargas[9]
    c2.image(chart_svg(style, d9["lagna"]["sign"], d9["planets"], a, "D9 Navamsa"))
    div = st.selectbox(
        "Any varga",
        DIVISIONS,
        index=DIVISIONS.index(10),
        format_func=lambda d: f"D{d}",
        key="varga_pick",
    )
    v = vargas[div]
    st.image(chart_svg(style, v["lagna"]["sign"], v["planets"], a, f"D{div}"))
    st.caption("Simple console renderer; the production SVG renderer arrives in Stage 6.")


def tab_dasha(resp: dict[str, Any]) -> None:
    dasha = resp["data"]["dasha"]
    at = datetime.fromisoformat(st.session_state.body["at"])
    st.write(f"**Current:** {views.current_dasha(resp['data'], 5)}")
    for maha in dasha["vimshottari_tree"] or []:
        current = datetime.fromisoformat(maha["start"]) <= at < datetime.fromisoformat(maha["end"])
        label = f"{'▶ ' if current else ''}{maha['name'].capitalize()} Mahadasha  {maha['start'][:10]} → {maha['end'][:10]}"
        with st.expander(label, expanded=current):
            rows = views.dasha_tree_rows(maha["children"], at)
            df = pd.DataFrame(rows)
            st.dataframe(
                df.style.apply(
                    lambda r: ["background-color:#fff2b3" if r["current"] else "" for _ in r],
                    axis=1,
                ),
                hide_index=True,
                use_container_width=True,
            )
    st.subheader("Yogini dasha")
    for maha in dasha["yogini_tree"] or []:
        with st.expander(
            f"{maha['name'].capitalize()} ({maha['lord']})  {maha['start'][:10]} → {maha['end'][:10]}"
        ):
            st.dataframe(pd.DataFrame(views.dasha_tree_rows(maha["children"], at)), hide_index=True)


def tab_panchang(resp: dict[str, Any]) -> None:
    p = resp["data"]["panchang_at_birth"]
    if p is None:
        st.info("No panchang: no sunrise at this place and date.")
        return
    rows = [
        ("Date (Hindu day)", p["date"]),
        ("Vara", L(f"planet.{p['vara_lord']}") + f" ({p['vara']})"),
        ("Paksha", p["paksha"]),
        *((name.capitalize(), ", ".join(f"{s['key'].split('.')[-1]} until {s['end'][11:16]}" for s in p[key]))
          for name, key in (("tithi", "tithis"), ("nakshatra", "nakshatras"), ("yoga", "yogas"), ("karana", "karanas"))),
        ("Month (shown)", f"{p['month']['key'].split('.')[-1]} ({p['month_system_reason']})"),
        ("Month amanta", p["month_amanta"]["key"].split(".")[-1] + (" (adhika)" if p["month_amanta"]["adhika"] else "")),
        ("Month purnimanta", p["month_purnimanta"]["key"].split(".")[-1]),
        ("Sunrise / sunset", f"{p['sunrise'][11:19]} / {p['sunset'][11:19]}"),
        ("Rahu Kaal", f"{p['rahu_kaal']['start'][11:16]} to {p['rahu_kaal']['end'][11:16]}"),
        ("Abhijit", f"{p['abhijit_muhurat']['start'][11:16]} to {p['abhijit_muhurat']['end'][11:16]}"
         + ("" if p["abhijit_auspicious"] else " (not auspicious on Wednesday)")),
    ]  # fmt: skip
    st.table(pd.DataFrame(rows, columns=["", "Value"]).set_index(""))


def tab_transits(resp: dict[str, Any]) -> None:
    tr = resp["data"]["transits"]
    lang = st.session_state.lang
    st.write(f"Transits at **{tr['at'][:16]} UTC**")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Planet": views.planet_name(p["planet"], t, lang),
                    "Sign": views.sign_name(p["sign"], t, lang),
                    "Degree": views.dms(p["degree_in_sign"]),
                    "Nakshatra": views.NAKSHATRAS[p["nakshatra"] - 1],
                    "From Lagna": p["house_from_lagna"],
                    "From Moon": p["house_from_moon"],
                    "Retro": "R" if p["retrograde"] else "",
                }
                for p in tr["positions"]
            ]
        ),
        hide_index=True,
    )
    s = tr["saturn"]
    st.write(f"**Sade Sati:** {'active, phase ' + str(s['sade_sati_phase']) if s['sade_sati_active'] else 'not active'}"
             f" · **Dhaiya:** {'active (' + s['dhaiya']['kind'] + ')' if s['dhaiya_active'] else 'not active'}")  # fmt: skip
    for label, period in (("Sade Sati", s["sade_sati"]), ("Dhaiya", s["dhaiya"])):
        if not period:
            continue
        st.write(f"{label} period: {period['start'][:10]} → {period['end'][:10]}")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Sign": views.sign_name(g["sign"], t, lang),
                        "From Moon": g["house_from_moon"],
                        "Inside": g["inside"],
                        "Entered retrograde": g["entered_retrograde"],
                        "Start": g["start"][:10],
                        "End": g["end"][:10],
                    }  # fmt: skip
                    for g in period["segments"]
                ]
            ),
            hide_index=True,
        )


def tab_ashtakavarga(resp: dict[str, Any]) -> None:
    rows, ok = views.ashtakavarga_rows(resp["data"]["ashtakavarga"], t, st.session_state.lang)
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    (st.success if ok else st.error)(
        f"SAV total = {resp['data']['ashtakavarga']['total']} (expected 337)"
    )


def tab_findings(cfg: ConsoleConfig, resp: dict[str, Any]) -> None:
    f, lang = resp["data"]["findings"], st.session_state.lang
    st.caption(resp["data"]["disclaimer"])
    st.subheader("Life-area scores")
    st.bar_chart(pd.Series(f["life_area_scores"]))
    st.subheader("Doshas")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Dosha": t(d["name_key"], lang),
                    "Cancelled": d["cancelled"],
                    "Severity": d["severity"] or "",
                    "Cancellations": ", ".join(k.split(".")[-1] for k in d["cancellation_keys"]),
                }  # fmt: skip
                for d in f["doshas"]
            ]
        ),
        hide_index=True,
    )
    st.subheader("Yogas and doshas: every finding")
    special = [r for r in f["active"] if r["family"] not in ("lordship", "placement")]
    for r in special:
        status = "present but cancelled" if r["cancelled"] else "present"
        with st.expander(f"{t(r['name_key'], lang)} · {status} · strength {r['strength']:.2f}"):
            st.write("**Why:** " + "; ".join(r["reasons"]))
            if r["cancelled"]:
                st.write(
                    "**Cancelled by:** "
                    + ("; ".join(r["cancellation_reasons"]) or ", ".join(r["cancellation_keys"]))
                )
            src = r["source"]
            st.write(
                f"**Source:** {src['text']}, {src['chapter']} — {'verified' if src['verified'] else '⚠️ unverified'}"
            )
            if r["activation"]:
                st.dataframe(
                    pd.DataFrame(
                        [{"Level": w["level"], "Dasha": " > ".join(w["path"]), "Start": w["start"][:10], "End": w["end"][:10]}
                         for w in r["activation"]]  # fmt: skip
                    ),
                    hide_index=True,
                )
            verdict_box(cfg, "findings", r["rule_id"])
    st.subheader("House lords and placements")
    st.dataframe(
        pd.DataFrame(views.finding_rows(f, t, lang, {"lordship", "placement"})), hide_index=True
    )
    st.subheader("Remedies")
    st.warning(t("disclaimer.guidance", lang))
    for rem in f["remedies"]:
        st.write(f"- {t(rem['key'], lang)} _(for {rem['linked_to']})_")


def tab_matching(cfg: ConsoleConfig, resp: dict[str, Any]) -> None:
    role = st.radio(
        "The chart in the sidebar is the", ["bride", "groom"], horizontal=True, key="m_role"
    )
    st.write("Second person:")
    other = birth_inputs(cfg, "p2")
    if other is None:
        return
    if st.button("Compute match", key="m_go"):
        first = st.session_state.body["birth"]
        bride, groom = (first, other) if role == "bride" else (other, first)
        try:
            st.session_state.match = client(cfg).matching_preview(
                {"bride": bride, "groom": groom, "settings": st.session_state.body["settings"]}
            )
        except ApiError as exc:
            st.error(str(exc))
    m = st.session_state.get("match")
    if not m:
        return
    d = m["data"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Total (shown)", f"{d['total']} / 36")
    c2.metric("Raw", d["total_raw"])
    c3.metric("After cancellation", d["total_after_cancellation"])
    st.write(f"**Verdict:** {d['verdict_key'].split('.')[-1].replace('_', ' ')}")
    for flag in d["flags"]:
        st.warning(t(flag, st.session_state.lang))
    st.dataframe(pd.DataFrame(views.matching_rows(d)), hide_index=True)
    st.write("**Manglik comparison**")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Person": who,
                    "Severity": d[f"{who}_manglik"]["severity"],
                    "Manglik": d[f"{who}_manglik"]["manglik"],
                    "From": ", ".join(d[f"{who}_manglik"]["from_references"]),
                    "Status": t(d[f"{who}_manglik"]["status_key"], st.session_state.lang),
                }  # fmt: skip
                for who in ("bride", "groom")
            ]
        ),
        hide_index=True,
    )
    st.caption(d["disclaimer"])


def _diff_table(diffs: list[Diff]) -> None:
    df = pd.DataFrame([{**d.__dict__, "ok": "PASS" if d.ok else "FAIL"} for d in diffs]).drop(
        columns=["ratio"]
    )
    st.dataframe(
        df.style.apply(
            lambda r: [
                "background-color:#d9f2d9" if r["ok"] == "PASS" else "background-color:#f8d0d0"
                for _ in r
            ],
            axis=1,
        ),
        hide_index=True,
        use_container_width=True,
    )


def tab_compare(cfg: ConsoleConfig) -> None:
    from scripts.import_reference_csv import (
        read_csv,
        read_dasha_csv,
        read_panchang_csv,
    )

    st.write(
        "Paste or upload reference values in the formats of `tests/golden/reference_template.csv`, "
        "`dasha_reference_template.csv` and `panchang_reference_template.csv`. The chart is "
        "recomputed through the API with the reference's own inputs and compared with the "
        "standard tolerances (planets 1 arcsec, Lagna 1 arcmin, dasha 1 min, panchang 2 min)."
    )
    kind = st.radio(
        "Reference type", ["chart (+ optional dashas)", "panchang"], horizontal=True, key="cmp_kind"
    )

    def to_path(label: str, key: str) -> Path | None:
        up = st.file_uploader(f"{label} CSV", type=["csv"], key=f"{key}_file")
        txt = st.text_area(f"…or paste {label} CSV (with header)", key=f"{key}_text")
        raw = up.getvalue().decode("utf-8-sig") if up else txt
        if not raw.strip():
            return None
        tmp = Path(tempfile.mkdtemp()) / f"{key}.csv"
        tmp.write_text(raw, encoding="utf-8")
        return tmp

    try:
        if kind.startswith("chart"):
            chart_csv, dasha_csv = to_path("Chart", "cmp_chart"), to_path("Dasha", "cmp_dasha")
            if chart_csv and st.button("Compare", key="cmp_go"):
                cases = {c.id: c for c in read_csv(chart_csv)}
                if dasha_csv:
                    for cid, rows in read_dasha_csv(dasha_csv, cases).items():
                        cases[cid] = cases[cid].model_copy(update={"dashas": rows})
                st.session_state.cmp = [
                    (
                        c,
                        compare_chart(
                            c,
                            client(cfg).chart_preview(preview_body(c.input, c.dasha_year_days))[
                                "data"
                            ],
                        ),
                    )
                    for c in cases.values()
                ]
            for case, diffs in st.session_state.get("cmp", []):
                ok = all(d.ok for d in diffs)
                st.subheader(f"{case.id}: {'all within tolerance' if ok else 'differences found'}")
                _diff_table(diffs)
                if ok and st.button(f"Add {case.id} to golden set", key=f"add_{case.id}"):
                    path = cfg.golden_dir / "charts_d1.json"
                    merged = {c.id: c for c in load_cases(path)} | {case.id: case}
                    save_cases(list(merged.values()), path)
                    st.success(f"Saved to {path}")
        else:
            p_csv = to_path("Panchang", "cmp_pan")
            if p_csv and st.button("Compare", key="cmp_pgo"):
                st.session_state.cmp_p = [
                    (
                        pc,
                        compare_panchang(
                            pc,
                            client(cfg).chart_preview(panchang_body(pc))["data"][
                                "panchang_at_birth"
                            ],
                        ),
                    )
                    for pc in read_panchang_csv(p_csv)
                ]
            for pc, diffs in st.session_state.get("cmp_p", []):
                ok = all(d.ok for d in diffs)
                st.subheader(f"{pc.id}: {'all within tolerance' if ok else 'differences found'}")
                _diff_table(diffs)
                if ok and st.button(f"Add {pc.id} to golden set", key=f"addp_{pc.id}"):
                    path = cfg.golden_dir / "panchang.json"
                    merged = {c.id: c for c in load_panchang_cases(path)} | {pc.id: pc}
                    save_panchang_cases(list(merged.values()), path)
                    st.success(f"Saved to {path}")
    except (SystemExit, ApiError, ValueError) as exc:
        st.error(f"Could not compare: {exc}")


def kundali_page(cfg: ConsoleConfig) -> None:  # noqa: PLR0915 (one block per tab)
    sidebar(cfg)
    st.title(L("console.title"))
    resp = st.session_state.get("resp")
    if not resp:
        st.info("Enter birth details in the sidebar and press **" + L("console.compute") + "**.")
        return
    names = ["summary", "charts", "planets", "houses", "dasha", "panchang", "transits",
             "ashtakavarga", "findings", "matching", "raw", "compare", "horoscope", "question"]  # fmt: skip
    tabs = dict(zip(names, st.tabs([L(f"console.tab.{n}") for n in names]), strict=True))
    lang = st.session_state.lang
    chart = resp["data"]["chart"]
    with tabs["summary"]:
        tab_summary(resp)
        verdict_box(cfg, "summary")
    with tabs["charts"]:
        tab_charts(resp)
        verdict_box(cfg, "charts")
    with tabs["planets"]:
        st.dataframe(
            pd.DataFrame(views.planet_rows(chart, t, lang)),
            hide_index=True,
            use_container_width=True,
        )
        verdict_box(cfg, "planets")
    with tabs["houses"]:
        st.caption(f"House system: {chart['settings']['house_system']}")
        st.dataframe(
            pd.DataFrame(views.house_rows(chart, t, lang)),
            hide_index=True,
            use_container_width=True,
        )
        verdict_box(cfg, "houses")
    with tabs["dasha"]:
        tab_dasha(resp)
        verdict_box(cfg, "dasha")
    with tabs["panchang"]:
        tab_panchang(resp)
        verdict_box(cfg, "panchang")
    with tabs["transits"]:
        tab_transits(resp)
        verdict_box(cfg, "transits")
    with tabs["ashtakavarga"]:
        tab_ashtakavarga(resp)
        verdict_box(cfg, "ashtakavarga")
    with tabs["findings"]:
        tab_findings(cfg, resp)
        verdict_box(cfg, "findings")
    with tabs["matching"]:
        tab_matching(cfg, resp)
        if st.session_state.get("match"):
            verdict_box(cfg, "matching")
    with tabs["raw"]:
        raw = json.dumps(resp, ensure_ascii=False, indent=2)
        st.download_button(
            "Download JSON", raw, file_name="kundali_preview.json", mime="application/json"
        )
        st.code(raw[:200_000], language="json")
    with tabs["compare"]:
        tab_compare(cfg)
    with tabs["horoscope"]:
        st.info(L("console.coming").replace("{stage}", "6"))
    with tabs["question"]:
        st.info(L("console.coming").replace("{stage}", "7A"))


# ---------------------------------------------------------------- accuracy pages


def golden_page(cfg: ConsoleConfig) -> None:
    st.title("Golden suite")
    st.write(
        f"Runs every case in `{cfg.golden_dir}` through the API. "
        "**Self-generated** cases come from Swiss Ephemeris itself and are **not independent "
        "verification**; only reference cases copied from JHora / Drik / AstroSage are."
    )
    if st.button("Run golden suite", type="primary", key="run_golden"):
        api = client(cfg)
        fresh = run_golden_suite(api, cfg.golden_dir)
        st.session_state.golden = fresh
        sm = summarise(fresh)
        try:
            v = api.version()
            store.record_run(
                cfg.database_url, engine_version=v["engine_version"], ruleset_version=v["ruleset_version"],
                run_by=st.session_state.user, details={r.id: r.passed for r in fresh}, **sm,
            )  # fmt: skip
        except (store.StoreError, ApiError) as exc:
            st.warning(f"Run not recorded: {exc}")
    results: list[Any] | None = st.session_state.get("golden")
    if not results:
        return
    sm = summarise(results)
    c = st.columns(4)
    c[0].metric("Passed", f"{sm['passed']} / {sm['total']}")
    c[1].metric("Independent", sm["independent"])
    c[2].metric("Self-generated", sm["self_generated"])
    c[3].metric("Failed", sm["total"] - sm["passed"])
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Kind": r.kind,
                    "Case": r.id,
                    "Type": "SELF-GENERATED (not independent)" if r.self_generated else "reference",
                    "Result": "PASS" if r.passed else "FAIL",
                    "Worst": (
                        f"{r.worst.item}: {r.worst.difference} (tol {r.worst.tolerance})"
                        if r.worst
                        else (r.error or "")
                    ),
                }  # fmt: skip
                for r in results
            ]
        ),
        hide_index=True,
        use_container_width=True,
    )
    for r in results:
        if not r.passed:
            with st.expander(f"FAIL {r.kind} {r.id}"):
                if r.error:
                    st.error(r.error)
                _diff_table([d for d in r.diffs if not d.ok] or r.diffs)


def dashboard_page(cfg: ConsoleConfig) -> None:
    st.title("Accuracy dashboard")
    golden: list[Any] = [
        *load_cases(cfg.golden_dir / "charts_d1.json"),
        *load_panchang_cases(cfg.golden_dir / "panchang.json"),
    ]
    c = st.columns(2)
    c[0].metric("Independent reference cases", sum(not g.self_generated for g in golden))
    c[1].metric("Self-generated cases", sum(g.self_generated for g in golden))
    try:
        run_rows = store.runs(cfg.database_url)
        note_rows = store.notes(cfg.database_url)
    except store.StoreError as exc:
        st.error(str(exc))
        return
    st.subheader("Golden-suite pass rate by engine version")
    if run_rows:
        df = pd.DataFrame(run_rows)
        st.bar_chart(df.groupby("engine_version")["pass_rate"].last())
        st.dataframe(df, hide_index=True)
    else:
        st.info("No golden runs recorded yet (Golden suite page).")
    st.subheader("Reviewer verdicts")
    if not note_rows:
        st.info("No verdicts yet.")
        return
    notes_df = pd.DataFrame(note_rows)
    notes_df["correct"] = notes_df["verdict"] == "correct"
    by_tab = notes_df.groupby("tab").agg(notes=("verdict", "size"), pct_correct=("correct", "mean"))
    by_tab["pct_correct"] = (100 * by_tab["pct_correct"]).round(1)
    st.write("**By tab**")
    st.dataframe(by_tab)
    rules = notes_df[notes_df["finding_id"] != ""]
    if not rules.empty:
        by_rule = rules.groupby("finding_id").agg(
            notes=("verdict", "size"), pct_correct=("correct", "mean")
        )
        by_rule["pct_correct"] = (100 * by_rule["pct_correct"]).round(1)
        st.write("**By rule**")
        st.dataframe(by_rule)
        wrong = sorted(set(rules.loc[rules["verdict"] == "incorrect", "finding_id"]))
        st.write("**Rules marked incorrect:** " + (", ".join(f"`{w}`" for w in wrong) or "none"))
    st.download_button(
        "Export all notes (CSV)",
        store.notes_csv(note_rows),
        file_name="review_notes.csv",
        mime="text/csv",
    )
    st.caption("The export contains chart inputs (birth details): store it securely.")


# ---------------------------------------------------------------- main


def main() -> None:
    st.set_page_config(page_title="Kundali Console", layout="wide")
    cfg = load_config()
    st.session_state.setdefault("lang", "en")
    if cfg.env not in ALLOWED_ENVS:
        st.error(f"The console runs only in {', '.join(ALLOWED_ENVS)} (KUNDALI_ENV={cfg.env}).")
        st.stop()
    if not cfg.users:
        st.error("No tester accounts configured (KUNDALI_CONSOLE_USERS).")
        st.stop()
    if not login(cfg):
        st.stop()
    page = st.navigation(
        [
            st.Page(lambda: kundali_page(cfg), title="Kundali", url_path="kundali", default=True),
            st.Page(lambda: golden_page(cfg), title="Golden suite", url_path="golden"),
            st.Page(lambda: dashboard_page(cfg), title="Accuracy dashboard", url_path="dashboard"),
        ]
    )
    page.run()


if __name__ == "__main__":  # streamlit runs the script as __main__
    main()
