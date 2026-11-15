"""English and Hindi examples for the data-collection operations
(accuracy programme, Step 2). The blind-check result reuses the computed
validation example (api.examples_questions); everything else is an
illustration with fixed ids."""

from __future__ import annotations

from typing import Any

from api.examples import (
    GENERATED_AT,
    PROFILE_ID,
    SAMPLE_BIRTH,
    SAMPLE_BIRTH_HI,
    TEST_PROFILE_ID,
    OpExamples,
    _event,
    _json,
)
from api.i18n import t

LANGS = ("en", "hi")
INVITE_ID = "3c4d5e6f-7a8b-4c9d-8e0f-1a2b3c4d5e6f"
TESTER = "tester"
EXPIRES = "2026-11-30T09:00:00Z"
URL = "https://staging.example.invalid/p/q2Vd8nW0bX3rL5tY7uZ9aC1eG4iK6mO8"


def _birth(lang: str) -> dict[str, Any]:
    return dict(_json(SAMPLE_BIRTH_HI if lang == "hi" else SAMPLE_BIRTH))


def _invite(lang: str, *, url: str | None = None, status: str = "open") -> dict[str, Any]:
    return {
        "id": INVITE_ID,
        "label": "चचेरी बहन आर" if lang == "hi" else "Cousin R",  # i18n: ignore (example)
        "source": "friends_family",
        "language": lang,
        "status": status,
        "created_at": GENERATED_AT,
        "expires_at": EXPIRES,
        "used_at": None,
        "test_profile_id": None,
        "url": url,
    }


def collect_examples() -> dict[str, OpExamples]:
    """operationId -> examples."""
    from api.examples_questions import validation_example

    val = validation_example()
    person_in = {
        lang: {
            "tester": TESTER,
            "label": "P0001",
            "birth": _birth(lang),
            "gender": "female",
            "birth_time_source": "birth_certificate",
            "source": "friends_family",
            "training_consent": True,
            "events": [
                {"type": "marriage", "date": "2016-02-14", "date_precision": "day"},
                {"type": "divorce", "date": "2021-06-01", "date_precision": "month"},
            ],
            "years_before": 2,
        }
        for lang in LANGS
    }
    person_out = {
        lang: {
            "test_profile_id": TEST_PROFILE_ID,
            "profile_id": PROFILE_ID,
            "created": True,
            "events_added": 2,
            "events_existing": 0,
            "group": "documented",
            "checks": [val[lang]],
            "not_checked": [{"type": "divorce", "date": "2021-06-01", "reason": "not_timeable"}],
        }
        for lang in LANGS
    }
    sheet = (  # i18n: ignore (sample CSV data, column names are a file format)
        "person_ref,date_of_birth,time_of_birth,place,lat,lng,tz,time_accuracy,rodden_rating,"
        "gender,event_type,event_date,event_date_precision,consent_training,source\n"
        "P0001,1988-03-14,06:42,Lucknow,,,,birth_certificate,AA,female,marriage,2014-11-23,day,"
        "yes,friends_family\n"
        "P0002,1975-09-30,22:15,Nowhereville,,,,family_memory,B,male,job_change,2003-05,month,"
        "yes,beta_user\n"
    )
    import_out = {
        lang: {
            "rows": 2,
            "people": 1,
            "errors": [
                {"row": 3, "column": "place", "code": "place_not_found",
                 "message": t("import_error.place_not_found", lang)}  # fmt: skip
            ],
            "warnings": [],
            "imported": False,
            "summary": None,
        }
        for lang in LANGS
    }
    submission = {
        lang: {
            "items": [
                {
                    "test_profile_id": TEST_PROFILE_ID,
                    "profile_id": PROFILE_ID,
                    "label": _invite(lang)["label"],
                    "source": "friends_family",
                    "submitted_at": GENERATED_AT,
                    "birth": _birth(lang),
                    "gender": "female",
                    "birth_time_source": "birth_certificate",
                    "group": "documented",
                    "events": [{**_event(lang), "source": "user", "verified": False}],
                }
            ]
        }
        for lang in LANGS
    }
    progress = {
        lang: {
            "target_people": 100,
            "people": 42,
            "people_consented": 40,
            "pending_review": 3,
            "by_source": {"friends_family": 25, "astrologer_case": 12, "beta_user": 5},
            "by_group": {"documented": 18, "family_memory": 19, "not_measured": 5},
            "events": 151,
            "events_verified": 151,
            "topics": [
                {"topic": tid, "name": t(f"question.topic.{tid}", lang), "focus": True,
                 "events": n, "people": p}  # fmt: skip
                for tid, n, p in (("marriage", 38, 36), ("career_job", 61, 39),
                                  ("childbirth", 22, 15))  # fmt: skip
            ],
            "invites": {"open": 6, "used": 9, "expired": 1, "revoked": 0},
        }
        for lang in LANGS
    }
    return {
        "add_console_person": OpExamples(201, person_out, request=person_in),
        "import_console_sheet": OpExamples(
            200,
            import_out,
            request={lang: {"tester": TESTER, "csv": sheet, "dry_run": True} for lang in LANGS},
        ),
        "create_console_invite": OpExamples(
            201,
            {lang: _invite(lang, url=URL) for lang in LANGS},
            request={
                lang: {"tester": TESTER, "label": _invite(lang)["label"],
                       "source": "friends_family", "language": lang, "days_valid": 14}  # fmt: skip
                for lang in LANGS
            },
        ),
        "list_console_invites": OpExamples(
            200, {lang: {"items": [_invite(lang)]} for lang in LANGS}
        ),
        "revoke_console_invite": OpExamples(204, None),
        "list_console_submissions": OpExamples(200, submission),
        "approve_console_submission": OpExamples(
            200,
            {lang: {**person_out[lang], "created": False, "events_added": 0, "events_existing": 2}
             for lang in LANGS},  # fmt: skip
            request={lang: {"tester": TESTER, "years_before": 2} for lang in LANGS},
        ),
        "reject_console_submission": OpExamples(204, None),
        "get_console_collection_progress": OpExamples(200, progress),
    }
