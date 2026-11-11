"""Check-ins, reactions, the signed-in account (consent, notices, data
export, deletion), devices, and admin rules/templates (Stage 8).

Logic lives in api.account_services and admin.rules_service.
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Path, Query, Request, Response, status

from api import account_services as acct
from api.auth import AuthCaller
from api.deps import CurrentUser, DbSession, Lang, Role, build_meta, require_role
from api.i18n import t
from api.pagination import conditional, paginate
from api.problems import ApiError
from api.schemas.account import (
    ConsentIn,
    DeviceIn,
    DevicePage,
    FeedbackIn,
    PendingFeedbackPage,
    PrivacyAcceptIn,
    ReactionIn,
    RulePage,
    RulePatch,
    RuleSummary,
    TemplatePage,
    TemplateSummary,
)
from api.schemas.responses import (
    ConsentResponse,
    DataExportResponse,
    DeletionResponse,
    DevicePageResponse,
    DeviceResponse,
    FeedbackResponse,
    MeResponse,
    NoticesResponse,
    PendingFeedbackPageResponse,
    ReactionResponse,
    RulePageResponse,
    RuleResponse,
    TemplatePageResponse,
)

router = APIRouter()
admin = APIRouter(tags=["admin"], dependencies=[require_role(Role.ADMIN)])

Cursor = Annotated[str | None, Query(description="next_cursor from the previous page")]
Limit = Annotated[int, Query(ge=1, le=100)]

# ---------------------------------------------------------------- feedback


@router.post(
    "/v1/predictions/{prediction_id}/feedback",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["feedback"],
)
def submit_prediction_feedback(
    prediction_id: Annotated[UUID, Path(description="From a horoscope or question answer")],
    body: FeedbackIn,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
) -> FeedbackResponse:
    """Did it happen? Allowed once the prediction window has ended (409
    ``feedback_not_due`` before); answering again revises it."""
    return FeedbackResponse(
        data=acct.submit_feedback(session, user, prediction_id, body), meta=build_meta(lang)
    )


@router.get("/v1/feedback/pending", response_model=PendingFeedbackPageResponse, tags=["feedback"])
def list_pending_feedback(
    session: DbSession, user: CurrentUser, lang: Lang, cursor: Cursor = None, limit: Limit = 20
) -> PendingFeedbackPageResponse:
    """Predictions across your profiles whose window has ended and that
    await a check-in, oldest first, with the question in your language."""
    rows = acct.pending(session, user, lang)
    items, nxt = paginate(
        rows, lambda r: (r.window_end.isoformat(), str(r.prediction_id)), cursor, limit
    )
    return PendingFeedbackPageResponse(
        data=PendingFeedbackPage(items=items, next_cursor=nxt), meta=build_meta(lang)
    )


@router.post(
    "/v1/horoscope/reactions",
    response_model=ReactionResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["feedback"],
)
def submit_horoscope_reaction(
    body: ReactionIn, session: DbSession, user: CurrentUser, lang: Lang
) -> ReactionResponse:
    """Thumbs up/down on a horoscope (one per horoscope; the last one
    counts). Engagement only: never used as an accuracy label."""
    return ReactionResponse(data=acct.react(session, user, body), meta=build_meta(lang))


# ---------------------------------------------------------------- notices & me


@router.get("/v1/notices", response_model=NoticesResponse, tags=["account"])
def get_notices(lang: Lang, request: Request, response: Response) -> NoticesResponse:
    """Current privacy notice and training-consent notice (versioned, in
    the request language), the grievance contact and the deletion period.
    Public: show it before sign-up."""
    out = NoticesResponse(data=acct.notices(lang), meta=build_meta(lang))
    conditional(request, response, out, max_age=3600, public=True)
    return out


@router.get("/v1/me", response_model=MeResponse, tags=["account"])
def get_me(caller: AuthCaller, session: DbSession, user: CurrentUser, lang: Lang) -> MeResponse:
    """The signed-in account: internal id, role (from the Firebase ``role``
    claim), consent and privacy-notice state. Creates the account on the
    first call."""
    return MeResponse(data=acct.me(session, user, caller), meta=build_meta(lang))


@router.put("/v1/me/privacy", response_model=MeResponse, tags=["account"])
def accept_privacy_notice(
    body: PrivacyAcceptIn, caller: AuthCaller, session: DbSession, user: CurrentUser, lang: Lang
) -> MeResponse:
    """Record that the user accepted this privacy-notice version (sign-up,
    and again when the notice changes). Audit-logged."""
    acct.accept_privacy(session, user, body.privacy_notice_version)
    return MeResponse(data=acct.me(session, user, caller), meta=build_meta(lang))


@router.get("/v1/me/consent", response_model=ConsentResponse, tags=["account"])
def get_consent(user: CurrentUser, lang: Lang) -> ConsentResponse:
    """Your training-consent decision (404 until you have made one)."""
    return ConsentResponse(data=acct.get_consent(user), meta=build_meta(lang))


@router.put("/v1/me/consent", response_model=ConsentResponse, tags=["account"])
def update_consent(
    body: ConsentIn, session: DbSession, user: CurrentUser, lang: Lang
) -> ConsentResponse:
    """Grant or withdraw consent to use your data (without your name, place
    rounded to the district) to improve predictions. Separate from using the
    app; audit-logged. Withdrawal excludes you from the next and every later
    training run."""
    c = acct.set_consent(session, user, body.training_consent, body.consent_text_version)
    return ConsentResponse(data=c, meta=build_meta(lang))


@router.get("/v1/me/export", response_model=DataExportResponse, tags=["account"])
def export_my_data(
    caller: AuthCaller, session: DbSession, user: CurrentUser, lang: Lang
) -> DataExportResponse:
    """Everything stored about you as one JSON document: account, profiles
    (decrypted), events, predictions, check-ins, questions, reactions,
    devices (no tokens), consent and its history."""
    return DataExportResponse(data=acct.export(session, user, caller), meta=build_meta(lang))


@router.delete(
    "/v1/me",
    response_model=DeletionResponse,
    status_code=status.HTTP_200_OK,
    tags=["account"],
)
def delete_my_account(
    caller: AuthCaller, session: DbSession, user: CurrentUser, lang: Lang
) -> DeletionResponse:
    """Delete your account and all your data now (hard delete). You are
    removed from all later training runs; encrypted backups expire by
    ``backups_purged_by``. If ``firebase_user_deleted`` is false, the app
    also deletes the Firebase account (``user.delete()``)."""
    return DeletionResponse(data=acct.delete_account(session, user, caller), meta=build_meta(lang))


# ---------------------------------------------------------------- devices


@router.post(
    "/v1/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["devices"],
)
def register_device(
    body: DeviceIn, session: DbSession, user: CurrentUser, lang: Lang
) -> DeviceResponse:
    """Register (or refresh) a push token for daily horoscope notifications.
    The same token registered again updates the existing device."""
    device, _ = acct.register_device(session, user, body)
    return DeviceResponse(data=device, meta=build_meta(lang))


@router.get("/v1/devices", response_model=DevicePageResponse, tags=["devices"])
def list_devices(session: DbSession, user: CurrentUser, lang: Lang) -> DevicePageResponse:
    """Your registered devices (tokens are never returned)."""
    return DevicePageResponse(
        data=DevicePage(items=acct.devices(session, user)), meta=build_meta(lang)
    )


@router.delete(
    "/v1/devices/{device_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    tags=["devices"],
)
def delete_device(
    device_id: Annotated[UUID, Path(description="Device id")], session: DbSession, user: CurrentUser
) -> Response:
    """Unregister a device (sign-out or notifications off)."""
    acct.delete_device(session, user, device_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------- admin: rules & templates


def _rule_out(row: object, lang: str) -> RuleSummary:
    from rules.findings import default_library

    names = {r.spec.id: r.spec.name_key for r in default_library().rules}
    rid = getattr(row, "id")  # noqa: B009
    return RuleSummary(
        id=rid,
        family=getattr(row, "family"),  # noqa: B009
        name=t(names.get(rid, rid), lang),
        enabled=getattr(row, "enabled"),  # noqa: B009
        base_weight=getattr(row, "base_weight"),  # noqa: B009
        weight=getattr(row, "weight"),  # noqa: B009
        version=getattr(row, "version"),  # noqa: B009
    )


def _rules(session: DbSession, family: str | None) -> tuple[list[object], str]:
    from admin.rules_service import list_rules, sync_rules

    version = sync_rules(session, actor="admin-api")  # no-op unless the library changed
    return list(list_rules(session, family)), version


@admin.get("/v1/admin/rules", response_model=RulePageResponse)
def admin_list_rules(
    session: DbSession,
    lang: Lang,
    family: Annotated[str | None, Query(pattern=r"^[a-z_]+$")] = None,
    cursor: Cursor = None,
    limit: Limit = 50,
) -> RulePageResponse:
    """Rule library with admin flags and current weights (the database copy
    is synced from rules/library first)."""
    rows, version = _rules(session, family)
    items, nxt = paginate(rows, lambda r: (getattr(r, "id"),), cursor, limit)  # noqa: B009
    return RulePageResponse(
        data=RulePage(
            items=[_rule_out(r, lang) for r in items], ruleset_version=version, next_cursor=nxt
        ),
        meta=build_meta(lang),
    )


@admin.patch("/v1/admin/rules/{rule_id}", response_model=RuleResponse)
def admin_update_rule(
    rule_id: Annotated[str, Path(pattern=r"^[a-z0-9_.-]+$")],
    body: RulePatch,
    session: DbSession,
    user: CurrentUser,
    lang: Lang,
) -> RuleResponse:
    """Enable/disable or reweight a rule. Writes a new ``ruleset_version``
    (audited) that live results use within 30 seconds."""
    from admin.rules_service import list_rules, set_rule_enabled, set_rule_weight
    from learning.live import STATE_CACHE

    if body.enabled is None and body.weight is None:
        raise ApiError(422, "validation_error", "send enabled and/or weight")
    _rules(session, None)
    actor = f"user:{user.id}"
    try:
        if body.enabled is not None:
            set_rule_enabled(session, rule_id, body.enabled, actor)
        if body.weight is not None:
            set_rule_weight(session, rule_id, body.weight, actor)
    except KeyError as exc:
        raise ApiError(404, "not_found") from exc
    STATE_CACHE.invalidate()
    row = next((r for r in list_rules(session) if r.id == rule_id), None)
    if row is None:
        raise ApiError(404, "not_found")
    return RuleResponse(data=_rule_out(row, lang), meta=build_meta(lang))


@admin.get("/v1/admin/templates", response_model=TemplatePageResponse)
def admin_list_templates(
    lang: Lang,
    language: Annotated[str | None, Query(pattern=r"^[a-z]{2,3}$")] = None,
    cursor: Cursor = None,
    limit: Limit = 50,
) -> TemplatePageResponse:
    """Interpretation templates (content/templates) with their variant
    counts. Status is ``draft`` until the astrologer and native-speaker
    reviews are signed off in docs/PROGRESS.md."""
    from content.checks import _template_entries
    from content.templates import store, template_version

    st = store()
    version = template_version()
    rows: list[TemplateSummary] = []
    for code in [language] if language else st.languages():
        for (kind, key, part), n in sorted(_template_entries(st, code).items()):
            rows.append(
                TemplateSummary(
                    id=f"{kind}:{key}.{part}",
                    language=code,
                    variants=n,
                    status="draft",
                    version=version,
                )
            )
    items, nxt = paginate(rows, lambda r: (r.language, r.id), cursor, limit)
    return TemplatePageResponse(
        data=TemplatePage(items=items, next_cursor=nxt), meta=build_meta(lang)
    )
