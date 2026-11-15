"""Participant page (accuracy programme, Step 2): a person opens the one-time
link a team member sent (``/p/<token>``) and enters their own birth details,
where the birth time comes from, and past life events, in English or Hindi.

Server-rendered HTML with no JavaScript and no outside resources: three
steps (details -> check and consent -> thank you). The page never shows a
prediction, so answers stay unbiased. The submission is saved to the
inviting tester's private list and waits in the review queue; it is not used
for accuracy or training until a team member approves it.

Privacy: the token is stored only as a hash and kept out of logs and Sentry
(route templates only); birth details are encrypted at rest like every
console person; consent to the privacy notice and to training use is
recorded with its notice version. Not part of the JSON API (no OpenAPI
operation).
"""

from __future__ import annotations

import datetime as dt
import secrets
from dataclasses import dataclass, field
from functools import lru_cache, partial
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

import anyio
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader, select_autoescape
from sqlalchemy import select
from sqlalchemy.orm import Session

import db.models as m
from api import collect_services as svc
from api.account_services import PRIVACY_TEXTS
from api.i18n import t
from api.learning_services import CONSENT_TEXTS
from api.ratelimit import limit_ip
from api.schemas.account import EventType
from api.schemas.collect import PersonEventIn
from api.schemas.profiles import BirthDetails, BirthPlace
from api.settings import get_settings
from db.repositories import InviteRepo, UserRepo, invite_token_hash

router = APIRouter(include_in_schema=False)

LANGS = ("en", "hi")
EVENT_ROWS = 5
# Past events the timing engine can check; the owner's first topics first.
EVENT_TYPES = ("marriage", "engagement", "first_job", "job_change", "promotion", "childbirth",
               "relocation", "foreign_travel", "property_purchase", "vehicle_purchase",
               "business_start", "education_milestone", "financial_gain", "legal_case")  # fmt: skip
TIME_SOURCES = ("birth_certificate", "hospital_record", "family_memory", "estimate")
GENDERS = ("female", "male", "other", "undisclosed")
# Birth-time accuracy for each source (learning.importer.ACCURACY).
ACCURACY = {"birth_certificate": "exact", "hospital_record": "exact",
            "family_memory": "approx_15min", "estimate": "approx_1hr"}  # fmt: skip
MAX_BODY = 20_000
TEMPLATES = Path(__file__).resolve().parent.parent / "templates"


@lru_cache(maxsize=1)
def _env() -> Environment:
    return Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


@dataclass
class Form:
    """The submitted fields, as typed (re-shown on errors)."""

    values: dict[str, str] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)  # field -> i18n key

    def get(self, name: str) -> str:
        return self.values.get(name, "")


@dataclass
class Parsed:
    birth_date: dt.date
    birth_time: dt.time | None
    place: str
    time_source: str | None
    gender: str
    events: list[PersonEventIn]


def _lang(value: str | None, default: str) -> str:
    return value if value in LANGS else (default if default in LANGS else "en")


def _page(template: str, lang: str, status: int = 200, **ctx: Any) -> HTMLResponse:
    nonce = secrets.token_urlsafe(12)
    html = (
        _env()
        .get_template(template)
        .render(t=partial(_t, lang), lang=lang, langs=LANGS, nonce=nonce, **ctx)
    )
    csp = (
        f"default-src 'none'; style-src 'nonce-{nonce}'; form-action 'self'; "  # i18n: ignore (CSP header)
        "frame-ancestors 'none'; base-uri 'none'"
    )
    return HTMLResponse(html, status_code=status, headers={"Content-Security-Policy": csp})


def _t(lang: str, key: str, **args: Any) -> str:
    return t(key, lang, **args)


def _invite(session: Session, token: str, *, lock: bool = False) -> m.ParticipantInvite | None:
    """An open invite (not used, revoked or expired), or None."""
    if not token or len(token) > 128:
        return None
    q = select(m.ParticipantInvite).where(
        m.ParticipantInvite.token_hash == invite_token_hash(token)
    )
    row = session.scalar(q.with_for_update() if lock else q)
    if row is None or InviteRepo.status(row, svc.now_utc()) != "open":
        return None
    return row


def _closed(lang: str) -> HTMLResponse:
    return _page("participant_closed.html", lang, status=404)


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


# ---------------------------------------------------------------- validation


def _parse(form: Form, today: dt.date) -> Parsed | None:
    """Check every field; errors go to ``form.errors`` as i18n keys."""
    v, err = form.get, form.errors
    birth: dt.date | None = None
    try:
        birth = dt.date.fromisoformat(v("dob"))
        if not dt.date(1900, 1, 1) <= birth <= today:
            err["dob"] = "participant.error.dob_range"
            birth = None
    except ValueError:
        err["dob"] = "participant.error.dob"
    known = v("time_known") != "no"
    btime: dt.time | None = None
    if known:
        try:
            btime = dt.time.fromisoformat(v("tob"))
        except ValueError:
            err["tob"] = "participant.error.tob"
    if len(v("place").strip()) < 2:
        err["place"] = "participant.error.place"
    source = v("time_source") or None
    if known and source not in TIME_SOURCES:
        err["time_source"] = "participant.error.time_source"
    gender = v("gender") or "undisclosed"
    if gender not in GENDERS:
        gender = "undisclosed"
    events = _parse_events(form, birth, today)
    if not events and not any(k.startswith("ev") for k in err):
        err["events"] = "participant.error.no_events"
    if err or birth is None:
        return None
    return Parsed(birth, btime, v("place").strip(), source if known else None, gender, events)


def _parse_events(form: Form, birth: dt.date | None, today: dt.date) -> list[PersonEventIn]:
    """Up to five past events: type + month (+ optional day)."""
    v, err = form.get, form.errors
    events: list[PersonEventIn] = []
    seen: set[tuple[str, dt.date]] = set()
    for i in range(EVENT_ROWS):
        kind, month, day = v(f"ev{i}_type"), v(f"ev{i}_month"), v(f"ev{i}_day")
        if not kind and not month:
            continue
        if kind not in EVENT_TYPES:
            err[f"ev{i}"] = "participant.error.event_type"
            continue
        try:
            year_s, month_s = month.split("-")[:2]
            when = dt.date(int(year_s), int(month_s), int(day) if day else 1)
        except ValueError:
            err[f"ev{i}"] = "participant.error.event_date"
            continue
        precision = "day" if day else "month"
        cut = (when.year, when.month)
        if cut > (today.year, today.month):
            err[f"ev{i}"] = "participant.error.event_future"
            continue
        if birth is not None and cut < (birth.year, birth.month):
            err[f"ev{i}"] = "participant.error.event_before_birth"
            continue
        if (kind, when) in seen:
            continue
        seen.add((kind, when))
        events.append(PersonEventIn(type=EventType(kind), date=when, date_precision=precision))
    return events


def _candidates(place: str, lang: str) -> list[Any]:
    from api.routers import places  # patched in tests (fixture place index)

    hits = places.engine_search(place, lang=lang, limit=5)
    if not hits and "," in place:
        hits = places.engine_search(place.split(",")[0].strip(), lang=lang, limit=5)
    return list(hits)


def _place_label(p: Any) -> str:
    parts = [p.name, p.admin1, p.country]
    return ", ".join(x for x in parts if x)


# ---------------------------------------------------------------- pages


def _form_context(invite: m.ParticipantInvite, form: Form) -> dict[str, Any]:
    return {
        "form": form,
        "rows": range(EVENT_ROWS),
        "event_types": EVENT_TYPES,
        "time_sources": TIME_SOURCES,
        "genders": GENDERS,
        "max_date": svc.qs.today_ist().isoformat(),
        "max_month": svc.qs.today_ist().strftime("%Y-%m"),
    }


@router.get("/p/{token}", response_class=HTMLResponse)
def participant_page(token: str, request: Request, lang: str | None = None) -> HTMLResponse:
    """Step 1: the details form."""
    from db.session import session_scope

    limit_ip(_client_ip(request))
    with session_scope(get_settings().database_url) as session:
        invite = _invite(session, token)
        code = _lang(lang, invite.language if invite else "en")
        if invite is None:
            return _closed(code)
        return _page("participant.html", code, step="details", token=token,
                     **_form_context(invite, Form()))  # fmt: skip


@router.post("/p/{token}", response_class=HTMLResponse)
async def participant_submit(token: str, request: Request) -> HTMLResponse:
    """Step 2 (check and consent) or step 3 (saved: thank you)."""
    limit_ip(_client_ip(request))
    body = await request.body()
    if len(body) > MAX_BODY:
        return _page("participant_closed.html", "en", status=413)
    raw = parse_qs(body.decode("utf-8", errors="replace"), keep_blank_values=True)
    form = Form(values={k: (vals[0] if vals else "").strip()[:200] for k, vals in raw.items()})
    return await anyio.to_thread.run_sync(partial(_submit, token, form))


def _submit(token: str, form: Form) -> HTMLResponse:
    from db.session import session_scope

    with session_scope(get_settings().database_url) as session:
        invite = _invite(session, token, lock=form.get("step") == "confirm")
        lang = _lang(form.get("lang"), invite.language if invite else "en")
        if invite is None:
            return _closed(lang)
        if form.get("step") == "edit":  # back from the check step
            return _page("participant.html", lang, step="details", token=token,
                         **_form_context(invite, form))  # fmt: skip
        parsed = _parse(form, svc.qs.today_ist())
        if parsed is None:
            return _page("participant.html", lang, status=422, step="details", token=token,
                         **_form_context(invite, form))  # fmt: skip
        places = _candidates(parsed.place, lang)
        if not places:
            form.errors["place"] = "participant.error.place_not_found"
            return _page("participant.html", lang, status=422, step="details", token=token,
                         **_form_context(invite, form))  # fmt: skip
        choice = form.get("place_id")
        chosen = next((p for p in places if str(p.geoname_id) == choice), None)
        ready = form.get("step") == "confirm"
        if ready and chosen is None:
            form.errors["place_id"] = "participant.error.place_choose"
        if ready and (form.get("privacy") != "on" or form.get("consent") != "on"):
            form.errors["consent"] = "participant.error.consent"
        if not ready or form.errors:
            return _page(
                "participant.html", lang, status=422 if form.errors else 200, step="check",
                token=token, parsed=parsed, places=places, place_label=_place_label,
                notices=_notices(lang), **_form_context(invite, form),
            )  # fmt: skip
        assert chosen is not None  # noqa: S101 (checked above)
        _save(session, invite, parsed, chosen)
        return _page("participant_done.html", lang)


def _notices(lang: str) -> dict[str, str]:
    s = get_settings()
    pv, tv = sorted(PRIVACY_TEXTS)[-1], sorted(CONSENT_TEXTS)[-1]
    return {
        "privacy": t(PRIVACY_TEXTS[pv], lang, days=s.deletion_backup_days,
                     contact=s.grievance_contact),
        "training": t(CONSENT_TEXTS[tv], lang),
    }  # fmt: skip


def _save(session: Session, invite: m.ParticipantInvite, p: Parsed, place: Any) -> None:
    """Saved to the inviting tester's list, waiting for review."""
    accuracy = ACCURACY.get(p.time_source or "", "exact") if p.birth_time else "unknown"
    birth = BirthDetails(
        date=p.birth_date,
        time=p.birth_time,
        time_accuracy=accuracy,
        place=BirthPlace(
            geoname_id=place.geoname_id, name=_place_label(place), latitude=place.latitude,
            longitude=place.longitude, timezone=place.timezone, region=place.region,
        ),  # fmt: skip
    )
    inputs = svc.console_inputs(birth, invite.label, p.gender, p.time_source, invite.source)
    tp, bp, _created = svc._save_person(
        session, tester=invite.created_by, label=invite.label, inputs=inputs,
        source=invite.source, review_status="pending",
    )  # fmt: skip
    user = session.get(m.User, bp.user_id)
    assert user is not None  # noqa: S101
    now = svc.now_utc()
    user.terms_version = sorted(PRIVACY_TEXTS)[-1]
    user.terms_accepted_at = now
    UserRepo(session).set_training_consent(user, True, sorted(CONSENT_TEXTS)[-1])
    svc._add_events(session, bp, p.events, source="user", verified=False)
    invite.used_at = now
    invite.test_profile_id = tp.id
    session.flush()
