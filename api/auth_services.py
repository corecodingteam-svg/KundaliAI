"""Account sign-up, sign-in, token refresh, sign-out and password change (api.accounts)."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api import accounts as a
from api.auth import Role
from api.problems import ApiError
from api.ratelimit import limit_heavy
from api.schemas.auth import LoginIn, PasswordChangeIn, RegisterIn
from api.schemas.auth import Session as SessionOut
from db import models as m
from db.repositories import AuditRepo

ROLES = {r.value for r in Role}


def _unauthorized(code: str) -> ApiError:
    return ApiError(401, code, headers={"WWW-Authenticate": 'Bearer realm="kundali"'})


def role_of(user: m.User) -> str:
    """The account's role (the stored one; unknown values are plain users)."""
    role = user.roles[0] if user.roles else Role.USER.value
    return role if role in ROLES else Role.USER.value


def session_for(user: m.User) -> SessionOut:
    role = role_of(user)
    pair = a.issue_tokens(user.uid, role, user.token_version)
    return SessionOut(
        access_token=pair.access_token,
        refresh_token=pair.refresh_token,
        expires_in=pair.expires_in,
        user_id=user.id,
        role=role,
    )


def _email(raw: str) -> tuple[str, str]:
    email = a.normalise_email(raw)
    if email is None:
        raise ApiError(422, "invalid_email")
    index = a.email_index(email)
    limit_heavy(f"auth:{index}")  # per-email attempt limit, on top of the per-IP limit
    return email, index


def _by_index(session: Session, index: str) -> m.User | None:
    return session.scalar(select(m.User).where(m.User.email_index == index))


def register(session: Session, body: RegisterIn) -> SessionOut:
    email, index = _email(body.email)
    problem = a.password_problem(body.password)
    if problem:
        raise ApiError(422, problem)
    if _by_index(session, index) is not None:
        raise ApiError(409, "email_taken")
    user = m.User(
        uid=a.new_uid(),
        email_index=index,
        email=email,
        password_hash=a.hash_password(body.password),
        language=body.language,
        roles=[Role.USER.value],
        last_login_at=datetime.now(UTC),
    )
    session.add(user)
    try:
        session.flush()
    except IntegrityError as exc:  # the same email registered at the same moment
        session.rollback()
        raise ApiError(409, "email_taken") from exc
    AuditRepo(session).record(f"user:{user.id}", "account.register", "user", str(user.id), {})
    return session_for(user)


def login(session: Session, body: LoginIn) -> SessionOut:
    _, index = _email(body.email)
    user = _by_index(session, index)
    # Always one full password hash, whether or not the account exists.
    if not a.verify_password(body.password, user.password_hash if user else None) or user is None:
        raise _unauthorized("invalid_credentials")
    if user.password_hash and a.needs_rehash(user.password_hash):
        user.password_hash = a.hash_password(body.password)
    user.last_login_at = datetime.now(UTC)
    session.flush()
    return session_for(user)


def refresh(session: Session, token: str) -> SessionOut:
    try:
        claims = a.verify_token(token, "refresh")
    except a.InvalidTokenError as exc:
        raise _unauthorized(exc.code) from exc
    user = session.scalar(select(m.User).where(m.User.uid == claims["sub"]))
    if user is None:
        raise _unauthorized("invalid_token")
    if claims.get("ver") != user.token_version:
        raise _unauthorized("token_revoked")
    return session_for(user)


def logout(session: Session, user: m.User) -> None:
    """Sign out everywhere: every refresh token of the account stops working."""
    user.token_version += 1
    session.flush()


def change_password(session: Session, user: m.User, body: PasswordChangeIn) -> SessionOut:
    if user.password_hash is None:
        raise ApiError(403, "forbidden")
    if not a.verify_password(body.current_password, user.password_hash):
        raise _unauthorized("invalid_credentials")
    problem = a.password_problem(body.new_password)
    if problem:
        raise ApiError(422, problem)
    user.password_hash = a.hash_password(body.new_password)
    user.token_version += 1
    session.flush()
    AuditRepo(session).record(f"user:{user.id}", "account.password", "user", str(user.id), {})
    return session_for(user)


def set_password(session: Session, user: m.User, password: str) -> None:
    """Operator reset (scripts/set_role.py --password): signs the account out everywhere."""
    problem = a.password_problem(password)
    if problem:
        raise ValueError(problem)
    user.password_hash = a.hash_password(password)
    user.token_version += 1
    session.flush()
