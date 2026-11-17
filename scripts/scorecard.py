#!/usr/bin/env python3
"""Accuracy scorecard: engine vs random (A), age (B) and classical (C).

    uv run python scripts/scorecard.py --wikidata --synthetic   # dev split only
    uv run python scripts/scorecard.py --wikidata --test        # also the frozen test split (logged)
    uv run python scripts/scorecard.py --db                     # consented, verified real events

Sources:
  --wikidata   data/public/wikidata_cases.jsonl (scripts/fetch_wikidata_cases.py);
               no birth times: every case is "not measured"
  --synthetic  sanity check: a planted signal the engine must find, and pure
               noise where it must show no gain (horoscope.questions.synthetic)
  --db         consented people with verified events (KUNDALI_DATABASE_URL),
               grouped by birth-time quality
Writes docs/reports/scorecard.{md,json}. See horoscope/questions/scorecard.py.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime
from datetime import time as dtime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from horoscope.questions import scorecard as sc  # noqa: E402
from horoscope.questions.backtest import Case  # noqa: E402

OUT = ROOT / "docs" / "reports"
WIKIDATA = ROOT / "data" / "public" / "wikidata_cases.jsonl"
TEST_LOG = OUT / "scorecard-test-runs.log"


def _versions() -> dict[str, str]:
    from horoscope.service import versions

    v = versions()
    return {"engine_version": v.engine_version, "model_version": v.model_version}


def _wikidata_job(job: tuple[dict[str, Any], int]) -> sc.Scored | None:
    from engine.chart import build_chart
    from engine.models import BirthInput, BirthTimeAccuracy
    from rules.findings import build_findings

    c, years = job
    birth = BirthInput(
        local_date=date.fromisoformat(c["birth_date"]), local_time=dtime(12, 0),
        tz_name=c["tz"], latitude=c["lat"], longitude=c["lng"],
        accuracy=BirthTimeAccuracy.UNKNOWN,
    )  # fmt: skip
    chart = build_chart(birth)
    case = Case(f"{c['key']}|{c['event_type']}", chart, build_findings(chart), c["event_type"],
                date.fromisoformat(c["event_date"]))  # fmt: skip
    return sc.score_case(case, years, source="wikidata", group="not_measured", person=c["key"],
                         versions=_versions())  # fmt: skip


def _case_job(job: tuple[Case, int, str, str, str]) -> sc.Scored | None:
    case, years, source, group, person = job
    return sc.score_case(case, years, source=source, group=group, person=person,
                         versions=_versions())  # fmt: skip


def _synthetic(n: int) -> list[tuple[Case, str, str, str]]:
    from horoscope.questions.synthetic import null as noise
    from horoscope.questions.synthetic import people, planted

    persons = people(n, 20261118)
    out = []
    for topic in ("marriage", "career_job", "childbirth"):
        out += [(c, "synthetic_planted", "documented", c.key) for c in planted(persons, topic, 1)]
        out += [(c, "synthetic_null", "documented", c.key) for c in noise(persons, topic, 2)]
    return out


def _db() -> list[tuple[Case, str, str, str]]:
    from api.learning_services import birth_details
    from api.question_services import time_group, today_ist
    from db.repositories import BacktestRepo
    from db.session import session_scope
    from engine.chart import build_chart
    from engine.models import ChartSettings
    from horoscope.questions.backtest import event_types
    from rules.findings import build_findings

    out = []
    with session_scope() as s:
        for c in BacktestRepo(s).cases(event_types(), today_ist()):
            p, e = c.profile, c.event
            chart = build_chart(birth_details(p).to_engine(), ChartSettings())
            gender = p.gender if p.gender in ("male", "female") else None
            case = Case(str(e.id), chart, build_findings(chart), e.type, e.event_date, gender)
            out.append((case, "db", time_group(p.birth_time_source, p.birth_time is not None),
                        str(p.id)))  # fmt: skip
    return out


def _pct(x: float | None) -> str:
    return "–" if x is None else f"{x * 100:.0f}%"


def _lift(x: dict[str, Any]) -> str:
    mark = " ✓" if x["better"] else ""
    return f"{x['mean'] * 100:+.1f} [{x['ci'][0] * 100:+.1f}, {x['ci'][1] * 100:+.1f}]{mark}"


def _row(name: str, g: dict[str, Any]) -> str:
    rel = "" if g["reliable"] else " *"
    return (
        f"| {name}{rel} | {g['n']} | {_pct(g['engine_hit3'])} "
        f"[{_pct(g['engine_hit3_ci'][0])}–{_pct(g['engine_hit3_ci'][1])}] | "
        f"{_pct(g['random_hit3'])} | {_pct(g['age_hit3'])} | {_pct(g['classical_hit3'])} | "
        f"{_lift(g['vs_random'])} | {_lift(g['vs_age'])} | {_lift(g['vs_classical'])} | "
        f"{g['median_distance']} |"
    )


def markdown(report: dict[str, Any]) -> str:
    v = report["versions"]
    lines = [
        "# Accuracy scorecard",
        "",
        f"Timing {v['timing']}, classical baseline {v['classical']}; splits: "
        f"{', '.join(report['splits'])}. Generated by `scripts/scorecard.py` on {report['date']}.",
        "",
        "**Hit** = the real event month falls inside one of the engine's top 3 windows. "
        "Baselines place windows of the same lengths: **A random** (expected chance), "
        "**B age** (most typical ages), **C classical** (simple rules of thumb). "
        "Lifts are percentage points with 95% bootstrap intervals; ✓ = better (interval "
        "above zero). * = fewer than 30 events (not reliable).",
        "",
    ]
    header = [
        "| Group | Events | Engine hit (95% CI) | A random | B age | C classical | vs A | vs B "
        "| vs C | Median distance (months) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for source, splits in report["results"].items():
        for split, by_years in splits.items():
            for years, node in by_years.items():
                when = (
                    "asked from the start of plausible ages (15 years searched)"
                    if years == "0"
                    else f"predicted {years} years before (event mid-range)"
                )
                lines += [f"## {source} · {split} · {when}", ""]
                lines += header
                lines.append(_row("**All**", node["overall"]))
                lines += [_row(t, g) for t, g in node["by_topic"].items()]
                if len(node["by_group"]) > 1:
                    lines += [_row(f"time: {k}", g) for k, g in node["by_group"].items()]
                lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--wikidata", nargs="?", const=str(WIKIDATA), default=None)
    ap.add_argument("--synthetic", nargs="?", const=300, type=int, default=None)
    ap.add_argument("--db", action="store_true")
    ap.add_argument(
        "--years",
        nargs="*",
        type=int,
        default=[0, 2, 5],
        help="0 = asked from the start of plausible ages (fair for the age baseline)",
    )
    ap.add_argument(
        "--test", action="store_true", help="also report the frozen test split (logged)"
    )
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    if not (args.wikidata or args.synthetic or args.db):
        ap.error("choose at least one source: --wikidata, --synthetic or --db")
    t0 = time.perf_counter()
    scored: list[sc.Scored] = []
    with ProcessPoolExecutor(args.workers) as pool:
        if args.wikidata:
            rows = [json.loads(x) for x in Path(args.wikidata).read_text().splitlines() if x]
            jobs = [(c, y) for c in rows for y in args.years]
            scored += [s for s in pool.map(_wikidata_job, jobs, chunksize=20) if s]
        cases: list[tuple[Case, str, str, str]] = []
        if args.synthetic:
            cases += _synthetic(args.synthetic)
        if args.db:
            cases += _db()
        jobs2 = [(c, y, src, grp, person) for c, src, grp, person in cases for y in args.years]
        scored += [s for s in pool.map(_case_job, jobs2, chunksize=10) if s]
    splits = ["dev", "test"] if args.test else ["dev"]
    report = sc.summarise(scored, splits)
    report["date"] = datetime.now(UTC).date().isoformat()
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "scorecard.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    (args.out / "scorecard.md").write_text(markdown(report) + "\n", encoding="utf-8")
    if args.test:
        sources = [s for s, on in (("wikidata", args.wikidata), ("synthetic", args.synthetic),
                                   ("db", args.db)) if on]  # fmt: skip
        with TEST_LOG.open("a", encoding="utf-8") as log:
            log.write(f"{datetime.now(UTC).isoformat(timespec='seconds')} "
                      f"{report['versions']} sources={sources}\n")  # fmt: skip
    print(
        f"scored {len(scored)} cases in {time.perf_counter() - t0:.0f}s -> {args.out}/scorecard.md"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
