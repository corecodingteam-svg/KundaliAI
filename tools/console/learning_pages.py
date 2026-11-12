"""Console pages for Stage 7: life events, check-ins, consent (per saved test
profile) and the read-only learning summary. Everything goes through the
internal API (/v1/console/...)."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pandas as pd  # type: ignore[import-untyped]
import streamlit as st

from api.i18n import t
from horoscope.periods import IST
from tools.console import store
from tools.console.api_client import ApiClient, ApiError
from tools.console.config import ConsoleConfig

EVENT_TYPES = (
    "marriage", "engagement", "divorce", "childbirth", "first_job", "job_change", "promotion",
    "job_loss", "business_start", "relocation", "foreign_travel", "property_purchase",
    "vehicle_purchase", "education_milestone", "major_illness", "surgery", "accident",
    "death_of_parent", "financial_gain", "financial_loss", "legal_case", "spiritual_initiation",
    "other",
)  # fmt: skip
OUTCOMES = ("happened", "partly", "did_not_happen", "not_sure")
CONSENT_VERSION = "2026-11-v1"
TIME_SOURCES = ("birth_certificate", "hospital_record", "family_memory", "estimate")


def _lang() -> str:
    return str(st.session_state.get("lang", "en"))


def L(key: str, **args: Any) -> str:  # noqa: N802 (short i18n helper, as in app.py)
    return t(key, _lang(), **args)


def _fmt(prefix: str) -> Any:
    """format_func with the language bound now (not when Streamlit calls it)."""
    lang = _lang()
    return lambda k: t(f"{prefix}.{k}", lang) if k else "—"


def _err(exc: ApiError) -> None:
    st.error(L("console.error.api", detail=str(exc)))


def _pick_subject(cfg: ConsoleConfig, api: ApiClient) -> dict[str, Any] | None:
    try:
        profiles = store.list_profiles(cfg.database_url, st.session_state.get("user"))
        subjects = {s["test_profile_id"]: s for s in api.subjects()}
    except (store.StoreError, ApiError) as exc:
        st.error(str(exc))
        return None
    if not profiles:
        st.info(L("console_learning.no_profiles"))
        return None
    labels = {p[0]: L("console.profile_label", name=p[1], tester=p[2]) for p in profiles}
    pick = st.selectbox(L("console.load_profile"), list(labels), format_func=labels.__getitem__)
    subject = subjects.get(pick)
    if subject is None or subject["profile_id"] is None:
        st.info(L("console_learning.enable_hint"))
        c: Sequence[Any] = st.columns(2)
        src = c[0].selectbox(
            L("console_learning.time_source"),
            ["", *TIME_SOURCES],
            format_func=_fmt("console_learning.time_source_name"),
        )
        rod = c[1].selectbox(L("console_learning.rodden"), ["", "AA", "A", "B", "C", "DD"])
        if st.button(L("console_learning.enable"), key="lp_enable"):
            body = {"birth_time_source": src or None, "rodden_rating": rod or None}
            try:
                subject = api.create_subject(pick, body)
                st.rerun()
            except ApiError as exc:
                _err(exc)
        return None
    return subject


def _consent(api: ApiClient, s: dict[str, Any]) -> None:
    st.subheader(L("console_learning.consent"))
    st.caption(L("consent.training.v1"))
    current = bool(s["consent"] and s["consent"]["training_consent"])
    st.write(
        L("console_learning.consent_state", state=L("common.yes") if current else L("common.no"))
        + (
            f" · {s['consent']['consent_text_version']} · {s['consent']['updated_at']}"
            if s["consent"]
            else ""
        )
    )
    label = "console_learning.withdraw" if current else "console_learning.grant"
    if st.button(L(label), key="lp_consent"):
        try:
            api.set_consent(s["profile_id"], not current, CONSENT_VERSION)
            st.rerun()
        except ApiError as exc:
            _err(exc)


def _events(api: ApiClient, pid: str) -> None:  # noqa: PLR0915 (one widget per line)
    st.subheader(L("console_learning.events"))
    try:
        events = api.events(pid)
    except ApiError as exc:
        _err(exc)
        return
    if events:
        df = pd.DataFrame(
            [
                {
                    L("console_learning.col.type"): L(f"life_event.{e['type']}"),
                    L("console_learning.col.date"): e["date"],
                    L("console_learning.col.precision"): L(f"date_precision.{e['date_precision']}"),
                    L("console_learning.col.source"): L(f"event_source.{e['source']}"),
                    L("console_learning.col.verified"): e["verified"],
                    "id": e["id"],
                }
                for e in events
            ]
        )
        st.dataframe(df, hide_index=True)
        ids = {e["id"]: f"{L('life_event.' + e['type'])} {e['date']}" for e in events}
        c: Sequence[Any] = st.columns(3)
        eid = c[0].selectbox(L("console_learning.event"), list(ids), format_func=ids.__getitem__)
        if c[1].button(L("console_learning.verify"), key="lp_verify"):
            try:
                current = next(e for e in events if e["id"] == eid)["verified"]
                api.verify_event(pid, eid, not current)
                st.rerun()
            except ApiError as exc:
                _err(exc)
        if c[2].button(L("console_learning.delete"), key="lp_delete"):
            try:
                api.delete_event(pid, eid)
                st.rerun()
            except ApiError as exc:
                _err(exc)
    else:
        st.info(L("console_learning.no_events"))
    with st.form("add_event"):
        c = st.columns(4)
        etype = c[0].selectbox(
            L("console_learning.col.type"), EVENT_TYPES, format_func=_fmt("life_event")
        )
        when = c[1].date_input(
            L("console_learning.col.date"),
            value=date(2015, 1, 1),
            min_value=date(1800, 1, 2),
            format="DD/MM/YYYY",
        )
        prec = c[2].selectbox(
            L("console_learning.col.precision"),
            ("day", "month", "year"),
            format_func=_fmt("date_precision"),
        )
        src = c[3].selectbox(
            L("console_learning.col.source"),
            ("astrologer", "user", "import"),
            format_func=_fmt("event_source"),
        )
        note = st.text_input(L("console_learning.note"), max_chars=500)
        if st.form_submit_button(L("console_learning.add_event")):
            body = {"type": etype, "date": when.isoformat(), "date_precision": prec,
                    "note": note or None, "source": src}  # fmt: skip
            try:
                api.add_event(pid, body)
                st.rerun()
            except ApiError as exc:
                _err(exc)
    with st.expander(L("console_learning.batch")):
        st.caption(L("console_learning.batch_hint"))
        seed = pd.DataFrame(
            {"type": ["first_job", "marriage", "relocation"], "date": ["2012-07-01", "2016-02-14", "2019-01-01"],
             "date_precision": ["month", "day", "year"]}  # fmt: skip
        )
        rows = st.data_editor(seed, num_rows="dynamic", key="batch_rows")
        if st.button(L("console_learning.add_batch"), key="lp_batch"):
            events_in = [
                {"type": r["type"], "date": str(r["date"]), "date_precision": r["date_precision"]}
                for r in rows.to_dict("records")
                if r.get("type")
            ]
            try:
                api.add_events(pid, events_in)
                st.rerun()
            except ApiError as exc:
                _err(exc)


def _predictions(api: ApiClient, pid: str) -> None:
    st.subheader(L("console_learning.predictions"))
    c: Sequence[Any] = st.columns(3)
    period = c[0].selectbox(L("console_learning.period"), ("daily", "weekly", "monthly", "quarterly", "yearly"), index=1, format_func=_fmt("period"))  # fmt: skip
    on = c[1].date_input(
        L("console_learning.horoscope_date"),
        value=datetime.now(UTC).astimezone(IST).date() - timedelta(days=14),
        format="DD/MM/YYYY",
    )
    if c[2].button(L("console_learning.store_horoscope"), key="lp_store"):
        try:
            out = api.store_horoscope(pid, period, on.isoformat())
            st.session_state["stored_horoscope"] = out["horoscope"]
            st.success(L("console_learning.stored", n=out["stored"]))
        except ApiError as exc:
            _err(exc)
    h = st.session_state.get("stored_horoscope")
    if h:
        c = st.columns(2)
        for col, reaction in zip(c, ("up", "down"), strict=True):
            if col.button(L(f"reaction.{reaction}"), key=f"react_{reaction}"):
                body = {"scope": "profile", "profile_id": pid, "period": h["period"],
                        "start_date": h["start"], "reaction": reaction}  # fmt: skip
                try:
                    api.react(pid, body)
                    st.toast(L("console_learning.reaction_saved"))
                except ApiError as exc:
                    _err(exc)
        st.caption(L("console_learning.reaction_hint"))
    try:
        preds = api.predictions(pid)
        pending = api.pending(pid)
    except ApiError as exc:
        _err(exc)
        return
    if preds:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        L("console_learning.col.area"): L(f"life_area.{p['area']}"),
                        L(
                            "console_learning.col.window"
                        ): f"{p['window_start']} – {p['window_end']}",
                        L("console_learning.col.kind"): p["kind"],
                        L("console_learning.col.live"): p["score"],
                        L("console_learning.col.shadow"): (p["shadow"] or {}).get("score"),
                        L("console_learning.col.status"): L(f"feedback.status.{p['status']}"),
                        L("console_learning.col.outcome"): (
                            L(f"feedback.outcome.{p['outcome']}") if p["outcome"] else ""
                        ),
                    }
                    for p in preds
                ]
            ),
            hide_index=True,
        )
    st.subheader(L("console_learning.pending"))
    if not pending:
        st.info(L("console_learning.no_pending"))
    for p in pending:
        c = st.columns([3, 2, 1])
        c[0].write(p["text"])
        outcome = c[1].selectbox(
            L("console_learning.answer"), OUTCOMES, key=f"o_{p['prediction_id']}",
            format_func=_fmt("feedback.outcome"),
        )  # fmt: skip
        if c[2].button(L("console_learning.save"), key=f"s_{p['prediction_id']}"):
            try:
                api.feedback(p["prediction_id"], outcome)
                st.rerun()
            except ApiError as exc:
                _err(exc)


def events_page(cfg: ConsoleConfig, api: ApiClient) -> None:
    st.title(L("console.page.events"))
    s = _pick_subject(cfg, api)
    if s is None:
        return
    elig = L(f"learning.eligibility.{s['eligibility_reason']}")
    st.write(
        L(
            "console_learning.subject_line",
            eligible=L("common.yes") if s["training_eligible"] else L("common.no"),
            reason=elig,
            events=s["counts"]["events"],
            predictions=s["counts"]["predictions"],
            feedback=s["counts"]["feedback"],
        )
    )
    _consent(api, s)
    _events(api, s["profile_id"])
    _predictions(api, s["profile_id"])


def learning_page(api: ApiClient) -> None:
    st.title(L("console.page.learning"))
    try:
        d = api.learning()
    except ApiError as exc:
        _err(exc)
        return
    c: Sequence[Any] = st.columns(3)
    c[0].metric(L("console_learning.flag"), L("common.yes") if d["live"] else L("common.no"))
    c[1].metric(L("console_learning.model_in_force"), d["model_version"])
    c[2].metric(L("console_learning.shadow_model"), d["shadow_model_version"] or "—")
    st.caption(L("console_learning.shadow_hint"))
    st.subheader(L("console_learning.data_volume"))
    st.dataframe(pd.DataFrame([d["data_volume"] | {"👍": d["reactions"].get("up", 0), "👎": d["reactions"].get("down", 0)}]), hide_index=True)  # fmt: skip
    st.subheader(L("console_learning.models"))
    if d["models"]:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "id": m["id"],
                        "name": m["name"],
                        "status": L(f"learning.status.{m['status']}"),
                        "promotable": m["promotable"],
                        "snapshot": (m["snapshot_hash"] or "")[:12],
                        "created_at": m["created_at"],
                    }  # fmt: skip
                    for m in d["models"]
                ]
            ),
            hide_index=True,
        )
    else:
        st.info(L("console_learning.no_models"))
    st.subheader(L("console_learning.runs"))
    if d["runs"]:
        st.dataframe(
            pd.DataFrame(
                [{"kind": r["kind"], "status": r["status"], "snapshot": (r["snapshot_hash"] or "")[:12],
                  "model": r["model_version"] or "", "created_at": r["created_at"],
                  "summary": str(r["summary"])} for r in d["runs"]]  # fmt: skip
            ),
            hide_index=True,
        )
    else:
        st.info(L("console_learning.no_runs"))
