"""Request dependencies: language, meta block, database session, caller,
user and roles."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Annotated, Any

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from api.auth import INTERNAL_ENVS, Role, heavy, resolve_caller, user_for  # noqa: F401 (re-export)
from api.auth import require_role as _require_role
from api.i18n import negotiate_language
from api.schemas.common import Meta
from api.settings import get_settings
from db.models import User
from engine import __version__ as engine_version

if TYPE_CHECKING:
    from learning.live import LearningState


def language(
    accept_language: Annotated[str | None, Header(include_in_schema=False)] = None,
) -> str:
    """Response language from Accept-Language: any served language pack
    (exact tag, then base language), else English."""
    return negotiate_language(accept_language)


Lang = Annotated[str, Depends(language)]


def active_ruleset_version() -> str:
    """Ruleset in force: an explicit KUNDALI_RULESET_VERSION, else the admin-edited
    ruleset version (database), else the loaded library's."""
    from rules.findings import default_library

    explicit = get_settings().ruleset_version
    if explicit:
        return explicit
    return learning_state().admin_version or default_library().version


def active_template_version() -> str:
    """Template set in force: an explicit KUNDALI_TEMPLATE_VERSION, else content/templates."""
    from content.templates import template_version

    return get_settings().template_version or template_version()


def db_session() -> Iterator[Session]:
    """A database transaction for the request (commit on success)."""
    from db.session import session_scope

    with session_scope(get_settings().database_url) as session:
        yield session


DbSession = Annotated[Session, Depends(db_session)]


def learning_state() -> LearningState:
    """Learned weights in force (cached ~30 s; classical when the database is
    unreachable or the ``learning.live`` flag is off)."""
    from db.session import session_scope
    from learning.live import STATE_CACHE, read_state

    def load() -> LearningState:
        with session_scope(get_settings().database_url) as session:
            return read_state(session)

    return STATE_CACHE.get(load)


def active_model_version() -> str:
    """``model_version`` in force: the live model's id when learning is live,
    else KUNDALI_MODEL_VERSION (default ``none``)."""
    state = learning_state()
    return state.model_version if state.live is not None else get_settings().model_version


def horoscope_versions() -> Any:
    """All version fields for horoscopes (horoscope.models.Versions)."""
    from horoscope.service import versions

    return versions(active_ruleset_version(), active_template_version(), active_model_version())


def version_headers(lang: str) -> dict[str, str]:
    """Version and language headers for non-JSON responses (images)."""
    m = build_meta(lang)
    return {
        "X-Engine-Version": m.engine_version,
        "X-Ruleset-Version": m.ruleset_version,
        "X-Template-Version": m.template_version,
        "X-Model-Version": m.model_version,
        "Content-Language": lang,
    }


def build_meta(lang: str) -> Meta:
    """Meta block for a response generated now."""
    return Meta(
        engine_version=engine_version,
        ruleset_version=active_ruleset_version(),
        template_version=active_template_version(),
        model_version=active_model_version(),
        language=lang,
        generated_at=datetime.now(UTC),
    )


def require_role(minimum: Role, *, internal: bool | None = None) -> Any:
    """Dependency enforcing a minimum role (api.auth). Tester endpoints are
    internal by default: dev and staging only, 404 in prod."""
    return _require_role(minimum, internal=minimum is Role.TESTER if internal is None else internal)


def current_user(request: Request, session: DbSession, lang: Lang) -> User:
    """The signed-in user's internal row (created on the first call)."""
    return user_for(session, resolve_caller(request), lang)


CurrentUser = Annotated["User", Depends(current_user)]
Heavy = Depends(heavy)
