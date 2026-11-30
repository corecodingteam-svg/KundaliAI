"""Sign-up, sign-in and sessions for own email + password accounts (api.auth_services)."""

from fastapi import APIRouter, Response, status

from api import auth_services as svc
from api.deps import CurrentUser, DbSession, Lang, build_meta
from api.schemas.auth import LoginIn, PasswordChangeIn, RefreshIn, RegisterIn, SessionResponse

router = APIRouter(tags=["auth"])


@router.post(
    "/v1/auth/register", response_model=SessionResponse, status_code=status.HTTP_201_CREATED
)
def register(body: RegisterIn, session: DbSession, lang: Lang) -> SessionResponse:
    """Create an account with email and password (at least 10 characters) and sign in.
    409 ``email_taken`` if the email already has an account."""
    return SessionResponse(data=svc.register(session, body), meta=build_meta(lang))


@router.post("/v1/auth/login", response_model=SessionResponse)
def login(body: LoginIn, session: DbSession, lang: Lang) -> SessionResponse:
    """Sign in. 401 ``invalid_credentials`` for a wrong email or password (the same answer
    either way)."""
    return SessionResponse(data=svc.login(session, body), meta=build_meta(lang))


@router.post("/v1/auth/refresh", response_model=SessionResponse)
def refresh(body: RefreshIn, session: DbSession, lang: Lang) -> SessionResponse:
    """A new access + refresh token pair. 401 ``token_revoked`` after a sign-out or password
    change, ``token_expired`` after 30 days."""
    return SessionResponse(data=svc.refresh(session, body.refresh_token), meta=build_meta(lang))


@router.post("/v1/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(session: DbSession, user: CurrentUser) -> Response:
    """Sign out on every device: all refresh tokens stop working (access tokens expire within
    15 minutes)."""
    svc.logout(session, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/v1/auth/password", response_model=SessionResponse)
def change_password(
    body: PasswordChangeIn, session: DbSession, user: CurrentUser, lang: Lang
) -> SessionResponse:
    """Change the password. Signs out every other device and returns new tokens for this one."""
    return SessionResponse(data=svc.change_password(session, user, body), meta=build_meta(lang))
