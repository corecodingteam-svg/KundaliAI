"""Timing engine and answers (Stage 7A): topics, significators, windows,
determinism, banned phrases, disclaimer, no certainty."""

from __future__ import annotations

import re
import subprocess
import sys
from datetime import date, time
from pathlib import Path

import pytest

from content.checks import banned_hits, load_banned
from engine.chart import build_chart
from engine.models import BirthInput, Chart
from horoscope.questions.answer import answer
from horoscope.questions.config import TOPICS, load_timing, load_topics
from horoscope.questions.intake import Intake, classify
from horoscope.questions.timing import month_add, time_question
from horoscope.service import versions
from rules.findings import build_findings, default_library
from rules.models import ChartFindings

ROOT = Path(__file__).resolve().parents[2]
AS_OF = date(2026, 11, 10)
QUESTIONS = {
    "en": ["When will I get married?", "Will I get a job in the next 2 years?",
           "How will my business be next year?"],
    "hi": ["मेरी शादी कब होगी?", "क्या अगले 2 साल में नौकरी मिलेगी?", "अगले साल मेरा व्यापार कैसा रहेगा?"],
}  # fmt: skip


@pytest.fixture(scope="module")
def chart() -> Chart:
    return build_chart(
        BirthInput(local_date=date(1995, 6, 15), local_time=time(10, 30),
                   tz_name="Asia/Kolkata", latitude=26.8467, longitude=80.9462)
    )  # fmt: skip


@pytest.fixture(scope="module")
def findings(chart: Chart) -> ChartFindings:
    return build_findings(chart)


def test_topics_complete_and_rules_exist() -> None:
    ts = load_topics()
    assert set(ts.topics) == set(TOPICS)
    ids = {r.spec.id for r in default_library().rules}
    for tp in ts.topics.values():
        for rid in tp.supporting_rules + tp.obstructing_rules:
            assert rid in ids or any(i.startswith(rid + ".") for i in ids), (tp.id, rid)
    assert ts.get("marriage").houses[7] == 1.0 and ts.get("marriage").varga == 9
    assert ts.get("career_job").varga == 10
    assert set(ts.get("career_job").karakas) == {"sun", "saturn", "mercury"}


def test_karaka_modes() -> None:
    m = load_topics().get("marriage")
    assert m.karakas_for("neutral", "male") == ["venus", "jupiter"]
    assert m.karakas_for("traditional", "male") == ["venus"]
    assert m.karakas_for("traditional", "female") == ["jupiter"]
    assert m.karakas_for("traditional", None) == ["venus", "jupiter"]


@pytest.mark.parametrize("topic", TOPICS)
def test_windows_shape(chart: Chart, findings: ChartFindings, topic: str) -> None:
    cfg = load_timing()
    r = time_question(chart, findings, topic, AS_OF, 60)
    assert len(r.months) == 60 and r.months[0].month == date(2026, 12, 1)
    assert 1 <= len(r.windows) <= 3
    used: set[int] = set()
    for w in r.windows:
        assert len(w.months) <= cfg.windows.max_months
        assert not used & set(w.months)
        used |= set(w.months)
        assert w.confidence in ("strong", "moderate", "weak")
        assert 0 <= w.score <= 100
    assert [w.rank for w in r.windows] == list(range(1, len(r.windows) + 1))
    scores = [w.score for w in r.windows]
    assert scores == sorted(scores, reverse=True)
    assert all(0 <= m.score <= 100 for m in r.months)
    # significators: the primary house lord is one, with its role
    primary = load_topics().get(topic).primary_house
    lord = chart.houses[primary - 1].lord.value
    sig = {s.planet: s for s in r.significators}
    assert any(x.kind == "lord" and x.house == primary for x in sig[lord].roles)
    assert r.significators[0].score == 1.0


def test_range_is_clamped(chart: Chart, findings: ChartFindings) -> None:
    assert len(time_question(chart, findings, "marriage", AS_OF, 400).months) == 180


def test_prior_is_never_decisive(chart: Chart, findings: ChartFindings) -> None:
    """Window seeds need evidence beyond the age prior."""
    cfg = load_timing()
    r = time_question(chart, findings, "marriage", AS_OF, 120)
    seeds = [r.months[w.peak] for w in r.windows]
    if any(m.evidence >= cfg.windows.min_evidence for m in r.months):
        assert all(m.evidence >= cfg.windows.min_evidence for m in seeds)
    weights = cfg.factor_weight
    assert weights["prior"] < weights["dasha"] and weights["prior"] < weights["double_transit"]


def _ans(chart: Chart, findings: ChartFindings, text: str, lang: str) -> str:
    return answer(classify(text, AS_OF), chart=chart, findings=findings, as_of=AS_OF, lang=lang,
                  subject="s1", versions=versions(), text=text, working=True).answer.model_dump_json()  # fmt: skip


def test_deterministic_in_process(chart: Chart, findings: ChartFindings) -> None:
    for lang, qs in QUESTIONS.items():
        for q in qs:
            assert _ans(chart, findings, q, lang) == _ans(chart, findings, q, lang)


def test_deterministic_across_processes(chart: Chart, findings: ChartFindings) -> None:
    code = (
        "from datetime import date, time\n"
        "from engine.chart import build_chart\nfrom engine.models import BirthInput\n"
        "from rules.findings import build_findings\nfrom horoscope.service import versions\n"
        "from horoscope.questions.answer import answer\nfrom horoscope.questions.intake import classify\n"
        "c = build_chart(BirthInput(local_date=date(1995,6,15), local_time=time(10,30), "
        "tz_name='Asia/Kolkata', latitude=26.8467, longitude=80.9462))\n"
        "q = 'मेरी शादी कब होगी?'\n"
        "print(answer(classify(q, date(2026,11,10)), chart=c, findings=build_findings(c), "
        "as_of=date(2026,11,10), lang='hi', subject='s1', versions=versions(), text=q, "
        "working=True).answer.model_dump_json())\n"
    )
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True,
                         check=True).stdout.strip()  # fmt: skip
    assert out == _ans(chart, findings, "मेरी शादी कब होगी?", "hi")


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_text_safe_disclaimed_and_never_certain(
    chart: Chart, findings: ChartFindings, lang: str
) -> None:
    lists, _ = load_banned()
    for topic in TOPICS:
        for qtype in ("when", "will", "period_outlook"):
            it = Intake(topic, qtype, None, "high", "user")
            a = answer(it, chart=chart, findings=findings, as_of=AS_OF, lang=lang, subject="s",
                       versions=versions(), working=True).answer  # fmt: skip
            texts = [a.summary, a.likelihood.text if a.likelihood else ""]
            texts += [r.text for w in a.windows for r in w.reasons]
            texts += [d.text for d in a.delaying_factors]
            for t in texts:
                assert t and "{" not in t and "question." not in t, t
                assert banned_hits(t, lang, lists) == [], t
                assert not re.search(r"\d\s*%", t), t  # no percentages
            assert a.disclaimer and a.windows and len(a.prediction_ids) == len(a.windows)
            if lang == "hi":
                assert re.search(r"[ऀ-ॿ]", a.summary)


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_refusal_and_unclear(chart: Chart, findings: ChartFindings, lang: str) -> None:
    lists, _ = load_banned()
    for text in ("When will I die?", "मेरी लॉटरी कब लगेगी?"):
        a = answer(classify(text, AS_OF), chart=chart, findings=findings, as_of=AS_OF, lang=lang,
                   subject="s", versions=versions(), text=text).answer  # fmt: skip
        assert a.refused and a.refusal and a.refusal_key and not a.windows
        assert not a.monthly_scores and not a.prediction_ids and a.disclaimer
        assert banned_hits(a.refusal, lang, lists) == []
    a = answer(classify("Tell me something", AS_OF), chart=chart, findings=findings, as_of=AS_OF,
               lang=lang, subject="s", versions=versions(), text="Tell me something").answer  # fmt: skip
    assert a.intake.needs_topic and len(a.topic_choices) == len(TOPICS) and not a.windows


def test_answer_fields(chart: Chart, findings: ChartFindings) -> None:
    a = answer(classify("When will I get married?", AS_OF), chart=chart, findings=findings,
               as_of=AS_OF, lang="en", subject="s", versions=versions(),
               text="When will I get married?", working=True).answer  # fmt: skip
    assert a.range_start == date(2026, 12, 1) and a.range_end == date(2031, 11, 30)
    assert len(a.monthly_scores) == 60
    ranks = {m.window for m in a.monthly_scores if m.window}
    assert ranks == {w.rank for w in a.windows}
    v = a.versions
    assert v.timing_version == "timing-2" and v.topics_version and v.intake_version == "intake-2"
    assert a.working is not None and a.working.significators and a.working.dasha_periods
    assert {w.rank for w in a.working.windows} == ranks
    # ids differ per subject and window, but are stable
    b = answer(classify("When will I get married?", AS_OF), chart=chart, findings=findings,
               as_of=AS_OF, lang="en", subject="other", versions=versions(),
               text="When will I get married?").answer  # fmt: skip
    assert a.question_id != b.question_id and set(a.prediction_ids).isdisjoint(b.prediction_ids)
    assert month_add(date(2026, 12, 1), 13) == date(2028, 1, 1)


# ---------------------------------------------------------------- owner decisions (2026-11-11)


def test_health_topic_uses_1st_and_6th_houses_only() -> None:
    tp = load_topics().get("health_wellbeing")
    assert tp.houses == {1: 1.0, 6: 0.8} and tp.primary_house == 1
    assert tp.event_types == [] and tp.delay_checks == [] and tp.karakas == []


@pytest.mark.parametrize(
    ("lang", "text"),
    [("en", "How will my health be next year?"), ("hi", "अगले साल मेरा स्वास्थ्य कैसा रहेगा?")],
)
def test_health_outlook_is_gentle_and_points_to_a_doctor(
    chart: Chart, findings: ChartFindings, lang: str, text: str
) -> None:
    from content.i18n import t

    lists, _ = load_banned()
    a = answer(classify(text, AS_OF), chart=chart, findings=findings, as_of=AS_OF, lang=lang,
               subject="s", versions=versions(), text=text).answer  # fmt: skip
    assert a.intake.topic == "health_wellbeing" and not a.refused and a.windows
    assert a.summary.endswith(t("question.health_note", lang)) and a.disclaimer
    assert a.delaying_factors == []
    words = ("disease", "illness", "diagnos", "surgery", "बीमारी", "रोग", "निदान")
    texts = [a.summary] + [r.text for w in a.windows for r in w.reasons]
    for x in texts:
        assert banned_hits(x, lang, lists) == [] and not any(w in x.lower() for w in words), x
    # the doctor note comes with every health answer, whatever its label
    for qtype in ("when", "will", "period_outlook"):
        b = answer(Intake("health_wellbeing", qtype, None, "high", "user"), chart=chart,
                   findings=findings, as_of=AS_OF, lang=lang, subject="s",
                   versions=versions()).answer  # fmt: skip
        assert t("question.health_note", lang) in b.summary


def test_family_answers_are_marked_and_keep_the_disclaimer(
    chart: Chart, findings: ChartFindings
) -> None:
    text = "When will my son get married?"
    a = answer(classify(text, AS_OF, family=True), chart=chart, findings=findings, as_of=AS_OF,
               lang="en", subject="family-1", versions=versions(), text=text,
               family=True).answer  # fmt: skip
    assert a.about == "family" and a.intake.topic == "marriage" and a.windows and a.disclaimer
    own = answer(classify(text, AS_OF), chart=chart, findings=findings, as_of=AS_OF, lang="en",
                 subject="self-1", versions=versions(), text=text).answer  # fmt: skip
    assert (
        own.refused and own.refusal_key == "question.refusal.other_person" and own.about == "self"
    )
