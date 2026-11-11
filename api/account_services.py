"""Account, consent, data rights, devices, check-ins and reactions for app
users (Stage 8). DPDP Act readiness: versioned notices (en + hi), audit-
logged consent changes, a full JSON export, and hard deletion.

Audit-log entries name the internal user id only (a random UUID), never
the Firebase uid, a name or birth details.
"""

from __future__ import annotations

import datetime as dt
import logging
import uuid
from datetime import UTC, datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from api.auth import Caller
from api.i18n import t
from api.learning_services import (
    CONSENT_TEXTS,
    consent_out,
    event_error,
    event_out,
    pending_out,
    today_ist,
)
from api.problems import ApiError
from api.schemas.account import (
    AccountDeleted,
    Consent,
    ConsentChange,
    DataExport,
    Device,
    DeviceIn,
    ExportPrediction,
    ExportReaction,
    Feedback,
    FeedbackIn,
    LifeEvent,
    Me,
    Notice,
    Notices,
    PendingFeedback,
    Reaction,
    ReactionIn,
)
from api.settings import get_settings
from api.user_services import forget_profile_cache, owned_profile, profile_out, questions
from db import models as m
from db.repositories import (
    AuditRepo,
    DeviceRepo,
    EventError,
    EventRepo,
    FeedbackRepo,
    PredictionRepo,
    ProfileRepo,
    ReactionRepo,
    UserRepo,
)

logger = logging.getLogger(__name__)

# Privacy notice versions (text in content/i18n: consent.privacy.<key>).
PRIVACY_TEXTS = {"2026-11-v1": "consent.privacy.v1"}


def _current(texts: dict[str, str]) -> str:
    return sorted(texts)[-1]


def _actor(user: m.User) -> str:
    return f"user:{user.id}"


# ---------------------------------------------------------------- notices & me


def notices(lang: str) -> Notices:
    """Current privacy and training-consent notices in ``lang``."""
    s = get_settings()
    pv, tv = _current(PRIVACY_TEXTS), _current(CONSENT_TEXTS)
    return Notices(
        privacy=Notice(
            version=pv,
            text=t(
                PRIVACY_TEXTS[pv], lang, days=s.deletion_backup_days, contact=s.grievance_contact
            ),
        ),
        training_consent=Notice(version=tv, text=t(CONSENT_TEXTS[tv], lang)),
        grievance_contact=s.grievance_contact,
        deletion_days=s.deletion_backup_days,
    )


def me(session: Session, user: m.User, caller: Caller) -> Me:
    return Me(
        user_id=user.id,
        role=caller.role.value,
        language=user.language,
        created_at=user.created_at,
        profiles=len(ProfileRepo(session).list_for(user)),
        consent=consent_out(user),
        privacy_notice_version=user.terms_version,
        privacy_accepted_at=user.terms_accepted_at,
    )


def accept_privacy(session: Session, user: m.User, version: str) -> None:
    if version not in PRIVACY_TEXTS:
        raise ApiError(422, "unknown_notice_version", version)
    user.terms_version = version
    user.terms_accepted_at = datetime.now(UTC)
    session.flush()
    AuditRepo(session).record(
        _actor(user), "notice.privacy", "user", str(user.id), {"version": version}
    )


def get_consent(user: m.User) -> Consent:
    c = consent_out(user)
    if c is None:
        raise ApiError(404, "not_found", "no consent decision recorded yet")
    return c


def set_consent(session: Session, user: m.User, granted: bool, version: str) -> Consent:
    """Grant or withdraw training consent (audited). A withdrawal excludes
    the user from the next and every later training run."""
    if version not in CONSENT_TEXTS:
        raise ApiError(422, "unknown_consent_version", version)
    UserRepo(session).set_training_consent(user, granted, version)
    AuditRepo(session).record(
        _actor(user), "consent.training", "user", str(user.id),
        {"granted": granted, "version": version},
    )  # fmt: skip
    out = consent_out(user)
    assert out is not None  # noqa: S101 (just set)
    return out


# ---------------------------------------------------------------- events


def events(session: Session, user: m.User, profile_id: uuid.UUID) -> list[LifeEvent]:
    p = owned_profile(session, user, profile_id)
    return [event_out(e) for e in EventRepo(session).list(p.id)]


def add_events(
    session: Session,
    user: m.User,
    profile_id: uuid.UUID,
    items: list[dict[str, object]],
    *,
    batch: bool,
) -> list[LifeEvent]:
    from api.learning_services import add_events as add

    p = owned_profile(session, user, profile_id)
    return add(session, p, [{**i, "source": "user"} for i in items], batch=batch)


def delete_event(
    session: Session, user: m.User, profile_id: uuid.UUID, event_id: uuid.UUID
) -> None:
    p = owned_profile(session, user, profile_id)
    if not EventRepo(session).delete(p.id, event_id):
        raise ApiError(404, "not_found")


# ---------------------------------------------------------------- check-ins & reactions


def _owned_prediction(session: Session, user: m.User, prediction_id: uuid.UUID) -> m.Prediction:
    pred = PredictionRepo(session).get(prediction_id)
    if pred is None or ProfileRepo(session).get(user, pred.profile_id) is None:
        raise ApiError(404, "not_found")
    return pred


def submit_feedback(
    session: Session, user: m.User, prediction_id: uuid.UUID, body: FeedbackIn
) -> Feedback:
    pred = _owned_prediction(session, user, prediction_id)
    try:
        row = FeedbackRepo(session).submit(pred, user.id, body.outcome, body.comment, today_ist())
    except EventError as exc:
        raise event_error(exc) from exc
    return Feedback(
        prediction_id=pred.id, outcome=row.outcome, comment=row.comment, recorded_at=row.updated_at
    )


def pending(session: Session, user: m.User, lang: str) -> list[PendingFeedback]:
    ids = [p.id for p in ProfileRepo(session).list_for(user)]
    return [pending_out(r, lang) for r in FeedbackRepo(session).pending(ids, today_ist())]


def react(session: Session, user: m.User, body: ReactionIn) -> Reaction:
    if (body.scope == "sign") != (body.moon_sign is not None) or (
        body.scope == "profile" and body.profile_id is None
    ):
        raise ApiError(
            422, "validation_error", "scope=sign needs moon_sign; profile needs profile_id"
        )
    if body.profile_id is not None:
        owned_profile(session, user, body.profile_id)
    row = ReactionRepo(session).set(
        user.id,
        scope=body.scope,
        sign=body.moon_sign,
        profile_id=body.profile_id,
        period=body.period,
        start=body.start_date,
        reaction=body.reaction,
    )
    return Reaction(**body.model_dump(), recorded_at=row.updated_at)


# ---------------------------------------------------------------- devices


def device_out(d: m.Device) -> Device:
    return Device(
        id=d.id,
        platform=d.platform,
        language=d.language,
        daily_horoscope=d.daily_horoscope,
        created_at=d.created_at,
    )


def register_device(session: Session, user: m.User, body: DeviceIn) -> tuple[Device, bool]:
    row, created = DeviceRepo(session).register(
        user.id, body.token, body.platform, body.language, body.daily_horoscope
    )
    session.refresh(row)
    return device_out(row), created


def devices(session: Session, user: m.User) -> list[Device]:
    return [device_out(d) for d in DeviceRepo(session).list(user.id)]


def delete_device(session: Session, user: m.User, device_id: uuid.UUID) -> None:
    if not DeviceRepo(session).delete(user.id, device_id):
        raise ApiError(404, "not_found")


# ---------------------------------------------------------------- data rights


def export(session: Session, user: m.User, caller: Caller) -> DataExport:
    """Everything stored about the user, decrypted, as one JSON document."""
    profiles = ProfileRepo(session).list_for(user)
    ev: list[LifeEvent] = []
    preds: list[ExportPrediction] = []
    fb: list[Feedback] = []
    qs = []
    for p in profiles:
        ev += [event_out(e) for e in EventRepo(session).list(p.id)]
        preds += [
            ExportPrediction(
                prediction_id=r.id,
                profile_id=r.profile_id,
                source=r.source,
                area=r.life_area,
                window_start=r.window_start,
                window_end=r.window_end,
                created_at=r.created_at,
            )
            for r in PredictionRepo(session).for_profile(p.id)
        ]
        fb += [
            Feedback(
                prediction_id=pr.id, outcome=f.outcome, comment=f.comment, recorded_at=f.updated_at
            )
            for pr, f in FeedbackRepo(session).for_profile(p.id)
        ]
        qs += questions(session, p)
    reactions = [
        ExportReaction(
            scope=r.scope,
            moon_sign=r.sign,
            profile_id=r.profile_id,
            period=r.period,
            start_date=r.start_date,
            reaction=r.reaction,
            recorded_at=r.updated_at,
        )
        for r in session.scalars(
            select(m.HoroscopeReaction)
            .where(m.HoroscopeReaction.user_id == user.id)
            .order_by(m.HoroscopeReaction.start_date)
        )
    ]
    history = [
        ConsentChange(at=a.at, action=a.action, details=a.details)
        for a in session.scalars(
            select(m.AuditLog)
            .where(m.AuditLog.entity_type == "user", m.AuditLog.entity_id == str(user.id))
            .order_by(m.AuditLog.id)
        )
        if a.action.startswith(("consent.", "notice."))
    ]
    AuditRepo(session).record(_actor(user), "data.export", "user", str(user.id), {})
    return DataExport(
        generated_at=datetime.now(UTC),
        account=me(session, user, caller),
        profiles=[profile_out(p) for p in profiles],
        events=ev,
        predictions=preds,
        feedback=fb,
        questions=qs,
        reactions=reactions,
        devices=devices(session, user),
        consent=consent_out(user),
        consent_history=history,
    )


def _delete_firebase_user(caller: Caller) -> bool:
    """Delete the Firebase account too, when a service account is configured."""
    if caller.via != "firebase" or not get_settings().firebase_credentials:
        return False
    from firebase_admin import auth

    from api.auth import firebase_app

    try:
        auth.delete_user(caller.uid, app=firebase_app())
    except Exception as exc:  # the app falls back to user.delete()
        logger.warning("firebase user deletion failed: %s", type(exc).__name__)
        return False
    return True


def delete_account(session: Session, user: m.User, caller: Caller) -> AccountDeleted:
    """Hard-delete the user and everything derived from them, now.

    Database cascades remove profiles, events, questions, predictions,
    check-ins, reactions and devices; Redis caches of each profile are
    dropped. Training snapshots already written keep only pseudonymised
    rows and are pruned after ``deletion_backup_days``; the user is absent
    from every later training run. Encrypted database backups expire on the
    same schedule (docs/PRIVACY.md).
    """
    s = get_settings()
    profiles = ProfileRepo(session).list_for(user)
    for p in profiles:
        forget_profile_cache(p.id)
    user_id = user.id
    AuditRepo(session).record(
        _actor(user), "account.delete", "user", str(user_id), {"profiles": len(profiles)}
    )
    session.execute(delete(m.User).where(m.User.id == user_id))
    session.expunge_all()
    session.flush()
    now = datetime.now(UTC)
    return AccountDeleted(
        deleted_at=now,
        backups_purged_by=now + dt.timedelta(days=s.deletion_backup_days),
        firebase_user_deleted=_delete_firebase_user(caller),
    )
