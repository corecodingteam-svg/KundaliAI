"""Kundali Test & Validation Console (internal only, never public).

    streamlit run tools/console/app.py

Everything is computed through the API (POST /v1/charts/preview,
POST /v1/matching/preview, GET /v1/places/search) with the console token.
See docs/CONSOLE.md.
"""

from __future__ import annotations

import contextlib
import json
import sys
import tempfile
from collections.abc import Sequence
from datetime import UTC, date, datetime, time
from functools import partial
from pathlib import Path
from typing import Any
from zoneinfo import available_timezones

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import httpx  # noqa: E402
import pandas as pd  # type: ignore[import-untyped]  # noqa: E402
import streamlit as st  # noqa: E402

from api.i18n import served_languages, t  # noqa: E402
from content.i18n import WEEKDAY_KEYS as WEEKDAYS  # noqa: E402
from content.i18n import catalog, hindu_date  # noqa: E402
from tests.golden.schema import (  # noqa: E402
    load_cases,
    load_panchang_cases,
    save_cases,
    save_panchang_cases,
)
from tools.console import (  # noqa: E402
    account_auth,
    collect_pages,
    learning_pages,
    question_pages,
    report_pages,
    store,
    tenant_pages,
    theme,
    views,
)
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
from tools.console.config import (  # noqa: E402
    ACCOUNT_ENVS,
    ALLOWED_ENVS,
    ConsoleConfig,
    load_config,
)

DIVISIONS = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)
ACCURACY = ("exact", "approx_15min", "approx_1hr", "unknown")
MAX_LOGIN_FAILURES = 5


def L(key: str, **args: Any) -> str:  # noqa: N802 (short i18n helper)
    return t(key, st.session_state.get("lang", "en"), **args)


def lang() -> str:
    return str(st.session_state.get("lang", "en"))


def choose(
    label: str,
    options: Sequence[str],
    key: str,
    prefix: str,
    *,
    radio: bool = False,
    container: Any = None,
    **kwargs: Any,
) -> str:
    """Selectbox (or radio) whose option labels are translated (``<prefix>.<option>``).

    The widget shows the translated labels themselves (no format_func) and
    its key includes the language, so a language switch re-renders it with
    new labels; the chosen value is kept across the switch.
    """
    keep = f"{key}__value"
    current = st.session_state.get(keep, options[0])
    labels = [L(f"{prefix}.{o}") for o in options]
    index = list(options).index(current) if current in options else 0
    host = container if container is not None else st
    widget = host.radio if radio else host.selectbox
    shown = widget(label, labels, index=index, key=f"{key}_{lang()}", **kwargs)
    value = options[labels.index(shown)] if shown in labels else options[0]
    st.session_state[keep] = value
    return str(value)


def client(cfg: ConsoleConfig) -> ApiClient:
    lang = st.session_state.get("lang", "en")
    if cfg.auth_mode != "account":
        return ApiClient(cfg.api_url, cfg.api_token, lang)
    session = st.session_state.get("account_session")
    if session is not None:
        try:
            session = account_auth.fresh(cfg.api_url, session, httpx.Client())
        except account_auth.AccountAuthError:
            st.session_state.pop("account_session", None)
            st.session_state.pop("user", None)
            st.error(L("console.session_expired"))
            st.stop()
        st.session_state.account_session = session
    return ApiClient(cfg.api_url, None, lang, bearer=session.access_token if session else None)


# ---------------------------------------------------------------- login


def _account_login(cfg: ConsoleConfig, email: str, password: str) -> str | None:
    """Sign in with an account and require the tester/admin role; returns an
    error message key, or None on success."""
    lang = st.session_state.get("lang", "en")
    try:
        session = account_auth.sign_in(cfg.api_url, email.strip(), password, httpx.Client(), lang)
    except account_auth.AccountAuthError:
        return "console.login_failed"
    if session is None:
        return "console.login_failed"
    if session.role not in ("tester", "admin"):
        return "console.login_no_role"
    st.session_state.account_session = session
    return None


def login(cfg: ConsoleConfig) -> bool:
    """Login gate. The form lives in a placeholder that is cleared on success.
    Staging/prod: an account with the tester/admin role. Local dev: the
    KUNDALI_CONSOLE_USERS logins."""
    if st.session_state.get("user"):
        return True
    account = cfg.auth_mode == "account"
    box = st.empty()
    with box.container(), st.columns([1, 1.3, 1])[1]:
        theme.login_header(
            L("console.title"),
            L("console.login_account_hint" if account else "console.login_hint"),
        )
        if st.session_state.get("failures", 0) >= MAX_LOGIN_FAILURES:
            st.error(L("console.login_locked"))
            return False
        with st.form("login"):
            label = "console.email" if account else "console.username"
            name = st.text_input(L(label), key="login_user")
            password = st.text_input(L("console.password"), type="password", key="login_pw")
            submitted = st.form_submit_button(
                L("console.login"), type="primary", use_container_width=True
            )
        if not submitted:
            return False
        if account:
            error = _account_login(cfg, name, password)
        else:
            error = None if authenticate(cfg.users, name, password) else "console.login_failed"
        if error is not None:
            st.session_state.failures = st.session_state.get("failures", 0) + 1
            st.error(L(error))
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


def _two(n: int) -> str:
    return f"{n:02d}"


MIN_DAY, MAX_DAY = date(1800, 1, 2), date(2399, 12, 30)  # engine range
TIME_ZONES = sorted(available_timezones())


def place_picker(cfg: ConsoleConfig, prefix: str, defaults: dict[str, Any]) -> dict[str, Any]:
    """Search + choose a place; returns place dict (name, lat, lng, tz, region,
    utc_offset). A new search pick refreshes the manual-override fields."""
    ss = st.session_state
    lat_k, lng_k, tz_k = f"{prefix}_lat", f"{prefix}_lng", f"{prefix}_tz"
    ss.setdefault(lat_k, float(defaults["latitude"]))
    ss.setdefault(lng_k, float(defaults["longitude"]))
    ss.setdefault(tz_k, defaults["timezone"] if defaults["timezone"] in TIME_ZONES else "UTC")
    q = st.text_input(
        L("console.place"), value=defaults.get("name", ""), key=f"{prefix}_q",
        placeholder=L("console.place_placeholder"),
    )  # fmt: skip
    if st.button(L("console.search_place"), key=f"{prefix}_search") and q.strip():
        try:
            ss[f"{prefix}_results"] = client(cfg).search_places(q)
        except ApiError as exc:
            st.error(L("console.error.api", detail=str(exc)))
    results = ss.get(f"{prefix}_results", [])
    place = dict(defaults)
    if results:
        labels = [
            f"{r['name']}, {r.get('admin1') or ''}, {r['country']} ({r['timezone']})"
            for r in results
        ]
        i = st.selectbox(
            L("console.matches"),
            range(len(results)),
            format_func=lambda k: labels[k],
            key=f"{prefix}_pick",
        )
        r = results[i if isinstance(i, int) else 0]
        place = {
            "name": f"{r['name']}, {r.get('admin1') or ''}, {r['country']}",
            "latitude": r["latitude"],
            "longitude": r["longitude"],
            "timezone": r["timezone"],
            "region": r.get("region"),
        }
        if ss.get(f"{prefix}_picked") != r.get("geoname_id"):
            ss[f"{prefix}_picked"] = r.get("geoname_id")
            ss[lat_k], ss[lng_k] = float(r["latitude"]), float(r["longitude"])
            ss[tz_k] = r["timezone"] if r["timezone"] in TIME_ZONES else "UTC"
    with st.expander(L("console.manual_override")):
        c = st.columns(2)
        place["latitude"] = c[0].number_input(
            L("console.latitude"), -90.0, 90.0, format="%.4f", step=0.0001, key=lat_k,
            help=L("console.lat_hint"),
        )  # fmt: skip
        place["longitude"] = c[1].number_input(
            L("console.longitude"), -180.0, 180.0, format="%.4f", step=0.0001, key=lng_k,
            help=L("console.lng_hint"),
        )  # fmt: skip
        place["timezone"] = st.selectbox(
            L("console.timezone"), TIME_ZONES, key=tz_k, help=L("console.timezone_hint")
        )
        place["utc_offset"] = offset_inputs(prefix)
    st.caption(
        L(
            "console.place_summary",
            name=place["name"],
            lat=f"{place['latitude']:.4f}",
            lng=f"{place['longitude']:.4f}",
            tz=place["timezone"],
        )
    )
    return place


def offset_inputs(prefix: str) -> str | None:
    """Optional fixed UTC offset as sign + hours + minutes + seconds
    (e.g. pre-1955 Bombay Time +04:51, Calcutta Time +05:53:20)."""
    ss = st.session_state
    if not st.checkbox(
        L("console.offset_on"), key=f"{prefix}_offon", help=L("console.offset_help")
    ):
        return None
    for k, v in (("_offsign", "+"), ("_offh", 5), ("_offm", 30), ("_offs", 0)):
        ss.setdefault(f"{prefix}{k}", v)
    c = st.columns(4)
    sign = c[0].selectbox(L("console.offset_sign"), ["+", "-"], key=f"{prefix}_offsign")
    hh = c[1].selectbox(L("console.hour"), list(range(15)), format_func=_two, key=f"{prefix}_offh")
    mm = c[2].selectbox(
        L("console.minute"), list(range(60)), format_func=_two, key=f"{prefix}_offm"
    )
    sec = c[3].selectbox(
        L("console.second"), list(range(60)), format_func=_two, key=f"{prefix}_offs"
    )
    text = f"{sign}{hh:02d}:{mm:02d}" + (f":{sec:02d}" if sec else "")
    st.caption(L("console.offset_preview", offset=text))
    return text


def _seed_offset(prefix: str, offset: str | None) -> None:
    ss = st.session_state
    ss[f"{prefix}_offon"] = bool(offset)
    if offset:
        parts = [int(x) for x in offset[1:].split(":")] + [0, 0]
        ss[f"{prefix}_offsign"] = offset[0]
        ss[f"{prefix}_offh"], ss[f"{prefix}_offm"], ss[f"{prefix}_offs"] = parts[:3]


def _time_labels(tv: time) -> tuple[str, str]:
    h12 = tv.hour % 12 or 12
    half = L("console.ampm.pm" if tv.hour >= 12 else "console.ampm.am")
    return f"{h12:02d}:{tv.minute:02d}:{tv.second:02d} {half}", tv.isoformat()


def time_inputs(prefix: str) -> time | None:
    """Time of birth: 12-hour (with AM/PM) or 24-hour, hours, minutes and
    seconds; or "time unknown". The canonical value survives a format switch."""
    ss = st.session_state
    tv: time = ss.get(f"{prefix}_tval", time(10, 30))
    if st.checkbox(L("console.time_unknown"), key=f"{prefix}_tunk"):
        st.caption(L("console.time_unknown_note"))
        return None
    fmt = choose(
        L("console.time_format"), ["h12", "h24"], f"{prefix}_tfmt", "console.time_format_option",
        radio=True, horizontal=True,
    )  # fmt: skip
    ss.setdefault(f"{prefix}_min", tv.minute)
    ss.setdefault(f"{prefix}_sec", tv.second)
    if fmt == "h12":
        ss.setdefault(f"{prefix}_h12", tv.hour % 12 or 12)
        ss.setdefault(f"{prefix}_ampm__value", "pm" if tv.hour >= 12 else "am")
        c = st.columns([1, 1, 1, 1.3])
        h12 = c[0].selectbox(
            L("console.hour"), list(range(1, 13)), format_func=_two, key=f"{prefix}_h12"
        )
        minute = c[1].selectbox(
            L("console.minute"), list(range(60)), format_func=_two, key=f"{prefix}_min"
        )
        sec = c[2].selectbox(
            L("console.second"), list(range(60)), format_func=_two, key=f"{prefix}_sec"
        )
        half = choose(
            L("console.ampm.label"), ["am", "pm"], f"{prefix}_ampm", "console.ampm", container=c[3]
        )
        hour = (h12 % 12) + (12 if half == "pm" else 0)
    else:
        ss.setdefault(f"{prefix}_h24", tv.hour)
        c24 = st.columns(3)
        hour = c24[0].selectbox(
            L("console.hour"), list(range(24)), format_func=_two, key=f"{prefix}_h24"
        )
        minute = c24[1].selectbox(
            L("console.minute"), list(range(60)), format_func=_two, key=f"{prefix}_min"
        )
        sec = c24[2].selectbox(
            L("console.second"), list(range(60)), format_func=_two, key=f"{prefix}_sec"
        )
    tv = time(int(hour), int(minute), int(sec))
    ss[f"{prefix}_tval"] = tv
    if fmt == "h12":
        ss.pop(f"{prefix}_h24", None)
    else:
        ss.pop(f"{prefix}_h12", None)
        ss.pop(f"{prefix}_ampm__value", None)
    t12, t24 = _time_labels(tv)
    st.markdown(
        f'<span class="kx-pill">{L("console.time_preview", t12=t12, t24=t24)}</span>',
        unsafe_allow_html=True,
    )
    return tv


def seed_birth(prefix: str, birth: dict[str, Any]) -> None:
    """Put a saved birth into the form widgets (before they render)."""
    ss = st.session_state
    if birth.get("date"):
        ss[f"{prefix}_date"] = date.fromisoformat(birth["date"])
    known = bool(birth.get("time"))
    ss[f"{prefix}_tunk"] = not known
    if known:
        ss[f"{prefix}_tval"] = time.fromisoformat(birth["time"])
        for k in ("_h12", "_h24", "_min", "_sec", "_ampm__value"):
            ss.pop(f"{prefix}{k}", None)
        for code in served_languages():
            ss.pop(f"{prefix}_ampm_{code}", None)
    acc = birth.get("time_accuracy")
    if acc in ACCURACY and acc != "unknown":
        ss[f"{prefix}_acc__value"] = acc
        for code in served_languages():
            ss.pop(f"{prefix}_acc_{code}", None)
    place = birth.get("place") or {}
    if place:
        ss[f"{prefix}_q"] = place.get("name", "")
        ss.pop(f"{prefix}_results", None)
        ss.pop(f"{prefix}_picked", None)
        ss[f"{prefix}_lat"] = float(place["latitude"])
        ss[f"{prefix}_lng"] = float(place["longitude"])
        ss[f"{prefix}_tz"] = place.get("timezone") if place.get("timezone") in TIME_ZONES else "UTC"
    _seed_offset(prefix, birth.get("utc_offset"))


DEFAULT_PLACE = {
    "name": "Lucknow, Uttar Pradesh, India",  # i18n: ignore (default test place data)
    "latitude": 26.8467,
    "longitude": 80.9462,
    "timezone": "Asia/Kolkata",
    "region": "IN.36",
}


def birth_inputs(
    cfg: ConsoleConfig, prefix: str, saved: dict[str, Any] | None = None
) -> dict[str, Any] | None:
    """Date / time / accuracy / place widgets -> API BirthDetails dict."""
    saved = saved or {}
    ss = st.session_state
    ss.setdefault(
        f"{prefix}_date",
        date.fromisoformat(saved["date"]) if saved.get("date") else date(1990, 8, 15),
    )
    st.subheader(L("console.section.datetime"))
    picked = st.date_input(
        L("console.date_of_birth"), min_value=MIN_DAY, max_value=MAX_DAY, format="DD/MM/YYYY",
        key=f"{prefix}_date", help=L("console.date_hint"),
    )  # fmt: skip
    st.markdown(f"**{L('console.time_of_birth')}**")
    tv = time_inputs(prefix)
    accuracy = "unknown"
    if tv is not None:
        accuracy = choose(
            L("console.time_accuracy"), [a for a in ACCURACY if a != "unknown"], f"{prefix}_acc",
            "time_accuracy",
        )  # fmt: skip
    st.subheader(L("console.section.place"))
    place = place_picker(cfg, prefix, saved.get("place", DEFAULT_PLACE))
    offset = place.pop("utc_offset", "") or None
    t12 = _time_labels(tv)[0] if tv is not None else L("console.time_unknown_short")
    st.markdown(
        f'<span class="kx-pill">{L("console.birth_summary", date=picked.strftime("%d/%m/%Y"), time=t12, place=place["name"], tz=place["timezone"], offset=offset or L("console.offset_rules"))}</span>',
        unsafe_allow_html=True,
    )  # i18n: ignore (markup around translated text)
    birth: dict[str, Any] = {
        "date": picked.isoformat(),
        "time": tv.isoformat() if tv is not None else None,
        "time_accuracy": accuracy,
        "place": {k: v for k, v in place.items() if v is not None},
    }
    if offset:
        birth["utc_offset"] = offset
    return birth


def appearance() -> None:
    """Accent colour (presets or a brand hex) and the current light/dark mode."""
    with st.expander(L("console.appearance"), icon=":material/palette:"):
        accent = choose(
            L("console.accent"), [*theme.ACCENTS, "custom"], "accent", "console.accent_option",
            radio=True, horizontal=True,
        )  # fmt: skip
        theme.swatches()
        if accent == "custom":
            st.session_state.setdefault("accent_hex", "#D9661F")
            st.color_picker(L("console.accent_custom"), key="accent_hex")
        mode = "dark" if theme.is_dark() else "light"
        st.caption(L("console.mode_now", mode=L(f"console.mode_option.{mode}")))
        st.caption(L("console.mode_hint"))


def sidebar(cfg: ConsoleConfig) -> dict[str, Any] | None:
    with st.sidebar:
        st.write(L("console.signed_in_as", user=st.session_state.user))
        if st.button(L("console.logout"), icon=":material/logout:"):
            for k in list(st.session_state):
                del st.session_state[k]
            st.rerun()
        langs = served_languages()
        st.session_state.lang = st.radio(
            L("console.language"),
            langs,
            format_func=lambda c: catalog().info(c).native_name,
            horizontal=True,
            key="lang_pick",
        )
        appearance()
        st.divider()
        entry = profile_loader(cfg, "p1")
        saved = entry["birth"] if entry else None
        manage_profiles(cfg, entry)
        st.subheader(L("console.section.person"))
        st.session_state.setdefault("name", "")
        name = st.text_input(
            L("console.name_optional"), key="name", max_chars=100,
            placeholder=L("console.name_placeholder"),
        )  # fmt: skip
        birth = birth_inputs(cfg, "p1", saved)
        st.subheader(L("console.settings"))
        ayanamsa = choose(
            L("console.ayanamsa"), ["lahiri", "raman", "kp", "true_chitra"], "ayan", "ayanamsa"
        )
        house = choose(
            L("console.house_system"),
            ["whole_sign", "equal", "sripati"],
            "house",
            "house_system",
        )
        node = choose(L("console.node"), ["mean", "true"], "node", "node_type")
        st.session_state.style = choose(
            L("console.chart_style"), ["north", "south"], "style_pick", "console.style"
        )
        month = choose(
            L("console.month_system"),
            ["auto", "amanta", "purnimanta"],
            "month",
            "console.month_option",
        )
        transit = st.date_input(
            L("console.transit_date"),
            date.today(),  # noqa: DTZ011 (console default: today's date on this machine)
            key="transit",
            min_value=MIN_DAY,
            max_value=MAX_DAY,
            format="DD/MM/YYYY",
        )
        if birth is None:
            return None
        body = {
            "birth": birth,
            "settings": {"ayanamsa": ayanamsa, "house_system": house, "node_type": node},
            "panchang_settings": {"month_system": month},
            "include_dasha_tree": True,
            "at": datetime.combine(transit, time(6, 30), tzinfo=UTC).isoformat(),
        }
        clicked = st.button(
            L("console.compute"), type="primary", key="compute", icon=":material/auto_awesome:",
            use_container_width=True,
        )  # fmt: skip
        if clicked and compute(cfg, body):
            remember_birth(cfg, "p1", birth, name)  # auto-saved to your profiles
        if st.session_state.get("resp"):
            m = st.session_state.resp["data"]["chart"]["moment"]
            flags = [L(f"console.flag.{k}") for k in views.TIME_FLAGS if m[k]]
            st.caption(
                L(
                    "console.utc_offset_used",
                    offset=views.offset_text(m["utc_offset"]),
                    utc=m["utc_datetime"][:19],
                )
                + (f" ({', '.join(flags)})" if flags else "")
            )
        if st.button(
            L("console.save_profile"), key="save_profile", icon=":material/bookmark_add:",
            use_container_width=True,
        ):  # fmt: skip
            try:
                store.save_profile(
                    cfg.database_url,
                    name or birth["place"]["name"],
                    {**birth, "name": name},
                    st.session_state.user,
                )
                st.success(L("console.saved"))
            except store.StoreError as exc:
                st.error(L("console.error.store", detail=str(exc)))
        return body


def _short_place(name: str) -> str:
    return name.split(",")[0].strip()


def auto_label(birth: dict[str, Any], code: str | None = None) -> str:
    """'15/08/1990 10:30:00 AM · Lucknow' for a birth without a name."""
    code = code or lang()
    day = date.fromisoformat(birth["date"]).strftime("%d/%m/%Y")
    tm = (
        _time_text(time.fromisoformat(birth["time"]), code)
        if birth.get("time")
        else t("console.time_unknown_short", code)
    )
    return f"{day} {tm} · {_short_place(birth['place']['name'])}"  # i18n: ignore (data)


def _time_text(tv: time, code: str) -> str:
    half = t("console.ampm.pm" if tv.hour >= 12 else "console.ampm.am", code)
    return f"{tv.hour % 12 or 12:02d}:{tv.minute:02d}:{tv.second:02d} {half}"


def _entry_label(entry: dict[str, Any] | None, code: str) -> str:
    if entry is None:
        return "—"
    b = entry["birth"]
    when = auto_label(b, code).rsplit(" · ", 1)[0]
    place = _short_place(b["place"]["name"])
    pin = "📌 " if entry["pinned"] else ""
    tag = t("console.profile_sample_tag", code) if entry["kind"] == "sample" else ""
    if entry["label"] in {auto_label(b, c) for c in served_languages()}:  # unnamed birth
        return f"{pin}{when} · {place}{tag}"  # i18n: ignore (data)
    return t(
        "console.profile_entry", code, pin=pin, name=entry["label"], when=when, place=place, tag=tag
    )


def _label_for(by_id: dict[str, dict[str, Any]], code: str, key: str) -> str:
    return _entry_label(by_id.get(key), code)


def profile_loader(cfg: ConsoleConfig, prefix: str = "p1") -> dict[str, Any] | None:
    """Pick a saved birth: the tester's own (pinned, then most recently used)
    and the shared samples. A newly picked entry fills the form below it."""
    ss = st.session_state
    user = ss.get("user", "")
    keep = f"{prefix}_profile_pick"  # chosen profile id (survives language switches)
    forced: str | None = None  # a selection made by the console, not the tester
    try:
        items = store.entries(cfg.database_url, user)
        if prefix == "p1" and not ss.get("restored"):
            ss["restored"] = True  # first run after sign-in: bring back the last birth
            forced = store.last_for(cfg.database_url, user)
    except store.StoreError as exc:
        st.caption(L("console.profiles_unavailable", detail=str(exc)))
        return None
    if not items:
        return None
    by_id = {e["id"]: e for e in items}
    pending = ss.pop(f"{prefix}_pending", None)  # just auto-saved: select it, no refill
    if pending in by_id:
        forced = pending
        ss[f"{prefix}_loaded"] = pending
    options = ["—", *by_id]
    widget = f"{keep}_{lang()}"  # one widget per language: labels are translated
    if forced in by_id:
        ss[keep] = forced
        ss.pop(widget, None)  # show the console's choice, not the old widget value
    if ss.get(keep) not in by_id:
        ss[keep] = "—"  # nothing chosen, or the profile was deleted
    if ss.get(widget) not in options:
        ss.pop(widget, None)
    pick = st.selectbox(
        L("console.load_profile"),
        options,
        index=options.index(ss[keep]),
        format_func=partial(_label_for, by_id, lang()),  # language bound now
        key=widget,
        help=L("console.load_profile_help"),
    )
    ss[keep] = pick
    if pick == "—":
        ss[f"{prefix}_loaded"] = None
        return None
    entry = by_id[pick]
    if ss.get(f"{prefix}_loaded") != pick:  # newly picked: fill the form
        ss[f"{prefix}_loaded"] = pick
        seed_birth(prefix, entry["birth"])
        if prefix == "p1":
            ss["name"] = entry["birth"].get("name") or ""
        if prefix == "p1":
            with contextlib.suppress(store.StoreError):
                store.touch(cfg.database_url, user, pick)
    return entry


def manage_profiles(cfg: ConsoleConfig, entry: dict[str, Any] | None) -> None:
    """Rename, pin or delete the selected profile; clear unpinned ones."""
    ss = st.session_state
    user, url = ss.get("user", ""), cfg.database_url
    with st.expander(L("console.manage_profiles"), icon=":material/folder_managed:"):
        try:
            if entry is None:
                st.caption(L("console.manage_pick_first"))
            elif entry["kind"] == "sample" or not entry["mine"]:
                st.caption(L("console.sample_readonly"))
            else:
                new = st.text_input(L("console.rename"), entry["label"], key=f"ren_{entry['id']}")
                c = st.columns(3)
                if c[0].button(L("console.rename_btn"), key="pr_rename", use_container_width=True):
                    store.rename(url, user, entry["id"], new)
                    st.rerun()
                pin_label = "console.unpin" if entry["pinned"] else "console.pin"
                if c[1].button(L(pin_label), key="pr_pin", use_container_width=True):
                    store.set_pinned(url, user, entry["id"], not entry["pinned"])
                    st.rerun()
                if c[2].button(L("console.delete_profile"), key="pr_del", use_container_width=True):
                    store.delete_own(url, user, entry["id"])
                    ss.pop("p1_profile_pick", None)
                    st.rerun()
            st.divider()
            sure = st.checkbox(L("console.confirm_clear"), key="pr_sure")
            if st.button(L("console.clear_unpinned"), key="pr_clear", disabled=not sure):
                n = store.clear_unpinned(url, user)
                ss.pop("p1_profile_pick", None)
                ss["pr_cleared"] = n
                st.rerun()
            if "pr_cleared" in ss:
                st.caption(L("console.cleared", n=ss.pop("pr_cleared")))
        except store.StoreError as exc:
            st.error(L("console.error.store", detail=str(exc)))


def remember_birth(cfg: ConsoleConfig, prefix: str, birth: dict[str, Any], name: str = "") -> None:
    """Auto-save a computed birth to this tester's private list."""
    try:
        pid = store.remember(
            cfg.database_url,
            st.session_state.get("user", ""),
            name.strip() or auto_label(birth),
            {**birth, "name": name.strip()},
            mark_used=prefix == "p1",  # a matching partner is not "your last birth"
        )
        st.session_state[f"{prefix}_pending"] = pid
    except store.StoreError as exc:
        st.caption(L("console.error.store", detail=str(exc)))


def compute(cfg: ConsoleConfig, body: dict[str, Any]) -> bool:
    try:
        st.session_state.resp = client(cfg).chart_preview(body)
        st.session_state.body = body
    except ApiError as exc:
        st.session_state.resp = None
        st.error(L("console.error.api", detail=str(exc)))
        return False
    return True


# ---------------------------------------------------------------- verdicts


def verdict_box(cfg: ConsoleConfig, tab: str, finding_id: str | None = None) -> None:
    key = f"v_{tab}_{finding_id or 'tab'}"
    with st.form(key):
        st.caption(
            L("console.verdict")
            + (f" — `{finding_id}`" if finding_id else f" — {L(f'console.tab.{tab}')}")
        )
        verdicts = ["correct", "incorrect", "unsure"]
        labels = [L(f"console.{v}") for v in verdicts]
        shown = st.radio(
            L("console.verdict"),
            labels,
            horizontal=True,
            label_visibility="collapsed",
            key=f"{key}_r_{lang()}",  # per language: labels change with it
        )
        choice = verdicts[labels.index(shown)] if shown in labels else verdicts[0]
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
                st.success(L("console.verdict_saved"))
            except store.StoreError as exc:
                st.error(L("console.error.store", detail=str(exc)))


# ---------------------------------------------------------------- tabs


def tab_summary(resp: dict[str, Any]) -> None:
    rows = views.summary_rows(resp, t, lang())
    st.table(pd.DataFrame(rows, columns=["", L("console.col.value")]).set_index(""))


def _image_body(division: int, fmt: str = "svg", scale: int = 1) -> dict[str, Any]:
    body = st.session_state.body
    return {
        "birth": body["birth"],
        "settings": body["settings"],
        "division": division,
        "style": st.session_state.style,
        "theme": st.session_state.get("chart_theme_value", "light"),
        "degrees": bool(st.session_state.get("chart_degrees", False)),
        "format": fmt,
        "scale": scale,
    }


def tab_charts(cfg: ConsoleConfig) -> None:
    c0, c00 = st.columns(2)
    st.session_state.chart_theme_value = choose(
        L("console.chart_theme"),
        ["light", "dark"],
        "chart_theme",
        "console.theme",
        radio=True,
        container=c0,
        horizontal=True,
    )
    c00.checkbox(L("console.chart_degrees"), key="chart_degrees")
    api = client(cfg)
    try:
        c1, c2 = st.columns(2)
        c1.image(api.chart_image(_image_body(1)).decode("utf-8"))
        c2.image(api.chart_image(_image_body(9)).decode("utf-8"))
        div = st.selectbox(
            L("console.any_varga"),
            DIVISIONS,
            index=DIVISIONS.index(10),
            format_func=lambda d: f"D{d}",
            key="varga_pick",
        )
        svg = api.chart_image(_image_body(div))
        st.image(svg.decode("utf-8"))
    except ApiError as exc:
        st.error(L("console.error.api", detail=str(exc)))
        return
    d1, d2, d3 = st.columns(3)
    d1.download_button(
        L("console.download_svg"),
        svg,
        file_name=f"chart_D{div}.svg",
        mime="image/svg+xml",
        key="dl_svg",
    )
    scale = d2.selectbox(
        L("console.png_scale"), [1, 2, 3], format_func=lambda k: f"{k}x", key="png_scale"
    )
    try:
        png = api.chart_image(_image_body(div, "png", scale))
        d3.download_button(
            L("console.download_png"),
            png,
            file_name=f"chart_D{div}@{scale}x.png",
            mime="image/png",
            key="dl_png",
        )
    except ApiError as exc:
        d3.caption(L("console.png_unavailable", detail=exc.title))
    st.caption(L("console.renderer_note"))


# ---------------------------------------------------------------- horoscope


PERIODS = ("daily", "weekly", "monthly", "quarterly", "yearly")
SIGN_KEYS = (
    "aries", "taurus", "gemini", "cancer", "leo", "virgo",
    "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces",
)  # fmt: skip


def _horoscope_view(cfg: ConsoleConfig, resp: dict[str, Any], col: Any) -> None:
    h = resp["data"]

    def c(key: str) -> str:
        return L(f"console.col.{key}")

    with col:
        st.subheader(L(f"horoscope.kind.{h['kind']}"))
        st.caption(
            L("console.horoscope_header", sign=h["moon_sign_name"], start=h["start"], end=h["end"])
        )
        st.metric(L("horoscope.label.overall"), f"{h['overall_score']} / 100")
        st.write(h["summary"])
        st.bar_chart(pd.Series({a["name"]: a["score"] for a in h["areas"]}), horizontal=True)
        st.dataframe(
            pd.DataFrame(
                [
                    {c("area"): a["name"], c("score"): a["score"], c("text"): a["text"]}
                    for a in h["areas"]
                ]
            ),
            hide_index=True,
        )
        if h["key_dates"]:
            st.write(f"**{L('horoscope.label.key_dates')}**")
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            c("date"): k["date"],
                            c("kind"): L(f"console.keydate.{k['kind']}"),
                            c("text"): k["text"],
                            c("why"): "; ".join(k["reasons"]),
                        }
                        for k in h["key_dates"]
                    ]
                ),
                hide_index=True,
            )
        lk = h["lucky"]
        window = (
            L(
                "common.from_to",
                start=lk["time_window"]["start"][:5],
                end=lk["time_window"]["end"][:5],
            )
            if lk["time_window"]
            else L("common.none")
        )
        st.write(
            f"**{L('horoscope.label.lucky')}:** {lk['colour']} · {lk['number']} · {window} "
            f"({lk['date']}; {lk['rule']})"
        )
        st.write(f"**{L('horoscope.label.dos')}:** " + " ".join(h["dos"]))
        st.write(f"**{L('horoscope.label.donts')}:** " + " ".join(h["donts"]))
        if h["remedies"]:
            st.write(f"**{L('horoscope.label.remedies')}:**")
            for r in h["remedies"]:
                st.write(f"- **{r['kind_name']}**: {r['text']}")
            st.caption(h["remedies_disclaimer"])
        st.write(f"**{L('horoscope.label.predictions')}**")
        for p in h["predictions"]:
            with st.expander(f"{p['text']} ({p['window_start']} → {p['window_end']})"):
                st.caption(L("console.prediction_rules", rules=", ".join(p["rule_ids"])))
                st.code(p["prediction_id"])
                verdict_box(cfg, "horoscope", p["prediction_id"])
        st.caption(h["disclaimer"])
        st.dataframe(
            pd.DataFrame(
                [(L(f"console.version.{k}"), v) for k, v in h["versions"].items()],
                columns=["", c("value")],
            ),
            hide_index=True,
        )
        verdict_box(cfg, "horoscope", f"{h['kind']}:{h['period']}:{h['start']}")
        with st.expander(L("console.tab.raw")):
            st.code(json.dumps(resp, ensure_ascii=False, indent=2)[:100_000], language="json")


def tab_horoscope(cfg: ConsoleConfig, resp: dict[str, Any]) -> None:
    body = st.session_state.body
    default_day = date.fromisoformat(body["at"][:10])
    c1, c2 = st.columns(2)
    period = choose(L("console.horoscope_period"), PERIODS, "h_period", "period", container=c1)
    on = c2.date_input(
        L("console.horoscope_date"), default_day, key="h_date",
        min_value=MIN_DAY, max_value=MAX_DAY, format="DD/MM/YYYY",
    )  # fmt: skip
    if st.button(L("console.horoscope_go"), type="primary", key="h_go"):
        moon = next(p for p in resp["data"]["chart"]["planets"] if p["planet"] == "moon")
        api = client(cfg)
        try:
            st.session_state.horoscopes = (
                api.horoscope_generic(SIGN_KEYS[moon["sign"] - 1], period, on.isoformat()),
                api.horoscope_personal(
                    {
                        "birth": body["birth"],
                        "settings": body["settings"],
                        "period": period,
                        "date": on.isoformat(),
                    }
                ),
            )
        except ApiError as exc:
            st.error(L("console.error.api", detail=str(exc)))
            return
    pair = st.session_state.get("horoscopes")
    if not pair:
        st.info(L("console.horoscope_hint", button=L("console.horoscope_go")))
        return
    left, right = st.columns(2)
    _horoscope_view(cfg, pair[0], left)
    _horoscope_view(cfg, pair[1], right)


def tab_dasha(resp: dict[str, Any]) -> None:
    dasha = resp["data"]["dasha"]
    at = datetime.fromisoformat(st.session_state.body["at"])
    st.write(L("console.current_dasha_value", path=views.current_dasha(resp["data"], t, lang(), 5)))
    hl = theme.row_css("current")  # readable in light and dark mode
    for maha in dasha["vimshottari_tree"] or []:
        current = datetime.fromisoformat(maha["start"]) <= at < datetime.fromisoformat(maha["end"])
        label = ("▶ " if current else "") + L(
            "console.mahadasha_label",
            lord=L(f"planet.{maha['name']}"),
            start=maha["start"][:10],
            end=maha["end"][:10],
        )
        with st.expander(label, expanded=current):
            rows = views.dasha_tree_rows(maha["children"], at, t, lang())
            df = pd.DataFrame(rows)
            st.dataframe(
                df.style.apply(
                    lambda r: [hl if r["current"] else "" for _ in r],
                    axis=1,
                ),
                hide_index=True,
                use_container_width=True,
                column_config={
                    "current": st.column_config.CheckboxColumn(L("console.col.current"))
                },
            )
    st.subheader(L("console.yogini_dasha"))
    for maha in dasha["yogini_tree"] or []:
        with st.expander(
            L(
                "console.yogini_label",
                name=L(f"yogini.{maha['name']}"),
                lord=L(f"planet.{maha['lord']}"),
                start=maha["start"][:10],
                end=maha["end"][:10],
            )
        ):
            st.dataframe(
                pd.DataFrame(views.dasha_tree_rows(maha["children"], at, t, lang())),
                hide_index=True,
            )


def tab_panchang(resp: dict[str, Any]) -> None:
    p = resp["data"]["panchang_at_birth"]
    if p is None:
        st.info(L("console.no_panchang"))
        return

    def spans(key: str) -> str:
        return ", ".join(f"{L(s['key'])} {L('common.until', time=s['end'][11:16])}" for s in p[key])

    def month(m: dict[str, Any]) -> str:
        name = L(m["key"])
        return L("panchang.adhika_month", month=name) if m["adhika"] else name

    def window(w: dict[str, Any]) -> str:
        return L("common.from_to", start=w["start"][11:16], end=w["end"][11:16])

    rows = [
        (L("console.hindu_day"), p["date"]),
        (L("console.hindu_date"), hindu_date(p, lang())),
        (L("console.vara"), L(f"weekday.{WEEKDAYS[p['vara'] - 1]}")),
        (L("console.paksha"), L(f"paksha.{p['paksha']}")),
        (L("console.tithi"), spans("tithis")),
        (L("console.nakshatra_col"), spans("nakshatras")),
        (L("console.yoga_col"), spans("yogas")),
        (L("console.karana"), spans("karanas")),
        (
            L("console.month_shown"),
            f"{month(p['month'])} ({L('panchang.month_reason.' + p['month_system_reason'])})",
        ),
        (L("panchang.month_system.amanta"), month(p["month_amanta"])),
        (L("panchang.month_system.purnimanta"), month(p["month_purnimanta"])),
        (
            f"{L('panchang.sunrise')} / {L('panchang.sunset')}",
            f"{p['sunrise'][11:19]} / {p['sunset'][11:19]}",
        ),
        (L("panchang.rahu_kaal"), window(p["rahu_kaal"])),
        (
            L("panchang.abhijit"),
            window(p["abhijit_muhurat"])
            + ("" if p["abhijit_auspicious"] else f" ({L('panchang.abhijit_not_auspicious')})"),
        ),
    ]
    st.table(pd.DataFrame(rows, columns=["", L("console.col.value")]).set_index(""))


def tab_transits(resp: dict[str, Any]) -> None:
    tr = resp["data"]["transits"]
    lg = lang()

    def c(key: str) -> str:
        return L(f"console.col.{key}")

    st.write(L("console.transits_at", at=tr["at"][:16]))
    st.dataframe(
        pd.DataFrame(
            [
                {
                    c("planet"): views.planet_name(p["planet"], t, lg),
                    c("sign"): views.sign_name(p["sign"], t, lg),
                    c("degree"): views.dms(p["degree_in_sign"]),
                    c("nakshatra"): views.nakshatra_name(p["nakshatra"], t, lg),
                    c("from_lagna"): p["house_from_lagna"],
                    c("from_moon"): p["house_from_moon"],
                    c("retro"): L("console.mark.retro") if p["retrograde"] else "",
                }
                for p in tr["positions"]
            ]
        ),
        hide_index=True,
    )
    s = tr["saturn"]
    sade = (
        L("console.sade_sati_active", phase=str(s["sade_sati_phase"]))
        if s["sade_sati_active"]
        else L("common.not_active")
    )
    dhaiya = (
        f"{L('common.active')} ({L('saturn_phase.' + s['dhaiya']['kind'])})"
        if s["dhaiya_active"]
        else L("common.not_active")
    )
    st.write(f"**{L('saturn_phase.sade_sati')}:** {sade} · **{L('console.dhaiya')}:** {dhaiya}")
    for label, period in (
        (L("saturn_phase.sade_sati"), s["sade_sati"]),
        (L("console.dhaiya"), s["dhaiya"]),
    ):
        if not period:
            continue
        st.write(
            L(
                "console.period_dates",
                label=label,
                start=period["start"][:10],
                end=period["end"][:10],
            )
        )
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        c("sign"): views.sign_name(g["sign"], t, lg),
                        c("from_moon"): g["house_from_moon"],
                        c("inside"): views.yes_no(g["inside"], t, lg),
                        c("entered_retrograde"): views.yes_no(g["entered_retrograde"], t, lg),
                        c("start"): g["start"][:10],
                        c("end"): g["end"][:10],
                    }  # fmt: skip
                    for g in period["segments"]
                ]
            ),
            hide_index=True,
        )


def tab_ashtakavarga(resp: dict[str, Any]) -> None:
    rows, ok = views.ashtakavarga_rows(resp["data"]["ashtakavarga"], t, lang())
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    (st.success if ok else st.error)(
        L("console.sav_total", total=resp["data"]["ashtakavarga"]["total"])
    )


def tab_findings(cfg: ConsoleConfig, resp: dict[str, Any]) -> None:
    f, lg = resp["data"]["findings"], lang()

    def c(key: str) -> str:
        return L(f"console.col.{key}")

    st.caption(f["disclaimer"])
    st.subheader(L("console.life_area_scores"))
    st.bar_chart(pd.Series({a["name"]: a["score"] for a in f["life_areas"]}))
    for a in f["life_areas"]:
        st.write(f"**{a['name']} ({a['score']})** {a['text']}")
    st.subheader(L("console.doshas"))
    st.dataframe(
        pd.DataFrame(
            [
                {
                    c("dosha"): d["name"],
                    c("status"): d["status_text"],
                    c("cancellations"): "; ".join(d["cancellation_texts"]),
                }  # fmt: skip
                for d in f["doshas"]
            ]
        ),
        hide_index=True,
    )
    st.subheader(L("console.every_finding"))
    special = [r for r in f["active"] if r["family"] not in ("lordship", "placement")]
    for r in special:
        with st.expander(
            L(
                "console.finding_label",
                name=r["name"],
                status=views.status_text(r, t, lg),
                strength=f"{r['strength']:.2f}",
            )
        ):
            st.write(r["interpretation"])
            if r["timing"]:
                st.caption(r["timing"])
            st.write(f"**{L('console.why')}:** " + "; ".join(r["reason_texts"]))
            if r["cancelled"]:
                st.write(f"**{L('console.cancelled_by')}:** " + "; ".join(r["cancellation_texts"]))
            src = r["source"]
            verified = L("console.verified") if src["verified"] else "⚠️ " + L("console.unverified")
            st.write(f"**{L('console.source')}:** {src['text']}, {src['chapter']} — {verified}")
            if r["activation"]:
                st.dataframe(
                    pd.DataFrame(
                        [
                            {
                                c("level"): L(f"dasha.{w['level']}"),
                                c("dasha"): views.dasha_path(w["path"], t, lg),
                                c("start"): w["start"][:10],
                                c("end"): w["end"][:10],
                            }
                            for w in r["activation"]
                        ]
                    ),
                    hide_index=True,
                )
            verdict_box(cfg, "findings", r["rule_id"])
    st.subheader(L("console.lords_and_placements"))
    st.dataframe(
        pd.DataFrame(views.finding_rows(f, t, lg, {"lordship", "placement"})), hide_index=True
    )
    st.subheader(L("console.remedies"))
    st.warning(f["remedies_disclaimer"] + " " + f["disclaimer"])
    for rem in f["remedies"]:
        st.write(f"- **{rem['kind_name']}** ({rem['for_text']}): {rem['text']}")


def tab_matching(cfg: ConsoleConfig, resp: dict[str, Any]) -> None:
    role = choose(
        L("console.sidebar_chart_is"),
        ["bride", "groom"],
        "m_role",
        "console",
        radio=True,
        horizontal=True,
    )
    st.write(L("console.second_person"))
    profile_loader(cfg, "p2")  # pick the partner from your profiles or the samples
    other = birth_inputs(cfg, "p2")
    if other is None:
        return
    if st.button(L("console.compute_match"), key="m_go"):
        first = st.session_state.body["birth"]
        bride, groom = (first, other) if role == "bride" else (other, first)
        try:
            st.session_state.match = client(cfg).matching_preview(
                {"bride": bride, "groom": groom, "settings": st.session_state.body["settings"]}
            )
            remember_birth(cfg, "p2", other)  # the partner is saved too
        except ApiError as exc:
            st.error(L("console.error.api", detail=str(exc)))
    m = st.session_state.get("match")
    if not m:
        return
    d = m["data"]
    text = d["text"]
    c1, c2, c3 = st.columns(3)
    c1.metric(L("console.total_shown"), f"{d['total']} / 36")
    c2.metric(L("console.col.raw"), d["total_raw"])
    c3.metric(L("console.col.after_cancellation"), d["total_after_cancellation"])
    st.write(f"**{L('console.verdict_label')}:** {text['verdict']}")
    for flag in text["flags"]:
        st.warning(flag)
    st.dataframe(pd.DataFrame(views.matching_rows(d, t, lang())), hide_index=True)
    st.write(f"**{L('console.manglik_comparison')}**")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    L("console.col.person"): L(f"console.{who}"),
                    L("console.col.severity"): text[f"{who}_manglik"]["severity"],
                    L("console.col.manglik"): views.yes_no(
                        d[f"{who}_manglik"]["manglik"], t, lang()
                    ),
                    L("console.col.from"): text[f"{who}_manglik"]["references"],
                    L("console.col.status"): text[f"{who}_manglik"]["status"],
                }  # fmt: skip
                for who in ("bride", "groom")
            ]
        ),
        hide_index=True,
    )
    if text["manglik_both"]:
        st.info(text["manglik_both"])
    st.caption(d["disclaimer"])


def _diff_table(diffs: list[Diff]) -> None:
    passed, failed = L("console.pass"), L("console.fail")
    df = pd.DataFrame([{**d.__dict__, "ok": passed if d.ok else failed} for d in diffs]).drop(
        columns=["ratio"]
    )
    ok, bad = theme.row_css("pass"), theme.row_css("fail")
    st.dataframe(
        df.style.apply(
            lambda r: [ok if r["ok"] == passed else bad for _ in r],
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

    st.write(L("console.compare_help"))
    kind = choose(
        L("console.reference_type"),
        ["chart", "panchang"],
        "cmp_kind",
        "console.reference",
        radio=True,
        horizontal=True,
    )

    def to_path(label: str, key: str) -> Path | None:
        up = st.file_uploader(L("console.csv_upload", label=label), type=["csv"], key=f"{key}_file")
        txt = st.text_area(L("console.csv_paste", label=label), key=f"{key}_text")
        raw = up.getvalue().decode("utf-8-sig") if up else txt
        if not raw.strip():
            return None
        tmp = Path(tempfile.mkdtemp()) / f"{key}.csv"
        tmp.write_text(raw, encoding="utf-8")
        return tmp

    try:
        if kind == "chart":
            chart_csv = to_path(L("console.reference.chart_csv"), "cmp_chart")
            dasha_csv = to_path(L("console.reference.dasha_csv"), "cmp_dasha")
            if chart_csv and st.button(L("console.compare"), key="cmp_go"):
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
                st.subheader(
                    f"{case.id}: {L('console.within_tolerance' if ok else 'console.differences')}"
                )
                _diff_table(diffs)
                if ok and st.button(L("console.add_golden", id=case.id), key=f"add_{case.id}"):
                    path = cfg.golden_dir / "charts_d1.json"
                    merged = {c.id: c for c in load_cases(path)} | {case.id: case}
                    save_cases(list(merged.values()), path)
                    st.success(L("console.saved_to", path=str(path)))
        else:
            p_csv = to_path(L("console.reference.panchang_csv"), "cmp_pan")
            if p_csv and st.button(L("console.compare"), key="cmp_pgo"):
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
                st.subheader(
                    f"{pc.id}: {L('console.within_tolerance' if ok else 'console.differences')}"
                )
                _diff_table(diffs)
                if ok and st.button(L("console.add_golden", id=pc.id), key=f"addp_{pc.id}"):
                    path = cfg.golden_dir / "panchang.json"
                    merged = {c.id: c for c in load_panchang_cases(path)} | {pc.id: pc}
                    save_panchang_cases(list(merged.values()), path)
                    st.success(L("console.saved_to", path=str(path)))
    except (SystemExit, ApiError, ValueError) as exc:
        st.error(L("console.compare_failed", detail=str(exc)))


def kundali_page(cfg: ConsoleConfig) -> None:  # noqa: PLR0915 (one block per tab)
    sidebar(cfg)
    st.header(L("console.page.kundali"))
    resp = st.session_state.get("resp")
    if not resp:
        st.info(L("console.start_hint", button=L("console.compute")))
        return
    names = ["summary", "charts", "planets", "houses", "dasha", "panchang", "transits",
             "ashtakavarga", "findings", "reports", "matching", "raw", "compare", "horoscope",
             "question"]  # fmt: skip
    tabs = dict(zip(names, st.tabs([L(f"console.tab.{n}") for n in names]), strict=True))
    lg = lang()
    chart = resp["data"]["chart"]
    with tabs["summary"]:
        tab_summary(resp)
        verdict_box(cfg, "summary")
    with tabs["charts"]:
        tab_charts(cfg)
        verdict_box(cfg, "charts")
    with tabs["planets"]:
        st.dataframe(
            pd.DataFrame(views.planet_rows(chart, t, lg)),
            hide_index=True,
            use_container_width=True,
        )
        verdict_box(cfg, "planets")
    with tabs["houses"]:
        st.caption(
            f"{L('console.house_system')}: {L('house_system.' + chart['settings']['house_system'])}"
        )
        st.dataframe(
            pd.DataFrame(views.house_rows(chart, t, lg)),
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
    with tabs["reports"]:
        report_pages.reports_tab(cfg, client(cfg))
        verdict_box(cfg, "reports")
    with tabs["matching"]:
        tab_matching(cfg, resp)
        if st.session_state.get("match"):
            verdict_box(cfg, "matching")
    with tabs["raw"]:
        raw = json.dumps(resp, ensure_ascii=False, indent=2)
        st.download_button(
            L("console.download_json"),
            raw,
            file_name="kundali_preview.json",
            mime="application/json",
        )
        st.code(raw[:200_000], language="json")
    with tabs["compare"]:
        tab_compare(cfg)
    with tabs["horoscope"]:
        tab_horoscope(cfg, resp)
    with tabs["question"]:
        question_pages.ask_tab(cfg, client(cfg))


# ---------------------------------------------------------------- accuracy pages


def golden_page(cfg: ConsoleConfig) -> None:
    st.title(L("console.page.golden"))
    st.write(L("console.golden_help", dir=str(cfg.golden_dir)))
    if st.button(L("console.run_golden"), type="primary", key="run_golden"):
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
            st.warning(L("console.run_not_recorded", detail=str(exc)))
    results: list[Any] | None = st.session_state.get("golden")
    if not results:
        return
    sm = summarise(results)
    c = st.columns(4)
    c[0].metric(L("console.passed"), f"{sm['passed']} / {sm['total']}")
    c[1].metric(L("console.independent"), sm["independent"])
    c[2].metric(L("console.self_generated"), sm["self_generated"])
    c[3].metric(L("console.failed"), sm["total"] - sm["passed"])
    st.dataframe(
        pd.DataFrame(
            [
                {
                    L("console.col.kind"): r.kind,
                    L("console.col.case"): r.id,
                    L("console.col.type"): L(
                        "console.self_generated_case"
                        if r.self_generated
                        else "console.reference_case"
                    ),
                    L("console.col.result"): L("console.pass" if r.passed else "console.fail"),
                    L("console.col.worst"): (
                        L(
                            "console.worst_value",
                            item=r.worst.item,
                            difference=str(r.worst.difference),
                            tolerance=str(r.worst.tolerance),
                        )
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
            with st.expander(f"{L('console.fail')} {r.kind} {r.id}"):
                if r.error:
                    st.error(r.error)
                _diff_table([d for d in r.diffs if not d.ok] or r.diffs)


def dashboard_page(cfg: ConsoleConfig) -> None:
    st.title(L("console.page.dashboard"))
    golden: list[Any] = [
        *load_cases(cfg.golden_dir / "charts_d1.json"),
        *load_panchang_cases(cfg.golden_dir / "panchang.json"),
    ]
    c = st.columns(2)
    c[0].metric(L("console.independent_cases"), sum(not g.self_generated for g in golden))
    c[1].metric(L("console.self_generated_cases"), sum(g.self_generated for g in golden))
    try:
        run_rows = store.runs(cfg.database_url)
        note_rows = store.notes(cfg.database_url)
    except store.StoreError as exc:
        st.error(L("console.error.store", detail=str(exc)))
        return
    st.subheader(L("console.pass_rate_by_version"))
    if run_rows:
        df = pd.DataFrame(run_rows)
        st.bar_chart(df.groupby("engine_version")["pass_rate"].last())
        st.dataframe(df, hide_index=True)
    else:
        st.info(L("console.no_runs"))
    st.subheader(L("console.reviewer_verdicts"))
    if not note_rows:
        st.info(L("console.no_verdicts"))
        return
    notes_df = pd.DataFrame(note_rows)
    notes_df["correct"] = notes_df["verdict"].isin(["correct", "agree"])  # agree: question tab
    by_tab = notes_df.groupby("tab").agg(notes=("verdict", "size"), pct_correct=("correct", "mean"))
    by_tab["pct_correct"] = (100 * by_tab["pct_correct"]).round(1)
    st.write(f"**{L('console.by_tab')}**")
    st.dataframe(by_tab)
    rules = notes_df[notes_df["finding_id"] != ""]
    if not rules.empty:
        by_rule = rules.groupby("finding_id").agg(
            notes=("verdict", "size"), pct_correct=("correct", "mean")
        )
        by_rule["pct_correct"] = (100 * by_rule["pct_correct"]).round(1)
        st.write(f"**{L('console.by_rule')}**")
        st.dataframe(by_rule)
        wrong = sorted(set(rules.loc[rules["verdict"] == "incorrect", "finding_id"]))
        st.write(
            f"**{L('console.rules_marked_incorrect')}:** "
            + (", ".join(f"`{w}`" for w in wrong) or L("common.none"))
        )
    st.download_button(
        L("console.export_notes"),
        store.notes_csv(note_rows),
        file_name="review_notes.csv",
        mime="text/csv",
    )
    st.caption(L("console.export_warning"))


# ---------------------------------------------------------------- main


INFO_DIR = Path(__file__).resolve().parent / "info"


def info_page() -> None:
    """Project overview: what is built, what is left, customer-experience
    ideas (tools/console/info/<lang>.md; English when a language has none)."""
    path = INFO_DIR / f"{lang()}.md"
    if not path.exists():
        st.caption(L("console.info.fallback"))
        path = INFO_DIR / "en.md"
    st.markdown(path.read_text(encoding="utf-8"))


@st.cache_resource(show_spinner=False)
def _ensure_samples(url: str | None) -> int:
    """Add the shared sample births once per console process."""
    try:
        return store.ensure_samples(url)
    except store.StoreError:
        _ensure_samples.clear()  # retry on the next run (database not ready yet)
        return 0


def _accent() -> str:
    """The chosen accent, read from the widget itself (this run's click),
    not from the value saved at the end of the previous run."""
    options = [*theme.ACCENTS, "custom"]
    shown = str(st.session_state.get(f"accent_{lang()}", ""))
    labels = {L(f"console.accent_option.{o}"): o for o in options}
    name = labels.get(shown) or str(st.session_state.get("accent__value", theme.DEFAULT_ACCENT))
    return theme.accent_hex(name, st.session_state.get("accent_hex"))


def main() -> None:
    st.set_page_config(
        page_title=t("console.page_title", "en"), page_icon=":material/brightness_7:", layout="wide"
    )
    cfg = load_config()
    st.session_state.setdefault("lang", "en")
    theme.inject(_accent())
    allowed = ACCOUNT_ENVS if cfg.auth_mode == "account" else ALLOWED_ENVS
    if cfg.env not in allowed:
        st.error(L("console.env_refused", envs=", ".join(allowed), env=cfg.env))
        st.stop()
    if cfg.auth_mode != "account":
        if cfg.env != "dev":
            st.error(L("console.env_login_dev_only"))
            st.stop()
        if not cfg.users:
            st.error(L("console.no_users"))
            st.stop()
    if not login(cfg):
        st.stop()
    _ensure_samples(cfg.database_url)
    theme.banner(
        L("console.title"),
        L("console.banner_sub"),
        [cfg.env.upper(), st.session_state.get("user", ""), catalog().info(lang()).native_name],
    )
    account = st.session_state.get("account_session")
    role = account.role if account is not None else None
    admin_pages = (
        [
            st.Page(
                lambda: tenant_pages.tenants_page(client(cfg), role),
                title=L("console.page.tenants"),
                icon=":material/key:",
                url_path="tenants",
            )
        ]
        if role == "admin"
        else []
    )
    page = st.navigation(
        [
            st.Page(
                lambda: kundali_page(cfg),
                title=L("console.page.kundali"),
                icon=":material/auto_awesome:",
                url_path="kundali",
                default=True,
            ),
            st.Page(
                lambda: golden_page(cfg),
                title=L("console.page.golden"),
                url_path="golden",
                icon=":material/verified:",
            ),
            st.Page(
                lambda: dashboard_page(cfg),
                title=L("console.page.dashboard"),
                icon=":material/monitoring:",
                url_path="dashboard",
            ),
            st.Page(
                lambda: learning_pages.events_page(cfg, client(cfg)),
                title=L("console.page.events"),
                icon=":material/event_note:",
                url_path="events",
            ),
            st.Page(
                lambda: learning_pages.learning_page(client(cfg)),
                title=L("console.page.learning"),
                icon=":material/model_training:",
                url_path="learning",
            ),
            st.Page(
                lambda: collect_pages.collection_page(client(cfg)),
                title=L("console.page.collect"),
                icon=":material/group_add:",
                url_path="collect",
            ),
            st.Page(
                lambda: question_pages.backtest_page(client(cfg)),
                title=L("console.page.backtest"),
                icon=":material/history:",
                url_path="backtest",
            ),
            *admin_pages,
            st.Page(
                info_page, title=L("console.page.info"), url_path="info", icon=":material/info:"
            ),
        ]
    )
    page.run()


if __name__ == "__main__":  # streamlit runs the script as __main__
    main()
