#!/usr/bin/env python3
"""Public backtest cases from Wikidata (CC0) for the accuracy scorecard.

    uv run python scripts/fetch_wikidata_cases.py            # ~45 countries
    uv run python scripts/fetch_wikidata_cases.py --countries Q668

For people with an exact (day) date of birth and a birthplace with
coordinates, takes the first marriage (spouse "start time") and the birth
of the first child, each dated to at least the month. Writes
data/public/wikidata_cases.jsonl (git-ignored): Wikidata id, birth date,
coordinates, IANA time zone (offline lookup), event type, event date and
precision. **No names or other details are kept.**

Wikidata has **no birth times**: charts are cast for 12:00 local time with
accuracy "unknown", so every case is in the "not measured" birth-time group
(dasha timing from a noon chart can be off by years). These cases test the
pipeline and the date-level factors and give a first public baseline; they
cannot show the engine's accuracy with documented birth times.

Read-only queries to https://query.wikidata.org (public SPARQL endpoint),
spaced out and retried politely; nothing about our users is sent.
"""

from __future__ import annotations

import argparse
import csv
import http.client
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "KundaliEngineResearch/0.1 (accuracy backtest; python-urllib)"
OUT = ROOT / "data" / "public" / "wikidata_cases.jsonl"
COUNTRIES = (
    "Q668", "Q843", "Q902", "Q854", "Q837",  # India, Pakistan, Bangladesh, Sri Lanka, Nepal
    "Q30", "Q145", "Q16", "Q408", "Q664", "Q27",  # US, UK, Canada, Australia, NZ, Ireland
    "Q183", "Q142", "Q38", "Q29", "Q45", "Q55", "Q31", "Q40", "Q39",  # W. Europe
    "Q34", "Q20", "Q35", "Q33", "Q36", "Q213", "Q28", "Q218", "Q41", "Q212", "Q159",  # N/E Europe
    "Q17", "Q884", "Q148", "Q252", "Q928", "Q43", "Q801", "Q794", "Q79",  # Asia, Middle East
    "Q155", "Q96", "Q414", "Q258", "Q1033", "Q114",  # Americas, Africa
)  # fmt: skip

PEOPLE = """
 ?p wdt:P27 wd:{country}; wdt:P31 wd:Q5 .
 ?p p:P569/psv:P569 [wikibase:timeValue ?dob; wikibase:timePrecision 11] .
 ?p wdt:P19/p:P625/psv:P625 [wikibase:geoLatitude ?lat; wikibase:geoLongitude ?lon] .
 {extra}
"""
EVENTS = {
    "marriage": """
 ?p p:P26 ?st . ?st pqv:P580 [wikibase:timeValue ?ev; wikibase:timePrecision ?prec] .
 FILTER(?prec >= 10)
""",
    "childbirth": """
 ?p wdt:P40 ?child .
 ?child p:P569/psv:P569 [wikibase:timeValue ?ev; wikibase:timePrecision ?prec] .
 FILTER(?prec >= 10)
""",
}
DECADES = [(y, y + 10) for y in range(1900, 2000, 10)]


def _query(sparql: str, retries: int = 4) -> list[dict[str, str]] | None:
    """Rows of a SPARQL SELECT, or None after a server timeout."""
    url = ENDPOINT + "?" + urllib.parse.urlencode({"query": sparql})
    req = urllib.request.Request(url, headers={"Accept": "text/csv", "User-Agent": USER_AGENT})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                text = resp.read().decode("utf-8")
            if "upstream request timeout" in text[:200]:
                return None
            try:
                return list(csv.DictReader(io.StringIO(text, newline="")))
            except csv.Error:
                return None  # malformed (cut) result: the caller splits it
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(10 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(10 * (attempt + 1))
        except http.client.IncompleteRead:
            return None  # the server cut a large result: the caller splits it
    return None


def _select(country: str, event: str, years: tuple[int, int] | None) -> str:
    extra = EVENTS[event]
    if years:
        lo, hi = years
        extra += (
            f' FILTER(?dob >= "{lo}-01-01T00:00:00Z"^^xsd:dateTime && '
            f'?dob < "{hi}-01-01T00:00:00Z"^^xsd:dateTime)'
        )
    body = PEOPLE.format(country=country, extra=extra)
    return f"SELECT ?p ?dob ?lat ?lon ?ev ?prec WHERE {{{body}}}"


def fetch(country: str, event: str, pause: float) -> Iterator[dict[str, str]]:
    rows = _query(_select(country, event, None))
    time.sleep(pause)
    if rows is not None:
        yield from rows
        return
    for years in DECADES:  # too big for one query: split by birth decade
        part = _query(_select(country, event, years))
        time.sleep(pause)
        if part is None:
            print(f"  {country} {event} {years}: server timeout, skipped", file=sys.stderr)
            continue
        yield from part


def _day(text: str) -> date | None:
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


def cases(rows: list[tuple[str, dict[str, str]]]) -> list[dict[str, Any]]:
    """First event of each type per person, with sanity filters."""
    from engine.geo import timezone_at

    best: dict[tuple[str, str], dict[str, Any]] = {}
    for event, r in rows:
        if any(not r.get(k) for k in ("p", "dob", "lat", "lon", "ev", "prec")):
            continue  # incomplete row (cut result)
        qid = r["p"].rsplit("/", 1)[-1]
        born, when = _day(r["dob"]), _day(r["ev"])
        if born is None or when is None or born.year < 1900:
            continue
        precision = "day" if r["prec"] == "11" else "month"
        when = when if precision == "day" else when.replace(day=1)
        age = (when - born).days / 365.25
        if not 14 <= age <= 70 or when >= date(2026, 1, 1):
            continue
        key = (qid, event)
        if key in best and best[key]["event_date"] <= when.isoformat():
            continue
        best[key] = {
            "key": f"wd:{qid}",
            "birth_date": born.isoformat(),
            "lat": round(float(r["lat"]), 4),
            "lng": round(float(r["lon"]), 4),
            "event_type": event,
            "event_date": when.isoformat(),
            "precision": precision,
        }
    out = []
    for c in sorted(best.values(), key=lambda c: (c["key"], c["event_type"])):
        tz = timezone_at(c["lat"], c["lng"])
        if tz:
            out.append({**c, "tz": tz, "source": "wikidata"})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--countries", nargs="*", default=list(COUNTRIES))
    ap.add_argument("--pause", type=float, default=2.0, help="seconds between queries")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    rows: list[tuple[str, dict[str, str]]] = []
    cache = args.out.parent / "wikidata_cache"  # one file per query: a re-run resumes
    cache.mkdir(parents=True, exist_ok=True)
    for country in args.countries:
        for event in EVENTS:
            f = cache / f"{country}_{event}.json"
            if f.exists():
                got = json.loads(f.read_text(encoding="utf-8"))
            else:
                got = list(fetch(country, event, args.pause))
                f.write_text(json.dumps(got), encoding="utf-8")
            print(f"{country} {event}: {len(got)} rows", flush=True)
            rows += [(event, r) for r in got]
    out = cases(rows)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(c) + "\n" for c in out), encoding="utf-8")
    people = len({c["key"] for c in out})
    by = {e: sum(c["event_type"] == e for c in out) for e in EVENTS}
    print(f"wrote {len(out)} cases ({people} people; {by}) to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
