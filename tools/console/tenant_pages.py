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


def tenants_page(api: ApiClient, role: str | None) -> None:
    st.title(L("console.page.tenants"))
    st.caption(L("console_tenants.intro"))
    if role != "admin":
        st.error(L("console_tenants.admin_only"))
        return
    _credentials_box()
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
