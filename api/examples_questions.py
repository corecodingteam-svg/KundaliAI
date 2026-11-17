"""English and Hindi examples for the Stage 7A operations (questions,
question history, console questions, backtests).

Answers are computed by the engine for the sample birth (api.examples) as of
2026-11-10, with classical weights; the backtest summary is an illustration
with fixed numbers (a real run needs stored events).
"""

from __future__ import annotations

from datetime import date
from functools import lru_cache
from typing import Any

from api.examples import (
    GENERATED_AT,
    PROFILE_ID,
    SAMPLE_BIRTH,
    SAMPLE_BIRTH_HI,
    OpExamples,
    _json,
)
from horoscope.questions.config import load_timing

LANGS = ("en", "hi")
AS_OF = date(2026, 11, 10)
RUN_ID = "5e6f7a8b-9c0d-4e1f-a2b3-c4d5e6f70819"
TEXT = {"en": "When will I get married?", "hi": "मेरी शादी कब होगी?"}  # i18n: ignore (example)
PAGE = {"next_cursor": None}


@lru_cache(maxsize=1)
def _answers() -> dict[str, dict[str, Any]]:
    from api.deps import horoscope_versions
    from api.services import chart_or_error
    from engine.models import ChartSettings
    from horoscope.questions.answer import answer
    from horoscope.questions.intake import classify
    from horoscope.service import birth_subject
    from learning.live import CLASSICAL_STATE, STATE_CACHE
    from rules.findings import build_findings

    out: dict[str, dict[str, Any]] = {"preview": {}, "stored": {}, "refused": {}, "unclear": {}}
    with STATE_CACHE.forced(CLASSICAL_STATE):
        chart = chart_or_error(SAMPLE_BIRTH, ChartSettings(), "birth")
        findings = build_findings(chart)
        v = horoscope_versions()
        for lang in LANGS:
            args = {"chart": chart, "findings": findings, "as_of": AS_OF, "lang": lang,
                    "versions": v}  # fmt: skip
            text = TEXT[lang]
            prev = answer(classify(text, AS_OF), subject=birth_subject(chart), text=text,
                          working=True, **args)  # fmt: skip
            out["preview"][lang] = _trim(_json(prev.answer))
            stored = answer(classify(text, AS_OF), subject=PROFILE_ID, text=text, **args)
            out["stored"][lang] = _trim(_json(stored.answer))
            no = {"en": "When will I win the lottery?", "hi": "मेरी लॉटरी कब लगेगी?"}[
                lang
            ]  # i18n: ignore (example)
            out["refused"][lang] = _json(
                answer(classify(no, AS_OF), subject=PROFILE_ID, text=no, **args).answer
            )
            vague = {"en": "What should I do now?", "hi": "मुझे अब क्या करना चाहिए?"}[
                lang
            ]  # i18n: ignore (example)
            out["unclear"][lang] = _json(
                answer(classify(vague, AS_OF), subject=PROFILE_ID, text=vague, **args).answer
            )
    return out


def _trim(a: dict[str, Any]) -> dict[str, Any]:
    """Shorter lists keep the spec small (real responses carry all of them)."""
    a = {**a, "monthly_scores": a["monthly_scores"][:12]}
    w = a.get("working")
    if w:
        a["working"] = {
            **w,
            "dasha_periods": w["dasha_periods"][:4],
            "double_transit_months": w["double_transit_months"][:6],
            "windows": [{**x, "months": x["months"][:1]} for x in w["windows"]],
        }
    return a


def _stored_item(lang: str) -> dict[str, Any]:
    a = _answers()["stored"][lang]
    return {"question_id": a["question_id"], "created_at": GENERATED_AT, "answer": a}


def _group(n: int, hit3: float, lo: float, hi: float, rnd: float, age: float) -> dict[str, Any]:
    return {
        "n": n, "hit3": hit3, "hit3_ci": [lo, hi], "hit1": round(hit3 / 2.5, 4),
        "median_distance": 4.0, "median_distance_ci": [2.0, 7.0], "median_rank": 21.0,
        "random_hit3": rnd, "random_median_distance": 14.5, "age_hit3": age,
        "age_median_distance": 11.0, "lift_random": round(hit3 - rnd, 4),
        "lift_random_ci": [round(lo - rnd, 4), round(hi - rnd, 4)],
        "lift_age": round(hit3 - age, 4), "lift_age_ci": [round(lo - age, 4), round(hi - age, 4)],
        "better_than_baselines": False, "reliable": n >= 30,
    }  # fmt: skip


def _run(detail: bool) -> dict[str, Any]:
    g = _group(12, 0.25, 0.0891, 0.5323, 0.1042, 0.1667)
    run: dict[str, Any] = {
        "id": RUN_ID,
        "created_at": GENERATED_AT,
        "run_by": "console",
        "params": {"years_before": 5, "topic": None, "include_undocumented_times": False},
        "skipped": {"before_birth": 1, "not_eligible:time_accuracy_too_low": 3},
        "versions": {"engine_version": "0.4.0", "model_version": "none",
                     "ruleset_version": "1.1.0", "timing_version": load_timing().version,
                     "topics_version": "1.0.0"},  # fmt: skip
        "summary": {
            "overall": g,
            "by_topic": {"marriage": _group(7, 0.2857, 0.0822, 0.6411, 0.1012, 0.1429),
                         "career_job": _group(5, 0.2, 0.0362, 0.6245, 0.1083, 0.2)},  # fmt: skip
            "by_version": {"0.4.0/timing-1/1.0.0/none": g},
            "min_reliable": 30,
        },
        "cases": [],
    }
    if detail:
        run["cases"] = [
            {
                "profile_id": PROFILE_ID, "topic": "marriage", "event_type": "marriage",
                "event_month": "2016-02-01", "as_of": "2010-12-01", "years_before": 5,
                "rank": 9, "range_months": 120, "in_top1": False, "in_top3": True,
                "distance": 0, "window_months": 13, "random_hit": 0.1083, "age_hit": False,
            }  # fmt: skip
        ]
    return run


PAST_TEXT = {
    "en": "When did I get married?",
    "hi": "मेरी शादी कब हुई थी?",
}  # i18n: ignore (example)
PAST_EVENT = date(2016, 2, 14)
EVENT_ID = "b4c5d6e7-f809-4a1b-9c2d-3e4f5a6b7c8d"


@lru_cache(maxsize=1)
def _validations() -> dict[str, dict[str, Any]]:
    """A computed blind check: marriage on 14 Feb 2016, predicted as of 2
    years before from the sample birth only."""
    from api.deps import horoscope_versions
    from api.question_services import _matched_window
    from api.services import chart_or_error
    from engine.models import ChartSettings
    from horoscope.questions import backtest as bt
    from horoscope.questions.answer import answer
    from horoscope.questions.intake import from_user
    from learning.live import CLASSICAL_STATE, STATE_CACHE
    from rules.findings import build_findings

    out: dict[str, dict[str, Any]] = {}
    with STATE_CACHE.forced(CLASSICAL_STATE):
        chart = chart_or_error(SAMPLE_BIRTH, ChartSettings(), "birth")
        findings = build_findings(chart)
        v = horoscope_versions()
        versions = {"engine_version": v.engine_version, "model_version": v.model_version}
        row = bt.run_case(bt.Case(EVENT_ID, chart, findings, "marriage", PAST_EVENT, "female"),
                          2, versions=versions)  # fmt: skip
        assert row is not None  # noqa: S101 (example data)
        for lang in LANGS:
            intake = from_user("marriage", "when", row.range_months, PAST_TEXT[lang], row.as_of)
            res = answer(intake, chart=chart, findings=findings, as_of=row.as_of, lang=lang,
                         subject=PROFILE_ID, versions=v, text=PAST_TEXT[lang],
                         gender="female")  # fmt: skip
            result = {
                "topic": row.topic, "event_type": "marriage",
                "event_month": row.event_month.isoformat(), "as_of": row.as_of.isoformat(),
                "years_before": 2, "range_months": row.range_months, "rank": row.rank,
                "in_top1": row.in_top1, "in_top3": row.in_top3,
                "matched_window": _matched_window(row, res), "distance": row.distance,
                "window_months": row.window_months, "random_hit": row.random_hit,
                "age_hit": row.age_hit, "group": "documented",
            }  # fmt: skip
            out[lang] = {
                "answer": _trim(_json(res.answer)),
                "result": result,
                "event": {
                    "id": EVENT_ID, "profile_id": PROFILE_ID, "type": "marriage",
                    "date": "2016-02-01", "date_precision": "month", "note": None,
                    "source": "user", "verified": False, "created_at": GENERATED_AT,
                },  # fmt: skip
                "run_id": RUN_ID,
            }
    return out


def question_examples() -> dict[str, OpExamples]:
    a = _answers()
    val = _validations()
    preview_req = {
        lang: {
            "birth": _json(SAMPLE_BIRTH if lang == "en" else SAMPLE_BIRTH_HI),
            "question": {"text": TEXT[lang]},
            "as_of": AS_OF.isoformat(),
            "working": True,
        }
        for lang in LANGS
    }
    ask_req = {lang: {"text": TEXT[lang]} for lang in LANGS}
    return {
        "preview_question": OpExamples(200, a["preview"], request=preview_req),
        "ask_question": OpExamples(201, a["stored"], request=ask_req),
        "list_questions": OpExamples(
            200, {lang: {"items": [_stored_item(lang)], **PAGE} for lang in LANGS}
        ),
        "ask_console_question": OpExamples(
            201,
            a["stored"],
            request={lang: {"text": TEXT[lang], "as_of": AS_OF.isoformat()} for lang in LANGS},
        ),
        "list_console_questions": OpExamples(
            200, {lang: {"items": [_stored_item(lang)], **PAGE} for lang in LANGS}
        ),
        "run_console_backtest": OpExamples(
            201,
            {lang: _run(True) for lang in LANGS},
            request={lang: {"years_before": 5, "topic": None} for lang in LANGS},
        ),
        "list_console_backtests": OpExamples(
            200, {lang: {"items": [_run(False)]} for lang in LANGS}
        ),
        "get_console_backtest": OpExamples(200, {lang: _run(True) for lang in LANGS}),
        "validate_console_past_event": OpExamples(
            201,
            val,
            request={
                lang: {"event_type": "marriage", "event_date": "2016-02-01",
                       "date_precision": "month", "years_before": 2, "text": PAST_TEXT[lang],
                       "birth_time_source": "birth_certificate"}  # fmt: skip
                for lang in LANGS
            },
        ),
        "list_console_validations": OpExamples(
            200,
            {
                lang: {"items": [val[lang]["result"]], "top3_hits": int(val[lang]["result"]["in_top3"]),
                       "total": 1}  # fmt: skip
                for lang in LANGS
            },
        ),
    }


def refused_example(lang: str) -> dict[str, Any]:
    return _answers()["refused"][lang]


def unclear_example(lang: str) -> dict[str, Any]:
    return _answers()["unclear"][lang]


def stored_item(lang: str) -> dict[str, Any]:
    return _stored_item(lang)


def validation_example() -> dict[str, dict[str, Any]]:
    """The computed blind-check result, per language (data collection)."""
    return {lang: dict(_validations()[lang]["result"]) for lang in LANGS}
