"""Accuracy programme, Step 2: the Data collection page.

Tabs: Progress (team-wide counts against the 100-person target), Quick entry
(the birth on the Kundali page + past events; counts at once, checked
blind), Import (the template sheet: check, then import), Invite links (one
link per person; they enter their own details) and Review (participant
submissions wait here until approved). Everything goes through the internal
API (/v1/console/people, /imports, /invites, /submissions, /collection).
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd  # type: ignore[import-untyped]
import streamlit as st

from api.i18n import t
from tools.console.api_client import ApiClient, ApiError
from tools.console.question_pages import PAST_EVENTS, TIME_SOURCES, _pick, _today

SOURCES = ("friends_family", "astrologer_case", "beta_user", "other")
GENDERS = ("undisclosed", "female", "male", "other")
GROUPS = ("documented", "family_memory", "not_measured")
ROWS = 5
TEMPLATE = Path(__file__).with_name("collect_template.csv")


def _lang() -> str:
    return str(st.session_state.get("lang", "en"))


def L(key: str, **args: Any) -> str:  # noqa: N802 (short i18n helper, as in app.py)
    return t(key, _lang(), **args)


def _err(exc: ApiError) -> None:
    st.error(L("console.error.api", detail=str(exc)))


def _tester() -> str:
    return str(st.session_state.get("user", ""))


def collection_page(api: ApiClient) -> None:
    st.header(L("console_collect.title"))
    st.caption(L("console_collect.help"))
    try:
        pending = len(api.submissions(_tester()))
    except ApiError as exc:
        _err(exc)
        return
    review = L("console_collect.tab.review") + (f" ({pending})" if pending else "")
    tabs = st.tabs(
        [L("console_collect.tab.progress"), L("console_collect.tab.quick"),
         L("console_collect.tab.import"), L("console_collect.tab.invites"), review]
    )  # fmt: skip
    with tabs[0]:
        _progress(api)
    with tabs[1]:
        _quick_entry(api)
    with tabs[2]:
        _import(api)
    with tabs[3]:
        _invites(api)
    with tabs[4]:
        _review(api)


# ---------------------------------------------------------------- progress


def _progress(api: ApiClient) -> None:
    try:
        p = api.collection()
    except ApiError as exc:
        _err(exc)
        return
    c = st.columns(4)
    c[0].metric(L("console_collect.people"), f"{p['people']} / {p['target_people']}")
    c[1].metric(L("console_collect.consented"), p["people_consented"])
    c[2].metric(L("console_collect.pending"), p["pending_review"])
    c[3].metric(L("console_collect.events"), p["events"])
    st.progress(min(1.0, p["people"] / max(1, p["target_people"])))
    left, right = st.columns(2)
    with left:
        st.markdown(f"**{L('console_collect.by_source')}**")
        st.dataframe(
            pd.DataFrame(
                [{L("console_collect.col.source"): L(f"console_collect.source.{k}"),
                  L("console_collect.col.people"): n}  # fmt: skip
                 for k, n in sorted(p["by_source"].items(), key=lambda x: -x[1])]
            ),
            hide_index=True,
            use_container_width=True,
        )
    with right:
        st.markdown(f"**{L('console_collect.by_group')}**")
        st.dataframe(
            pd.DataFrame(
                [{L("console_collect.col.group"): L(f"console.ask.past.group_short.{g}"),
                  L("console_collect.col.people"): p["by_group"].get(g, 0)}  # fmt: skip
                 for g in GROUPS]
            ),
            hide_index=True,
            use_container_width=True,
        )
        st.caption(L("console_collect.group_note"))
    st.markdown(f"**{L('console_collect.by_topic')}**")
    st.dataframe(
        pd.DataFrame(
            [{L("console_collect.col.topic"): ("★ " if x["focus"] else "") + x["name"],
              L("console_collect.col.people"): x["people"],
              L("console_collect.col.events"): x["events"]}  # fmt: skip
             for x in p["topics"]]
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(L("console_collect.focus_note"))
    inv = p["invites"]
    st.caption(
        L("console_collect.invite_counts", open=inv["open"], used=inv["used"],
          expired=inv["expired"], revoked=inv["revoked"])  # fmt: skip
    )
    st.caption(L("console_collect.backtest_hint"))


# ---------------------------------------------------------------- quick entry


def _event_rows() -> list[dict[str, Any]]:
    """Five event rows: what happened, when, how exact."""
    events: list[dict[str, Any]] = []
    for i in range(ROWS):
        c = st.columns([1.4, 1, 1])
        kind = _pick(c[0], "selectbox", L("console_collect.event_n", n=i + 1),
                     ["", *PAST_EVENTS],
                     lambda e: t(f"life_event.{e}", _lang()) if e else "—", f"qe_type{i}")  # fmt: skip
        when = c[1].date_input(
            L("console_collect.event_date"), value=None, min_value=date(1900, 1, 1),
            max_value=_today(), key=f"qe_date{i}", format="DD/MM/YYYY",
        )  # fmt: skip
        prec = _pick(c[2], "selectbox", L("console_collect.precision"), ["month", "day", "year"],
                     lambda x: t(f"date_precision.{x}", _lang()), f"qe_prec{i}")  # fmt: skip
        if kind and when is not None:
            events.append({"type": kind, "date": when.isoformat(), "date_precision": prec})
    return events


def _quick_entry(api: ApiClient) -> None:
    body = st.session_state.get("body")
    if not body:
        st.info(L("console_collect.need_birth"))
        return
    birth = body["birth"]
    when = f"{birth['date']} {birth.get('time') or L('console_collect.time_unknown')}"
    st.markdown(L("console_collect.person", when=when, place=birth["place"]["name"]))
    st.caption(L("console_collect.quick_help"))
    with st.form("qe_form"):
        c = st.columns(3)
        label = c[0].text_input(
            L("console_collect.label"), value=st.session_state.get("name") or "", key="qe_label",
            help=L("console_collect.label_help"),
        )  # fmt: skip
        source = _pick(c[1], "selectbox", L("console_collect.source_label"), list(SOURCES),
                       lambda s: L(f"console_collect.source.{s}"), "qe_source")  # fmt: skip
        tsrc = _pick(c[2], "selectbox", L("console_learning.time_source"), ["", *TIME_SOURCES],
                     lambda s: t(f"console_learning.time_source_name.{s}", _lang()) if s
                     else L("console.ask.past.time_source_none"), "qe_tsrc")  # fmt: skip
        c2 = st.columns(3)
        gender = _pick(c2[0], "selectbox", L("console_collect.gender"), list(GENDERS),
                       lambda g: t(f"participant.gender.{g}", _lang()), "qe_gender")  # fmt: skip
        years = _pick(c2[1], "radio", L("console.ask.past.years_before"), ["2", "5"],
                      lambda n: L("console.ask.past.years_option", n=n), "qe_years",
                      horizontal=True)  # fmt: skip
        consent = c2[2].checkbox(L("console_collect.consent"), key="qe_consent",
                                 help=L("console_collect.consent_help"))  # fmt: skip
        st.markdown(f"**{L('console_collect.events_heading')}**")
        events = _event_rows()
        submitted = st.form_submit_button(L("console_collect.save_person"), type="primary")
    if submitted:
        if not label.strip():
            st.warning(L("console_collect.need_label"))
        elif not events:
            st.warning(L("console_collect.need_events"))
        else:
            req = {
                "tester": _tester(), "label": label.strip(), "birth": birth, "gender": gender,
                "birth_time_source": tsrc or None, "source": source,
                "training_consent": consent, "events": events, "years_before": int(years),
            }  # fmt: skip
            try:
                st.session_state.qe_result = api.add_person(req)
            except ApiError as exc:
                _err(exc)
    out = st.session_state.get("qe_result")
    if out:
        _person_result(out)


def _person_result(out: dict[str, Any], approved: bool = False) -> None:
    if approved:
        st.success(L("console_collect.approved_msg", n=out["events_existing"]))
    else:
        key = "console_collect.saved_new" if out["created"] else "console_collect.saved_existing"
        st.success(L(key, added=out["events_added"], existing=out["events_existing"]))
    st.caption(L(f"console.ask.past.group.{out['group']}"))
    rows = [
        {
            L("console.ask.past.event_type"): t(f"life_event.{c['event_type']}", _lang()),
            L("console.backtest.col.event_month"): c["event_month"][:7],
            L("console_collect.col.result"): (
                L("console_collect.hit", n=c["matched_window"]) if c["matched_window"]
                else L("console_collect.miss", d=c["distance"])
            ),
            L("console.backtest.col.rank"): c["rank"],
        }  # fmt: skip
        for c in out["checks"]
    ]
    if rows:
        st.markdown(f"**{L('console_collect.checks')}**")
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    for x in out["not_checked"]:
        st.caption(
            L(f"console_collect.not_checked.{x['reason']}",
              event=t(f"life_event.{x['type']}", _lang()), date=x["date"])  # fmt: skip
        )


# ---------------------------------------------------------------- import


def _import(api: ApiClient) -> None:
    st.caption(L("console_collect.import_help"))
    st.download_button(
        L("console_collect.template"), TEMPLATE.read_bytes(), file_name="kundali_people_template.csv",
        mime="text/csv", key="im_template",
    )  # fmt: skip
    with st.expander(L("console_collect.columns")):
        st.markdown(L("console_collect.columns_text"))
    up = st.file_uploader(L("console_collect.upload"), type=["csv"], key="im_file")
    skip = st.checkbox(L("console_collect.skip_invalid"), key="im_skip")
    c = st.columns(2)
    check = c[0].button(L("console_collect.check"), key="im_check", use_container_width=True)
    go = c[1].button(L("console_collect.import"), key="im_go", type="primary",
                     use_container_width=True, disabled=up is None)  # fmt: skip
    if (check or go) and up is not None:
        text = up.getvalue().decode("utf-8-sig", errors="replace")
        req = {"tester": _tester(), "csv": text, "dry_run": not go, "skip_invalid": skip}
        try:
            st.session_state.im_result = api.import_sheet(req)
        except ApiError as exc:
            _err(exc)
    out = st.session_state.get("im_result")
    if not out:
        return
    st.markdown(L("console_collect.sheet", rows=out["rows"], people=out["people"],
                  errors=len(out["errors"])))  # fmt: skip
    if out["errors"]:
        st.warning(L("console_collect.has_errors"))
        _problems(out["errors"])
    if out["warnings"]:
        st.caption(L("console_collect.warnings"))
        _problems(out["warnings"])
    s = out.get("summary")
    if out["imported"] and s:
        st.success(L("console_collect.imported", people=s["people_created"],
                     existing=s["people_existing"], events=s["events_created"],
                     eligible=s["training_eligible"]))  # fmt: skip
        st.caption(L("console_collect.backtest_hint"))
    elif not out["errors"]:
        st.info(L("console_collect.ready"))


def _problems(items: list[dict[str, Any]]) -> None:
    st.dataframe(
        pd.DataFrame(
            [{L("console_collect.col.row"): x["row"], L("console_collect.col.column"): x["column"],
              L("console_collect.col.problem"): x["message"]} for x in items]  # fmt: skip
        ),
        hide_index=True,
        use_container_width=True,
    )


# ---------------------------------------------------------------- invite links


def _invites(api: ApiClient) -> None:
    st.caption(L("console_collect.invite_help"))
    with st.form("inv_form"):
        c = st.columns([1.5, 1, 1, 1])
        label = c[0].text_input(L("console_collect.invite_label"), key="inv_label",
                                help=L("console_collect.invite_label_help"))  # fmt: skip
        source = _pick(c[1], "selectbox", L("console_collect.source_label"), list(SOURCES),
                       lambda s: L(f"console_collect.source.{s}"), "inv_source")  # fmt: skip
        page_lang = _pick(c[2], "selectbox", L("console_collect.page_language"), ["en", "hi"],
                          lambda x: {"en": "English", "hi": "हिन्दी"}[x], "inv_lang")  # fmt: skip
        days = c[3].number_input(L("console_collect.days_valid"), 1, 60, 14, key="inv_days")
        made = st.form_submit_button(L("console_collect.create_link"), type="primary")
    if made:
        if not label.strip():
            st.warning(L("console_collect.need_label"))
        else:
            try:
                inv = api.create_invite({"tester": _tester(), "label": label.strip(),
                                         "source": source, "language": page_lang,
                                         "days_valid": int(days)})  # fmt: skip
                st.session_state.inv_new = inv
            except ApiError as exc:
                _err(exc)
    new = st.session_state.get("inv_new")
    if new and new.get("url"):
        st.success(L("console_collect.link_ready", label=new["label"]))
        st.code(new["url"], language=None)
        st.caption(L("console_collect.link_once"))
    try:
        items = api.invites(_tester())
    except ApiError as exc:
        _err(exc)
        return
    if not items:
        st.caption(L("console_collect.no_links"))
        return
    st.dataframe(
        pd.DataFrame(
            [{L("console_collect.invite_label"): x["label"],
              L("console_collect.col.status"): L(f"console_collect.status.{x['status']}"),
              L("console_collect.col.created"): x["created_at"][:10],
              L("console_collect.col.expires"): x["expires_at"][:10],
              L("console_collect.col.used"): (x["used_at"] or "")[:10]}  # fmt: skip
             for x in items]
        ),
        hide_index=True,
        use_container_width=True,
    )
    open_ = [x for x in items if x["status"] == "open"]
    if open_:
        by_id = {x["id"]: x for x in open_}
        c = st.columns([2, 1])
        pick = c[0].selectbox(L("console_collect.revoke_pick"), list(by_id),
                              format_func=lambda i: by_id[i]["label"], key="inv_revoke_pick")  # fmt: skip
        if c[1].button(L("console_collect.revoke"), key="inv_revoke", use_container_width=True):
            try:
                api.revoke_invite(pick, _tester())
                st.rerun()
            except ApiError as exc:
                _err(exc)


# ---------------------------------------------------------------- review


def _review(api: ApiClient) -> None:
    st.caption(L("console_collect.review_help"))
    done = st.session_state.pop("rv_done", None)
    if done:
        _person_result(done, approved=True)
    try:
        items = api.submissions(_tester())
    except ApiError as exc:
        _err(exc)
        return
    if not items:
        st.info(L("console_collect.no_submissions"))
        return
    for s in items:
        b = s["birth"]
        title = L("console_collect.submission", label=s["label"], when=s["submitted_at"][:10])
        with st.expander(title, expanded=len(items) == 1):
            src = s["birth_time_source"]
            st.markdown(
                "\n".join(
                    f"- {x}"
                    for x in (
                        L("console_collect.sub_birth", date=b["date"],
                          time=b.get("time") or L("console_collect.time_unknown"),
                          place=b["place"]["name"]),  # fmt: skip
                        L("console_collect.sub_time_source",
                          source=t(f"console_learning.time_source_name.{src}", _lang()) if src
                          else L("console.ask.past.time_source_none")),  # fmt: skip
                        L(f"console.ask.past.group.{s['group']}"),
                        L("console_collect.sub_source",
                          source=L(f"console_collect.source.{s['source'] or 'other'}")),  # fmt: skip
                    )
                )
            )
            st.dataframe(
                pd.DataFrame(
                    [{L("console.ask.past.event_type"): t(f"life_event.{e['type']}", _lang()),
                      L("console_collect.event_date"): e["date"],
                      L("console_collect.precision"): t(f"date_precision.{e['date_precision']}",
                                                        _lang())}  # fmt: skip
                     for e in s["events"]]
                ),
                hide_index=True,
                use_container_width=True,
            )
            tid = s["test_profile_id"]
            c = st.columns([1, 1, 1])
            if c[0].button(L("console_collect.approve"), key=f"rv_ok_{tid}", type="primary",
                           use_container_width=True):  # fmt: skip
                try:
                    st.session_state.rv_done = api.approve_submission(tid, _tester())
                    st.rerun()
                except ApiError as exc:
                    _err(exc)
            sure = c[1].checkbox(L("console_collect.reject_sure"), key=f"rv_sure_{tid}")
            if c[2].button(L("console_collect.reject"), key=f"rv_no_{tid}", disabled=not sure,
                           use_container_width=True):  # fmt: skip
                try:
                    api.reject_submission(tid, _tester())
                    st.rerun()
                except ApiError as exc:
                    _err(exc)
