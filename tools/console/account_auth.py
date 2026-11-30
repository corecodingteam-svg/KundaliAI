"""Account sign-in for the console: the same email + password accounts as the app.

The console signs testers in with ``POST /v1/auth/login`` and sends the access token to the API
as ``Authorization: Bearer``; the API checks the role (tester or admin, set with
scripts/set_role.py). Access tokens last 15 minutes; the console renews them with the refresh
token two minutes before expiry. Passwords and tokens are never logged or stored on disk.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, replace

import httpx

REFRESH_MARGIN = 120  # seconds before expiry


class AccountAuthError(Exception):
    """The API could not be reached or answered unexpectedly."""


@dataclass(frozen=True)
class AccountSession:
    """A signed-in console session (kept in Streamlit session state only)."""

    email: str
    role: str
    access_token: str
    refresh_token: str
    expires_at: float  # epoch seconds

    def __repr__(self) -> str:
        return f"AccountSession(email={self.email!r}, role={self.role!r}, tokens=<hidden>)"


def _post(http: httpx.Client, url: str, body: dict[str, str], lang: str) -> httpx.Response:
    try:
        return http.post(url, json=body, headers={"Accept-Language": lang}, timeout=15)
    except httpx.HTTPError as exc:
        raise AccountAuthError(type(exc).__name__) from exc


def sign_in(
    api_url: str, email: str, password: str, http: httpx.Client, lang: str = "en",
    now: float | None = None,
) -> AccountSession | None:  # fmt: skip
    """Sign in; None for a wrong email or password, AccountAuthError on outages."""
    r = _post(http, f"{api_url}/v1/auth/login", {"email": email, "password": password}, lang)
    if r.status_code in (401, 422):
        return None
    if r.status_code != 200:
        raise AccountAuthError(f"status {r.status_code}")
    data = r.json()["data"]
    t = time.time() if now is None else now
    return AccountSession(
        email=email.strip().lower(),
        role=str(data["role"]),
        access_token=str(data["access_token"]),
        refresh_token=str(data["refresh_token"]),
        expires_at=t + int(data.get("expires_in", 900)),
    )


def refresh(
    api_url: str, session: AccountSession, http: httpx.Client, now: float | None = None
) -> AccountSession:
    """A new token pair from the refresh token (AccountAuthError if it was revoked or expired)."""
    r = _post(http, f"{api_url}/v1/auth/refresh", {"refresh_token": session.refresh_token}, "en")
    if r.status_code != 200:
        raise AccountAuthError(f"refresh failed ({r.status_code})")
    data = r.json()["data"]
    t = time.time() if now is None else now
    return replace(
        session,
        role=str(data["role"]),
        access_token=str(data["access_token"]),
        refresh_token=str(data["refresh_token"]),
        expires_at=t + int(data.get("expires_in", 900)),
    )


def fresh(
    api_url: str, session: AccountSession, http: httpx.Client, now: float | None = None
) -> AccountSession:
    """The session, refreshed when its access token expires within two minutes."""
    t = time.time() if now is None else now
    if session.expires_at - t > REFRESH_MARGIN:
        return session
    return refresh(api_url, session, http, now=t)
