"""Question intake: free text (English or Hindi) → topic, question type and
time range, or a polite refusal (Stage 7A, ADR 0009).

1. **Sensitive / out of scope first**: death, lifespan, medical questions,
   lottery/gambling/betting, harming others, and questions about another
   person (they need their own chart). These return a refusal message key
   and never a prediction.
2. **Keyword and phrase rules** (``config/intake_v1.yaml``), en + hi. Each
   matched keyword adds its weight to its topic. The answer is *confident*
   when the best topic reaches ``min_score`` and leads the next by
   ``min_margin``; otherwise ``needs_topic`` is set and the caller asks the
   user to pick a topic from a list.
3. **Optional LLM classifier** (``KUNDALI_QUESTION_LLM``, default off), used
   only when the keyword rules are not confident. It may return only JSON
   ``{topic, question_type, time_range}`` with values from the fixed lists;
   anything else is discarded. It never produces timings: the time range is
   only the span the user asked about, which the timing engine then scores.

Pure and deterministic apart from the optional LLM call.
"""

from __future__ import annotations

import calendar
import json
import logging
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml

from content.text import nfc
from horoscope.questions.config import CONFIG_DIR, QUESTION_TYPES, TOPICS, load_timing

logger = logging.getLogger(__name__)

DEFAULT_INTAKE = CONFIG_DIR / "intake_v1.yaml"
GENERAL = "general_period_outlook"
REFUSAL_KINDS = ("death", "lifespan", "medical", "gambling", "harm", "other_person")
Source = Literal["keywords", "llm", "user"]
Complete = Callable[[str, str], str]  # (system, text) -> reply


@dataclass(frozen=True)
class Intake:
    """What a question asks."""

    topic: str | None
    question_type: str
    time_range_months: int | None
    confidence: Literal["high", "low"]
    source: Source
    refused: bool = False
    refusal: str | None = None  # one of REFUSAL_KINDS
    past: bool = False  # asks about something that already happened (validation)
    matched: tuple[str, ...] = ()
    scores: dict[str, float] = field(default_factory=dict)

    @property
    def needs_topic(self) -> bool:
        return not self.refused and (self.topic is None or self.confidence == "low")


@dataclass(frozen=True)
class _Rules:
    version: str
    min_score: float
    min_margin: float
    topics: dict[str, dict[str, dict[str, float]]]
    types: dict[str, dict[str, list[str]]]
    default_type: dict[str, str]
    time_ranges: list[tuple[re.Pattern[str], str]]
    sensitive: dict[str, dict[str, list[str]]]
    other_person: dict[str, re.Pattern[str]]
    other_exempt: dict[str, re.Pattern[str]]
    past: dict[str, list[str]] = field(default_factory=dict)


@lru_cache(maxsize=2)
def load_rules(path: str | None = None) -> _Rules:
    data: dict[str, Any] = yaml.safe_load(Path(path or DEFAULT_INTAKE).read_text(encoding="utf-8"))
    topics = {
        t: {lang: {normalise(k): float(v) for k, v in kw.items()} for lang, kw in langs.items()}
        for t, langs in data["topics"].items()
    }
    unknown = sorted(set(topics) - set(TOPICS))
    if unknown or set(data["types"]) - set(QUESTION_TYPES):
        raise ValueError(f"intake config: unknown topics/types {unknown}")
    op = data["other_person"]
    return _Rules(
        version=str(data["version"]),
        min_score=float(data["min_score"]),
        min_margin=float(data["min_margin"]),
        topics=topics,
        types={
            k: {lang: [normalise(p) for p in ps] for lang, ps in v.items()}
            for k, v in data["types"].items()
        },
        default_type=dict(data["default_type"]),
        time_ranges=[(re.compile(r["pattern"]), r["unit"]) for r in data["time_ranges"]],
        sensitive={
            k: {lang: [normalise(p) for p in ps] for lang, ps in v.items()}
            for k, v in data["sensitive"].items()
        },
        other_person={lang: re.compile(op[lang]) for lang in ("en", "hi")},
        other_exempt={lang: re.compile(p) for lang, p in op.get("exempt", {}).items()},
        past={
            lang: [normalise(p) for p in ps] for lang, ps in data.get("past_markers", {}).items()
        },
    )


def intake_version() -> str:
    return load_rules().version


# ---------------------------------------------------------------- text


_PUNCT = re.compile('[?!.,;:"\u201c\u201d\u2018()\\[\\]{}\u0964\u0965|/\\\\-]+')


def normalise(text: str) -> str:
    """NFC, lower case, native digits → 0-9, punctuation → space, single spaces."""
    s = nfc(text).lower().replace("\u2019", "'")
    s = "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in s)
    s = _PUNCT.sub(" ", s.replace("‍", "").replace("‌", ""))
    return " ".join(s.split())


def _has(text: str, phrase: str) -> bool:
    """Whole-word match for Latin phrases, substring for other scripts."""
    if phrase.isascii():
        return re.search(rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])", text) is not None
    return phrase in text


# ---------------------------------------------------------------- pieces


def refusal_kind(text: str, rules: _Rules | None = None, *, family: bool = False) -> str | None:
    """The sensitive category a question falls in, if any. ``family``: the
    question is asked on one of the user's own saved family profiles, so
    asking about that person ("my son's marriage") is allowed."""
    r = rules or load_rules()
    norm = normalise(text)
    for kind, langs in r.sensitive.items():
        if any(_has(norm, p) for ps in langs.values() for p in ps):
            return kind
    if family:
        return None
    spaced = f" {norm} "
    for lang, pat in r.other_person.items():
        if pat.search(spaced):
            exempt = r.other_exempt.get(lang)
            if exempt is None or not exempt.search(spaced):
                return "other_person"
    return None


def topic_scores(text: str, rules: _Rules | None = None) -> tuple[dict[str, float], list[str]]:
    r = rules or load_rules()
    norm = normalise(text)
    scores: dict[str, float] = {}
    matched: list[str] = []
    for topic, langs in r.topics.items():
        for kw in langs.values():
            for phrase, w in kw.items():
                if _has(norm, phrase):
                    scores[topic] = scores.get(topic, 0.0) + w
                    matched.append(phrase)
    return scores, sorted(set(matched))


def question_type(text: str, topic: str | None, rules: _Rules | None = None) -> str:
    r = rules or load_rules()
    norm = normalise(text)
    for qtype in ("when", "period_outlook", "will"):
        if any(_has(norm, p) for ps in r.types[qtype].values() for p in ps):
            return qtype
    return r.default_type.get(topic or "", r.default_type["_other"])


def _months_until_end_of(year: int, as_of: date) -> int:
    return max(1, (year - as_of.year) * 12 + (12 - as_of.month))


def time_range(text: str, as_of: date, rules: _Rules | None = None) -> int | None:
    """Months (from the month after ``as_of``) the question asks about."""
    r = rules or load_rules()
    norm = normalise(text)
    for pat, unit in r.time_ranges:
        m = pat.search(norm)
        if not m:
            continue
        num = next((g for g in m.groups() if g), None)
        if unit == "years" and num:
            return int(num) * 12
        if unit == "months" and num:
            return int(num)
        if unit == "this_year":
            return _months_until_end_of(as_of.year, as_of)
        if unit == "next_year":
            return _months_until_end_of(as_of.year + 1, as_of)
        if unit == "year_number" and num and int(num) >= as_of.year:
            return _months_until_end_of(int(num), as_of)
    return None


def clamp_range(months: int | None, qtype: str) -> int:
    cfg = load_timing()
    default = cfg.range_months["outlook_default" if qtype == "period_outlook" else "default"]
    return max(1, min(months or default, cfg.range_months["max"]))


# ---------------------------------------------------------------- classify


def classify(
    text: str,
    as_of: date,
    *,
    llm: Complete | None = None,
    rules: _Rules | None = None,
    family: bool = False,
) -> Intake:
    """Classify a free-text question (any of en/hi; mixed is fine).
    ``family``: asked on a saved family profile (see refusal_kind)."""
    r = rules or load_rules()
    past = is_past(text, r)
    kind = refusal_kind(text, r, family=family)
    if kind is not None:
        return Intake(None, "when", None, "high", "keywords", refused=True, refusal=kind, past=past)
    scores, matched = topic_scores(text, r)
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], TOPICS.index(kv[0])))
    # The general outlook is a fallback: its cues ("next year", "future")
    # also appear in specific questions ("How will my career be next year?").
    specific = [kv for kv in ranked if kv[0] != GENERAL]
    if specific and specific[0][1] >= r.min_score:
        ranked = specific
    best, best_score = ranked[0] if ranked else (None, 0.0)
    second = ranked[1][1] if len(ranked) > 1 else 0.0
    confident = (
        best is not None and best_score >= r.min_score and best_score - second >= r.min_margin
    )
    qtype = question_type(text, best, r)
    if qtype == "period_outlook" and best in (None, GENERAL) and not specific:
        best, confident = GENERAL, True  # "How will the next year be for me?"
    months = time_range(text, as_of, r)
    if not confident and llm is not None:
        guess = llm_classify(text, llm)
        if guess is not None:
            topic, qt, rng = guess
            return Intake(
                topic, qt, rng if rng is not None else months, "high", "llm",
                matched=tuple(matched), scores=scores, past=past,
            )  # fmt: skip
    return Intake(
        best,
        qtype,
        months,
        "high" if confident else "low",
        "keywords",
        matched=tuple(matched),
        scores={k: round(v, 3) for k, v in sorted(scores.items())},
        past=past,
    )


def from_user(
    topic: str,
    qtype: str | None,
    months: int | None,
    text: str | None,
    as_of: date,
    *,
    family: bool = False,
) -> Intake:
    """The user picked the topic (and maybe the type/range) from the list.
    Free text, if any, still goes through the refusal check."""
    past = is_past(text)
    if text:
        kind = refusal_kind(text, family=family)
        if kind is not None:
            return Intake(None, "when", None, "high", "user", refused=True, refusal=kind, past=past)
    qt = qtype or (question_type(text, topic) if text else None)
    if qt is None:
        r = load_rules()
        qt = r.default_type.get(topic, r.default_type["_other"])
    rng = months if months is not None else (time_range(text, as_of) if text else None)
    return Intake(topic, qt, rng, "high", "user", past=past)


def is_past(text: str | None, rules: _Rules | None = None) -> bool:
    """Whether the question asks about something that already happened
    ("When did I get married?", "मेरी शादी कब हुई थी?")."""
    if not text:
        return False
    r = rules or load_rules()
    norm = normalise(text)
    raw = nfc(text).lower()
    for phrases in r.past.values():
        for p in phrases:
            if _has(norm, p) or (not p.isascii() and p in raw):
                return True
    return False


# ---------------------------------------------------------------- optional LLM


LLM_SYSTEM = (  # i18n: ignore (LLM instruction, never shown)
    "Classify a user's astrology question. Reply with JSON only, exactly "
    '{"topic": T, "question_type": Q, "time_range": N} where T is one of '
    + ", ".join(TOPICS)
    + ' or null, Q is one of "when", "will", "period_outlook", and N is the number '
    "of months the user asks about (integer) or null. Do not answer the question, "
    "do not predict anything and add no other keys or text."
)


def llm_classify(text: str, complete: Complete) -> tuple[str, str, int | None] | None:
    """Ask the LLM; accept only a strict JSON object with allowed values."""
    try:
        reply = complete(LLM_SYSTEM, text[:500]).strip()
        data = json.loads(reply)
    except Exception as exc:
        logger.warning("question classifier LLM failed: %s", type(exc).__name__)
        return None
    if not isinstance(data, dict) or set(data) != {"topic", "question_type", "time_range"}:
        return None
    topic, qt, rng = data["topic"], data["question_type"], data["time_range"]
    if topic not in TOPICS or qt not in QUESTION_TYPES:
        return None
    if rng is not None and (
        not isinstance(rng, int) or isinstance(rng, bool) or not 1 <= rng <= 180
    ):
        return None
    return str(topic), str(qt), rng


def default_llm(enabled: bool, model: str) -> Complete | None:
    """The Claude-backed classifier when the flag is on, else None."""
    if not enabled:
        return None
    from horoscope.llm import anthropic_complete

    return anthropic_complete(model)


def month_end(d: date) -> date:
    return d.replace(day=calendar.monthrange(d.year, d.month)[1])
