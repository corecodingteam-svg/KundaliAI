"""Content: coverage in en + hi, templates, fake and scaffolded languages,
determinism, banned phrases, hard-coded text."""

from __future__ import annotations

import random
import subprocess
import sys
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

import pytest
import yaml

from content.checks import banned_hits, check_language, load_banned
from content.i18n import Catalog, catalog, t
from content.localize import (
    interpretation,
    life_area_summaries,
    localize_findings,
    localize_matching,
    period_intro,
    template_key,
)
from content.messages import keys_used, render
from content.templates import BANDS, LEVELS, PERIODS, TemplateStore, store
from engine.chart import build_chart
from engine.constants import MASA_KEYS, NAKSHATRA_KEYS, TITHI_KEYS, YOGA_KEYS, karana_key
from engine.matching import match
from engine.models import BirthInput, Chart
from rules.findings import build_findings, default_library
from rules.models import LIFE_AREAS, ActiveRule, Source
from scripts import check_hardcoded_text, new_language
from tests.content.conftest import install
from tests.rules.helpers import BASE

ROOT = Path(__file__).resolve().parents[2]
LAUNCHED = ("en", "hi")
ON = date(2026, 11, 10)


def _pool(n: int, seed: int = 20261110) -> list[Chart]:
    rng = random.Random(seed)  # fixed seed: deterministic test data
    out = []
    for _ in range(n):
        d = date(1900, 1, 1) + timedelta(days=rng.randrange(0, 200 * 365))
        out.append(
            build_chart(
                BirthInput(
                    local_date=d,
                    local_time=time(rng.randrange(24), rng.randrange(60)),
                    tz_name="UTC",
                    latitude=rng.uniform(-50, 55),
                    longitude=rng.uniform(-180, 180),
                )
            )
        )
    return out


POOL = _pool(60)


def _synthetic_rule(rule_id: str, strength: float, cancelled: bool) -> ActiveRule:
    """An ActiveRule for any library rule (to render every template)."""
    spec = default_library().by_id()[rule_id].spec
    planets = ["jupiter"]
    if rule_id.startswith("placement."):
        planets = [rule_id.split(".")[1].split("_h")[0]]
    if rule_id.startswith("dosha.kaal_sarp") or rule_id == "dosha.kaal_amrit":
        planets = ["ketu", "rahu"]
    return ActiveRule(
        rule_id=rule_id,
        family=spec.family,
        name_key=spec.name_key,
        nature=spec.nature,
        life_areas=list(spec.life_areas),
        strength=strength,
        weight=spec.base_weight,
        planets=planets,
        reasons=[],
        cancelled=cancelled,
        cancellation_reasons=[],
        source=Source(text="t", chapter="c"),
    )


# ---------------------------------------------------------------- coverage (CI gate)


@pytest.mark.parametrize("lang", LAUNCHED)
def test_every_key_and_template_exists(lang: str) -> None:
    rep = check_language(lang, Catalog(), TemplateStore())
    assert rep.errors(strict=True) == []
    assert not rep.untranslated


@pytest.mark.parametrize("lang", LAUNCHED)
def test_every_launch_rule_has_names_templates_and_remedies(lang: str) -> None:
    lib = default_library()
    assert len(lib.rules) >= 311
    pack = catalog().pack(lang)
    for rule in lib.rules:
        assert rule.spec.name_key in pack, rule.spec.id
        key = template_key(rule.spec.id, store(), lang)
        assert key is not None, rule.spec.id
        assert store().variants(lang, "rules", key, "meaning") or all(
            store().variants(lang, "rules", key, lvl) for lvl in LEVELS
        ), rule.spec.id
    for remedy in lib.remedies:
        assert remedy in pack


@pytest.mark.parametrize("lang", LAUNCHED)
def test_engine_keys_have_names(lang: str) -> None:
    pack = catalog().pack(lang)
    keys = (
        [f"nakshatra.{k}" for k in NAKSHATRA_KEYS]
        + [f"tithi.{k}" for k in TITHI_KEYS]
        + [f"yoga.{k}" for k in YOGA_KEYS]
        + [f"karana.{karana_key(n)}" for n in range(1, 61)]
        + [f"masa.{k}" for k in MASA_KEYS]
        + [f"house.ordinal.{h}" for h in range(1, 13)]
        + [f"house.lord.{h}" for h in range(1, 13)]
        + [f"house.topic.{h}" for h in range(1, 13)]
        + [f"life_area.{a}" for a in LIFE_AREAS]
        + [
            f"koota.{k}"
            for k in ("varna", "vashya", "tara", "yoni", "graha_maitri", "gana", "bhakoot", "nadi")
        ]
        + [f"manglik_severity.{s}" for s in ("none", "mild", "strong")]
        + [
            f"weekday.{d}"
            for d in ("sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday")
        ]
        + [
            f"errors.{e}"
            for e in ("validation_error", "not_found", "internal_error", "unauthorized")
        ]
        + ["disclaimer.guidance", "disclaimer.remedies", "disclaimer.health"]
    )
    assert [k for k in keys if k not in pack] == []
    assert len([k for k in pack if k.startswith("life_event.")]) == 23


@pytest.mark.parametrize("lang", LAUNCHED)
def test_reasons_and_matching_on_real_charts_have_no_missing_keys(lang: str) -> None:
    pack = catalog().pack(lang)
    needed: set[str] = set()
    for chart in POOL:
        f = build_findings(chart, with_activation=False)
        for r in f.active:
            for m in [*r.reasons, *r.cancellation_reasons]:
                needed |= keys_used(m)
                assert "{" not in render(m, lang), (r.rule_id, render(m, lang))
        for d in f.doshas:
            needed |= set(d.cancellation_keys)
    for a, b in zip(POOL[::2], POOL[1::2], strict=False):
        res = match(a, b)
        needed |= {k.explanation_key for k in res.kootas} | {res.verdict_key} | set(res.flags)
        needed |= {c for k in res.kootas for c in k.cancellation_keys}
        needed |= {res.bride_manglik.status_key, *res.bride_manglik.cancellation_keys}
        text = localize_matching(res, lang)
        assert all("{" not in k.explanation for k in text.kootas)
    assert sorted(k for k in needed if k not in pack) == []


# ---------------------------------------------------------------- templates


@pytest.mark.parametrize("lang", LAUNCHED)
def test_every_rule_renders_every_level(lang: str) -> None:
    seen: set[str] = set()
    for rule in default_library().rules:
        for strength, cancelled in ((0.9, False), (0.5, False), (0.2, False), (0.5, True)):
            r = _synthetic_rule(rule.spec.id, strength, cancelled)
            text = interpretation(r, BASE, lang, ("seed", ON.isoformat()))
            assert text and "{{" not in text and "{" not in text, (rule.spec.id, text)
            seen.add(text)
    assert len(seen) > 400  # wording varies by rule and strength


@pytest.mark.parametrize("lang", LAUNCHED)
def test_life_areas_and_periods_render(lang: str) -> None:
    for score in (20, 50, 65, 90):
        rows = life_area_summaries(dict.fromkeys(LIFE_AREAS, score), lang, ("s", "d"))
        assert len(rows) == 8 and all(r.text for r in rows)
        health = next(r for r in rows if r.area == "health")
        assert t("disclaimer.health", lang) in health.text
        for period in PERIODS:
            assert period_intro(period, score, ON, lang, "aries")
    assert {"low", "mixed", "good", "strong"} == set(BANDS)


def test_health_text_points_to_a_doctor() -> None:
    assert "doctor" in t("disclaimer.health", "en")
    assert "डॉक्टर" in t("disclaimer.health", "hi")


def test_static_check_catches_unknown_variable(
    content_copy: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    p = content_copy / "templates" / "en" / "rules.yaml"
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    data["yoga.amala"]["meaning"][0] = "{{ user_name }} has {{ planet }}"
    p.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    cat, tpl = install(content_copy, monkeypatch)
    errors = check_language("en", cat, tpl).errors(strict=True)
    assert any("user_name" in e for e in errors)


def test_banned_phrases(content_copy: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    lists, _ = load_banned()
    assert banned_hits("This will definitely happen", "en", lists) == [
        "definitely will"
    ] or banned_hits("This will definitely happen", "en", lists)
    assert banned_hits("मृत्यु का योग", "hi", lists) == ["मृत्यु"]
    assert banned_hits("महामृत्युंजय मंत्र", "hi", lists) == []  # allowed mantra name
    assert banned_hits("an uncertainty principle", "en", lists) == []  # whole words only
    # injecting a banned phrase into a template fails the check
    p = content_copy / "templates" / "hi" / "frames.yaml"
    p.write_text(
        p.read_text(encoding="utf-8").replace("प्रबल है।", "प्रबल है, निश्चित रूप से।", 1),
        encoding="utf-8",
    )
    cat, tpl = install(content_copy, monkeypatch)
    assert any("banned" in e for e in check_language("hi", cat, tpl).errors(strict=True))


# ---------------------------------------------------------------- fake and new languages


def _fake_half_pack(root: Path) -> None:
    """Language 'xx': every second English key and template entry, marked."""
    en = Catalog(root / "i18n").pack("en")
    nested: dict[str, object] = {}
    for i, (key, value) in enumerate(sorted(en.items())):
        if i % 2:
            continue
        node = nested
        *parents, leaf = key.split(".")
        for part in parents:
            node = node.setdefault(part, {})  # type: ignore[assignment]
            if not isinstance(node, dict):
                break
        else:
            node[leaf] = f"⟦{value}⟧"
    (root / "i18n" / "xx").mkdir()
    (root / "i18n" / "xx" / "half.yaml").write_text(
        yaml.safe_dump(nested, allow_unicode=True), encoding="utf-8"
    )
    (root / "templates" / "xx").mkdir()
    for kind in ("rules", "frames"):
        data = yaml.safe_load(
            (root / "templates" / "en" / f"{kind}.yaml").read_text(encoding="utf-8")
        )
        half = {k: v for i, (k, v) in enumerate(sorted(data.items())) if i % 2 == 0}
        (root / "templates" / "xx" / f"{kind}.yaml").write_text(
            yaml.safe_dump(half, allow_unicode=True), encoding="utf-8"
        )
    meta = root / "i18n" / "languages.yaml"
    meta.write_text(
        meta.read_text(encoding="utf-8")
        + "  xx: {native_name: Fake, english_name: Fake, script: Latn, direction: ltr, font: Noto Sans, numerals: latn, babel: en, status: beta}\n",
        encoding="utf-8",
    )


def test_half_translated_language_renders_with_english_fallback(
    content_copy: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _fake_half_pack(content_copy)
    cat, _ = install(content_copy, monkeypatch)
    assert "xx" in cat.served()
    # every key renders (translated or English), never raises
    for key in cat.pack("en"):
        assert cat.t(key, "xx", house="1st", lord="L", planet="Sun", n=2, stage="6")
    # every template, every rule, every level, on real charts
    n = 0
    for chart in POOL[:15]:
        f = localize_findings(
            build_findings(chart),
            chart,
            "xx",
            seed="aries",
            on=ON,
            at=datetime(2026, 11, 10, tzinfo=UTC),
        )
        n += len(f.active)
        assert all(r.interpretation and r.name for r in f.active)
    for rule in default_library().rules:
        for lvl in ((0.9, False), (0.2, False), (0.5, True)):
            assert interpretation(_synthetic_rule(rule.spec.id, *lvl), BASE, "xx", ("s",))
    assert n > 300
    missing = cat.missing.report()["xx"]
    assert any(k.startswith("template:") for k in missing) and len(missing) > 100


@pytest.mark.parametrize(("code", "rtl"), [("ta", False), ("ur", True)])
def test_scaffold_new_language(
    content_copy: Path, monkeypatch: pytest.MonkeyPatch, code: str, rtl: bool
) -> None:
    written = new_language.scaffold(code, content_copy, {})
    assert (content_copy / "i18n" / code / "README.yaml") in written
    assert (content_copy / "templates" / code / "README.yaml").exists()
    cat, _ = install(content_copy, monkeypatch)
    info = cat.info(code)
    assert info.status == "scaffold" and info.rtl is rtl
    assert info.font == ("Noto Nastaliq Urdu" if code == "ur" else "Noto Sans Tamil")
    assert code in cat.served()
    # metadata file keeps its comments and other entries
    meta = (content_copy / "i18n" / "languages.yaml").read_text(encoding="utf-8")
    assert meta.startswith("# Language metadata") and "  hi: {" in meta
    # sample render: English fallback, no exceptions
    f = localize_findings(build_findings(BASE), BASE, code, seed="libra", on=ON)
    assert f.language == code and f.active[0].interpretation
    assert t("sign.libra", code) == "Libra"
    # second run is idempotent
    new_language.scaffold(code, content_copy, {})


def test_scaffold_unknown_language_with_flags(
    content_copy: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    new_language.scaffold(
        "bho",
        content_copy,
        {"native_name": "भोजपुरी", "script": "Deva", "font": "Noto Sans Devanagari"},
    )
    cat, _ = install(content_copy, monkeypatch)
    assert cat.info("bho").native_name == "भोजपुरी" and "bho" in cat.served()


def test_new_language_cli(tmp_path: Path) -> None:
    import shutil

    root = tmp_path / "content"
    shutil.copytree(ROOT / "content" / "i18n", root / "i18n")
    out = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "new_language.py"), "te", "--root", str(root)],
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    assert "i18n_check.py --lang te" in out.stdout


# ---------------------------------------------------------------- determinism


def test_variant_choice_is_deterministic() -> None:
    f = build_findings(BASE)
    at = datetime(2026, 11, 10, tzinfo=UTC)
    a = localize_findings(f, BASE, "hi", seed="libra", on=ON, at=at)
    b = localize_findings(f, BASE, "hi", seed="libra", on=ON, at=at)
    assert a.model_dump_json() == b.model_dump_json()
    texts = {
        tuple(
            r.interpretation
            for r in localize_findings(
                f, BASE, "en", seed="libra", on=ON + timedelta(days=d)
            ).active
        )
        for d in range(10)
    }
    assert len(texts) > 1  # different days pick different variants
    other_seed = localize_findings(f, BASE, "en", seed="aries", on=ON)
    same_seed = localize_findings(f, BASE, "en", seed="libra", on=ON)
    assert other_seed.model_dump_json() != same_seed.model_dump_json()


# ---------------------------------------------------------------- hard-coded text


def test_no_hard_coded_user_facing_text() -> None:
    assert check_hardcoded_text.scan() == []


def test_hard_coded_text_check_detects_prose(tmp_path: Path) -> None:
    p = tmp_path / "ui.py"
    p.write_text(
        "import streamlit as st\n"
        'st.write("Hello")\n'
        'LABEL = "Birth details are missing"\n'
        'OK = "planet.sun"\n'
        'IGN = "Some words here"  # i18n: ignore (test)\n'
        'def f():\n    """Docstrings are fine here."""\n    raise ValueError("errors are developer text")\n',
        encoding="utf-8",
    )
    found = check_hardcoded_text.scan([p])
    assert len(found) == 2 and "Hello" in found[0] and "Birth details" in found[1]


def test_i18n_check_script_passes() -> None:
    out = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "i18n_check.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode == 0, out.stdout[-2000:]
    assert "unreadable" not in out.stdout


def test_unreadable_pack_is_skipped_and_reported(tmp_path: Path) -> None:
    """A YAML error in one pack never breaks rendering (English fallback),
    but the catalog records it so scripts/i18n_check.py fails."""
    (tmp_path / "en").mkdir()
    (tmp_path / "en" / "a.yaml").write_text("greeting: Hello\n", encoding="utf-8")
    (tmp_path / "en" / "b.yaml").write_text("bad: one: two\n", encoding="utf-8")
    cat = Catalog(tmp_path)
    assert cat.pack("en") == {"greeting": "Hello"}
    assert cat.unreadable == ["en/b.yaml"]
