"""Kundali page → Reports tab (ADR 0011): the birth-chart report from the
API (POST /v1/charts/preview/report). Sub-tabs: Doshas, Yogas, Sade Sati &
Dhaiya, Key events. The console only displays; every value comes from the
engine."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

import altair as alt
import pandas as pd  # type: ignore[import-untyped]
import streamlit as st

from api.i18n import t
from tools.console.api_client import ApiClient, ApiError
from tools.console.config import ConsoleConfig

BADGE = {"present": "red", "mild": "orange", "cancelled": "gray", "absent": "gray"}
LEVEL = {"strong": "green", "moderate": "blue", "weak": "gray", "cancelled": "gray"}
INTENSITY = {"major": "red", "moderate": "orange", "minor": "gray"}


def _lang() -> str:
    return str(st.session_state.get("lang", "en"))


def L(key: str, **args: Any) -> str:  # noqa: N802 (short i18n helper, as in app.py)
    return t(key, _lang(), **args)


def _badge(color: str, text: str) -> str:
    return f":{color}-badge[{text}]"


def _report(api: ApiClient) -> dict[str, Any] | None:
    """The report for the computed birth, cached per birth, settings and language."""
    body = st.session_state.get("body")
    if not body:
        return None
    req = {k: body[k] for k in ("birth", "settings", "at") if k in body}
    key = json.dumps([req, _lang()], sort_keys=True, default=str)
    cache = st.session_state.setdefault("report_cache", {})
    if key not in cache:
        try:
            cache.clear()
            cache[key] = api.report_preview(req)
        except ApiError as exc:
            st.error(L("console.error.api", detail=str(exc)))
            return None
    return dict(cache[key])


def reports_tab(cfg: ConsoleConfig, api: ApiClient) -> None:
    r = _report(api)
    if r is None:
        return
    s = r["summary"]
    c = st.columns(4)
    c[0].metric(L("console.report.doshas_present"), s["doshas_present"],
                help=L("console.report.doshas_help", mild=s["doshas_mild"],
                       cancelled=s["doshas_cancelled"]))  # fmt: skip
    c[1].metric(L("console.report.yogas_notable"), s["yogas_notable"],
                help=L("console.report.yogas_help", n=s["yogas_present"]))  # fmt: skip
    c[2].metric(L("console.report.sade_sati"),
                L("console.report.sade_sati_now" if s["sade_sati_now"] else "console.report.sade_sati_not"),
                help=s["sade_sati_text"])  # fmt: skip
    c[3].metric(L("console.report.events"), len(r["key_events"]))
    st.caption(s["sade_sati_text"] + (f" · {L('console.report.next_event')}: {s['next_event']}"
                                      if s["next_event"] else ""))  # fmt: skip
    sub = st.tabs(
        [L(f"console.report.tab.{k}") for k in ("doshas", "yogas", "sade_sati", "events")]
    )
    with sub[0]:
        _doshas(r)
    with sub[1]:
        _yogas(r)
    with sub[2]:
        _sade_sati(r)
    with sub[3]:
        _events(r)
    st.caption(r["disclaimer"])


# ---------------------------------------------------------------- doshas


def _rule_body(rule: dict[str, Any]) -> None:
    st.write(rule["interpretation"])
    if rule["reasons"]:
        st.markdown("\n".join(f"- {x}" for x in rule["reasons"]))
    if rule["cancellations"]:
        st.markdown(f"**{L('console.report.cancelled_by')}**")
        st.markdown("\n".join(f"- {x}" for x in rule["cancellations"]))
    if rule["timing"]:
        st.caption(f"⏳ {rule['timing']}")
    st.caption(f"{L('console.report.source')}: {rule['source']}")


def _doshas(r: dict[str, Any]) -> None:
    shown = [d for d in r["doshas"] if d["status"] != "absent"]
    absent = [d["name"] for d in r["doshas"] if d["status"] == "absent"]
    if not shown:
        st.success(L("console.report.no_doshas"))
    for d in shown:
        with st.container(border=True):
            st.markdown(f"#### {d['name']} {_badge(BADGE[d['status']], d['status_text'])}")
            if d["details"]:
                st.markdown("\n".join(f"- {x}" for x in d["details"]))
            for rule in d["rules"]:
                label = rule["name"] if len(d["rules"]) > 1 or rule["name"] != d["name"] else ""
                if label:
                    st.markdown(f"**{label}**")
                _rule_body(rule)
            if d["note"]:
                st.info(d["note"])
            if d["remedies"]:
                with st.expander(L("console.report.remedies")):
                    st.markdown("\n".join(f"- {x}" for x in d["remedies"]))
                    st.caption(r["remedies_disclaimer"])
    if absent:
        st.caption(f"{L('console.report.not_present')}: {', '.join(absent)}")


# ---------------------------------------------------------------- yogas


def _yoga_card(y: dict[str, Any], group: str) -> None:
    level = y["strength_level"]
    tags = [_badge(LEVEL.get(level, "gray"), L(f"console.report.level.{level}"))]
    if y["secondary"]:
        tags.append(_badge("gray", L("console.report.secondary")))
    with st.container(border=True):
        st.markdown(f"**{y['name']}** {' '.join(tags)}")
        st.caption(group)
        _rule_body(y)


def _yogas(r: dict[str, Any]) -> None:
    notable = [(y, g["name"]) for g in r["yogas"] for y in g["rules"] if y["notable"]]
    st.markdown(f"#### {L('console.report.notable')}")
    if notable:
        for y, group in sorted(notable, key=lambda x: -x[0]["strength"]):
            _yoga_card(y, group)
    else:
        st.caption(L("console.report.no_notable"))
    st.markdown(f"#### {L('console.report.all_yogas')}")
    st.caption(L("console.report.all_yogas_help"))
    for g in r["yogas"]:
        title = L("console.report.group_count", name=g["name"], n=g["present"])
        with st.expander(title, expanded=False):
            if not g["rules"]:
                st.caption(L("console.report.none_in_group"))
            for y in g["rules"]:
                _yoga_card(y, g["name"])


# ---------------------------------------------------------------- Sade Sati


def _d(iso: str) -> str:
    """DD/MM/YYYY, as everywhere in the console."""
    return date.fromisoformat(iso).strftime("%d/%m/%Y")


def _sade_sati(r: dict[str, Any]) -> None:
    rows = []
    for c in r["sade_sati"]:
        for p in c["phases"]:
            rows.append({"row": L("console.report.cycle", n=c["number"]),
                         "kind": L("console.report.phase", n=p["phase"]),
                         "start": p["start"], "end": p["end"]})  # fmt: skip
    for d in r["dhaiya"]:
        rows.append({"row": d["name"], "kind": d["name"], "start": d["start"], "end": d["end"]})
    if not rows:
        st.caption(L("console.report.no_sade_sati"))
        return
    df = pd.DataFrame(rows)
    df["start"], df["end"] = pd.to_datetime(df["start"]), pd.to_datetime(df["end"])
    bars = (
        alt.Chart(df)
        .mark_bar(cornerRadius=3)
        .encode(
            x=alt.X("start:T", title=None),
            x2="end:T",
            y=alt.Y("row:N", title=None, sort=None, axis=alt.Axis(labelLimit=260)),
            color=alt.Color("kind:N", title=None),
            tooltip=["kind:N", "start:T", "end:T"],
        )
    )
    today = (
        alt.Chart(pd.DataFrame([{"d": pd.Timestamp(r["as_of"])}]))
        .mark_rule(color="#e03131", strokeDash=[4, 3])
        .encode(x="d:T")
    )
    st.altair_chart((bars + today).properties(height=60 + 28 * df["row"].nunique()),
                    use_container_width=True)  # fmt: skip
    st.caption(L("console.report.today_marker"))
    table = [
        {L("console.report.col.cycle"): c["number"],
         L("console.report.col.start"): _d(c["start"]), L("console.report.col.end"): _d(c["end"]),
         L("console.report.col.age"): f"{c['age_start']:.0f}–{c['age_end']:.0f}",
         L("console.report.col.status"): L("console.report.status."
                                           + ("now" if c["current"] else "past" if c["past"] else "future"))}  # fmt: skip
        for c in r["sade_sati"]
    ]
    st.dataframe(pd.DataFrame(table), hide_index=True, use_container_width=True)
    if r["dhaiya"]:
        st.markdown(f"**{L('console.report.dhaiya')}**")
        st.dataframe(
            pd.DataFrame(
                [{L("console.report.col.kind"): d["name"], L("console.report.col.start"): _d(d["start"]),
                  L("console.report.col.end"): _d(d["end"]),
                  L("console.report.col.age"): f"{d['age_start']:.0f}"} for d in r["dhaiya"]]  # fmt: skip
            ),
            hide_index=True,
            use_container_width=True,
        )


# ---------------------------------------------------------------- key events


def _events(r: dict[str, Any]) -> None:
    events = r["key_events"]
    kinds = sorted({e["kind"] for e in events})
    c = st.columns([2, 1])
    labels = [L(f"console.report.kind.{k}") for k in kinds]
    picked = c[0].multiselect(L("console.report.filter"), labels, default=labels,
                              key=f"rep_kinds_{_lang()}")  # fmt: skip
    chosen = {k for k, lbl in zip(kinds, labels, strict=True) if lbl in picked}
    show_past = c[1].toggle(L("console.report.show_past"), value=True, key="rep_past")
    rows = [e for e in events if e["kind"] in chosen and (show_past or not e["past"])]
    if not rows:
        st.caption(L("console.report.no_events"))
        return
    st.caption(L("console.report.events_help"))
    year = None
    for e in rows:
        y = date.fromisoformat(e["start"]).year
        if y != year:
            st.markdown(f"##### {y}")
            year = y
        dim = "gray" if e["past"] else INTENSITY[e["intensity"]]
        when = date.fromisoformat(e["start"]).strftime("%d/%m/%Y")
        badge = _badge(dim, L("console.report.intensity." + e["intensity"]))
        age = L("console.report.age", age=round(e["age"]))
        st.markdown(f"{badge} **{e['title']}** · {when} · {age}  \n{e['text']}")
