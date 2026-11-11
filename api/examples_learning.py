"""English and Hindi examples for the Stage 7 operations (console learning
endpoints, admin learning endpoints, new user-facing drafts).

The stored-horoscope example reuses the engine-computed personal horoscope
(api.examples); everything else is an illustration with fixed ids.
"""

from __future__ import annotations

from typing import Any

from api.examples import (
    EVENT_ID,
    GENERATED_AT,
    MODEL_ID,
    PREDICTION_ID,
    PROFILE_ID,
    REVIEW_ID,
    TEST_PROFILE_ID,
    OpExamples,
    _event,
    _event_in,
    _same,
    _trim_horoscope,
)
from api.i18n import t

LANGS = ("en", "hi")
PAGE = {"next_cursor": None}
CONSENT = {
    "training_consent": True,
    "consent_text_version": "2026-11-v1",
    "updated_at": GENERATED_AT,
}
SHADOW_ID = "weights-20261115-7c2e9d04"
IN_KEYS = ("type", "date", "date_precision", "note")


def _events(lang: str) -> list[dict[str, Any]]:
    hi = lang == "hi"
    base = _event(lang)
    return [
        base,
        {
            **base,
            "id": "c5d6e7f8-0912-4b2c-8d3e-4f5a6b7c8d9e",
            "type": "marriage",
            "date": "2016-02-14",
            "date_precision": "day",
            "note": None,
        },
        {
            **base,
            "id": "d6e7f809-1a23-4c3d-9e4f-5a6b7c8d9e0f",
            "type": "relocation",
            "date": "2019-01-01",
            "date_precision": "year",
            "note": "Moved to Bengaluru" if not hi else "बेंगलुरु चले गए",  # i18n: ignore (example)
        },
    ]


def _console_event(e: dict[str, Any]) -> dict[str, Any]:
    return {**e, "source": "astrologer", "verified": True}


def _subject(lang: str) -> dict[str, Any]:
    return {
        "test_profile_id": TEST_PROFILE_ID,
        "profile_id": PROFILE_ID,
        "label": "P0001",
        "created_by": "tester",
        "time_accuracy": "exact",
        "birth_time_source": "birth_certificate",
        "rodden_rating": "AA",
        "training_eligible": True,
        "eligibility_reason": "rodden",
        "consent": CONSENT,
        "counts": {"events": 3, "predictions": 4, "feedback": 1},
    }


def _stored(h: dict[str, Any]) -> list[dict[str, Any]]:
    scores = {a["area"]: a["score"] for a in h["areas"]}
    out = []
    for i, p in enumerate(h["predictions"]):
        live = scores[p["area"]]
        shadow = live + (2 if p["kind"] == "positive" else -1)
        out.append(
            {
                "prediction_id": p["prediction_id"],
                "area": p["area"],
                "kind": p["kind"],
                "period": h["period"],
                "window_start": p["window_start"],
                "window_end": p["window_end"],
                "score": live,
                "shadow": {
                    "model_version": SHADOW_ID,
                    "score": shadow,
                    "kind": p["kind"],
                    "weights_hash": "5b1f0c9e2d7a4e11",
                },
                "model_version": h["versions"]["model_version"],
                "status": "answered" if i == 0 else "pending",
                "outcome": "happened" if i == 0 else None,
            }
        )
    return out


def _model(status: str = "shadow", model_id: str = SHADOW_ID) -> dict[str, Any]:
    return {
        "id": model_id,
        "name": "weights",
        "status": status,
        "promotable": False,
        "snapshot_hash": "9e3b1d4c7a2f6e08b5c1d9a3e7f20461",
        "mlflow_run_id": "4b8e2d1c9a7f4e3b8c6d5a2f1e0b9c7d",
        "metrics": {
            "rules.marriage.auc": 0.58,
            "baseline.unweighted_rules.marriage.auc": 0.56,
            "baseline.age_gender.marriage.auc": 0.61,
        },
        "created_at": "2026-11-15T21:30:00Z",
    }


def _pending(lang: str) -> dict[str, Any]:
    area = t("life_area_lower.career", lang)
    from datetime import date

    from content.i18n import format_date

    text = t(
        "feedback.question.positive",
        lang,
        area=area,
        start=format_date(date(2026, 11, 8), lang, "long"),
        end=format_date(date(2026, 11, 14), lang, "long"),
    )
    return {
        "prediction_id": PREDICTION_ID,
        "profile_id": PROFILE_ID,
        "area": "career",
        "kind": "positive",
        "text": text,
        "window_start": "2026-11-08",
        "window_end": "2026-11-14",
    }


def _report(lang: str) -> dict[str, Any]:
    details = {
        "snapshot_hash": "9e3b1d4c7a2f6e08b5c1d9a3e7f20461",
        "data_volume": {"people": 0, "events": 0, "feedback": 0},
        "recommendation": "keep_shadow",
        "promotable": False,
    }
    return {
        "generated_at": GENERATED_AT,
        "model_version": SHADOW_ID,
        "data_volume": {"people": 0, "events": 0, "feedback": 0},
        "metrics": {},
        "baselines": {},
        "recommendation": t("learning.recommendation.keep_shadow", lang),
        "promotable": False,
        "details": details,
    }


def _small(h: dict[str, Any]) -> dict[str, Any]:
    """A shorter horoscope (the full one is already in the preview examples)."""
    h = _trim_horoscope(h)
    return {
        **h,
        "key_dates": h["key_dates"][:2],
        "events": h["events"][:1],
        "remedies": h["remedies"][:1],
        "dos": h["dos"][:2],
        "donts": h["donts"][:2],
    }


def learning_examples(c: dict[str, Any]) -> dict[str, OpExamples]:
    """operationId -> examples for Stage 7 operations."""
    horo = {lang: _small(c["horoscope_personal"][lang]) for lang in LANGS}
    stored = {lang: _stored(horo[lang]) for lang in LANGS}
    flag_off = {"live": False, "model_version": "none", "updated_at": GENERATED_AT}
    reaction_in = {
        "scope": "profile",
        "moon_sign": None,
        "profile_id": PROFILE_ID,
        "period": "weekly",
        "start_date": "2026-11-08",
        "reaction": "up",
    }
    review = {
        "id": REVIEW_ID,
        "kind": "rule_candidate",
        "status": "pending",
        "created_at": GENERATED_AT,
        "payload": {
            "description": "Jupiter transit over natal Venus during Venus antar",  # i18n: ignore (example)
            "event_family": "marriage",
            "support": 64,
            "lift": 1.4,
        },
    }
    return {
        # ---- user-facing drafts (Stage 8)
        "create_life_event_batch": OpExamples(
            201,
            {lang: {"items": _events(lang)} for lang in LANGS},
            request={
                lang: {"events": [{k: e[k] for k in IN_KEYS} for e in _events(lang)]}
                for lang in LANGS
            },
        ),
        "submit_horoscope_reaction": OpExamples(
            201,
            _same({**reaction_in, "recorded_at": GENERATED_AT}),
            request=_same(reaction_in),
        ),
        # ---- console (tester)
        "list_console_subjects": OpExamples(
            200, {lang: {"items": [_subject(lang)], **PAGE} for lang in LANGS}
        ),
        "create_console_subject": OpExamples(
            201,
            {lang: _subject(lang) for lang in LANGS},
            request=_same({"birth_time_source": "birth_certificate", "rodden_rating": "AA"}),
        ),
        "list_console_events": OpExamples(
            200,
            {lang: {"items": [_console_event(e) for e in _events(lang)], **PAGE} for lang in LANGS},
        ),
        "create_console_event": OpExamples(
            201,
            {lang: _console_event(_event(lang)) for lang in LANGS},
            request={
                lang: {**_event_in(lang), "source": "astrologer", "verified": True}
                for lang in LANGS
            },
        ),
        "create_console_event_batch": OpExamples(
            201,
            {lang: {"items": [_console_event(e) for e in _events(lang)]} for lang in LANGS},
            request={
                lang: {
                    "events": [
                        {
                            "type": e["type"],
                            "date": e["date"],
                            "date_precision": e["date_precision"],
                            "note": e["note"],
                            "source": "astrologer",
                            "verified": True,
                        }
                        for e in _events(lang)
                    ]
                }
                for lang in LANGS
            },
        ),
        "verify_console_event": OpExamples(
            200,
            {lang: _console_event(_event(lang)) for lang in LANGS},
            request=_same({"verified": True}),
        ),
        "delete_console_event": OpExamples(204, None),
        "get_console_consent": OpExamples(200, _same(CONSENT)),
        "set_console_consent": OpExamples(
            200,
            _same(CONSENT),
            request=_same({"training_consent": True, "consent_text_version": "2026-11-v1"}),
        ),
        "create_console_horoscope": OpExamples(
            201,
            {
                lang: {
                    "horoscope": horo[lang],
                    "stored": len(stored[lang]),
                    "predictions": [
                        {**p, "status": "pending", "outcome": None} for p in stored[lang]
                    ],
                }
                for lang in LANGS
            },
            request=_same({"period": "weekly", "date": "2026-11-10"}),
        ),
        "list_console_predictions": OpExamples(
            200, {lang: {"items": stored[lang], **PAGE} for lang in LANGS}
        ),
        "list_console_pending_feedback": OpExamples(
            200, {lang: {"items": [_pending(lang)], **PAGE} for lang in LANGS}
        ),
        "submit_console_feedback": OpExamples(
            201,
            {
                lang: {
                    "prediction_id": PREDICTION_ID,
                    "outcome": "partly",
                    "comment": None,
                    "recorded_at": GENERATED_AT,
                }
                for lang in LANGS
            },
            request=_same({"outcome": "partly", "comment": None}),
        ),
        "submit_console_reaction": OpExamples(
            201,
            _same({**reaction_in, "recorded_at": GENERATED_AT}),
            request=_same(reaction_in),
        ),
        "get_console_learning": OpExamples(
            200,
            _same(
                {
                    "live": False,
                    "model_version": "none",
                    "shadow_model_version": SHADOW_ID,
                    "models": [_model()],
                    "runs": [
                        {
                            "id": "e1f2a3b4-c5d6-4e7f-8a9b-0c1d2e3f4a5b",
                            "kind": "export",
                            "status": "ok",
                            "snapshot_hash": "9e3b1d4c7a2f6e08b5c1d9a3e7f20461",
                            "model_version": None,
                            "created_at": "2026-11-15T20:30:00Z",
                            "summary": {"people": 0, "events": 0, "feedback": 0},
                        }
                    ],
                    "data_volume": {
                        "users": 3,
                        "consented_users": 1,
                        "events": 3,
                        "predictions": 4,
                        "feedback": 1,
                        "reactions": 1,
                    },
                    "reactions": {"up": 1},
                }
            ),
        ),
        # ---- admin
        "admin_get_learning_flag": OpExamples(200, _same(flag_off)),
        "admin_set_learning_flag": OpExamples(200, _same(flag_off), request=_same({"live": False})),
        "admin_list_models": OpExamples(
            200,
            _same(
                {
                    "items": [_model(), _model("retired", MODEL_ID)],
                    **PAGE,
                }
            ),
        ),
        "admin_promote_model": OpExamples(
            200, _same(_model("live", MODEL_ID) | {"promotable": True})
        ),
        "admin_retire_model": OpExamples(200, _same(_model("retired", MODEL_ID))),
        "admin_get_learning_report": OpExamples(200, {lang: _report(lang) for lang in LANGS}),
        "admin_list_review_queue": OpExamples(200, _same({"items": [review], **PAGE})),
        "admin_decide_review_item": OpExamples(
            200,
            _same({**review, "status": "rejected"}),
            request=_same(
                {
                    "decision": "rejected",
                    "note": "Not a classical combination",
                }  # i18n: ignore (example)
            ),
        ),
    }


__all__ = ["EVENT_ID", "learning_examples"]
