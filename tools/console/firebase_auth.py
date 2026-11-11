"""Firebase email/password sign-in for the console (staging; Stage 8).

The console signs testers in through the Firebase Auth REST API (the same
accounts as the app) and sends the resulting ID token to the API as
``Authorization: Bearer``. The API verifies it and checks the ``role``
custom claim (tester or admin, set with scripts/set_role.py). ID tokens last
an hour; the console refreshes them with the refresh token five minutes
before expiry. Passwords and tokens are never logged or stored on disk.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, replace

import httpx

SIGN_IN_URL = "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword"
REFRESH_URL = "https://securetoken.googleapis.com/v1/token"
REFRESH_MARGIN = 300  # seconds before expiry
# Firebase answers 400 with these for wrong credentials (not an outage).
BAD_CREDENTIALS = (
    "EMAIL_NOT_FOUND",
    "INVALID_PASSWORD",
    "INVALID_LOGIN_CREDENTIALS",
    "INVALID_EMAIL",
    "USER_DISABLED",
    "TOO_MANY_ATTEMPTS_TRY_LATER",
)


class FirebaseAuthError(Exception):
    """Firebase could not be reached or answered unexpectedly."""


@dataclass(frozen=True)
class FirebaseSession:
    """A signed-in console session (kept in Streamlit session state only)."""

    email: str
    id_token: str
    refresh_token: str
    expires_at: float  # epoch seconds

    def __repr__(self) -> str:
        return f"FirebaseSession(email={self.email!r}, tokens=<hidden>)"


def sign_in(
    email: str, password: str, api_key: str, http: httpx.Client, now: float | None = None
) -> FirebaseSession | None:
    """Sign in; None for wrong credentials, FirebaseAuthError on outages."""
    try:
        r = http.post(
            SIGN_IN_URL,
            params={"key": api_key},
            json={"email": email, "password": password, "returnSecureToken": True},
            timeout=15,
        )
    except httpx.HTTPError as exc:
        raise FirebaseAuthError(type(exc).__name__) from exc
    if r.status_code == 400:
        message = str((r.json().get("error") or {}).get("message", ""))
        if message.split(" ")[0] in BAD_CREDENTIALS:
            return None
        raise FirebaseAuthError("bad request")
    if r.status_code != 200:
        raise FirebaseAuthError(f"status {r.status_code}")
    body = r.json()
    t = time.time() if now is None else now
    return FirebaseSession(
        email=str(body.get("email", email)),
        id_token=str(body["idToken"]),
        refresh_token=str(body["refreshToken"]),
        expires_at=t + int(body.get("expiresIn", 3600)),
    )


def refresh(
    session: FirebaseSession, api_key: str, http: httpx.Client, now: float | None = None
) -> FirebaseSession:
    """A new ID token from the refresh token."""
    try:
        r = http.post(
            REFRESH_URL,
            params={"key": api_key},
            data={"grant_type": "refresh_token", "refresh_token": session.refresh_token},
            timeout=15,
        )
    except httpx.HTTPError as exc:
        raise FirebaseAuthError(type(exc).__name__) from exc
    if r.status_code != 200:
        raise FirebaseAuthError(f"refresh failed ({r.status_code})")
    body = r.json()
    t = time.time() if now is None else now
    return replace(
        session,
        id_token=str(body["id_token"]),
        refresh_token=str(body["refresh_token"]),
        expires_at=t + int(body.get("expires_in", 3600)),
    )


def fresh(
    session: FirebaseSession, api_key: str, http: httpx.Client, now: float | None = None
) -> FirebaseSession:
    """The session, refreshed when its ID token expires within 5 minutes."""
    t = time.time() if now is None else now
    if session.expires_at - t > REFRESH_MARGIN:
        return session
    return refresh(session, api_key, http, now=t)
