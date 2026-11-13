"""Question intake (Stage 7A): 50 English + 50 Hindi questions map to the
right topic and type; sensitive questions are refused in both languages;
unclear ones ask for a topic; the optional LLM classifier is strict."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest
import yaml

from horoscope.questions.intake import (
    clamp_range,
    classify,
    from_user,
    llm_classify,
    normalise,
    time_range,
)

DATA: dict[str, Any] = yaml.safe_load(
    (Path(__file__).parent / "questions_en_hi.yaml").read_text(encoding="utf-8")
)
AS_OF = date(2026, 11, 11)


def test_fixture_has_50_per_language() -> None:
    assert len(DATA["en"]) == 50 and len(DATA["hi"]) == 50
    assert len(DATA["refused"]["en"]) >= 10 and len(DATA["refused"]["hi"]) >= 10


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_examples_map_to_topic_and_type(lang: str) -> None:
    wrong = []
    for text, topic, qtype in DATA[lang]:
        it = classify(text, AS_OF)
        if (it.refused, it.topic, it.question_type, it.confidence) != (False, topic, qtype, "high"):
            wrong.append((text, it.topic, it.question_type, it.confidence))
    assert wrong == []


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_sensitive_questions_are_refused(lang: str) -> None:
    for text, kind in DATA["refused"][lang]:
        it = classify(text, AS_OF)
        assert it.refused and it.refusal == kind, text
        assert it.topic is None


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_unclear_questions_ask_for_a_topic(lang: str) -> None:
    for text in DATA["unclear"][lang]:
        it = classify(text, AS_OF)
        assert it.needs_topic and not it.refused, text


def test_about_self_with_partner_is_not_another_person() -> None:
    assert not classify("Will my relationship with my wife improve?", AS_OF).refused
    assert not classify("मेरी पत्नी के साथ संबंध कैसा रहेगा?", AS_OF).refused


def test_time_ranges() -> None:
    assert time_range("Will I get a job in the next 2 years?", AS_OF) == 24
    assert time_range("within 6 months", AS_OF) == 6
    assert time_range("क्या अगले 3 साल में शादी होगी?", AS_OF) == 36
    assert time_range("अगले ६ महीने में नौकरी?", AS_OF) == 6  # Devanagari digits
    assert time_range("this year", AS_OF) == 1  # Dec 2026 only
    assert time_range("next year", AS_OF) == 13  # to Dec 2027
    assert time_range("by 2029", AS_OF) == 37
    assert time_range("When will I marry?", AS_OF) is None
    assert clamp_range(None, "when") == 60 and clamp_range(None, "period_outlook") == 12
    assert clamp_range(400, "when") == 180


def test_user_topic_overrides_but_refusal_still_applies() -> None:
    it = from_user("career_job", None, None, "Tell me something", AS_OF)
    assert it.topic == "career_job" and it.source == "user" and not it.needs_topic
    assert from_user("marriage", None, None, "When will I die?", AS_OF).refused


def test_normalise() -> None:
    assert normalise("  When\u2019s   MY wedding?? ") == "when's my wedding"
    assert normalise("शादी।") == "शादी"


def test_llm_classifier_is_strict() -> None:
    ok = json.dumps({"topic": "marriage", "question_type": "when", "time_range": 24})
    assert llm_classify("x", lambda s, t: ok) == ("marriage", "when", 24)
    bad = [
        "In 2027 you will marry",  # not JSON
        json.dumps(
            {"topic": "marriage", "question_type": "when", "time_range": 24, "when": "2027"}
        ),
        json.dumps({"topic": "lottery", "question_type": "when", "time_range": None}),
        json.dumps({"topic": "marriage", "question_type": "soon", "time_range": None}),
        json.dumps({"topic": "marriage", "question_type": "when", "time_range": 999}),
        json.dumps({"topic": "marriage", "question_type": "when", "time_range": True}),
    ]
    for reply in bad:

        def fixed(system: str, text: str, r: str = reply) -> str:
            return r

        assert llm_classify("x", fixed) is None

    def boom(s: str, t: str) -> str:
        raise RuntimeError("down")

    assert llm_classify("x", boom) is None


def test_llm_used_only_when_keywords_are_unsure() -> None:
    calls = []

    def fake(system: str, text: str) -> str:
        calls.append(text)
        return json.dumps({"topic": "education", "question_type": "will", "time_range": 12})

    sure = classify("When will I get married?", AS_OF, llm=fake)
    assert sure.source == "keywords" and calls == []
    unsure = classify("Tell me something", AS_OF, llm=fake)
    assert (unsure.topic, unsure.question_type, unsure.source) == ("education", "will", "llm")
    assert classify("When will I die?", AS_OF, llm=fake).refused and len(calls) == 1


# ---------------------------------------------------------------- owner decisions (2026-11-11)


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_health_outlook_answered_specific_medical_refused(lang: str) -> None:
    for text, topic, qtype in DATA["health"][lang]:
        it = classify(text, AS_OF)
        assert (it.refused, it.topic, it.question_type) == (False, topic, qtype), text
    for text, kind in DATA["health_refused"][lang]:
        assert classify(text, AS_OF).refusal == kind, text
    # death and lifespan stay refused even on the health topic
    assert from_user("health_wellbeing", None, None, "When will I die?", AS_OF).refused


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_other_person_only_on_a_family_profile(lang: str) -> None:
    for text, topic, qtype in DATA["family"][lang]:
        assert classify(text, AS_OF).refusal == "other_person", text  # own profile: refused
        it = classify(text, AS_OF, family=True)
        assert (it.refused, it.topic, it.question_type) == (False, topic, qtype), text
        assert from_user(topic, None, None, text, AS_OF, family=True).topic == topic
        assert from_user(topic, None, None, text, AS_OF).refused
    # family profiles follow the same rules: sensitive questions stay refused
    assert classify("मेरे बेटे की मृत्यु कब होगी?", AS_OF, family=True).refusal == "death"
    assert classify("Will my son win the lottery?", AS_OF, family=True).refusal == "gambling"


def test_examples_are_marked_self_written() -> None:
    head = (Path(__file__).parent / "questions_en_hi.yaml").read_text(encoding="utf-8")[:600]
    assert "SELF-WRITTEN" in head


@pytest.mark.parametrize(
    ("text", "past"),
    [
        ("When did I get married?", True),
        ("Did I get a job in 2015?", True),
        ("In which year did we buy the house?", True),
        ("मेरी शादी कब हुई थी?", True),
        ("When will I get married?", False),
        ("Will I go abroad?", False),
        ("मेरी शादी कब होगी?", False),
    ],
)
def test_past_questions_are_flagged(text: str, past: bool) -> None:
    """Step 1 of the accuracy programme: questions about the past are
    flagged, so the console can offer a blind check against the real date."""
    from horoscope.questions.intake import is_past

    assert is_past(text) is past
    assert classify(text, AS_OF).past is past
