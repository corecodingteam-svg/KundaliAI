"""English and Hindi examples for every operation in the OpenAPI contract.

Chart, varga, dasha, transit, place, panchang, findings, matching and
horoscope examples are **computed by the engine** for a fixed sample birth
(Lucknow, 1990-05-15 10:30 IST) so they are real. Account, event, feedback
and admin examples are hand-written with realistic values.

Every example is validated against its Pydantic model in
tests/api/test_openapi.py.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time
from functools import lru_cache
from pathlib import Path
from typing import Any

from api.deps import horoscope_versions
from api.i18n import t
from api.schemas.insights import MatchingPreviewIn
from api.schemas.profiles import BirthDetails, BirthPlace, ChartPreviewIn
from api.services import chart_preview, matching_preview
from content.templates import template_version
from engine.dasha import vimshottari
from engine.geo import PlaceIndex
from engine.models import ChartSettings
from engine.panchang import panchang
from engine.vargas import varga_chart
from horoscope.service import birth_subject, generic_horoscope, personal_horoscope
from render.chart_svg import render_chart

FIXTURE_INDEX = (
    Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "places_sample.jsonl.gz"
)
GENERATED_AT = "2026-11-10T06:00:00Z"
AT = datetime(2026, 11, 10, 6, 0, tzinfo=UTC)

PROFILE_ID = "3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01"
PROFILE_B_ID = "7a2b3c4d-5e6f-4a1b-8c2d-9e0f1a2b3c4d"
EVENT_ID = "b4c5d6e7-f809-4a1b-9c2d-3e4f5a6b7c8d"
PREDICTION_ID = "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f"
PREDICTION_2_ID = "d2e3f4a5-b6c7-4d8e-9f0a-1b2c3d4e5f60"
QUESTION_ID = "e3f4a5b6-c7d8-4e9f-8a1b-2c3d4e5f6071"
DEVICE_ID = "f4a5b6c7-d8e9-4f0a-9b1c-2d3e4f5a6b7c"
REVIEW_ID = "a5b6c7d8-e9f0-4a1b-8c2d-3e4f5a6b7c8e"
TEST_PROFILE_ID = "0b1c2d3e-4f50-4a6b-8c7d-9e0f1a2b3c4d"
MODEL_ID = "weights-20261108-3f9a2c1b"

PARAM_EXAMPLES: dict[str, Any] = {
    "profile_id": PROFILE_ID,
    "event_id": EVENT_ID,
    "prediction_id": PREDICTION_ID,
    "rule_id": "yoga.gaja_kesari",
    "slug": "grahvarta",
    "varga": "D9",
    "moon_sign": "sagittarius",
    "test_profile_id": TEST_PROFILE_ID,
    "model_id": MODEL_ID,
    "item_id": REVIEW_ID,
    "run_id": "5e6f7a8b-9c0d-4e1f-a2b3-c4d5e6f70819",  # api.examples_questions.RUN_ID
    "device_id": DEVICE_ID,
    "invite_id": "3c4d5e6f-7a8b-4c9d-8e0f-1a2b3c4d5e6f",  # api.examples_collect.INVITE_ID
}

# Required query parameters (examples for the mock server and tests).
QUERY_EXAMPLES: dict[str, Any] = {"q": "Mumbai", "tester": "tester"}

SAMPLE_BIRTH = BirthDetails(
    date=date(1990, 5, 15),
    time=time(10, 30),
    place=BirthPlace(
        geoname_id=1264733,
        name="Lucknow, Uttar Pradesh, India",
        latitude=26.8467,
        longitude=80.9462,
        timezone="Asia/Kolkata",
        region="IN.36",
    ),
)
BRIDE_BIRTH = BirthDetails(
    date=date(1992, 8, 21),
    time=time(7, 15),
    place=BirthPlace(
        geoname_id=1275339,
        name="Mumbai, Maharashtra, India",
        latitude=19.0728,
        longitude=72.8826,
        timezone="Asia/Kolkata",
        region="IN.16",
    ),
)
BRIDE_BIRTH_HI = BRIDE_BIRTH.model_copy(
    update={"place": BRIDE_BIRTH.place.model_copy(update={"name": "मुंबई, महाराष्ट्र, भारत"})}
)
SAMPLE_BIRTH_HI = SAMPLE_BIRTH.model_copy(
    update={"place": SAMPLE_BIRTH.place.model_copy(update={"name": "लखनऊ, उत्तर प्रदेश, भारत"})}
)


@dataclass
class OpExamples:
    """Examples for one operation: request body and success response, per language."""

    status: int
    response: dict[str, Any] | None  # {"en": data, "hi": data}
    request: dict[str, Any] | None = None  # {"en": body, "hi": body}
    media: dict[str, dict[str, str]] = field(default_factory=dict)  # media type -> {lang: body}


TENANT_EXAMPLE: dict[str, Any] = {
    "slug": "grahvarta",
    "name": "GrahVarta",
    "client_id": "kp_1a2b3c4d",
    "role": "user",
    "rate_limit_per_minute": 600,
    "is_active": True,
    "users": 12,
    "created_at": "2026-12-01T08:00:00Z",
    "key_rotated_at": None,
}
USAGE_TOTALS_EXAMPLE: dict[str, Any] = {
    "calls": 1204,
    "successful": 1180,
    "client_errors": 20,
    "server_errors": 0,
    "rate_limited": 4,
    "avg_ms": 182.4,
    "max_ms": 1630.2,
}
TENANT_CREATE_EXAMPLE: dict[str, Any] = {
    "slug": "grahvarta",
    "name": "GrahVarta",
    "role": "user",
    "rate_limit_per_minute": 600,
}
TENANT_CREDENTIALS_EXAMPLE: dict[str, Any] = {
    "tenant": TENANT_EXAMPLE,
    "client_id": "kp_1a2b3c4d",
    "client_secret": "example-secret-shown-only-once",
}


def _json(model: Any) -> Any:
    return model.model_dump(mode="json")


def _same(data: Any) -> dict[str, Any]:
    return {"en": data, "hi": data}


def _profile(lang: str) -> dict[str, Any]:
    return {
        "id": PROFILE_ID,
        "name": "Asha Verma" if lang == "en" else "आशा वर्मा",
        "relation": "self",
        "gender": "female",
        "birth": _json(SAMPLE_BIRTH if lang == "en" else SAMPLE_BIRTH_HI),
        "birth_time_source": "birth_certificate",
        "settings": _json(ChartSettings()),
        "created_at": "2026-11-01T09:15:00Z",
        "updated_at": "2026-11-01T09:15:00Z",
    }


def _profile_in(lang: str) -> dict[str, Any]:
    p = _profile(lang)
    keys = ("name", "relation", "gender", "birth", "birth_time_source", "settings")
    return {k: p[k] for k in keys}


# ---------------------------------------------------------------- computed examples

EXAMPLE_ROUTINE_RULES = 3  # lordship / placement rules kept per family in examples


def _trim_findings(f: dict[str, Any]) -> dict[str, Any]:
    """Keep every yoga and dosha but only a few of the 252 routine lordship and
    placement rules, so the committed spec stays small (examples only)."""
    kept: list[dict[str, Any]] = []
    seen: dict[str, int] = {}
    for r in f["active"]:
        fam = r["family"]
        if fam in ("lordship", "placement"):
            seen[fam] = seen.get(fam, 0) + 1
            if seen[fam] > EXAMPLE_ROUTINE_RULES:
                continue
        kept.append({**r, "activation": r["activation"][:2]})
    return {**f, "active": kept}


def _trim_horoscope(h: dict[str, Any]) -> dict[str, Any]:
    """Examples keep a few key dates and events (the full lists are long)."""
    return {**h, "key_dates": h["key_dates"][:4], "events": h["events"][:3]}


def _trim_preview(p: dict[str, Any]) -> dict[str, Any]:
    return {**p, "findings": _trim_findings(p["findings"])}


def _trim_report(r: dict[str, Any]) -> dict[str, Any]:
    """Keep the example readable: the first key events and Dhaiya periods."""
    return {**r, "key_events": r["key_events"][:6], "dhaiya": r["dhaiya"][:2]}


@lru_cache(maxsize=1)
def _computed() -> dict[str, Any]:
    """Engine-computed examples, always with classical weights (the spec must
    not depend on the learning flag of whatever database is configured)."""
    from learning.live import CLASSICAL_STATE, STATE_CACHE

    with STATE_CACHE.forced(CLASSICAL_STATE):
        return _compute()


def _compute() -> dict[str, Any]:
    preview = chart_preview(ChartPreviewIn(birth=SAMPLE_BIRTH, at=AT), AT)
    preview_hi = chart_preview(ChartPreviewIn(birth=SAMPLE_BIRTH_HI, at=AT), AT, "hi")
    findings = {"en": preview.findings, "hi": preview_hi.findings}
    chart = preview.chart
    timeline = vimshottari.dasha_timeline(
        chart, 2, datetime(2026, 1, 1, tzinfo=UTC), datetime(2028, 1, 1, tzinfo=UTC)
    )
    today = panchang(date(2026, 11, 10), 26.8467, 80.9462, "Asia/Kolkata", region="IN.36")
    match = {
        lang: _json(
            matching_preview(MatchingPreviewIn(bride=BRIDE_BIRTH, groom=SAMPLE_BIRTH), lang)
        )
        for lang in ("en", "hi")
    }
    from api.services import report_preview

    report = {
        lang: _trim_report(_json(report_preview(ChartPreviewIn(birth=b, at=AT), AT, lang)))
        for lang, b in (("en", SAMPLE_BIRTH), ("hi", SAMPLE_BIRTH_HI))
    }
    return {
        "report": report,
        "chart": _json(chart),
        "d9": _json(varga_chart(chart, 9)),
        "preview": {"en": _trim_preview(_json(preview)), "hi": _trim_preview(_json(preview_hi))},
        "findings": {lang: _trim_findings(_json(f)) for lang, f in findings.items()},
        "yogas": {
            lang: {
                "items": [_json(r) for r in f.yogas()][:6],
                "ruleset_version": f.ruleset_version,
                "disclaimer": t("disclaimer.guidance", lang),
            }
            for lang, f in findings.items()
        },
        "doshas": {
            lang: {
                "items": [_json(d) for d in f.doshas],
                "remedies": [_json(r) for r in f.remedies],
                "ruleset_version": f.ruleset_version,
                "disclaimer": t("disclaimer.guidance", lang),
            }
            for lang, f in findings.items()
        },
        "timeline": [_json(p) for p in timeline],
        "current": [_json(p) for p in preview.dasha.vimshottari_current.periods],
        "transits": _json(preview.transits),
        "ashtakavarga": _json(preview.ashtakavarga),
        "panchang": _json(today),
        "matching": match,
        "horoscope_generic": {
            lang: _json(
                generic_horoscope(9, "weekly", date(2026, 11, 10), lang, horoscope_versions())
            )
            for lang in ("en", "hi")
        },
        "horoscope_personal": {
            lang: _json(
                personal_horoscope(
                    chart,
                    "weekly",
                    date(2026, 11, 10),
                    lang,
                    horoscope_versions(),
                    birth_subject(chart),
                )
            )
            for lang in ("en", "hi")
        },
        # Fonts are embedded in real responses; omitted here to keep the spec small.
        "svg": {
            lang: re.sub(
                r"@font-face\{[^}]*\}",
                "",
                render_chart(chart, varga_chart(chart, 9), style="north", lang=lang),
            )
            for lang in ("en", "hi")
        },
    }


@lru_cache(maxsize=1)
def _places() -> dict[str, Any]:
    idx = PlaceIndex(FIXTURE_INDEX)
    return {
        lang: [_json(r) for r in idx.search("Mumbai", lang=lang, limit=3)] for lang in ("en", "hi")
    }


# ---------------------------------------------------------------- hand-written examples


def _event(lang: str) -> dict[str, Any]:
    return {
        "id": EVENT_ID,
        "profile_id": PROFILE_ID,
        "type": "first_job",
        "date": "2012-07-01",
        "date_precision": "month",
        "note": "Joined a bank in Pune" if lang == "en" else "पुणे में एक बैंक में नौकरी शुरू की",
        "source": "user",
        "verified": False,
        "created_at": "2026-11-01T09:20:00Z",
    }


def _event_in(lang: str) -> dict[str, Any]:
    e = _event(lang)
    return {k: e[k] for k in ("type", "date", "date_precision", "note")}


CONSENT = {
    "training_consent": True,
    "consent_text_version": "2026-11-v1",
    "updated_at": GENERATED_AT,
}
USER_ID = "9c8b7a6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d"


def _me(lang: str) -> dict[str, Any]:
    return {
        "user_id": USER_ID,
        "email": "asha@example.com",
        "role": "user",
        "language": lang,
        "created_at": "2026-11-01T09:10:00Z",
        "profiles": 1,
        "consent": CONSENT,
        "privacy_notice_version": "2026-11-v1",
        "privacy_accepted_at": "2026-11-01T09:10:30Z",
    }


def _device(lang: str) -> dict[str, Any]:
    return {
        "id": DEVICE_ID,
        "platform": "android",
        "language": lang,
        "daily_horoscope": True,
        "created_at": GENERATED_AT,
    }


def _notices(lang: str) -> dict[str, Any]:
    from api.account_services import notices

    return notices(lang).model_dump(mode="json")


# ---------------------------------------------------------------- registry


def operation_examples() -> dict[str, OpExamples]:
    """operationId -> examples."""
    from api.examples_questions import stored_item

    c = _computed()
    page = {"next_cursor": None}
    preview_req = ChartPreviewIn(birth=SAMPLE_BIRTH, at=AT)
    preview_req_hi = preview_req.model_copy(update={"birth": SAMPLE_BIRTH_HI})
    match_req = {
        "en": _json(MatchingPreviewIn(bride=BRIDE_BIRTH, groom=SAMPLE_BIRTH)),
        "hi": _json(MatchingPreviewIn(bride=BRIDE_BIRTH_HI, groom=SAMPLE_BIRTH_HI)),
    }

    ex: dict[str, OpExamples] = {
        "health": OpExamples(200, _same({"status": "ok"})),
        "version": OpExamples(
            200,
            _same(
                {
                    "engine_version": c["chart"]["engine_version"],
                    "ruleset_version": c["findings"]["en"]["ruleset_version"],
                    "template_version": template_version(),
                    "model_version": "none",
                }
            ),
        ),
        "search_places": OpExamples(
            200, {lang: {"items": items} for lang, items in _places().items()}
        ),
        "get_profile_report": OpExamples(200, c["report"]),
        "preview_birth_report": OpExamples(
            200,
            c["report"],
            request={"en": _json(preview_req), "hi": _json(preview_req_hi)},
        ),
        "preview_chart": OpExamples(
            200,
            c["preview"],
            request={"en": _json(preview_req), "hi": _json(preview_req_hi)},
        ),
        "tenant_me": OpExamples(
            200, _same({"slug": "grahvarta", "uid": "tenant:grahvarta:user-42", "role": "user"})
        ),
        "tenant_kundli": OpExamples(
            200,
            {
                lang: {"chart": c["preview"][lang], "report": c["report"][lang]}
                for lang in ("en", "hi")
            },
            request={"en": _json(preview_req), "hi": _json(preview_req_hi)},
        ),
        "tenant_matching": OpExamples(200, c["matching"], request=match_req),
        "tenant_kundli_image": OpExamples(
            200,
            None,
            request={
                lang: {
                    "birth": _json(SAMPLE_BIRTH if lang == "en" else SAMPLE_BIRTH_HI),
                    "division": 1,
                    "style": "north",
                    "theme": "light",
                    "format": "svg",
                }
                for lang in ("en", "hi")
            },
            media={"image/svg+xml": c["svg"]},
        ),
        "create_profile": OpExamples(
            201,
            {lang: _profile(lang) for lang in ("en", "hi")},
            request={lang: _profile_in(lang) for lang in ("en", "hi")},
        ),
        "list_profiles": OpExamples(
            200, {lang: {"items": [_profile(lang)], **page} for lang in ("en", "hi")}
        ),
        "get_profile": OpExamples(200, {lang: _profile(lang) for lang in ("en", "hi")}),
        "update_profile": OpExamples(
            200,
            {lang: _profile(lang) for lang in ("en", "hi")},
            request={lang: _profile_in(lang) for lang in ("en", "hi")},
        ),
        "delete_profile": OpExamples(204, None),
        "get_kundali": OpExamples(200, _same(c["chart"])),
        "get_varga_chart": OpExamples(200, _same(c["d9"])),
        "get_varga_chart_image": OpExamples(200, None, media={"image/svg+xml": c["svg"]}),
        "preview_chart_image": OpExamples(
            200,
            None,
            request={
                lang: {
                    "birth": _json(SAMPLE_BIRTH if lang == "en" else SAMPLE_BIRTH_HI),
                    "division": 9,
                    "style": "north",
                    "theme": "light",
                    "format": "svg",
                }
                for lang in ("en", "hi")
            },
            media={"image/svg+xml": c["svg"]},
        ),
        "get_dasha_timeline": OpExamples(
            200, _same({"system": "vimshottari", "levels": 2, "items": c["timeline"], **page})
        ),
        "get_current_dasha": OpExamples(
            200, _same({"system": "vimshottari", "at": GENERATED_AT, "periods": c["current"]})
        ),
        "get_findings": OpExamples(200, c["findings"]),
        "get_yogas": OpExamples(200, c["yogas"]),
        "get_doshas": OpExamples(200, c["doshas"]),
        "get_ashtakavarga": OpExamples(200, _same(c["ashtakavarga"])),
        "get_transits": OpExamples(200, _same(c["transits"])),
        "get_personal_horoscope": OpExamples(200, c["horoscope_personal"]),
        "get_generic_horoscope": OpExamples(200, c["horoscope_generic"]),
        "preview_generic_horoscope": OpExamples(200, c["horoscope_generic"]),
        "preview_personal_horoscope": OpExamples(
            200,
            c["horoscope_personal"],
            request={
                lang: {
                    "birth": _json(SAMPLE_BIRTH if lang == "en" else SAMPLE_BIRTH_HI),
                    "settings": _json(ChartSettings()),
                    "period": "weekly",
                    "date": "2026-11-10",
                }
                for lang in ("en", "hi")
            },
        ),
        "create_life_event": OpExamples(
            201,
            {lang: _event(lang) for lang in ("en", "hi")},
            request={lang: _event_in(lang) for lang in ("en", "hi")},
        ),
        "list_life_events": OpExamples(
            200, {lang: {"items": [_event(lang)], **page} for lang in ("en", "hi")}
        ),
        "delete_life_event": OpExamples(204, None),
        "get_panchang": OpExamples(200, _same(c["panchang"])),
        "match_profiles": OpExamples(
            200,
            c["matching"],
            request=_same({"bride_profile_id": PROFILE_B_ID, "groom_profile_id": PROFILE_ID}),
        ),
        "preview_matching": OpExamples(200, c["matching"], request=match_req),
        "submit_prediction_feedback": OpExamples(
            201,
            {
                lang: {
                    "prediction_id": PREDICTION_ID,
                    "outcome": "happened",
                    "comment": (
                        "Got praise in the team meeting"
                        if lang == "en"
                        else "टीम मीटिंग में सराहना मिली"
                    ),
                    "recorded_at": "2026-11-17T08:00:00Z",
                }
                for lang in ("en", "hi")
            },
            request={
                lang: {
                    "outcome": "happened",
                    "comment": (
                        "Got praise in the team meeting"
                        if lang == "en"
                        else "टीम मीटिंग में सराहना मिली"
                    ),
                }
                for lang in ("en", "hi")
            },
        ),
        "list_pending_feedback": OpExamples(
            200,
            {
                lang: {
                    "items": [
                        {
                            "prediction_id": PREDICTION_ID,
                            "profile_id": PROFILE_ID,
                            "area": "career",
                            "kind": "positive",
                            "text": (
                                "Recognition for recent work"
                                if lang == "en"
                                else "हाल के काम की सराहना"
                            ),
                            "window_start": "2026-11-10",
                            "window_end": "2026-11-16",
                        }
                    ],
                    **page,
                }
                for lang in ("en", "hi")
            },
        ),
        "update_consent": OpExamples(
            200,
            _same(
                {
                    "training_consent": True,
                    "consent_text_version": "2026-11-v1",
                    "updated_at": GENERATED_AT,
                }
            ),
            request=_same({"training_consent": True, "consent_text_version": "2026-11-v1"}),
        ),
        "export_my_data": OpExamples(
            200,
            {
                lang: {
                    "generated_at": GENERATED_AT,
                    "account": _me(lang),
                    "profiles": [_profile(lang)],
                    "events": [_event(lang)],
                    "predictions": [
                        {
                            "prediction_id": PREDICTION_ID,
                            "profile_id": PROFILE_ID,
                            "source": "horoscope",
                            "area": "career",
                            "window_start": "2026-11-10",
                            "window_end": "2026-11-16",
                            "created_at": GENERATED_AT,
                        }
                    ],
                    "feedback": [],
                    "questions": [stored_item(lang)],
                    "reactions": [],
                    "devices": [_device(lang)],
                    "consent": CONSENT,
                    "consent_history": [
                        {
                            "at": GENERATED_AT,
                            "action": "consent.training",
                            "details": {"granted": True, "version": "2026-11-v1"},
                        }
                    ],
                }
                for lang in ("en", "hi")
            },
        ),
        "delete_my_account": OpExamples(
            200,
            _same(
                {
                    "deleted_at": GENERATED_AT,
                    "backups_purged_by": "2026-12-10T06:00:00Z",
                }
            ),
        ),
        "register_device": OpExamples(
            201,
            {lang: _device(lang) for lang in ("en", "hi")},
            request={
                lang: {
                    "token": "fcm-token-example-0123456789abcdef",
                    "platform": "android",
                    "language": lang,
                    "daily_horoscope": True,
                }
                for lang in ("en", "hi")
            },
        ),
        "list_devices": OpExamples(
            200, {lang: {"items": [_device(lang)]} for lang in ("en", "hi")}
        ),
        "delete_device": OpExamples(204, None),
        "get_me": OpExamples(200, {lang: _me(lang) for lang in ("en", "hi")}),
        "accept_privacy_notice": OpExamples(
            200,
            {lang: _me(lang) for lang in ("en", "hi")},
            request=_same({"privacy_notice_version": "2026-11-v1"}),
        ),
        "get_consent": OpExamples(200, _same(CONSENT)),
        "get_notices": OpExamples(200, {lang: _notices(lang) for lang in ("en", "hi")}),
        "admin_tenant_usage_overview": OpExamples(
            200,
            _same(
                {
                    "days": 30,
                    "since": "2026-11-02T00:00:00+05:30",
                    "items": [
                        {
                            **USAGE_TOTALS_EXAMPLE,
                            "slug": "grahvarta",
                            "name": "GrahVarta",
                            "client_id": "kp_1a2b3c4d",
                            "is_active": True,
                            "last_used_at": "2026-12-01T21:00:00+05:30",
                        }
                    ],
                }
            ),
        ),
        "admin_tenant_usage": OpExamples(
            200,
            _same(
                {
                    "slug": "grahvarta",
                    "name": "GrahVarta",
                    "days": 30,
                    "since": "2026-11-02T00:00:00+05:30",
                    "totals": USAGE_TOTALS_EXAMPLE,
                    "daily": [{"day": "2026-12-01", "successful": 1180, "errors": 24}],
                    "endpoints": [
                        {
                            "method": "POST",
                            "route": "/v1/tenant/kundli",
                            "calls": 1204,
                            "errors": 24,
                            "avg_ms": 182.4,
                            "max_ms": 1630.2,
                        }
                    ],
                    "statuses": [
                        {"status": 200, "calls": 1180},
                        {"status": 422, "calls": 20},
                        {"status": 429, "calls": 4},
                    ],
                }
            ),
        ),
        "admin_list_tenants": OpExamples(200, _same({"items": [TENANT_EXAMPLE]})),
        "admin_register_tenant": OpExamples(
            201,
            _same(TENANT_CREDENTIALS_EXAMPLE),
            request=_same(TENANT_CREATE_EXAMPLE),
        ),
        "admin_rotate_tenant_secret": OpExamples(200, _same(TENANT_CREDENTIALS_EXAMPLE)),
        "admin_update_tenant": OpExamples(
            200, _same({**TENANT_EXAMPLE, "is_active": False}), request=_same({"is_active": False})
        ),
        "admin_list_rules": OpExamples(
            200,
            {
                lang: {
                    "items": [
                        {
                            "id": "yoga.gaja_kesari",
                            "family": "yoga",
                            "name": "Gaja Kesari Yoga" if lang == "en" else "गजकेसरी योग",
                            "enabled": True,
                            "base_weight": 0.6,
                            "weight": 0.6,
                            "version": "1",
                        }
                    ],
                    "ruleset_version": "0.0.0",
                    **page,
                }
                for lang in ("en", "hi")
            },
        ),
        "admin_update_rule": OpExamples(
            200,
            {
                lang: {
                    "id": "yoga.gaja_kesari",
                    "family": "yoga",
                    "name": "Gaja Kesari Yoga" if lang == "en" else "गजकेसरी योग",
                    "enabled": True,
                    "base_weight": 0.6,
                    "weight": 0.55,
                    "version": "2",
                }
                for lang in ("en", "hi")
            },
            request=_same({"weight": 0.55}),
        ),
        "admin_list_templates": OpExamples(
            200,
            _same(
                {
                    "items": [
                        {
                            "id": "yoga.gaja_kesari.summary",
                            "language": "hi",
                            "variants": 3,
                            "status": "approved",
                            "version": "1",
                        }
                    ],
                    **page,
                }
            ),
        ),
    }
    from api.examples_collect import collect_examples
    from api.examples_learning import learning_examples
    from api.examples_questions import question_examples

    session = {
        "access_token": "eyJhbGciOiJIUzI1NiJ9.access.example",
        "refresh_token": "eyJhbGciOiJIUzI1NiJ9.refresh.example",
        "token_type": "bearer",
        "expires_in": 900,
        "user_id": USER_ID,
        "role": "user",
    }
    ex.update(
        {
            "register": OpExamples(
                201,
                _same(session),
                request={
                    lang: {
                        "email": "asha@example.com",
                        "password": "a long passphrase",
                        "language": lang,
                    }
                    for lang in ("en", "hi")
                },
            ),
            "login": OpExamples(
                200,
                _same(session),
                request=_same({"email": "asha@example.com", "password": "a long passphrase"}),
            ),
            "refresh": OpExamples(
                200, _same(session), request=_same({"refresh_token": session["refresh_token"]})
            ),
            "logout": OpExamples(204, None),
            "change_password": OpExamples(
                200,
                _same(session),
                request=_same(
                    {
                        "current_password": "a long passphrase",
                        "new_password": "a new long passphrase",
                    }
                ),
            ),
        }
    )
    ex.update(learning_examples(c))
    ex.update(question_examples())
    ex.update(collect_examples())
    return ex
