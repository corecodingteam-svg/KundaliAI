#!/usr/bin/env python3
"""Backtest the question timing engine on verified past events and write an
HTML report.

    uv run python scripts/run_backtest.py
    uv run python scripts/run_backtest.py --topic marriage --years-before 5
    uv run python scripts/run_backtest.py --years-before 2 --out data/reports/bt.html

For each verified (day or month precision) past event of a person whose
user has training consent, the engine is run as of ``--years-before`` years
before the event and the rank of the real event month, top-1/top-3 hits and
the distance to the nearest window are recorded and compared with random
and age-based windows (ADR 0009). Results are stored as a backtest run
(console Backtest page) and flow into the nightly training export for
consented people. Fewer than 30 events: "not yet reliable".

By default only training-eligible birth times are used (Rodden AA/A or a
documented time, learning/config/learning_v1.yaml);
``--include-undocumented-times`` uses every consented person.

``--synthetic planted|null`` runs on synthetic charts instead of the
database (nothing is stored): a self-check that the backtest detects a
planted pattern and reports no improvement on random events.

Database: KUNDALI_DATABASE_URL (or --database-url).
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _synthetic(
    kind: str, topic: str | None, years: int, n: int
) -> tuple[dict[str, Any], dict[str, str], dict[str, int]]:
    from horoscope.questions import backtest as bt
    from horoscope.questions import synthetic

    tp = topic or "marriage"
    people = synthetic.people(n, seed=11)
    cases = (
        synthetic.planted(people, tp, seed=5)
        if kind == "planted"
        else synthetic.null(people, tp, seed=6)
    )
    versions = {"engine_version": "synthetic", "model_version": "none"}
    rows, skipped = bt.run(cases, years, versions=versions)
    return bt.summarise(rows), versions, skipped


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--topic", default=None, help="One topic (default: all topics with event types)"
    )
    ap.add_argument("--years-before", type=int, choices=(2, 5), default=5)
    ap.add_argument("--include-undocumented-times", action="store_true")
    ap.add_argument("--out", type=Path, default=None, help="HTML report path")
    ap.add_argument("--lang", default="en", choices=("en", "hi"))
    ap.add_argument("--database-url", default=None)
    ap.add_argument("--synthetic", choices=("planted", "null"), default=None)
    ap.add_argument("--synthetic-people", type=int, default=150)
    args = ap.parse_args(argv)

    from horoscope.questions.config import TOPICS
    from horoscope.questions.report import render

    if args.topic and args.topic not in TOPICS:
        ap.error(f"--topic must be one of {', '.join(TOPICS)}")
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    out = args.out or ROOT / "data" / "reports" / f"backtest-{stamp}.html"
    params = {"years_before": args.years_before, "topic": args.topic or "all"}

    if args.synthetic:
        summary, versions, skipped = _synthetic(
            args.synthetic, args.topic, args.years_before, args.synthetic_people
        )
        params["synthetic"] = args.synthetic
    else:
        from api.question_services import run_backtest
        from api.schemas.questions import BacktestRunIn
        from db.session import session_scope

        body = BacktestRunIn(
            years_before=args.years_before,
            topic=args.topic,
            include_undocumented_times=args.include_undocumented_times,
        )
        with session_scope(args.database_url) as s:
            run = run_backtest(s, body, "script")
            summary, versions = run.summary, dict(run.versions)
            skipped = dict(run.params.get("skipped", {}))
            params["include_undocumented_times"] = args.include_undocumented_times
            params["run_id"] = str(run.id)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(summary, params, versions, skipped, args.lang), encoding="utf-8")
    ov = summary["overall"]
    reliable = (
        ""
        if ov["reliable"]
        else f"  ** NOT YET RELIABLE: fewer than {summary['min_reliable']} events **"
    )
    print(f"events: {ov['n']}{reliable}")
    if ov["n"]:
        print(
            f"top-3 hit rate: {ov['hit3']:.1%} (95% CI {ov['hit3_ci'][0]:.1%}-{ov['hit3_ci'][1]:.1%}); "
            f"random windows {ov['random_hit3']:.1%}; age-based {ov['age_hit3']:.1%}"
        )
        print(f"top-1 hit rate: {ov['hit1']:.1%}; median distance: {ov['median_distance']} months")
        print(
            "better than both baselines" if ov["better_than_baselines"]
            else "no improvement over the baselines shown"
        )  # fmt: skip
    for k, v in sorted(skipped.items()):
        print(f"skipped {k}: {v}")
    print(f"report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
