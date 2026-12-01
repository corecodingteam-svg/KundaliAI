"""Console page: manage tenants (admin role only).

Register a client application, hand it a Client ID + Client Secret, enable or disable its API
access, change its rate limit, or issue new credentials. Everything goes through
/v1/admin/tenants; the console never touches the tenants table itself. A Client Secret is shown
once, right after it is created or rotated, and is kept only in this browser session until the
admin dismisses it.
"""

from __future__ import annotations

from typing import Any

import pandas as pd  # type: ignore[import-untyped]
import streamlit as st

from api.i18n import t
from tools.console.api_client import ApiClient, ApiError

ROLES = ("user", "tester")
SHOWN_KEY = "tenant_new_credentials"


def _lang() -> str:
    return str(st.session_state.get("lang", "en"))


def L(key: str, **args: Any) -> str:  # noqa: N802 (short i18n helper, as in app.py)
    return t(key, _lang(), **args)


def _err(exc: ApiError) -> None:
    st.error(L("console.error.api", detail=str(exc)))


def _when(value: str | None) -> str:
    return value[:16].replace("T", " ") if value else "—"


def _credentials_box() -> None:
    """The credentials just created or rotated (shown once)."""
    creds = st.session_state.get(SHOWN_KEY)
    if not creds:
        return
    with st.container(border=True):
        st.subheader(L("console_tenants.new_title", name=creds["tenant"]["name"]))
        st.warning(L("console_tenants.new_warning"))
        st.markdown(f"**{L('console_tenants.client_id')}**")
        st.code(creds["client_id"], language=None)
        st.markdown(f"**{L('console_tenants.client_secret')}**")
        st.code(creds["client_secret"], language=None)
        st.caption(L("console_tenants.how_to_use"))
        st.code(
            "X-Client-Id: " + creds["client_id"] + "\nX-Client-Secret: " + creds["client_secret"],
            language="http",
        )
        if st.button(L("console_tenants.saved_it"), type="primary"):
            st.session_state.pop(SHOWN_KEY, None)
            st.rerun()


def _register(api: ApiClient) -> None:
    with st.expander(L("console_tenants.register"), expanded=False), st.form("tenant_register"):
        name = st.text_input(
            L("console_tenants.name"), placeholder="Partner App"
        )  # i18n: ignore (example name)
        slug = st.text_input(
            L("console_tenants.slug"),
            placeholder="partner-app",
            help=L("console_tenants.slug_help"),
        )
        c1, c2 = st.columns(2)
        role = c1.selectbox(
            L("console_tenants.role"), ROLES, format_func=lambda r: L(f"console_tenants.roles.{r}")
        )
        rate = c2.number_input(
            L("console_tenants.rate"), min_value=1, max_value=100_000, value=600, step=60
        )
        if not st.form_submit_button(L("console_tenants.register_button"), type="primary"):
            return
        if not name.strip() or not slug.strip():
            st.error(L("console_tenants.need_name"))
            return
        try:
            creds = api.register_tenant(
                {"slug": slug.strip().lower(), "name": name.strip(), "role": role,
                 "rate_limit_per_minute": int(rate)}
            )  # fmt: skip
        except ApiError as exc:
            _err(exc)
            return
        st.session_state[SHOWN_KEY] = creds
        st.rerun()


def _table(rows: list[dict[str, Any]]) -> None:
    on, off = L("console_tenants.state_on"), L("console_tenants.state_off")
    df = pd.DataFrame(
        [
            {
                L("console_tenants.name"): r["name"],
                L("console_tenants.slug"): r["slug"],
                L("console_tenants.client_id"): r["client_id"],
                L("console_tenants.api_access"): on if r["is_active"] else off,
                L("console_tenants.role"): L(f"console_tenants.roles.{r['role']}"),
                L("console_tenants.rate"): r["rate_limit_per_minute"],
                L("console_tenants.users"): r["users"],
                L("console_tenants.created"): _when(r["created_at"]),
                L("console_tenants.rotated"): _when(r.get("key_rotated_at")),
            }
            for r in rows
        ]
    )
    st.dataframe(df, hide_index=True, use_container_width=True)


def _manage(api: ApiClient, rows: list[dict[str, Any]]) -> None:
    st.subheader(L("console_tenants.manage"))
    by_slug = {r["slug"]: r for r in rows}
    slug = st.selectbox(
        L("console_tenants.pick"),
        list(by_slug),
        format_func=lambda s: f"{by_slug[s]['name']} ({s})",
        key="tenant_pick",
    )
    row = by_slug[slug]
    left, right = st.columns(2)
    with left, st.container(border=True):
        st.markdown(f"**{L('console_tenants.api_access')}**")
        if row["is_active"]:
            st.success(L("console_tenants.access_on"))
            label, value = L("console_tenants.disable"), False
        else:
            st.error(L("console_tenants.access_off"))
            label, value = L("console_tenants.enable"), True
        if st.button(
            label, key=f"toggle_{slug}", type="secondary" if value is False else "primary"
        ):
            try:
                api.update_tenant(slug, {"is_active": value})
            except ApiError as exc:
                _err(exc)
            else:
                st.rerun()
        st.caption(L("console_tenants.access_note"))
    with right, st.container(border=True):
        st.markdown(f"**{L('console_tenants.rotate_title')}**")
        st.caption(L("console_tenants.rotate_note"))
        sure = st.checkbox(L("console_tenants.rotate_confirm"), key=f"rotate_ok_{slug}")
        if st.button(L("console_tenants.rotate"), key=f"rotate_{slug}", disabled=not sure):
            try:
                st.session_state[SHOWN_KEY] = api.rotate_tenant(slug)
            except ApiError as exc:
                _err(exc)
            else:
                st.rerun()
    with st.form(f"tenant_edit_{slug}"):
        st.markdown(f"**{L('console_tenants.edit')}**")
        name = st.text_input(L("console_tenants.name"), value=row["name"])
        c1, c2 = st.columns(2)
        role = c1.selectbox(
            L("console_tenants.role"),
            ROLES,
            index=ROLES.index(row["role"]) if row["role"] in ROLES else 0,
            format_func=lambda r: L(f"console_tenants.roles.{r}"),
        )
        rate = c2.number_input(
            L("console_tenants.rate"), min_value=1, max_value=100_000,
            value=int(row["rate_limit_per_minute"]), step=60,
        )  # fmt: skip
        if st.form_submit_button(L("console_tenants.save")):
            changes = {
                k: v
                for k, v in (
                    ("name", name.strip()),
                    ("role", role),
                    ("rate_limit_per_minute", int(rate)),
                )
                if v != row[k]
            }
            if not changes:
                st.info(L("console_tenants.no_changes"))
                return
            try:
                api.update_tenant(slug, changes)
            except ApiError as exc:
                _err(exc)
            else:
                st.rerun()


PERIODS = (1, 7, 30, 90)


def _pct(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "—"


def _usage(api: ApiClient) -> None:
    c1, c2 = st.columns([3, 1])
    days = c1.radio(
        L("console_tenants.usage.period"),
        PERIODS,
        index=2,
        horizontal=True,
        format_func=lambda d: L(f"console_tenants.usage.days_{d}"),
        key="usage_days",
    )
    c2.button(L("console_tenants.usage.refresh"), key="usage_refresh", use_container_width=True)
    try:
        overview = api.tenant_usage_overview(int(days))
    except ApiError as exc:
        _err(exc)
        return
    items = overview["items"]
    st.caption(L("console_tenants.usage.since", since=_when(overview["since"])))
    total = sum(i["calls"] for i in items)
    ok = sum(i["successful"] for i in items)
    m = st.columns(4)
    m[0].metric(L("console_tenants.usage.calls"), f"{total:,}")
    m[1].metric(L("console_tenants.usage.success_rate"), _pct(ok, total))
    m[2].metric(
        L("console_tenants.usage.errors"),
        f"{sum(i['client_errors'] + i['server_errors'] for i in items):,}",
    )
    m[3].metric(
        L("console_tenants.usage.rate_limited"), f"{sum(i['rate_limited'] for i in items):,}"
    )
    st.dataframe(
        pd.DataFrame(
            [
                {
                    L("console_tenants.name"): i["name"],
                    L("console_tenants.client_id"): i["client_id"],
                    L("console_tenants.api_access"): L(
                        "console_tenants.state_on"
                        if i["is_active"]
                        else "console_tenants.state_off"
                    ),
                    L("console_tenants.usage.calls"): i["calls"],
                    L("console_tenants.usage.success_rate"): _pct(i["successful"], i["calls"]),
                    L("console_tenants.usage.client_errors"): i["client_errors"],
                    L("console_tenants.usage.server_errors"): i["server_errors"],
                    L("console_tenants.usage.rate_limited"): i["rate_limited"],
                    L("console_tenants.usage.avg_ms"): i["avg_ms"],
                    L("console_tenants.usage.max_ms"): i["max_ms"],
                    L("console_tenants.usage.last_used"): _when(i.get("last_used_at")),
                }
                for i in items
            ]
        ),
        hide_index=True,
        use_container_width=True,
    )
    if not items:
        return
    st.subheader(L("console_tenants.usage.one_tenant"))
    names = {i["slug"]: i["name"] for i in items}
    slug = st.selectbox(
        L("console_tenants.pick"),
        list(names),
        format_func=lambda s: f"{names[s]} ({s})",
        key="usage_pick",
    )
    try:
        d = api.tenant_usage(slug, int(days))
    except ApiError as exc:
        _err(exc)
        return
    t = d["totals"]
    if not t["calls"]:
        st.info(L("console_tenants.usage.no_calls"))
        return
    t5 = st.columns(5)
    t5[0].metric(L("console_tenants.usage.calls"), f"{t['calls']:,}")
    t5[1].metric(L("console_tenants.usage.success_rate"), _pct(t["successful"], t["calls"]))
    t5[2].metric(L("console_tenants.usage.client_errors"), f"{t['client_errors']:,}")
    t5[3].metric(L("console_tenants.usage.server_errors"), f"{t['server_errors']:,}")
    t5[4].metric(L("console_tenants.usage.avg_ms"), f"{t['avg_ms']:,.0f} ms")
    ok_label, err_label = L("console_tenants.usage.successful"), L("console_tenants.usage.errors")
    daily = pd.DataFrame(
        [{"day": x["day"], ok_label: x["successful"], err_label: x["errors"]} for x in d["daily"]]
    ).set_index("day")
    st.markdown(f"**{L('console_tenants.usage.per_day')}**")
    st.bar_chart(daily, color=["#2e7d32", "#c62828"])
    left, right = st.columns([2, 1])
    with left:
        st.markdown(f"**{L('console_tenants.usage.per_endpoint')}**")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        L("console_tenants.usage.endpoint"): f"{e['method']} {e['route']}",
                        L("console_tenants.usage.calls"): e["calls"],
                        L("console_tenants.usage.errors"): e["errors"],
                        L("console_tenants.usage.avg_ms"): e["avg_ms"],
                        L("console_tenants.usage.max_ms"): e["max_ms"],
                    }
                    for e in d["endpoints"]
                ]
            ),
            hide_index=True,
            use_container_width=True,
        )
    with right:
        st.markdown(f"**{L('console_tenants.usage.per_status')}**")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        L("console_tenants.usage.status"): x["status"],
                        L("console_tenants.usage.calls"): x["calls"],
                    }
                    for x in d["statuses"]
                ]
            ),
            hide_index=True,
            use_container_width=True,
        )
    st.caption(L("console_tenants.usage.note"))


def tenants_page(api: ApiClient, role: str | None) -> None:
    st.title(L("console.page.tenants"))
    st.caption(L("console_tenants.intro"))
    if role != "admin":
        st.error(L("console_tenants.admin_only"))
        return
    _credentials_box()
    manage_tab, usage_tab = st.tabs(
        [L("console_tenants.tab_manage"), L("console_tenants.tab_usage")]
    )
    with usage_tab:
        _usage(api)
    with manage_tab:
        _register(api)
        try:
            rows = api.tenants()
        except ApiError as exc:
            _err(exc)
            return
        if not rows:
            st.info(L("console_tenants.none"))
            return
        _table(rows)
        _manage(api, rows)
        with st.expander(L("console_tenants.connect_title")):
            st.markdown(L("console_tenants.connect_body"))
            st.code(
                "curl -X POST https://<kundlipro-host>/v1/tenant/kundli \\\n"  # i18n: ignore (code)
                '  -H "X-Client-Id: kp_xxxxxxxx" \\\n'
                '  -H "X-Client-Secret: <client secret>" \\\n'
                '  -H "X-Tenant-User: <your user id>" \\\n'
                '  -H "Content-Type: application/json" -d @birth.json',
                language="bash",
            )
