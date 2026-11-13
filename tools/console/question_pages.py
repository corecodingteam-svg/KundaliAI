"""Console part 2 (Stage 7A): the "Ask a Question" tab and the Backtest page.
Everything goes through the internal API (/v1/questions/preview,
/v1/console/profiles/{id}/questions, /v1/console/backtests)."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime
from typing import Any

import altair as alt
import pandas as pd  # type: ignore[import-untyped]
import streamlit as st

from api.i18n import t
from horoscope.periods import IST
from horoscope.questions.config import TOPICS
from tools.console import store
from tools.console.api_client import ApiClient, ApiError
from tools.console.config import ConsoleConfig

QTYPES = ("when", "will", "period_outlook")
VERDICTS = ("agree", "disagree", "unsure")
FACTORS = ("dasha", "double_transit", "bindus", "rules", "prior")
# Step 1 of the accuracy programme: past events the engine can time, the
# owner's first topics (marriage, job, childbirth, relocation, property) first.
PAST_EVENTS = ("marriage", "engagement", "first_job", "job_change", "promotion", "childbirth",
               "relocation", "foreign_travel", "property_purchase", "vehicle_purchase",
               "business_start", "education_milestone", "financial_gain", "legal_case")  # fmt: skip
TIME_SOURCES = ("birth_certificate", "hospital_record", "family_memory", "estimate")
BT_TOPICS = ("marriage", "career_job", "business", "finance_wealth", "property_vehicle",
             "foreign_travel_settlement", "education", "childbirth", "legal_matters")  # fmt: skip


def _lang() -> str:
    return str(st.session_state.get("lang", "en"))


def L(key: str, **args: Any) -> str:  # noqa: N802 (short i18n helper, as in app.py)
    return t(key, _lang(), **args)


def _fmt(prefix: str, auto: str) -> Any:
    lang = _lang()
    return lambda k: t(f"{prefix}.{k}", lang) if k else t(auto, lang)


def _pick(
    host: Any, widget: str, label: str, options: list[str], name: Any, key: str, **kw: Any
) -> str:
    """Selectbox/radio showing translated labels (no format_func, which the
    Streamlit test runner does not replay), keyed per language."""
    labels = [name(o) for o in options]
    shown = getattr(host, widget)(label, labels, key=f"{key}_{_lang()}", **kw)
    return str(options[labels.index(shown)]) if shown in labels else options[0]


def _today() -> date:
    return datetime.now(UTC).astimezone(IST).date()


def _subject_for_loaded_profile(api: ApiClient) -> str | None:
    """Birth profile id when the loaded saved profile is a console subject."""
    pick = st.session_state.get("p1_profile_pick")
    if not pick or pick == "—":
        return None
    try:
        for s in api.subjects():
            if s["test_profile_id"] == pick and s["profile_id"]:
                return str(s["profile_id"])
    except ApiError:
        return None
    return None


# ---------------------------------------------------------------- ask a question


def ask_tab(cfg: ConsoleConfig, api: ApiClient) -> None:
    body = st.session_state.get("body")
    if not body:
        return
    st.subheader(L("console.ask.header"))
    mode = _pick(st, "radio", L("console.ask.mode"), ["future", "past"],
                 lambda m: L(f"console.ask.mode_{m}"), "ask_kind", horizontal=True)  # fmt: skip
    if mode == "past":
        past_view(cfg, api)
        return
    with st.form("ask_form"):
        text = st.text_input(
            L("console.ask.text"), placeholder=L("console.ask.placeholder"), key="ask_text"
        )
        c = st.columns(3)
        topic = _pick(c[0], "selectbox", L("console.ask.topic"), ["", *TOPICS],
                      _fmt("question.topic", "console.ask.topic_auto"), "ask_topic")  # fmt: skip
        qtype = _pick(c[1], "selectbox", L("console.ask.type"), ["", *QTYPES],
                      _fmt("question.type", "console.ask.type_auto"), "ask_type")  # fmt: skip
        years = c[2].slider(L("console.ask.range"), 1, 15, 5, key="ask_years")
        c2 = st.columns(3)
        as_of = c2[0].date_input(
            L("console.ask.as_of"), value=_today(), key="ask_as_of", format="DD/MM/YYYY"
        )
        mode = _pick(c2[1], "radio", L("console.ask.karaka_mode"), ["neutral", "traditional"],
                     lambda m: L(f"console.ask.karaka_{m}"), "ask_mode", horizontal=True)  # fmt: skip
        gender = c2[2].selectbox(L("console.ask.gender"), ["", "female", "male"], key="ask_gender")
        relation = _pick(st, "radio", L("console.ask.relation"), ["self", "family"],
                         lambda r: L(f"console.ask.relation_{r}"), "ask_relation",
                         horizontal=True)  # fmt: skip
        subject = _subject_for_loaded_profile(api)
        save = st.checkbox(L("console.ask.store"), key="ask_store", disabled=subject is None)
        if subject is None:
            st.caption(L("console.ask.store_unavailable"))
        submitted = st.form_submit_button(L("console.ask.submit"), type="primary")
    if submitted:
        q: dict[str, Any] = {"range_months": years * 12}
        if text.strip():
            q["text"] = text.strip()
        if topic:
            q["topic"] = topic
        if qtype:
            q["question_type"] = qtype
        if "text" not in q and "topic" not in q:
            st.warning(L("console.ask.choose_topic"))
            return
        try:
            if save and subject:
                resp = api.ask_subject(
                    subject, {**q, "as_of": as_of.isoformat(), "karaka_mode": mode}
                )
                st.success(L("console.ask.stored", id=resp["data"]["question_id"],
                             count=len(resp["data"]["prediction_ids"])))  # fmt: skip
                prev = api.question_preview(_preview_body(body, q, as_of, mode, gender, relation))
                st.session_state.qa = prev
            else:
                st.session_state.qa = api.question_preview(
                    _preview_body(body, q, as_of, mode, gender, relation)
                )
        except ApiError as exc:
            st.error(L("console.error.api", detail=str(exc)))
            return
    shown = st.session_state.get("qa")
    if shown:
        _answer_view(cfg, shown)


def _preview_body(
    body: dict[str, Any], q: dict[str, Any], as_of: date, mode: str, gender: str, relation: str
) -> dict[str, Any]:
    return {
        "birth": body["birth"],
        "settings": body.get("settings", {}),
        "question": q,
        "as_of": as_of.isoformat(),
        "karaka_mode": mode,
        "gender": gender or None,
        "working": True,
        "relation": relation,
    }


# ---------------------------------------------------------------- past events (blind check)


def past_view(cfg: ConsoleConfig, api: ApiClient) -> None:
    """Step 1 of the accuracy programme: the engine predicts blind (as of
    2 or 5 years before, from the birth chart only), then the real date is
    scored. The event is saved as a life event and a backtest result."""
    ss = st.session_state
    pick = ss.get("p1_profile_pick")
    if not pick or pick == "—":
        st.info(L("console.ask.past.need_profile"))
        return
    st.caption(L("console.ask.past.help"))
    try:
        subject = next((s for s in api.subjects() if s["test_profile_id"] == pick), None)
    except ApiError as exc:
        st.error(L("console.error.api", detail=str(exc)))
        return
    current = (subject or {}).get("birth_time_source") or ""
    with st.form("past_form"):
        c = st.columns(3)
        event = _pick(c[0], "selectbox", L("console.ask.past.event_type"), list(PAST_EVENTS),
                      lambda e: t(f"life_event.{e}", _lang()), "past_event")  # fmt: skip
        when = c[1].date_input(
            L("console.ask.past.event_date"),
            value=None,
            min_value=date(1900, 1, 1),
            max_value=_today(),
            key="past_date",
            format="DD/MM/YYYY",
        )
        precision = _pick(c[2], "radio", L("console.ask.past.precision"), ["month", "day"],
                          lambda p: t(f"date_precision.{p}", _lang()), "past_precision")  # fmt: skip
        c2 = st.columns(2)
        years = _pick(c2[0], "radio", L("console.ask.past.years_before"), ["2", "5"],
                      lambda n: L("console.ask.past.years_option", n=n), "past_years",
                      horizontal=True)  # fmt: skip
        sources = (
            [current, *(x for x in TIME_SOURCES if x != current)]
            if current
            else ["", *TIME_SOURCES]
        )
        source = _pick(c2[1], "selectbox", L("console.ask.past.time_source"), sources,
                       _fmt("console_learning.time_source_name", "console.ask.past.time_source_none"),
                       "past_source")  # fmt: skip
        text = st.text_input(L("console.ask.past.text"), placeholder=L("console.ask.placeholder"),
                             key="past_text")  # fmt: skip
        note = st.text_input(L("console.ask.past.note"), key="past_note")
        submitted = st.form_submit_button(L("console.ask.past.submit"), type="primary")
    if submitted:
        if when is None:
            st.warning(L("console.ask.past.need_date"))
        else:
            body: dict[str, Any] = {
                "event_type": event,
                "event_date": when.isoformat(),
                "date_precision": precision,
                "years_before": int(years),
                "text": text.strip() if len(text.strip()) >= 3 else None,
                "note": note.strip() or None,
                "birth_time_source": source or None,
            }
            try:
                subject = api.create_subject(pick, {"birth_time_source": source or None})
                ss.past_result = {"pick": pick, **api.validate_past(subject["profile_id"], body)}
            except ApiError as exc:
                st.error(L("console.error.api", detail=str(exc)))
    shown = ss.get("past_result")
    if shown and shown.get("pick") == pick:
        _past_result(cfg, shown)
    if subject and subject.get("profile_id"):
        _past_history(api, str(subject["profile_id"]))


def _past_result(cfg: ConsoleConfig, out: dict[str, Any]) -> None:
    r = out["result"]
    month = r["event_month"][:7]
    if r["matched_window"]:
        st.success(L("console.ask.past.result_hit", month=month, n=r["matched_window"]))
    else:
        st.warning(L("console.ask.past.result_miss", month=month, d=r["distance"]))
    st.markdown(
        "\n".join(
            f"- {x}"
            for x in (
                L("console.ask.past.as_of", date=r["as_of"], months=r["range_months"]),
                L("console.ask.past.rank", rank=r["rank"], total=r["range_months"]),
                L("console.ask.past.random", pct=f"{r['random_hit'] * 100:.0f}%"),
                L(
                    "console.ask.past.age",
                    hit=t("common." + ("yes" if r["age_hit"] else "no"), _lang()),
                ),
                L(f"console.ask.past.group.{r['group']}"),
                L("console.ask.past.saved"),
            )
        )
    )
    _answer_view(cfg, {"data": out["answer"]}, event_month=month)


def _past_history(api: ApiClient, profile_id: str) -> None:
    st.markdown(f"#### {L('console.ask.past.history')}")
    try:
        page = api.validations(profile_id)
    except ApiError as exc:
        st.error(L("console.error.api", detail=str(exc)))
        return
    if not page["items"]:
        st.caption(L("console.ask.past.none_yet"))
        return
    st.caption(L("console.ask.past.history_score", hits=page["top3_hits"], total=page["total"]))
    c = "console.backtest.col."
    yes, no = t("common.yes", _lang()), t("common.no", _lang())
    st.dataframe(
        pd.DataFrame(
            [
                {
                    L(c + "topic"): t(f"question.topic.{x['topic']}", _lang()),
                    L("console.ask.past.event_type"): t(f"life_event.{x['event_type']}", _lang()),
                    L(c + "event_month"): x["event_month"][:7],
                    L(c + "as_of"): x["as_of"],
                    L(c + "rank"): x["rank"],
                    L(c + "in_top3"): yes if x["in_top3"] else no,
                    L(c + "distance"): x["distance"],
                    L("console.ask.past.col_group"): L(
                        f"console.ask.past.group_short.{x['group']}"
                    ),
                }  # fmt: skip
                for x in page["items"]
            ]
        ),
        hide_index=True,
        use_container_width=True,
    )


def _answer_view(cfg: ConsoleConfig, resp: dict[str, Any], event_month: str | None = None) -> None:
    """Windows, timeline, delays. ``event_month`` (YYYY-MM) marks the real
    month of a past event on the timeline (blind check)."""
    a = resp["data"]
    it = a["intake"]
    st.markdown(
        L(
            "console.ask.detected",
            topic=it["topic_name"] or "—",
            type=it["question_type_name"],
            months=it["time_range_months"],
            confidence=it["confidence"],
            source=it["source"],
        )
    )
    if a["refused"]:
        st.warning(f"**{L('console.ask.refused')}** — {a['refusal']}")
        st.caption(a["disclaimer"])
        return
    if it.get("past") and event_month is None:
        st.info(L("console.ask.past_hint"))
    if it["needs_topic"]:
        st.info(a["summary"])
        st.caption(L("console.ask.choose_topic"))
        return
    st.write(a["summary"])
    if a["likelihood"]:
        st.caption(f"{L('console.ask.likelihood')}: {a['likelihood']['text']}")
    st.markdown(f"#### {L('console.ask.windows')}")
    cols = st.columns(max(1, len(a["windows"])))
    for col, w in zip(cols, a["windows"], strict=False):
        with col.container(border=True):
            st.markdown(f"**{L('console.ask.window_card', rank=w['rank'], period=w['period'])}**")
            st.metric(L("console.ask.score"), w["score"], help=w["confidence_label"])
            st.caption(w["confidence_label"])
            st.markdown("\n".join(f"- {r['text']}" for r in w["reasons"]))
    st.markdown(f"#### {L('console.ask.timeline')}")
    df = pd.DataFrame(
        [
            {
                "month": pd.to_datetime(m["month"] + "-01"),
                "score": m["score"],
                "window": f"#{m['window']}" if m["window"] else "—",
            }
            for m in a["monthly_scores"]
        ]
    )
    chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("month:T", title=L("console.ask.col.month")),
            y=alt.Y("score:Q", title=L("console.ask.score"), scale=alt.Scale(domain=[0, 100])),
            color=alt.Color(
                "window:N",
                title=L("console.ask.col.window"),
                scale=alt.Scale(
                    domain=["#1", "#2", "#3", "—"],
                    range=["#2f9e44", "#1c7ed6", "#f08c00", "#ced4da"],
                ),  # fmt: skip
            ),
            tooltip=["month:T", "score:Q", "window:N"],
        )
        .properties(height=240)
    )
    if event_month:
        real = pd.DataFrame([{"month": pd.to_datetime(event_month + "-01"),
                              "label": L("console.ask.past.real_month")}])  # fmt: skip
        rule = alt.Chart(real).mark_rule(color="#e03131", strokeWidth=2, strokeDash=[4, 3])
        text = alt.Chart(real).mark_text(align="left", dx=4, dy=-6, color="#e03131")
        chart = alt.layer(
            chart,
            rule.encode(x="month:T"),
            text.encode(x="month:T", y=alt.value(8), text="label:N"),
        )
    st.altair_chart(chart, use_container_width=True)
    st.markdown(f"#### {L('console.ask.delays')}")
    if a["delaying_factors"]:
        st.markdown("\n".join(f"- {d['text']}" for d in a["delaying_factors"]))
    else:
        st.caption(L("console.ask.no_delays"))
    if st.toggle(L("console.ask.show_working"), key="ask_working") and a.get("working"):
        _working(a["working"])
    with st.expander(L("console.ask.versions")):
        st.json(a["versions"])
    with st.expander(L("console.tab.raw")):
        st.code(json.dumps(resp, ensure_ascii=False, indent=2)[:200_000], language="json")
    st.caption(a["disclaimer"])
    _verdict(cfg, a)


def _working(w: dict[str, Any]) -> None:
    c = "console.ask.col."
    st.markdown(f"**{L('console.ask.significators')}**")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    L(c + "planet"): s["planet_name"],
                    L(c + "score"): s["score"],
                    L(c + "strength"): s["strength"],
                    L(c + "roles"): "; ".join(r["text"] for r in s["roles"]),
                }  # fmt: skip
                for s in w["significators"]
            ]
        ),
        hide_index=True,
        use_container_width=True,
    )
    if w["afflictions"]:
        st.markdown(f"**{L('console.ask.afflictions')}**")
        st.write(
            ", ".join(f"{x['planet_name']} ({'; '.join(x['reasons'])})" for x in w["afflictions"])
        )
    st.markdown(f"**{L('console.ask.dasha_used')}**")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    L(c + "maha"): t(f"planet.{d['maha']}", _lang()),
                    L(c + "antar"): t(f"planet.{d['antar']}", _lang()),
                    L(c + "start"): d["start"][:10],
                    L(c + "end"): d["end"][:10],
                    L(c + "score"): f"{d['maha_score']:.2f} / {d['antar_score']:.2f}",
                }  # fmt: skip
                for d in w["dasha_periods"]
            ]
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.markdown(f"**{L('console.ask.double_transit')}**")
    st.write(
        ", ".join(
            f"{m['month']} ({t('question.ref.' + m['ref'], _lang())}, {m['house']})"
            for m in w["double_transit_months"]
        )
        or t("common.none", _lang())
    )
    st.markdown(f"**{L('console.ask.contributions')}**")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    L(c + "window"): f"#{x['rank']}",
                    **{
                        L(f"console.ask.factor.{f}"): round(x["contributions"].get(f, 0.0), 3)
                        for f in FACTORS
                    },
                }  # fmt: skip
                for x in w["windows"]
            ]
        ),
        hide_index=True,
        use_container_width=True,
    )


def _verdict(cfg: ConsoleConfig, a: dict[str, Any]) -> None:
    with st.form("ask_verdict"):
        labels = [L(f"console.ask.verdict.{v}") for v in VERDICTS]
        shown = st.radio(L("console.verdict"), labels, horizontal=True, key=f"ask_v_{_lang()}")
        choice = VERDICTS[labels.index(shown)] if shown in labels else VERDICTS[0]
        comment = st.text_input(L("console.comment"), key="ask_v_comment")
        if st.form_submit_button(L("console.save_verdict")):
            try:
                store.add_note(
                    cfg.database_url,
                    tester_name=st.session_state.user,
                    tab="question",
                    verdict=choice,
                    comment=comment,
                    chart_input=st.session_state.get("body", {}),
                    versions=a["versions"],
                    finding_id=f"question.{a['intake']['topic']}",
                )
                st.success(L("console.verdict_saved"))
            except store.StoreError as exc:
                st.error(L("console.error.store", detail=str(exc)))


# ---------------------------------------------------------------- backtest


def _group_rows(groups: dict[str, Any], label: Any) -> pd.DataFrame:
    c = "console.backtest.col."

    def pct(x: float | None) -> str:
        return "–" if x is None else f"{100 * x:.1f}%"

    def ci(v: list[float]) -> str:
        return f"{pct(v[0])} – {pct(v[1])}"

    return pd.DataFrame(
        [
            {
                L(c + "topic"): label(k),
                L(c + "n"): g["n"],
                L(c + "hit3"): pct(g["hit3"]),
                L(c + "hit3_ci"): ci(g["hit3_ci"]),
                L(c + "hit1"): pct(g["hit1"]),
                L(c + "median_distance"): g["median_distance"],
                L(c + "random"): pct(g["random_hit3"]),
                L(c + "age"): pct(g["age_hit3"]),
                L(c + "lift_random"): f"{pct(g['lift_random'])} ({ci(g['lift_random_ci'])})",
                L(c + "lift_age"): f"{pct(g['lift_age'])} ({ci(g['lift_age_ci'])})",
                L(c + "reliable"): t("common.yes" if g["reliable"] else "common.no", _lang()),
            }  # fmt: skip
            for k, g in groups.items()
        ]
    )


def backtest_page(api: ApiClient) -> None:
    st.title(L("console.backtest.title"))
    st.caption(L("console.backtest.help"))
    c = st.columns(3)
    years = c[0].radio(L("console.backtest.years_before"), [5, 2], horizontal=True, key="bt_years")
    topic = _pick(c[1], "selectbox", L("console.backtest.topic"), ["", *BT_TOPICS],
                  _fmt("question.topic", "console.backtest.all_topics"), "bt_topic")  # fmt: skip
    undocumented = c[2].checkbox(L("console.backtest.include_undocumented"), key="bt_undoc")
    if st.button(L("console.backtest.run"), type="primary", key="bt_run"):
        with st.spinner(L("console.backtest.running")):
            try:
                st.session_state.bt = api.run_backtest(
                    {
                        "years_before": years,
                        "topic": topic or None,
                        "include_undocumented_times": undocumented,
                    }  # fmt: skip
                )
            except ApiError as exc:
                st.error(L("console.error.api", detail=str(exc)))
    try:
        runs = api.backtests()
    except ApiError as exc:
        st.error(L("console.error.api", detail=str(exc)))
        return
    if not runs:
        st.info(L("console.backtest.no_cases"))
        return
    st.subheader(L("console.backtest.runs"))
    labels = {
        r["id"]: f"{r['created_at'][:16]} · {r['params'].get('years_before')}y · "
        f"{r['params'].get('topic') or L('console.backtest.all_topics')} · n={r['summary']['overall']['n']}"
        for r in runs
    }
    current = st.session_state.get("bt")
    default = current["id"] if current and current["id"] in labels else runs[0]["id"]
    pick = st.selectbox(L("console.backtest.runs"), list(labels), index=list(labels).index(default),
                        format_func=labels.__getitem__, key="bt_pick")  # fmt: skip
    if pick not in labels:  # a label kept from another language (Streamlit 1.6x)
        pick = default
    run = current if current and current["id"] == pick else api.backtest(pick)
    _run_view(run)


def _run_view(run: dict[str, Any]) -> None:
    s = run["summary"]
    ov = s["overall"]
    st.subheader(L("console.backtest.dashboard"))
    if not ov["reliable"]:
        st.warning(L("console.backtest.not_reliable", min=s["min_reliable"]))
    if ov["n"] == 0:
        st.info(L("console.backtest.no_cases"))
    elif ov["better_than_baselines"]:
        st.success(L("console.backtest.better"))
    else:
        st.info(L("console.backtest.not_better"))
    m = st.columns(4)
    m[0].metric(L("console.backtest.col.n"), ov["n"])
    m[1].metric(
        L("console.backtest.col.hit3"), "–" if ov["hit3"] is None else f"{100 * ov['hit3']:.1f}%"
    )
    m[2].metric(L("console.backtest.col.random"),
                "–" if ov["random_hit3"] is None else f"{100 * ov['random_hit3']:.1f}%")  # fmt: skip
    m[3].metric(L("console.backtest.col.median_distance"), ov["median_distance"] or "–")
    lang = _lang()
    st.markdown(f"**{L('console.backtest.by_topic')}**")
    st.dataframe(_group_rows(s["by_topic"], lambda k: t(f"question.topic.{k}", lang)),
                 hide_index=True, use_container_width=True)  # fmt: skip
    if s["by_topic"]:
        bars = pd.DataFrame(
            [
                {"topic": t(f"question.topic.{k}", lang), "series": name, "hit": g[key] or 0.0}
                for k, g in s["by_topic"].items()
                for name, key in (
                    ("engine", "hit3"),
                    (L("console.backtest.col.random"), "random_hit3"),
                    (L("console.backtest.col.age"), "age_hit3"),
                )  # fmt: skip
            ]
        )
        st.altair_chart(
            alt.Chart(bars)
            .mark_bar()
            .encode(
                x=alt.X("series:N", title=None),
                y=alt.Y("hit:Q", axis=alt.Axis(format="%")),
                color="series:N",
                column=alt.Column("topic:N", title=None),
            ),  # fmt: skip
        )
    st.markdown(f"**{L('console.backtest.by_version')}**")
    st.dataframe(_group_rows(s["by_version"], str), hide_index=True, use_container_width=True)
    if run.get("skipped"):
        st.caption(", ".join(f"{k}: {v}" for k, v in sorted(run["skipped"].items())))
    if run.get("cases"):
        c = "console.backtest.col."
        with st.expander(L("console.backtest.cases")):
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            L(c + "topic"): t(f"question.topic.{x['topic']}", lang),
                            L(c + "event_month"): x["event_month"][:7],
                            L(c + "as_of"): x["as_of"],
                            L(c + "rank"): f"{x['rank']} / {x['range_months']}",
                            L(c + "in_top1"): x["in_top1"],
                            L(c + "in_top3"): x["in_top3"],
                            L(c + "distance"): x["distance"],
                        }  # fmt: skip
                        for x in run["cases"]
                    ]
                ),
                hide_index=True,
                use_container_width=True,
            )
