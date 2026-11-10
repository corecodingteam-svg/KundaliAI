"""Stage 6 horoscopes: periods, scoring, builder, determinism, safety,
performance, Varshphal, caching."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from content.checks import banned_hits, load_banned
from engine.models import Planet
from engine.varshphal import annual_chart, muntha_sign, solar_return, varsha_containing
from horoscope.config import load_config
from horoscope.models import Horoscope
from horoscope.periods import PERIODS, next_period, period_for
from horoscope.scoring import Subject, score_period
from horoscope.service import (
    HoroscopeCache,
    birth_subject,
    cached_personal,
    generic_horoscope,
    personal_horoscope,
    personal_period,
    versions,
)
from rules.findings import build_findings
from rules.models import LIFE_AREAS
from tests.rules.helpers import BASE

ROOT = Path(__file__).resolve().parents[2]
ON = date(2026, 11, 21)  # a Saturday


# ---------------------------------------------------------------- periods


def test_periods() -> None:
    assert period_for("daily", ON).days == 1
    w = period_for("weekly", ON)
    assert (w.start, w.end) == (date(2026, 11, 15), date(2026, 11, 21))
    assert w.start.weekday() == 6  # Sunday
    m = period_for("monthly", date(2026, 2, 10))
    assert (m.start, m.end) == (date(2026, 2, 1), date(2026, 2, 28))
    q = period_for("quarterly", date(2026, 11, 21))
    assert (q.start, q.end) == (date(2026, 10, 1), date(2026, 12, 31))
    assert period_for("yearly", ON).days == 365
    assert next_period("weekly", ON).start == date(2026, 11, 22)
    assert next_period("quarterly", date(2026, 12, 25)).start == date(2027, 1, 1)
    assert next_period("daily", ON).start == date(2026, 11, 22)


# ---------------------------------------------------------------- engine: Varshphal


def test_solar_return_matches_natal_sun() -> None:
    sr = solar_return(BASE, 2026)
    annual = annual_chart(BASE, sr)
    natal = BASE.planet(Planet.SUN).longitude
    assert abs(annual.planet(Planet.SUN).longitude - natal) < 1e-4
    assert abs((sr.date() - date(2026, 5, 15)).days) <= 1
    start, nxt, years = varsha_containing(BASE, date(2026, 11, 21))
    assert start < datetime(2026, 11, 21, tzinfo=UTC) < nxt and years == 36
    assert muntha_sign(BASE, 12) == BASE.lagna.sign  # one full cycle
    p = personal_period("yearly", ON, BASE)
    assert p.start == start.date() and p.days in (365, 366)


# ---------------------------------------------------------------- scoring


@pytest.mark.parametrize("kind", PERIODS)
def test_scores_in_range_and_explained(kind: str) -> None:
    f = build_findings(BASE)
    ps = score_period(Subject.personal(BASE, f), personal_period(kind, ON, BASE))  # type: ignore[arg-type]
    assert set(ps.areas) == set(LIFE_AREAS)
    for a in ps.areas.values():
        assert 0 <= a.score <= 100
        assert a.contributions  # every score is explained by factor ids
    assert 0 <= ps.overall <= 100
    families = {k.split(".")[0] for a in ps.areas.values() for k in a.contributions}
    assert {"gochar", "gochar_lagna", "bindus", "dasha"} <= families
    if kind == "yearly":
        assert ps.varshphal is not None and "varshphal" in families
    if kind != "daily":
        assert ps.key_days and all(ps.period.contains(k.on) for k in ps.key_days)


def test_generic_uses_transits_only() -> None:
    ps = score_period(Subject.generic(5), period_for("monthly", ON))
    families = {k.split(".")[0] for a in ps.areas.values() for k in a.contributions}
    assert families <= {"gochar", "event"}
    assert ps.dasha == [] and ps.varshphal is None


def test_scores_are_centred_across_signs() -> None:
    scores = [
        a.score
        for sign in range(1, 13)
        for a in score_period(Subject.generic(sign), period_for("monthly", ON)).areas.values()
    ]
    mean = sum(scores) / len(scores)
    assert 38 <= mean <= 62 and max(scores) - min(scores) >= 20


def test_weights_are_versioned_config() -> None:
    cfg = load_config()
    assert cfg.version == "scoring-1"
    h = generic_horoscope(1, "daily", ON, "en", versions())
    assert h.versions.scoring_version == "scoring-1"


# ---------------------------------------------------------------- builder


def _texts(h: Horoscope) -> list[str]:
    out = [h.summary, *h.dos, *h.donts, h.lucky.rule, h.disclaimer, h.remedies_disclaimer]
    out += [a.text for a in h.areas] + [k.text for k in h.key_dates]
    out += [r for k in h.key_dates for r in k.reasons]
    out += (
        [p.text for p in h.predictions] + [r.text for r in h.remedies] + [e.text for e in h.events]
    )
    return out


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_full_horoscope_fields(lang: str) -> None:
    v = versions()
    h = personal_horoscope(BASE, "monthly", ON, lang, v, birth_subject(BASE))
    assert h.kind == "personal" and h.language == lang
    assert len(h.areas) == 8 and all(a.text for a in h.areas)
    assert h.summary and h.dos and h.donts and h.key_dates
    assert h.lucky.colour and 1 <= h.lucky.number <= 9
    assert h.remedies and h.remedies_disclaimer and h.disclaimer
    assert h.dasha and h.versions == v
    for p in h.predictions:
        assert p.window_start == h.start and p.window_end == h.end
        assert p.rule_ids and p.text and p.kind in ("positive", "caution")
    for text in _texts(h):
        assert "{" not in text and "}" not in text, text
    if lang == "hi":
        assert any("ऀ" <= c <= "ॿ" for c in h.summary)


def test_prediction_ids_are_stable_and_scoped() -> None:
    v = versions()
    a = personal_horoscope(BASE, "weekly", ON, "en", v, "profile:a")
    b = personal_horoscope(BASE, "weekly", ON, "hi", v, "profile:a")
    c = personal_horoscope(BASE, "weekly", ON, "en", v, "profile:b")
    ids = [p.prediction_id for p in a.predictions]
    assert ids == [p.prediction_id for p in b.predictions]  # language does not change the id
    assert not set(ids) & {p.prediction_id for p in c.predictions}


def test_determinism_same_process_and_fresh_process() -> None:
    v = versions()
    one = personal_horoscope(BASE, "weekly", ON, "hi", v, "profile:x").model_dump_json()
    two = personal_horoscope(BASE, "weekly", ON, "hi", v, "profile:x").model_dump_json()
    assert one == two
    code = (
        "from datetime import date; from tests.rules.helpers import BASE;"
        "from horoscope.service import personal_horoscope, versions;"
        "print(personal_horoscope(BASE,'weekly',date(2026,11,21),'hi',versions(),'profile:x')"
        ".model_dump_json())"
    )
    fresh = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True
    )
    assert fresh.stdout.strip() == one


def test_variants_differ_between_days_and_signs() -> None:
    v = versions()
    texts = {
        generic_horoscope(4, "daily", ON + timedelta(days=d), "en", v).summary for d in range(7)
    }
    assert len(texts) > 3


def test_banned_phrases_absent_from_generated_horoscopes() -> None:
    lists, _ = load_banned()
    v = versions()
    bad: list[tuple[str, str, object, str]] = []
    for lang in ("en", "hi"):
        for kind in PERIODS:
            for sign in range(1, 13):
                h = generic_horoscope(sign, kind, ON, lang, v)
                bad += [
                    (lang, kind, sign, x) for t in _texts(h) for x in banned_hits(t, lang, lists)
                ]
            hp = personal_horoscope(BASE, kind, ON, lang, v, "p")
            bad += [(lang, kind, "p", x) for t in _texts(hp) for x in banned_hits(t, lang, lists)]
    assert bad == []


def test_health_text_never_diagnoses() -> None:
    v = versions()
    for sign in range(1, 13):
        h = generic_horoscope(sign, "monthly", ON, "en", v)
        health = next(a for a in h.areas if a.area == "health").text.lower()
        assert not any(w in health for w in ("disease", "illness", "diagnos", "cancer"))


# ---------------------------------------------------------------- performance


def test_all_generic_horoscopes_for_a_day_under_60s() -> None:
    v = versions()
    t0 = time.perf_counter()
    n = 0
    for kind in PERIODS:  # worst case: every period due on the same day
        for lang in ("en", "hi"):
            for sign in range(1, 13):
                generic_horoscope(sign, kind, date(2027, 3, 3), lang, v)
                n += 1
    elapsed = time.perf_counter() - t0
    assert n == 120 and elapsed < 60, elapsed


def test_personal_daily_uncached_under_500ms() -> None:
    from engine.chart import build_chart
    from engine.models import BirthInput

    chart = build_chart(BASE.birth.model_copy(update={"local_date": date(1987, 2, 3)}))
    assert isinstance(chart.birth, BirthInput)
    v = versions()
    generic_horoscope(1, "daily", date(2026, 12, 2), "en", v)  # warm imports and templates
    t0 = time.perf_counter()
    personal_horoscope(chart, "daily", date(2026, 12, 9), "en", v, "perf")
    elapsed = time.perf_counter() - t0
    assert elapsed < 0.5, elapsed


# ---------------------------------------------------------------- caching


class _Store:
    def __init__(self) -> None:
        self.d: dict[str, bytes] = {}
        self.ex: dict[str, int | None] = {}

    def get(self, key: str) -> bytes | None:
        return self.d.get(key)

    def set(self, key: str, value: bytes, ex: int | None = None) -> bool:
        self.d[key], self.ex[key] = value, ex
        return True

    def incrby(self, key: str, amount: int = 1) -> int:
        self.d[key] = str(int(self.d.get(key, b"0")) + amount).encode()
        return int(self.d[key])


def test_personal_cache_until_period_end_and_encrypted() -> None:
    store = _Store()
    cache = HoroscopeCache(store)
    now = datetime(2026, 11, 21, 6, 0, tzinfo=UTC)
    v = versions()
    h1, hit1 = cached_personal(cache, now, BASE, "weekly", ON, "en", v, "profile:1")
    h2, hit2 = cached_personal(cache, now, BASE, "weekly", ON, "en", v, "profile:1")
    assert (hit1, hit2) == (False, True) and h1 == h2
    ((key, blob),) = store.d.items()
    assert b"summary" not in blob  # encrypted at rest
    # TTL: until the end of Saturday 21 Nov IST (+ 6 h grace)
    assert 15 * 3600 < (store.ex[key] or 0) < 25 * 3600
    other_versions = v.model_copy(update={"template_version": "9.9.9"})
    _, hit3 = cached_personal(cache, now, BASE, "weekly", ON, "en", other_versions, "profile:1")
    assert hit3 is False  # versions are part of the key


def test_generated_json_is_valid_for_api_model() -> None:
    h = generic_horoscope(7, "quarterly", ON, "hi", versions())
    again = Horoscope.model_validate(json.loads(h.model_dump_json()))
    assert again == h
