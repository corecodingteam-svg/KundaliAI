# ADR 0001: Fixed product and calculation decisions

- **Status:** Accepted
- **Date:** 2026-11-10
- **Source:** `CLAUDE.md` / `docs/BUILD_PROMPT.md`, Part 1 (owner brief)

## Context

The Kundali Engine is a private Python backend for our own Astro app (Android,
iOS, web). It computes Vedic birth charts, interprets them through a
data-driven rule engine, generates horoscopes, answers timing questions and
learns from verified life events. The owner fixed a set of decisions up front
so that results are consistent and auditable from day one. This ADR records
them. **None of them may change without the owner's approval**; any change
needs a new ADR that supersedes the relevant row.

## Product constraints

- Personal product for our own app only: no third-party API customers, no
  paywall, billing or plan tiers.
- Launch 10 December 2026 (code freeze 7 December). Items marked
  *post-launch* are designed for (interfaces exist) but not built.
- Launch languages: English (`en`) and Hindi (`hi`). Any further language
  (all 22 scheduled Indian languages and beyond) is added with translation
  files only: no code changes, and no runtime errors when a key is missing
  (fall back to English and log).
- Users mostly in India; data stored in India (AWS Mumbai, `ap-south-1`).

## Decisions

| Topic | Decision |
| --- | --- |
| Zodiac | Sidereal |
| Default ayanamsa | Lahiri (Chitrapaksha). Also supported: Raman, KP, True Chitra |
| Default house system | Whole Sign. Also supported: Equal, Sripati (Porphyry) |
| Nodes | Mean Rahu by default; True node as an option; Ketu = Rahu + 180° |
| Default dasha | Vimshottari, 5 levels (Maha → Prana), 365.25-day year |
| Chart styles | North Indian and South Indian (SVG) |
| Horoscope periods | daily, weekly, monthly, quarterly, yearly; generic (by Moon sign) and personalised |
| ML at launch | Shadow mode: learns and reports, does not change live results until an admin flag enables it |
| Text generation | Templates are the source of truth; an LLM may only rephrase facts produced by the engine |
| Question answering | Timings come only from engine calculations (dasha, transits, rules), never from an LLM |
| Disclaimer | Every prediction response carries a guidance-only disclaimer (not medical, legal or financial advice) |

### Out of scope for v1

Live astrologer chat, payments, KP system, Lal Kitab, Western astrology,
PDF reports (post-launch), full Shadbala (post-launch; Ashtakavarga ships at
launch).

## Consequences

- `engine/` must expose ayanamsa, house system and node type as explicit
  parameters with the defaults above; every output records which were used.
- Every result carries `engine_version`, `ruleset_version`,
  `template_version` and `model_version` so stored predictions can be
  reproduced (CLAUDE.md Part 3, rule 4).
- The learning layer needs an admin flag (`learning.live`) and must store
  shadow results alongside live ones.
- The text pipeline needs a fact-check guard that falls back to template
  text whenever LLM output adds facts.

## Open items needing an owner decision

1. **Swiss Ephemeris licence.** `pyswisseph` and the Swiss Ephemeris are
   dual-licensed: AGPL-3.0 or the Astrodienst commercial licence. Because the
   API is a network service, AGPL would require offering the backend source to
   users of the service. **Owner to choose** (commercial licence or AGPL
   compliance) before launch. Development continues under AGPL terms in the
   meantime; nothing has been distributed.

## Stage 0 implementation notes (tooling, not product decisions)

These are reversible engineering choices made while scaffolding:

- Python 3.12 via uv 0.7.12; dependencies pinned exactly in `pyproject.toml`
  and locked in `uv.lock`. Container base `python:3.12.11-slim-bookworm`.
- Heavy ML libraries live in the optional `ml` extra and are installed only in
  the worker image, which keeps the API image lean. Console (`streamlit`), PNG
  rendering (`cairosvg`) and the LLM client (`anthropic`) are separate extras.
- Local MLflow uses a SQLite backend store and a local artifact volume. In AWS
  it will move to RDS and S3 (Stage 9).
- Local docker-compose host ports are 8000 (API), 15432 (Postgres), 16379
  (Redis) and 15000 (MLflow), so they don't clash with other local stacks.
  Overridable in `.env`.
- Ephemeris coverage: `sepl_18`, `semo_18`, `seas_18` (1800–2399 CE) plus
  `sefstars.txt` for star-based ayanamsas (True Chitra uses Spica).
- Place data: GeoNames `cities500`, the full `alternateNamesV2` (all
  languages, about 750 MB, kept for future language packs), and
  `admin1`/`admin2` codes for state and district names.
