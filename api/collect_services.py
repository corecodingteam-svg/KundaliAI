"""Data collection for the accuracy programme (Step 2): team quick entry,
sheet import, participant invite links, the review queue and progress.

Owner decisions (2026-11-15): people send their own details through a
one-time link served by this API (no outside service), or the team enters
them (quick entry, sheet import). Team-entered data counts at once;
participant submissions wait for a team member's review before they are
used for accuracy or training. See ADR 0009 (Step 2 addendum).
"""

from __future__ import annotations

import datetime as dt
import json
import uuid
from collections import Counter
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

import db.models as m
from api import question_services as qs
from api.learning_services import event_error
from api.problems import ApiError
from api.schemas.collect import (
    ImportIn,
    ImportOut,
    ImportProblem,
    ImportSummary,
    Invite,
    InviteIn,
    InvitePage,
    NotChecked,
    PersonEventIn,
    PersonIn,
    PersonOut,
    Progress,
    ReviewIn,
    Submission,
    SubmissionPage,
    TopicProgress,
)
from api.schemas.profiles import BirthDetails
from api.schemas.questions import ValidationIn
from api.settings import get_settings
from db.repositories import (
    CollectRepo,
    ConsoleRepo,
    EventError,
    EventRepo,
    InviteRepo,
    SubjectRepo,
    UserRepo,
)

TARGET_PEOPLE = 100
# The owner's first topics (marriage, job, childbirth, relocation, property).
FOCUS_TOPICS = ("marriage", "career_job", "childbirth", "foreign_travel_settlement",
                "property_vehicle")  # fmt: skip
TEAM_CONSENT_VERSION = "team-2026-11-v1"  # consent collected by the team (paper/message)


def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


def console_inputs(
    birth: BirthDetails, label: str, gender: str, time_source: str | None, source: str
) -> dict[str, Any]:
    """Console test-profile inputs (as the sidebar saves them) plus the
    training block (gender, birth-time source, origin)."""
    inputs: dict[str, Any] = birth.model_dump(mode="json")
    inputs["name"] = label
    if birth.time is None:
        inputs["time_accuracy"] = "unknown"
    inputs["training"] = {"gender": gender, "birth_time_source": time_source, "origin": source}
    return inputs


def _group(bp: m.BirthProfile) -> str:
    return qs.time_group(bp.birth_time_source, bp.birth_time is not None)


# ---------------------------------------------------------------- people


def _save_person(
    session: Session,
    *,
    tester: str,
    label: str,
    inputs: dict[str, Any],
    source: str,
    review_status: str | None,
) -> tuple[m.TestProfile, m.BirthProfile, bool]:
    """The tester's entry for this birth (one per birth) with its subject.
    Team entries keep the entry's review state (new: counts at once)."""
    key = ConsoleRepo.birth_key(inputs)
    existing = session.scalar(
        select(m.TestProfile).where(
            m.TestProfile.created_by == tester, m.TestProfile.birth_key == key
        )
    )
    tp = ConsoleRepo(session).remember(tester, label, inputs, explicit_label=True, mark_used=False)
    if tp.source is None:
        tp.source = source
    if review_status is not None:
        # A participant's own entry always waits for review, even when the
        # team already had this birth (their new events need checking too).
        tp.review_status = review_status
    bp = SubjectRepo(session).ensure(tp.id)
    assert bp is not None  # noqa: S101 (just saved)
    training = inputs.get("training") or {}
    if training.get("birth_time_source"):
        bp.birth_time_source = training["birth_time_source"]
    if training.get("gender") and training["gender"] != "undisclosed":
        bp.gender = training["gender"]
    session.flush()
    return tp, bp, existing is None


def _add_events(
    session: Session,
    bp: m.BirthProfile,
    events: list[PersonEventIn],
    *,
    source: str,
    verified: bool,
) -> tuple[int, int]:
    """Add events (no duplicates); returns (added, already there)."""
    repo, today = EventRepo(session), qs.today_ist()
    added = existing = 0
    for e in events:
        fields = EventRepo.normalise(
            {"type": e.type.value, "event_date": e.date, "date_precision": e.date_precision}
        )
        old = repo.duplicate(bp.id, fields["type"], fields["event_date"])
        if old is not None:
            existing += 1
            if verified and not old.verified:
                old.verified = True
            continue
        try:
            repo.add(bp, today, **fields, note=e.note, source=source, verified=verified)
        except EventError as exc:  # before birth / in the future
            raise event_error(exc) from exc
        added += 1
    session.flush()
    return added, existing


def _blind_checks(
    session: Session, bp: m.BirthProfile, years_before: int, lang: str, run_by: str
) -> tuple[list[Any], list[NotChecked]]:
    """Blind check of every event of this person (as on the Ask tab):
    predicted ``years_before`` years earlier from the birth chart only."""
    checks: list[Any] = []
    skipped: list[NotChecked] = []
    for e in EventRepo(session).list(bp.id):
        if e.date_precision == "year":
            skipped.append(NotChecked(type=e.type, date=e.event_date, reason="year_only"))
            continue
        body = ValidationIn(
            event_type=e.type, event_date=e.event_date, date_precision=e.date_precision,
            years_before=years_before,
        )  # fmt: skip
        try:
            out = qs.validate_past(session, bp, body, lang, run_by)
        except ApiError as exc:
            if exc.code not in ("event_not_timeable", "event_too_early"):
                raise
            reason = "not_timeable" if exc.code == "event_not_timeable" else "too_early"
            skipped.append(NotChecked(type=e.type, date=e.event_date, reason=reason))
            continue
        checks.append(out.result)
    return checks, skipped


def add_person(session: Session, body: PersonIn, lang: str) -> PersonOut:
    """Team quick entry: counts at once (events verified)."""
    inputs = console_inputs(
        body.birth, body.label, body.gender, body.birth_time_source, body.source
    )
    tp, bp, created = _save_person(
        session, tester=body.tester, label=body.label, inputs=inputs, source=body.source,
        review_status=None,
    )  # fmt: skip
    user = session.get(m.User, bp.user_id)
    assert user is not None  # noqa: S101
    if user.training_consent != body.training_consent:
        UserRepo(session).set_training_consent(user, body.training_consent, TEAM_CONSENT_VERSION)
    added, existing = _add_events(session, bp, body.events, source="import", verified=True)
    checks, skipped = _blind_checks(session, bp, body.years_before, lang, f"console:{body.tester}")
    return PersonOut(
        test_profile_id=tp.id, profile_id=bp.id, created=created, events_added=added,
        events_existing=existing, group=_group(bp), checks=checks, not_checked=skipped,
    )  # fmt: skip


# ---------------------------------------------------------------- import


def _resolver() -> Any:
    from api.routers import places  # patched in tests (fixture place index)

    def resolve(name: str) -> tuple[float, float, str] | None:
        for q in (name, name.split(",")[0].strip()):
            for code in ("en", "hi"):
                hits = places.engine_search(q, lang=code, limit=1)
                if hits:
                    return hits[0].latitude, hits[0].longitude, hits[0].timezone
        return None

    return resolve


def run_import(session: Session, body: ImportIn, lang: str) -> ImportOut:
    """Check a filled template sheet; import it unless ``dry_run`` (or it has
    errors and ``skip_invalid`` is off). Team import: events count at once."""
    from learning.importer import apply_plan, parse

    try:
        plan = parse(body.csv, qs.today_ist(), _resolver())
    except FileNotFoundError as exc:
        raise ApiError(503, "place_index_unavailable") from exc

    def out(e: Any) -> ImportProblem:
        return ImportProblem(row=e.row, column=e.column, code=e.code, message=e.message(lang))

    result = ImportOut(
        rows=plan.rows,
        people=len(plan.persons),
        errors=[out(e) for e in plan.errors],
        warnings=[out(w) for w in plan.warnings],
        imported=False,
    )
    if body.dry_run or (plan.errors and not body.skip_invalid) or not plan.persons:
        return result
    s = apply_plan(session, plan, body.tester, qs.today_ist(), verified=True)
    result.imported = True
    result.summary = ImportSummary(
        people_created=s.people_created, people_existing=s.people_existing,
        consent_withdrawn=s.consent_withdrawn, events_created=s.events_created,
        events_existing=s.events_existing, training_eligible=s.training_eligible,
        not_eligible=s.not_eligible,
    )  # fmt: skip
    return result


# ---------------------------------------------------------------- invites


def invite_url(token: str) -> str:
    return f"{get_settings().participant_base_url.rstrip('/')}/p/{token}"


def invite_out(row: m.ParticipantInvite, url: str | None = None) -> Invite:
    return Invite(
        id=row.id, label=row.label, source=row.source, language=row.language,
        status=InviteRepo.status(row, now_utc()), created_at=row.created_at,
        expires_at=row.expires_at, used_at=row.used_at, test_profile_id=row.test_profile_id,
        url=url,
    )  # fmt: skip


def create_invite(session: Session, body: InviteIn) -> Invite:
    row, token = InviteRepo(session).create(
        label=body.label, source=body.source, created_by=body.tester, language=body.language,
        expires_at=now_utc() + dt.timedelta(days=body.days_valid),
    )  # fmt: skip
    session.refresh(row)
    return invite_out(row, invite_url(token))


def list_invites(session: Session, tester: str) -> InvitePage:
    return InvitePage(items=[invite_out(r) for r in InviteRepo(session).for_tester(tester)])


def revoke_invite(session: Session, invite_id: uuid.UUID, tester: str) -> None:
    row = InviteRepo(session).get(invite_id, tester)
    if row is None:
        raise ApiError(404, "not_found")
    if row.used_at is None and row.revoked_at is None:
        row.revoked_at = now_utc()
        session.flush()


# ---------------------------------------------------------------- review queue


def _own_pending(session: Session, test_profile_id: uuid.UUID, tester: str) -> m.TestProfile:
    tp = session.get(m.TestProfile, test_profile_id)
    if tp is None or tp.created_by != tester or tp.review_status != "pending":
        raise ApiError(404, "not_found")
    return tp


def submission_out(session: Session, tp: m.TestProfile) -> Submission:
    from api.learning_services import event_out

    bp = session.get(m.BirthProfile, tp.birth_profile_id)
    assert bp is not None  # noqa: S101 (submissions always have a subject)
    inputs = json.loads(tp.inputs)
    birth = BirthDetails.model_validate(
        {k: inputs[k] for k in inputs if k in BirthDetails.model_fields}
    )
    return Submission(
        test_profile_id=tp.id, profile_id=bp.id, label=tp.label, source=tp.source,
        submitted_at=tp.created_at, birth=birth, gender=bp.gender,
        birth_time_source=bp.birth_time_source, group=_group(bp),
        events=[event_out(e) for e in EventRepo(session).list(bp.id)],
    )  # fmt: skip


def pending_for(session: Session, tester: str) -> SubmissionPage:
    return SubmissionPage(
        items=[submission_out(session, tp) for tp in CollectRepo(session).pending(tester)]
    )


def approve(session: Session, test_profile_id: uuid.UUID, body: ReviewIn, lang: str) -> PersonOut:
    """Approve a participant's submission: its events count from now on and
    are checked blind."""
    tp = _own_pending(session, test_profile_id, body.tester)
    bp = session.get(m.BirthProfile, tp.birth_profile_id)
    assert bp is not None  # noqa: S101
    tp.review_status = "approved"
    events = EventRepo(session).list(bp.id)
    for e in events:
        e.verified = True
    session.flush()
    checks, skipped = _blind_checks(session, bp, body.years_before, lang, f"console:{body.tester}")
    return PersonOut(
        test_profile_id=tp.id, profile_id=bp.id, created=False, events_added=0,
        events_existing=len(events), group=_group(bp), checks=checks, not_checked=skipped,
    )  # fmt: skip


def reject(session: Session, test_profile_id: uuid.UUID, tester: str) -> None:
    """Reject a submission: everything the person sent is deleted."""
    CollectRepo(session).delete_person(_own_pending(session, test_profile_id, tester))


# ---------------------------------------------------------------- progress


def progress(session: Session, lang: str) -> Progress:
    """Team-wide counts (no personal data): people with at least one past
    event, by source and birth-time group; events by topic."""
    from api.i18n import t
    from horoscope.questions.backtest import topic_for_event
    from horoscope.questions.config import load_topics

    repo = CollectRepo(session)
    rows = repo.people()
    counts: dict[uuid.UUID, int] = dict(
        session.execute(  # type: ignore[arg-type]
            select(m.LifeEvent.profile_id, func.count()).group_by(m.LifeEvent.profile_id)
        ).all()
    )
    verified: dict[uuid.UUID, int] = dict(
        session.execute(  # type: ignore[arg-type]
            select(m.LifeEvent.profile_id, func.count())
            .where(m.LifeEvent.verified.is_(True))
            .group_by(m.LifeEvent.profile_id)
        ).all()
    )
    people = [
        (tp, bp, u) for tp, bp, u in rows if counts.get(bp.id) and tp.review_status != "pending"
    ]
    by_source = Counter(tp.source or "not_set" for tp, _bp, _u in people)
    by_group = Counter(_group(bp) for _tp, bp, _u in people)
    ids = [bp.id for _tp, bp, _u in people]
    topic_events: Counter[str] = Counter()
    topic_people: dict[str, set[uuid.UUID]] = {}
    if ids:
        for pid, etype in session.execute(
            select(m.LifeEvent.profile_id, m.LifeEvent.type).where(m.LifeEvent.profile_id.in_(ids))
        ).all():
            topic = topic_for_event(etype)
            if topic:
                topic_events[topic] += 1
                topic_people.setdefault(topic, set()).add(pid)
    topics = [
        TopicProgress(
            topic=tid, name=t(f"question.topic.{tid}", lang), focus=tid in FOCUS_TOPICS,
            events=topic_events[tid], people=len(topic_people.get(tid, ())),
        )  # fmt: skip
        for tid, tp in load_topics().topics.items()
        if tp.event_types
    ]
    topics.sort(key=lambda x: (not x.focus, FOCUS_TOPICS.index(x.topic) if x.focus else 0, x.topic))
    now = now_utc()
    invites = Counter(
        InviteRepo.status(r, now) for r in session.scalars(select(m.ParticipantInvite))
    )
    return Progress(
        target_people=TARGET_PEOPLE,
        people=len(people),
        people_consented=sum(1 for _tp, _bp, u in people if u.training_consent),
        pending_review=len(repo.pending()),
        by_source=dict(by_source),
        by_group={g: by_group.get(g, 0) for g in ("documented", "family_memory", "not_measured")},
        events=sum(counts.get(i, 0) for i in ids),
        events_verified=sum(verified.get(i, 0) for i in ids),
        topics=topics,
        invites={s: invites.get(s, 0) for s in ("open", "used", "expired", "revoked")},
    )
