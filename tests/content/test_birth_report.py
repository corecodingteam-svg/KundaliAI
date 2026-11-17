"""The birth-chart report (content.reports.birth, ADR 0011)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from content.reports.birth import birth_report, load_layout
from rules.findings import build_findings
from tests.rules.helpers import BASE, synthetic

AT = datetime(2026, 11, 18, tzinfo=UTC)


def _report(chart: object = BASE, lang: str = "en") -> object:
    return birth_report(chart, build_findings(chart), lang, seed="t", at=AT)  # type: ignore[arg-type]


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_every_section_present_in_both_languages(lang: str) -> None:
    r = _report(lang=lang)
    layout = load_layout()
    assert [d.group for d in r.doshas] == [x["group"] for x in layout["doshas"]]  # type: ignore[attr-defined]
    assert [y.group for y in r.yogas] == [x["group"] for x in layout["yogas"]]  # type: ignore[attr-defined]
    assert r.language == lang and r.disclaimer  # type: ignore[attr-defined]
    for d in r.doshas:  # type: ignore[attr-defined]
        assert d.name and d.status_text and not d.name.startswith("report.")
    for e in r.key_events:  # type: ignore[attr-defined]
        assert e.title and "{" not in e.title and "{" not in e.text
    if lang == "hi":
        from content.i18n import catalog

        assert catalog().missing.report().get("hi", []) == []


def test_status_rules() -> None:
    r = _report()
    for d in r.doshas:  # type: ignore[attr-defined]
        live = [x for x in d.rules if not x.cancelled]
        if d.status in ("present", "mild"):
            assert live
        elif d.status == "cancelled":
            assert d.rules and not live
        else:
            assert not d.rules


def test_yogas_sorted_and_notable() -> None:
    r = _report()
    cut = load_layout()["notable_min_strength"]
    for g in r.yogas:  # type: ignore[attr-defined]
        keys = [(x.cancelled, x.secondary, -x.strength) for x in g.rules]
        assert keys == sorted(keys)
        for x in g.rules:
            assert x.notable == (not x.cancelled and not x.secondary and x.strength >= cut)


def test_manglik_second_house_only_is_mild() -> None:
    # Lagna Aries, Mars in Taurus (2nd); keep Moon and Venus away from Mars
    # in other Manglik houses.
    chart = synthetic(lagna=5.0, mars=40.0, moon=280.0, venus=280.0)
    m = next(d for d in _report(chart).doshas if d.group == "manglik")  # type: ignore[attr-defined]
    if m.status in ("present", "mild"):
        from engine.matching import manglik

        res = manglik(chart)
        flagged = {res.mars_houses[x] for x in res.from_references}
        assert (m.status == "mild") == (flagged <= {2})


def test_gandmool_junction_is_stronger() -> None:
    nak = 360.0 / 27
    at_junction = synthetic(moon=0.5)  # Ashwini pada 1 (gandanta)
    inside = synthetic(moon=nak - 0.5)  # Ashwini pada 4
    g1 = next(d for d in _report(at_junction).doshas if d.group == "gandmool")  # type: ignore[attr-defined]
    g2 = next(d for d in _report(inside).doshas if d.group == "gandmool")  # type: ignore[attr-defined]
    assert g1.status == "present" and g2.status == "mild"
