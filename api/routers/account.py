"""Feedback, consent, data rights, devices and admin rules/templates.

**Draft** user-facing contract (implemented in Stage 8). The console versions
of feedback and consent are live in ``api.routers.learning`` (Stage 7).
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Path, Query, status

from api.deps import Lang, Role, not_implemented, require_role
from api.schemas.account import ConsentIn, DeviceIn, FeedbackIn, ReactionIn, RulePatch
from api.schemas.responses import (
    ConsentResponse,
    DataExportResponse,
    DeletionResponse,
    DeviceResponse,
    FeedbackResponse,
    PendingFeedbackPageResponse,
    ReactionResponse,
    RulePageResponse,
    RuleResponse,
    TemplatePageResponse,
)

router = APIRouter()
admin = APIRouter(tags=["admin"], dependencies=[require_role(Role.ADMIN)])

Cursor = Annotated[str | None, Query(description="Cursor from the previous page")]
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
    lang: Lang,
) -> FeedbackResponse:
    """Did it happen? (Allowed once the prediction window has ended.)"""
    raise not_implemented("Stage 8")


@router.get("/v1/feedback/pending", response_model=PendingFeedbackPageResponse, tags=["feedback"])
def list_pending_feedback(
    lang: Lang, cursor: Cursor = None, limit: Limit = 20
) -> PendingFeedbackPageResponse:
    """Predictions awaiting a check-in."""
    raise not_implemented("Stage 8")


@router.post(
    "/v1/horoscope/reactions",
    response_model=ReactionResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["feedback"],
)
def submit_horoscope_reaction(body: ReactionIn, lang: Lang) -> ReactionResponse:
    """Thumbs up/down on a horoscope. Engagement only: stored apart from
    check-ins and never used as an accuracy label."""
    raise not_implemented("Stage 8")


# ---------------------------------------------------------------- me


@router.put("/v1/me/consent", response_model=ConsentResponse, tags=["account"])
def update_consent(body: ConsentIn, lang: Lang) -> ConsentResponse:
    """Grant or withdraw consent to use your data for model training.
    Withdrawal excludes you from the next and every later training run."""
    raise not_implemented("Stage 8")


@router.get("/v1/me/export", response_model=DataExportResponse, tags=["account"])
def export_my_data(lang: Lang) -> DataExportResponse:
    """Download everything stored about you."""
    raise not_implemented("Stage 8")


@router.delete(
    "/v1/me",
    response_model=DeletionResponse,
    status_code=status.HTTP_202_ACCEPTED,
    tags=["account"],
)
def delete_my_account(lang: Lang) -> DeletionResponse:
    """Delete your account and all data (completed within 30 days)."""
    raise not_implemented("Stage 8")


@router.post(
    "/v1/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["devices"],
)
def register_device(body: DeviceIn, lang: Lang) -> DeviceResponse:
    """Register a push token for daily horoscope notifications."""
    raise not_implemented("Stage 6")


# ---------------------------------------------------------------- admin


@admin.get("/v1/admin/rules", response_model=RulePageResponse)
def admin_list_rules(
    lang: Lang,
    family: Annotated[str | None, Query()] = None,
    cursor: Cursor = None,
    limit: Limit = 50,
) -> RulePageResponse:
    """Rule library with current weights."""
    raise not_implemented("Stage 4")


@admin.patch("/v1/admin/rules/{rule_id}", response_model=RuleResponse)
def admin_update_rule(
    rule_id: Annotated[str, Path(pattern=r"^[a-z0-9_.-]+$")], body: RulePatch, lang: Lang
) -> RuleResponse:
    """Enable/disable or reweight a rule (creates a new ruleset_version)."""
    raise not_implemented("Stage 4")


@admin.get("/v1/admin/templates", response_model=TemplatePageResponse)
def admin_list_templates(
    lang: Lang,
    language: Annotated[str | None, Query(pattern=r"^[a-z]{2,3}$")] = None,
    cursor: Cursor = None,
    limit: Limit = 50,
) -> TemplatePageResponse:
    """Interpretation templates and their review status."""
    raise not_implemented("Stage 5")
