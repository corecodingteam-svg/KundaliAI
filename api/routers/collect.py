"""Accuracy programme, Step 2: data collection (``/v1/console/...``, tester
role, Test Console only). Team quick entry and sheet import count at once;
participant submissions (``/p/{token}``, api.routers.participant) wait in
the review queue until a team member approves them."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Path, Query, Response, status

from api import collect_services as svc
from api.deps import DbSession, Lang, Role, build_meta, require_role
from api.schemas.collect import ImportIn, InviteIn, PersonIn, ReviewIn
from api.schemas.responses import (
    ImportResponse,
    InvitePageResponse,
    InviteResponse,
    PersonResponse,
    ProgressResponse,
    SubmissionPageResponse,
)

router = APIRouter(tags=["internal"], dependencies=[require_role(Role.TESTER)])

TesterQuery = Annotated[
    str, Query(min_length=1, max_length=128, description="Console login: whose private list")
]
InviteId = Annotated[UUID, Path(description="Participant invite id")]
TestProfileId = Annotated[UUID, Path(description="Console test profile id of a submission")]


@router.post(
    "/v1/console/people", response_model=PersonResponse, status_code=status.HTTP_201_CREATED
)
def add_console_person(body: PersonIn, session: DbSession, lang: Lang) -> PersonResponse:
    """Quick entry by the team: one person with birth details, birth-time
    source, consent and 1-10 past events. Saved to the tester's private list
    (same birth, same entry); the events count at once and each timeable
    one is checked blind (2 or 5 years before, birth chart only)."""
    return PersonResponse(data=svc.add_person(session, body, lang), meta=build_meta(lang))


@router.post("/v1/console/imports", response_model=ImportResponse)
def import_console_sheet(body: ImportIn, session: DbSession, lang: Lang) -> ImportResponse:
    """Check (``dry_run``) or import a filled template sheet: one row per
    past event. Every problem is reported as row + column + message. Nothing
    is written when a row has an error unless ``skip_invalid``. People whose
    rows say consent ``no`` are not imported. Imported events count at once."""
    return ImportResponse(data=svc.run_import(session, body, lang), meta=build_meta(lang))


@router.post(
    "/v1/console/invites", response_model=InviteResponse, status_code=status.HTTP_201_CREATED
)
def create_console_invite(body: InviteIn, session: DbSession, lang: Lang) -> InviteResponse:
    """A one-time link for one person to enter their own birth details and
    past events (English or Hindi page). The link is in this response only;
    the token is stored as a hash."""
    return InviteResponse(data=svc.create_invite(session, body), meta=build_meta(lang))


@router.get("/v1/console/invites", response_model=InvitePageResponse)
def list_console_invites(tester: TesterQuery, session: DbSession, lang: Lang) -> InvitePageResponse:
    """This tester's invite links, newest first, with their status."""
    return InvitePageResponse(data=svc.list_invites(session, tester), meta=build_meta(lang))


@router.delete("/v1/console/invites/{invite_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_console_invite(invite_id: InviteId, tester: TesterQuery, session: DbSession) -> Response:
    """Revoke an unused link (it stops working at once)."""
    svc.revoke_invite(session, invite_id, tester)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/v1/console/submissions", response_model=SubmissionPageResponse)
def list_console_submissions(
    tester: TesterQuery, session: DbSession, lang: Lang
) -> SubmissionPageResponse:
    """Participant submissions waiting for this tester's review, oldest first."""
    return SubmissionPageResponse(data=svc.pending_for(session, tester), meta=build_meta(lang))


@router.post("/v1/console/submissions/{test_profile_id}/approve", response_model=PersonResponse)
def approve_console_submission(
    test_profile_id: TestProfileId, body: ReviewIn, session: DbSession, lang: Lang
) -> PersonResponse:
    """Approve a submission: its events count from now on (verified) and are
    checked blind."""
    out = svc.approve(session, test_profile_id, body, lang)
    return PersonResponse(data=out, meta=build_meta(lang))


@router.delete("/v1/console/submissions/{test_profile_id}", status_code=status.HTTP_204_NO_CONTENT)
def reject_console_submission(
    test_profile_id: TestProfileId, tester: TesterQuery, session: DbSession
) -> Response:
    """Reject a submission: everything the person sent is deleted."""
    svc.reject(session, test_profile_id, tester)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/v1/console/collection", response_model=ProgressResponse)
def get_console_collection_progress(session: DbSession, lang: Lang) -> ProgressResponse:
    """Collection progress for the whole team (counts only): people with past
    events against the 100-person target, by source and birth-time group;
    events by topic, the owner's first topics first; review queue; links."""
    return ProgressResponse(data=svc.progress(session, lang), meta=build_meta(lang))
