"""English and Hindi examples for every operation in the OpenAPI contract.

Chart, varga, dasha, transit and place examples are **computed by the engine**
for a fixed sample birth (Lucknow, 1990-05-15 10:30 IST) so they are real.
Interpretation/horoscope/question/panchang examples are hand-written
illustrations of future-stage output (values are plausible, not computed);
they are marked ``x-status: draft`` in the spec.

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

PARAM_EXAMPLES: dict[str, Any] = {
    "profile_id": PROFILE_ID,
    "event_id": EVENT_ID,
    "prediction_id": PREDICTION_ID,
    "rule_id": "yoga.gaja_kesari",
    "varga": "D9",
    "moon_sign": "sagittarius",
}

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
        "settings": _json(ChartSettings()),
        "created_at": "2026-11-01T09:15:00Z",
        "updated_at": "2026-11-01T09:15:00Z",
    }


def _profile_in(lang: str) -> dict[str, Any]:
    p = _profile(lang)
    return {k: p[k] for k in ("name", "relation", "gender", "birth", "settings")}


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


@lru_cache(maxsize=1)
def _computed() -> dict[str, Any]:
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
    return {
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


def _answer(lang: str) -> dict[str, Any]:
    en = lang == "en"
    return {
        "id": QUESTION_ID,
        "text": "When will I get married?" if en else "मेरी शादी कब होगी?",
        "topic": "marriage",
        "question_type": "when",
        "refused": False,
        "refusal_reason": None,
        "windows": [
            {
                "start": "2027-03-01",
                "end": "2027-10-31",
                "confidence": "moderate",
                "score": 71,
                "reasons": [
                    "Venus antardasha (7th lord)" if en else "शुक्र की अंतर्दशा (सप्तमेश)",
                    "Jupiter transits your 7th house" if en else "गुरु का सप्तम भाव में गोचर",
                ],
            }
        ],
        "delaying_factors": ["Saturn aspects the 7th house" if en else "शनि की सप्तम भाव पर दृष्टि"],
        "monthly_scores": [{"month": "2027-03", "score": 64}, {"month": "2027-04", "score": 71}],
        "prediction_ids": [PREDICTION_2_ID],
        "disclaimer": t("disclaimer.guidance", lang),
        "created_at": GENERATED_AT,
    }


def _event(lang: str) -> dict[str, Any]:
    return {
        "id": EVENT_ID,
        "profile_id": PROFILE_ID,
        "type": "first_job",
        "date": "2012-07-01",
        "date_precision": "month",
        "note": "Joined a bank in Pune" if lang == "en" else "पुणे में एक बैंक में नौकरी शुरू की",
        "verified": False,
        "created_at": "2026-11-01T09:20:00Z",
    }


def _event_in(lang: str) -> dict[str, Any]:
    e = _event(lang)
    return {k: e[k] for k in ("type", "date", "date_precision", "note")}


# ---------------------------------------------------------------- registry


def operation_examples() -> dict[str, OpExamples]:
    """operationId -> examples."""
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
        "preview_chart": OpExamples(
            200,
            c["preview"],
            request={"en": _json(preview_req), "hi": _json(preview_req_hi)},
        ),
        "preview_question": OpExamples(
            200,
            {
                lang: {
                    **_answer(lang),
                    "significators": [
                        {
                            "planet": "venus",
                            "roles": ["karaka", "7th lord"] if lang == "en" else ["कारक", "सप्तमेश"],
                        },
                        {
                            "planet": "jupiter",
                            "roles": (
                                ["aspects 7th house"] if lang == "en" else ["सप्तम भाव पर दृष्टि"]
                            ),
                        },
                    ],
                }
                for lang in ("en", "hi")
            },
            request={
                lang: {
                    "birth": _json(SAMPLE_BIRTH if lang == "en" else SAMPLE_BIRTH_HI),
                    "question": {"text": _answer(lang)["text"], "time_range_months": 24},
                    "as_of": "2026-11-10",
                }
                for lang in ("en", "hi")
            },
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
        "ask_question": OpExamples(
            201,
            {lang: _answer(lang) for lang in ("en", "hi")},
            request={
                lang: {"text": _answer(lang)["text"], "time_range_months": 24}
                for lang in ("en", "hi")
            },
        ),
        "list_questions": OpExamples(
            200, {lang: {"items": [_answer(lang)], **page} for lang in ("en", "hi")}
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
                    "profiles": [_profile(lang)],
                    "events": [_event(lang)],
                    "feedback": [],
                    "questions": [_answer(lang)],
                    "consent": {
                        "training_consent": True,
                        "consent_text_version": "2026-11-v1",
                        "updated_at": GENERATED_AT,
                    },
                }
                for lang in ("en", "hi")
            },
        ),
        "delete_my_account": OpExamples(202, _same({"scheduled_for": "2026-12-10T06:00:00Z"})),
        "register_device": OpExamples(
            201,
            {
                lang: {
                    "id": DEVICE_ID,
                    "platform": "android",
                    "language": lang,
                    "daily_horoscope": True,
                    "created_at": GENERATED_AT,
                }
                for lang in ("en", "hi")
            },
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
        "admin_list_review_queue": OpExamples(
            200,
            _same(
                {
                    "items": [
                        {
                            "id": REVIEW_ID,
                            "kind": "interpretation",
                            "created_at": GENERATED_AT,
                            "payload": {"rule_id": "yoga.gaja_kesari", "language": "hi"},
                        }
                    ],
                    **page,
                }
            ),
        ),
        "admin_get_learning_flag": OpExamples(
            200, _same({"live": False, "model_version": "none", "updated_at": GENERATED_AT})
        ),
        "admin_set_learning_flag": OpExamples(
            200,
            _same({"live": False, "model_version": "none", "updated_at": GENERATED_AT}),
            request=_same({"live": False}),
        ),
        "admin_get_learning_report": OpExamples(
            200,
            {
                lang: {
                    "generated_at": GENERATED_AT,
                    "model_version": "shadow-2026-11-09",
                    "data_volume": {"users": 0, "events": 0, "feedback": 0},
                    "metrics": {"auc": 0.0},
                    "baselines": {"classical_rules_auc": 0.0, "base_rate_auc": 0.0},
                    "recommendation": (
                        "Not enough data yet; keep shadow mode."
                        if lang == "en"
                        else "अभी पर्याप्त डेटा नहीं है; शैडो मोड जारी रखें।"
                    ),
                }
                for lang in ("en", "hi")
            },
        ),
    }
    return ex
