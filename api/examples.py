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

from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time
from functools import lru_cache
from pathlib import Path
from typing import Any

from api.i18n import t
from api.schemas.profiles import BirthDetails, BirthPlace, ChartPreviewIn
from engine.chart import build_chart
from engine.dasha import vimshottari, yogini
from engine.ephemeris import planet_positions
from engine.geo import PlaceIndex, resolve_birth_moment
from engine.models import ChartSettings, Planet
from engine.vargas import all_vargas, varga_chart, vargottama_bodies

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
    ),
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


@lru_cache(maxsize=1)
def _computed() -> dict[str, Any]:
    chart = build_chart(SAMPLE_BIRTH.to_engine())
    vim = vimshottari.vimshottari(chart)
    yog = yogini.yogini(chart)
    vim_now = vimshottari.current_periods(vim, AT)
    yog_now = yogini.current_periods(yog, AT)

    preview = {
        "chart": _json(chart),
        "vargas": [_json(v) for v in all_vargas(chart)],
        "vargottama": list(vargottama_bodies(chart)),
        "dasha": {
            "vimshottari_current": {
                "system": "vimshottari",
                "at": GENERATED_AT,
                "periods": [_json(p) for p in vim_now],
            },
            "yogini_current": {
                "system": "yogini",
                "at": GENERATED_AT,
                "periods": [_json(p) for p in yog_now],
            },
            "vimshottari_mahadashas": [_json(p) for p in vim.periods],
            "balance_at_birth_years": vim.balance_years,
        },
    }
    timeline = vimshottari.dasha_timeline(
        chart, 2, datetime(2026, 1, 1, tzinfo=UTC), datetime(2028, 1, 1, tzinfo=UTC)
    )

    # Transits on 2026-11-10 against the natal chart.
    moment = resolve_birth_moment(date(2026, 11, 10), time(11, 30), "Asia/Kolkata")
    now = planet_positions(moment.jd_ut)
    moon_sign = chart.planet(Planet.MOON).sign
    frame_lagna = chart.lagna.sign
    positions = []
    for p, b in now.items():
        sign = int(b.longitude // 30) + 1
        positions.append(
            {
                "planet": p.value,
                "longitude": b.longitude,
                "sign": sign,
                "degree_in_sign": b.longitude - (sign - 1) * 30,
                "nakshatra": int(b.longitude * 27 // 360) + 1,
                "retrograde": b.retrograde,
                "house_from_lagna": (sign - frame_lagna) % 12 + 1,
                "house_from_moon": (sign - moon_sign) % 12 + 1,
            }
        )
    return {
        "chart": _json(chart),
        "d9": _json(varga_chart(chart, 9)),
        "preview": preview,
        "timeline": [_json(p) for p in timeline],
        "current": [_json(p) for p in vim_now],
        "positions": positions,
    }


@lru_cache(maxsize=1)
def _places() -> dict[str, Any]:
    idx = PlaceIndex(FIXTURE_INDEX)
    return {
        lang: [_json(r) for r in idx.search("Mumbai", lang=lang, limit=3)] for lang in ("en", "hi")
    }


# ---------------------------------------------------------------- hand-written examples


def _ashtakavarga() -> dict[str, Any]:
    totals = {
        "sun": 48,
        "moon": 49,
        "mars": 39,
        "mercury": 54,
        "jupiter": 56,
        "venus": 52,
        "saturn": 39,
    }
    bav: dict[str, list[int]] = {}
    for k, (planet, total) in enumerate(totals.items()):
        base, extra = divmod(total, 12)
        bav[planet] = [base + (1 if (i * 5 + k) % 12 < extra else 0) for i in range(12)]
    sav = [sum(row[i] for row in bav.values()) for i in range(12)]
    return {"bhinnashtakavarga": bav, "sarvashtakavarga": sav, "total": sum(sav)}


FINDING = {
    "en": {
        "rule_id": "yoga.gaja_kesari",
        "family": "yoga",
        "name": "Gaja Kesari Yoga",
        "summary": "Jupiter in a kendra from the Moon supports reputation, wisdom and steady growth, "
        "especially during Jupiter periods.",
        "strength": 0.62,
        "planets": ["jupiter", "moon"],
        "life_areas": ["career", "education"],
        "nature": "benefic",
        "activation": [
            {"start": "2029-12-09", "end": "2045-12-09", "dasha_path": ["jupiter"]},
        ],
        "source": "BPHS ch. 36",
    },
    "hi": {
        "rule_id": "yoga.gaja_kesari",
        "family": "yoga",
        "name": "गजकेसरी योग",
        "summary": "चंद्रमा से केंद्र में गुरु प्रतिष्ठा, ज्ञान और स्थिर उन्नति देता है, " "विशेषकर गुरु की दशा में।",
        "strength": 0.62,
        "planets": ["jupiter", "moon"],
        "life_areas": ["career", "education"],
        "nature": "benefic",
        "activation": [
            {"start": "2029-12-09", "end": "2045-12-09", "dasha_path": ["jupiter"]},
        ],
        "source": "BPHS ch. 36",
    },
}
DOSHA = {
    "en": {
        "dosha": "manglik",
        "name": "Manglik Dosha",
        "present": True,
        "severity": 0.35,
        "cancelled": True,
        "cancellations": ["Mars in its own sign"],
        "remedies": ["Recite Hanuman Chalisa on Tuesdays"],
    },
    "hi": {
        "dosha": "manglik",
        "name": "मांगलिक दोष",
        "present": True,
        "severity": 0.35,
        "cancelled": True,
        "cancellations": ["मंगल अपनी राशि में"],
        "remedies": ["मंगलवार को हनुमान चालीसा का पाठ करें"],
    },
}


def _horoscope(lang: str, moon_sign: str | None) -> dict[str, Any]:
    en = lang == "en"
    return {
        "period": "daily",
        "start": "2026-11-10",
        "end": "2026-11-10",
        "moon_sign": moon_sign,
        "overall_score": 68,
        "areas": [
            {
                "area": "career",
                "score": 74,
                "summary": (
                    "A good day to finish pending work and talk to seniors."
                    if en
                    else "रुके हुए काम पूरे करने और वरिष्ठों से बात करने के लिए अच्छा दिन।"
                ),
            },
            {
                "area": "health",
                "score": 61,
                "summary": (
                    "Keep a regular routine and rest well."
                    if en
                    else "दिनचर्या नियमित रखें और पर्याप्त आराम करें।"
                ),
            },
        ],
        "summary": (
            "Steady progress; avoid hasty money decisions."
            if en
            else "स्थिर प्रगति; धन से जुड़े जल्दबाज़ी के फ़ैसलों से बचें।"
        ),
        "key_dates": [
            {"date": "2026-11-10", "note": "Moon in your 11th house" if en else "चंद्रमा एकादश भाव में"}
        ],
        "lucky": {
            "colour": "Yellow" if en else "पीला",
            "number": 3,
            "time_window": {"start": "10:15:00", "end": "11:45:00"},
        },
        "dos": ["Plan the week" if en else "सप्ताह की योजना बनाएँ"],
        "donts": ["Lend money" if en else "उधार न दें"],
        "predictions": [
            {
                "prediction_id": PREDICTION_ID,
                "area": "career",
                "text": "Recognition for recent work" if en else "हाल के काम की सराहना",
                "window_start": "2026-11-10",
                "window_end": "2026-11-16",
            }
        ],
        "disclaimer": t("disclaimer.guidance", lang),
    }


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


def _panchang(lang: str) -> dict[str, Any]:
    en = lang == "en"
    return {
        "date": "2026-11-10",
        "latitude": 26.8467,
        "longitude": 80.9462,
        "timezone": "Asia/Kolkata",
        "sunrise": "2026-11-10T06:21:00+05:30",
        "sunset": "2026-11-10T17:13:00+05:30",
        "moonrise": "2026-11-10T03:02:00+05:30",
        "moonset": "2026-11-10T15:41:00+05:30",
        "vara": {"number": 3, "name": "Tuesday" if en else "मंगलवार"},
        "tithi": {
            "number": 20,
            "name": "Krishna Panchami" if en else "कृष्ण पंचमी",
            "ends_at": "2026-11-10T21:04:00+05:30",
        },
        "nakshatra": {
            "number": 10,
            "name": "Magha" if en else "मघा",
            "ends_at": "2026-11-11T04:17:00+05:30",
        },
        "yoga": {
            "number": 4,
            "name": "Saubhagya" if en else "सौभाग्य",
            "ends_at": "2026-11-10T13:40:00+05:30",
        },
        "karana": {
            "number": 7,
            "name": "Taitila" if en else "तैतिल",
            "ends_at": "2026-11-10T09:31:00+05:30",
        },
        "rahu_kaal": {"start": "2026-11-10T14:30:00+05:30", "end": "2026-11-10T15:52:00+05:30"},
        "yamaganda": {"start": "2026-11-10T09:05:00+05:30", "end": "2026-11-10T10:26:00+05:30"},
        "gulika": {"start": "2026-11-10T11:47:00+05:30", "end": "2026-11-10T13:08:00+05:30"},
        "abhijit": {"start": "2026-11-10T11:25:00+05:30", "end": "2026-11-10T12:09:00+05:30"},
    }


def _matching(lang: str) -> dict[str, Any]:
    en = lang == "en"
    names = {
        "varna": ("Varna", "वर्ण", 1, 1),
        "vashya": ("Vashya", "वश्य", 2, 2),
        "tara": ("Tara", "तारा", 1.5, 3),
        "yoni": ("Yoni", "योनि", 3, 4),
        "graha_maitri": ("Graha Maitri", "ग्रह मैत्री", 5, 5),
        "gana": ("Gana", "गण", 6, 6),
        "bhakoot": ("Bhakoot", "भकूट", 0, 7),
        "nadi": ("Nadi", "नाड़ी", 8, 8),
    }
    kootas = [
        {
            "koota": k,
            "name": en_name if en else hi_name,
            "points": pts,
            "max_points": mx,
            "note": None,
        }
        for k, (en_name, hi_name, pts, mx) in names.items()
    ]
    return {
        "total": float(sum(v[2] for v in names.values())),
        "max_total": 36,
        "kootas": kootas,
        "manglik": [
            {"profile_id": PROFILE_ID, "manglik": False, "from_reference": [], "cancelled": False},
            {
                "profile_id": PROFILE_B_ID,
                "manglik": True,
                "from_reference": ["moon"],
                "cancelled": True,
            },
        ],
        "summary": (
            "26.5 of 36 gunas: a good match; Bhakoot dosha present."
            if en
            else "36 में से 26.5 गुण: अच्छा मिलान; भकूट दोष उपस्थित।"
        ),
        "disclaimer": t("disclaimer.guidance", lang),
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


def _svg(label: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">'
        '<rect width="400" height="400" fill="#fffaf0" stroke="#7a4b00"/>'
        '<path d="M0 0L400 400M400 0L0 400M200 0L400 200L200 400L0 200Z" fill="none" stroke="#7a4b00"/>'
        f'<text x="200" y="110" text-anchor="middle" font-size="14">{label}</text>'
        "</svg>"
    )


SVG_EXAMPLES = {"en": _svg("Asc Ke"), "hi": _svg("लग्न के")}


# ---------------------------------------------------------------- registry


def operation_examples() -> dict[str, OpExamples]:
    """operationId -> examples."""
    c = _computed()
    page = {"next_cursor": None}
    vis = {"en": t("disclaimer.guidance", "en"), "hi": t("disclaimer.guidance", "hi")}
    preview_req = ChartPreviewIn(birth=SAMPLE_BIRTH, at=AT)
    preview_req_hi = preview_req.model_copy(update={"birth": SAMPLE_BIRTH_HI})

    ex: dict[str, OpExamples] = {
        "health": OpExamples(200, _same({"status": "ok"})),
        "version": OpExamples(
            200,
            _same(
                {
                    "engine_version": c["chart"]["engine_version"],
                    "ruleset_version": "0.0.0",
                    "template_version": "0.0.0",
                    "model_version": "none",
                }
            ),
        ),
        "search_places": OpExamples(
            200, {lang: {"items": items} for lang, items in _places().items()}
        ),
        "preview_chart": OpExamples(
            200,
            _same(c["preview"]),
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
        "get_varga_chart_image": OpExamples(200, None, media={"image/svg+xml": SVG_EXAMPLES}),
        "get_dasha_timeline": OpExamples(
            200, _same({"system": "vimshottari", "levels": 2, "items": c["timeline"], **page})
        ),
        "get_current_dasha": OpExamples(
            200, _same({"system": "vimshottari", "at": GENERATED_AT, "periods": c["current"]})
        ),
        "get_findings": OpExamples(
            200,
            {
                lang: {
                    "findings": [FINDING[lang]],
                    "life_area_scores": {
                        "career": 72, "wealth": 64, "love_marriage": 58, "health": 61,
                        "family": 70, "education": 77, "travel": 55, "spirituality": 66,
                    },  # fmt: skip
                    "doshas": [DOSHA[lang]],
                    "disclaimer": vis[lang],
                }
                for lang in ("en", "hi")
            },
        ),
        "get_yogas": OpExamples(
            200,
            {lang: {"items": [FINDING[lang]], "disclaimer": vis[lang]} for lang in ("en", "hi")},
        ),
        "get_doshas": OpExamples(
            200, {lang: {"items": [DOSHA[lang]], "disclaimer": vis[lang]} for lang in ("en", "hi")}
        ),
        "get_ashtakavarga": OpExamples(200, _same(_ashtakavarga())),
        "get_transits": OpExamples(
            200,
            _same(
                {
                    "at": "2026-11-10T06:00:00Z",
                    "positions": c["positions"],
                    "sade_sati": {"active": False, "phase": None, "start": None, "end": None},
                    "dhaiya": {
                        "active": True,
                        "kind": "kantaka",
                        "start": "2025-03-29",
                        "end": "2027-06-03",
                    },
                    "upcoming_ingresses": [
                        {"planet": "jupiter", "sign": 4, "at": "2026-06-02T04:10:00Z"},
                    ],
                }
            ),
        ),
        "get_personal_horoscope": OpExamples(
            200, {lang: _horoscope(lang, None) for lang in ("en", "hi")}
        ),
        "get_generic_horoscope": OpExamples(
            200, {lang: _horoscope(lang, "sagittarius") for lang in ("en", "hi")}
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
        "get_panchang": OpExamples(200, {lang: _panchang(lang) for lang in ("en", "hi")}),
        "match_profiles": OpExamples(
            200,
            {lang: _matching(lang) for lang in ("en", "hi")},
            request=_same({"profile_a_id": PROFILE_ID, "profile_b_id": PROFILE_B_ID}),
        ),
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
