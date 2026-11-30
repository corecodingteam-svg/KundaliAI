"""Sign-up, sign-in and session bodies (own email + password accounts)."""

from __future__ import annotations

from typing import Literal
from uuid import UUID

from pydantic import Field

from api.schemas.common import ApiModel, Envelope

Email = Field(min_length=3, max_length=254, examples=["asha@example.com"])
Password = Field(min_length=1, max_length=256, description="Never logged or stored in plain text")


class RegisterIn(ApiModel):
    """A new account. The email is stored encrypted; the password only as a hash."""

    email: str = Email
    password: str = Field(
        min_length=1,
        max_length=256,
        description="At least 10 characters",
        examples=["a long passphrase"],
    )
    language: str = Field(default="en", pattern=r"^[a-z]{2,3}$", description="Preferred language")


class LoginIn(ApiModel):
    """Email and password of an existing account."""

    email: str = Email
    password: str = Password


class RefreshIn(ApiModel):
    """A refresh token from register, login or an earlier refresh."""

    refresh_token: str = Field(min_length=10, max_length=4096)


class PasswordChangeIn(ApiModel):
    """Change the password; every other signed-in device is signed out."""

    current_password: str = Password
    new_password: str = Field(min_length=1, max_length=256, description="At least 10 characters")


class Session(ApiModel):
    """Tokens for the account. Send ``access_token`` as ``Authorization: Bearer``; when it
    expires (``expires_in`` seconds), get a new pair from ``POST /v1/auth/refresh``."""

    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"  # noqa: S105 (the scheme name, not a secret)
    expires_in: int = Field(description="Access token lifetime in seconds", examples=[900])
    user_id: UUID
    role: Literal["user", "tester", "admin"]


class SessionResponse(Envelope):
    data: Session
