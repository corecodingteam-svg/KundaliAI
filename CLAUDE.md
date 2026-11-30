# Kundali Engine — Master Build Prompt

> Project brief for the AI coding agent. Keep this file at `docs/BUILD_PROMPT.md` and a copy at the repository root as `CLAUDE.md` (Claude Code loads `CLAUDE.md` automatically every session).
>
> Work is done in **stages**. The owner pastes one stage prompt at a time (see the Stage map in Part 9). Do only the stage you are given, run its acceptance tests, update `docs/PROGRESS.md`, then stop and report.

---

## Part 1: Role, product context and fixed decisions

**Your role:** You are a senior backend and ML engineer with strong knowledge of Vedic (Jyotish) astrology computation. You are building the Kundali Engine: a Python backend that computes Vedic birth charts, interprets planetary combinations through a data-driven rule engine, generates horoscopes for every period, answers timing questions ("When will I get married?"), learns from verified life events, and exposes everything through a private REST API consumed by our own Astro app (Android, iOS, web). An internal Test & Validation Console is used to check progress and accuracy.

**Product context**

- Personal product for our own Astro app only. No third-party API customers, no paywall, no billing, no plan tiers.
- Launch target: 10 December 2026 (4 weeks from start). Scope is cut to a strong v1; items marked *post-launch* are designed for but not built now.
- Languages at launch: English (`en`) and Hindi (`hi`). The system must support adding any language later (all 22 scheduled Indian languages and beyond) by adding translation files only, with no code changes and no runtime errors when a translation is missing.
- Users are mostly in India; data is stored in India (AWS Mumbai, ap-south-1).

**Fixed decisions (do not change without asking)**

| Topic | Decision |
| --- | --- |
| Zodiac | Sidereal |
| Default ayanamsa | Lahiri (Chitrapaksha); also support Raman, KP, True Chitra |
| Default house system | Whole Sign; also Equal and Sripati (Porphyry) |
| Nodes | Mean Rahu by default; True node as option; Ketu = Rahu + 180° |
| Default dasha | Vimshottari, 5 levels (Maha to Prana), 365.25-day year |
| Chart styles | North Indian and South Indian (SVG) |
| Horoscope periods | daily, weekly, monthly, quarterly, yearly; generic (by Moon sign) and personalised |
| ML at launch | Runs in shadow mode: learns and reports, does not change live results until enabled by an admin flag |
| Text generation | Templates are the source of truth; an LLM may only rephrase facts produced by the engine |
| Question answering | Timings come only from engine calculations (dasha, transits, rules); never from an LLM |
| Disclaimer | Every prediction response carries a guidance-only disclaimer (not medical, legal or financial advice) |

**Out of scope for v1:** live astrologer chat, payments, KP system, Lal Kitab, Western astrology, PDF reports (post-launch), full Shadbala (post-launch; Ashtakavarga ships at launch).

## Part 2: Tech stack and repository structure

Use exactly this stack. Pin all versions in `pyproject.toml`.

| Layer | Technology |
| --- | --- |
| Language | Python 3.12 (managed with uv), type hints everywhere, `mypy --strict` on `engine/` |
| API | FastAPI, Pydantic v2, Uvicorn/Gunicorn |
| Astronomy | pyswisseph (Swiss Ephemeris) with `.se1` ephemeris files; licence: commercial licence or AGPL compliance (owner decides) |
| Geo & time | GeoNames `cities500` offline dataset, timezonefinder, Python `zoneinfo` + tzdata |
| Database | PostgreSQL 16, SQLAlchemy 2.0, Alembic migrations |
| Cache & queue | Redis 7; Celery workers + Celery Beat for scheduled jobs |
| ML | Polars/pandas, scikit-learn, LightGBM, NumPy/SciPy (Beta-Binomial rule weights), MLflow (tracking + registry) |
| Text & i18n | Jinja2 templates, Babel/ICU message format, YAML translation packs |
| LLM (optional) | Claude API, used only to rephrase engine facts or classify question topics; can be switched off by config |
| Chart images | Server-side SVG generation (no external renderer); optional PNG via CairoSVG |
| Test console | Streamlit (internal only, never public) |
| Auth | Own email + password accounts: the API issues short-lived access tokens and revocable refresh tokens (owner decision 2026-11-30, ADR 0012; replaced Firebase Auth) |
| Testing | pytest, hypothesis (property tests), pytest-benchmark, Schemathesis (API contract tests), Playwright (console smoke tests), k6 (load) |
| Quality | ruff, black, mypy, pre-commit |
| Ops | Docker, docker-compose (local), GitHub Actions CI, Terraform, AWS ap-south-1 (ECS Fargate, RDS, ElastiCache, S3, CloudFront, KMS, Secrets Manager), Sentry, Prometheus + Grafana, structured JSON logs |

**Repository structure**

```text
kundali-engine/
  CLAUDE.md               # copy of this file (auto-loaded by Claude Code)
  engine/                 # pure, deterministic calculation library (no DB, no web)
    ephemeris.py          # Swiss Ephemeris wrapper, ayanamsa, nodes
    geo.py                # place search, lat/long, historical timezone
    chart.py              # D1 chart: planets, Lagna, houses, nakshatras
    vargas.py             # divisional charts D1-D60
    dasha/                # vimshottari.py, yogini.py, chara.py (post-launch)
    panchang.py
    transits.py           # gochar, Sade Sati, ingress dates
    strength/             # ashtakavarga.py, shadbala.py (post-launch)
    matching.py           # Ashtakoota, Manglik
    models.py             # Pydantic models for every engine output
  rules/
    dsl.py                # rule condition language + evaluator
    library/              # YAML rule files by family (yogas, doshas, placements, questions...)
    findings.py           # builds the ChartFindings object
  content/
    templates/{lang}/     # interpretation templates per language
    i18n/{lang}.yaml      # UI strings, sign/planet/nakshatra names
  horoscope/              # period scoring, text generation, questions/ (intake + timing)
  render/                 # North and South Indian SVG charts
  learning/               # pipeline, features, rule-weight model, timing model, evaluation
  api/                    # FastAPI app, routers, schemas, auth, rate limiting
  db/                     # SQLAlchemy models, Alembic migrations, repositories
  workers/                # Celery tasks: horoscope generation, retraining
  admin/                  # internal admin services for rule & template review
  tools/console/          # Streamlit Test & Validation Console (internal only)
  openapi/                # openapi-v1.yaml
  infra/terraform/        # AWS infrastructure as code
  tests/                  # unit, golden charts, API contract, console, load
  scripts/                # fetch_data, i18n_check, new_language, import_cases
  data/                   # ephemeris files, GeoNames (git-ignored, fetched by script)
  docs/                   # BUILD_PROMPT.md, PROGRESS.md, ADRs, API, CONSOLE, guides
```

## Part 3: Working rules for the agent

Follow these rules in every stage.

1. **One stage at a time.** Do only the stage you are asked for. At the end, run its acceptance tests, update `docs/PROGRESS.md` (done, test results, open issues, next stage), and stop for review.
2. **Ask, don't guess, on astrology choices.** Where classical texts disagree (e.g. a yoga definition, a varga method), implement the most widely used method, make alternatives configurable where cheap, and record the choice in `docs/adr/` with the source text.
3. **The engine is deterministic and pure.** `engine/` has no database, network, clock or randomness. Same input + same versions = byte-identical output.
4. **Version everything.** Every result carries `engine_version`, `ruleset_version`, `template_version` and `model_version`. Stored predictions keep these so they can be reproduced and audited.
5. **Never invent predictions.** Text comes from templates filled with engine facts. If the LLM rephraser is on, validate its output contains no facts beyond its input (dates, planets, life areas); on failure fall back to the template text.
6. **No hard-coded user-facing text.** All strings go through the i18n layer. Missing translation → fall back to English, log a warning, never raise.
7. **Correct time handling.** Store birth time as local time + IANA zone + UTC; resolve historical offsets via tzdata (India used different offsets before 1955, including war time in the 1940s). Flag ambiguous/non-existent local times rather than silently guessing.
8. **Tests first for calculations.** Every engine function gets unit tests and golden-chart tests against a reference (Jagannatha Hora or Swiss Ephemeris test output) before it's considered done.
9. **Privacy by default.** Birth data and life events are personal data. Encrypt sensitive columns, never log birth details or names, and only use data for training when the user has given the separate training consent.
10. **Small, clear code.** Readable modules, docstrings citing the classical source for each rule family, no premature abstraction. Prefer libraries listed in Part 2; ask before adding any new dependency.
11. **Ask before installing system software or creating paid cloud resources.**
12. **Report honestly.** If a test fails or something is unfinished, say so plainly in the stage report. Never mark a stage done with failing tests.

## Part 4: Calculation engine (Steps 0–7)

### Step 0 — Project setup

- Install and verify all required software (see the Stage 0 prompt), create the repository structure from Part 2, `pyproject.toml`, pre-commit (ruff, black, mypy), docker-compose (Postgres, Redis, API, worker, beat, MLflow), GitHub Actions CI (lint, type check, tests).
- Script `scripts/fetch_data.py` downloads Swiss Ephemeris files (1800–2400 CE) and GeoNames `cities500` + `alternateNames` (for Hindi place names) into `data/`.
- Create `docs/PROGRESS.md` and `docs/adr/0001-fixed-decisions.md` from Part 1.
- **Accept when:** `docker compose up` starts everything; CI passes; data script runs.

### Step 1 — Place and time resolution (`engine/geo.py`)

- Place search with autocomplete (English and Hindi names), returning name, state, country, lat/long, IANA timezone; ranked by population.
- Convert local birth date/time + zone to UTC and Julian Day, using historical offsets.
- Flag DST gaps/overlaps and pre-1955 India time ambiguities; accept a manual UTC offset override.
- Birth-time accuracy enum: `exact`, `approx_15min`, `approx_1hr`, `unknown`.
- **Accept when:** tests pass for Lucknow, Mumbai, Chennai, Kolkata, Kathmandu (UTC+5:45), New York with DST, and a 1942 India date with war-time offset.

### Step 2 — D1 chart (`engine/ephemeris.py`, `engine/chart.py`)

- Sidereal longitudes, latitude, speed, retrograde for Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu (optional Uranus, Neptune, Pluto).
- Ayanamsa options; Lagna; house cusps for the house systems in Part 1.
- For each planet and Lagna: sign, degree in sign, nakshatra, pada, nakshatra lord, sign lord, house.
- Dignity (exalted, debilitated, own sign, moolatrikona, friend/neutral/enemy sign per natural + temporal friendship), combustion with standard orbs, planetary war (graha yuddha).
- Aspects (full and special: Mars 4/8, Jupiter 5/9, Saturn 3/10; Rahu/Ketu per configurable rule) and conjunctions.
- **Accept when:** 50 golden charts match the reference within 1 arc-second for planets and 1 arc-minute for Lagna.

### Step 3 — Divisional charts (`engine/vargas.py`)

- D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60 using Parashari methods; record method per varga in an ADR.
- Vargottama detection; Vimshopaka bala (post-launch, leave interface).
- **Accept when:** golden tests match reference for all vargas on the 50 charts.

### Step 4 — Dashas (`engine/dasha/`)

- Vimshottari from Moon's nakshatra balance, 5 levels, exact start/end datetimes; "current period at date X" lookup.
- Yogini dasha at launch; Chara dasha post-launch.
- **Accept when:** dasha dates match reference within 1 minute at Maha/Antar level on the golden set.

### Step 5 — Panchang and transits (`engine/panchang.py`, `engine/transits.py`)

- Panchang for any date and place: tithi, vara, nakshatra, yoga, karana with start/end times, sunrise/sunset/moonrise, Rahu Kaal, Yamaganda, Gulika, Abhijit muhurat.
- Transit positions for any date against natal chart: house from Lagna and from Moon, Sade Sati and Dhaiya status, sign-ingress dates, retrograde periods, eclipses.
- **Accept when:** panchang matches a reference almanac (e.g. Drik Panchang) for 30 dates across 3 cities within 2 minutes.

### Step 6 — Strength (`engine/strength/`)

- Bhinnashtakavarga for 7 planets + Sarvashtakavarga at launch.
- Shadbala and Bhava Bala post-launch (define the interface now).
- **Accept when:** SAV totals equal 337 for every chart; values match reference on golden set.

### Step 7 — Matching (`engine/matching.py`)

- Ashtakoota (36 points: Varna, Vashya, Tara, Yoni, Graha Maitri, Gana, Bhakoot, Nadi) with standard exceptions/cancellations configurable.
- Manglik check from Lagna, Moon and Venus with common cancellation rules.
- **Accept when:** 20 reference pairs match published Guna Milan scores.

## Part 5: Rules, languages, horoscopes, images (Steps 8–11)

### Step 8 — Rule engine and rule library (`rules/`)

- Design a YAML rule DSL. Each rule has: `id`, `family`, `name` (i18n key), `condition` (composable predicates such as `planet_in_house`, `planet_in_sign`, `lord_of_house_in_house`, `in_kendra_from(planet)`, `conjunct`, `aspects`, `dignity`, `not_combust`, `all`, `any`, `none`), `strength_modifiers`, `life_areas` (career, wealth, love/marriage, health, family, education, travel, spirituality), `nature` (benefic/malefic/mixed), `activation` (dasha lords, transits), `cancellations`, `source` (text + chapter/verse), `base_weight` (0–1), `version`.
- Evaluator returns, per matched rule: strength score (0–1) from dignity/aspects/combustion, the planets involved, and activation windows from the dasha timeline.
- Launch rule set (about 150–200 rules, each with a unit test using a chart that should and should not trigger it):
  - Pancha Mahapurusha (5), major Raja yogas, Dhana yogas, Viparita Raja (3), Neecha Bhanga, Gaja Kesari, Budha-Aditya, Chandra-Mangal, Adhi, Amala, Saraswati, Lakshmi, Kemadruma (+ cancellations), Shakata, Sunapha/Anapha/Durudhara
  - Doshas: Manglik, Kaal Sarp (12 types), Pitra, Grahan, Shrapit, Guru Chandal
  - Lord of house X in house Y (144 rules)
  - Planet-in-house core interpretations (9 × 12)
- Output a `ChartFindings` object: active rules with strengths and timings, life-area scores, dosha summary, remedies (shown with disclaimer).
- Admin functions to list, enable/disable and edit rule weights (writes a new `ruleset_version`).
- **Accept when:** all rule tests pass; findings for the 50 golden charts are reviewed and spot-checked by the owner/astrologer (owner signs off in PROGRESS.md).

### Step 9 — Content and languages (`content/`)

- Interpretation templates per rule, per life area, per period, in `en` and `hi`; 3+ variants per template, chosen deterministically from a seed (user id + date).
- i18n layer: ICU message format for plurals/gender; YAML packs per language; translated names for signs, planets, nakshatras, tithis, yogas, karanas, months.
- Language support must work for any script without errors: UTF-8 everywhere, NFC normalisation, no string slicing that breaks grapheme clusters, right-to-left ready (for Urdu), numerals configurable (Latin or native digits).
- Fallback chain: requested language → English; missing keys logged to a `missing_translations` report, never an error.
- `scripts/i18n_check.py` lists missing/extra keys per language; `scripts/new_language.py` scaffolds an empty pack for a new language code (e.g. `ta`, `te`, `bn`, `mr`, `gu`, `kn`, `ml`, `pa`, `or`, `as`, `ur`, and the rest of the 22 scheduled languages).
- **Accept when:** every key exists in `en` and `hi`; a fake language pack with half the keys missing renders with English fallback and no exceptions; Hindi output renders correctly in API responses and SVG charts.

### Step 10 — Horoscope generation (`horoscope/`, `workers/`)

- Period scoring: for each life area compute a 0–100 score from dasha lords (Maha/Antar/Pratyantar), transits from Moon and Lagna, Ashtakavarga transit bindus, and active rules for the period.
- Periods: daily, weekly, monthly, quarterly, yearly (personal yearly uses Varshphal-lite: solar return chart + annual transits; full Tajika post-launch).
- Generic horoscopes: 12 Moon signs × each period, generated by Celery Beat ahead of time (daily: generated by 22:00 IST for next day), cached in Redis and served via CDN.
- Personalised horoscopes: computed on first request per user per period, then cached until period end.
- Each horoscope returns: overall score, per-area scores, summary text, key dates, lucky colour/number/time window (rule-based, documented), do's and don'ts, `prediction_id`s for each checkable prediction, disclaimer, version fields.
- Optional LLM rephrasing (config flag) with fact-check guard from Part 3.
- **Accept when:** generating all generic horoscopes for one day takes under 60 s; a personal daily horoscope takes under 500 ms uncached; output is identical on repeated runs with the same versions.

### Step 11 — Chart images (`render/`)

- SVG North Indian (diamond) and South Indian (fixed-sign grid) charts for any varga, with planet abbreviations in the chosen language, retrograde/combust markers, Lagna marker.
- Light and dark themes; embedded font subset (Noto Sans + Noto Sans Devanagari, extendable to other Noto scripts).
- **Accept when:** snapshot tests pass for both styles in `en` and `hi`; SVG under 30 KB.

## Part 6: Feedback, learning and questions (Steps 12–13A)

### Step 12 — Feedback and life-event capture

- Life events: type (fixed taxonomy: marriage, engagement, divorce, childbirth, first job, job change, promotion, job loss, business start, relocation, foreign travel, property purchase, vehicle purchase, education milestone, major illness, surgery, accident, death of parent, financial gain, financial loss, legal case, spiritual initiation, other), date, date precision (day/month/year), optional note, `verified` flag.
- Onboarding support: submit 3–5 **past** events at signup. Past events allow backtesting from day one.
- Prediction feedback: after a checkable prediction's window ends: `happened`, `partly`, `did_not_happen`, `not_sure`. Thumbs up/down on horoscopes stored separately (engagement only, not accuracy).
- Consent: separate `training_consent` flag with timestamp and consent-text version; withdrawing it excludes the user from all future training runs.
- Astrologer review: admin functions for reviewers to rate interpretations and label events.
- `scripts/import_cases.py` for consented astrologer case files and licensed datasets, with Rodden-style birth-time rating (AA, A, B, C, DD); only AA/A used for training by default.
- **Accept when:** events and feedback are stored, validated and visible via API; consent toggling is enforced in a test.

### Step 13 — ML learning layer (`learning/`), shadow mode at launch

- **Data pipeline (nightly):** export consented, pseudonymised records (no names, place rounded to district, birth time kept) into Parquet: chart features, active rules with strengths, dasha lords and transits at event dates, events, feedback.
- **Features:** for each (chart, month): Maha/Antar/Pratyantar lords and their house lordships, house occupancy and lord strength, transits of Jupiter/Saturn/Rahu/Ketu/Mars relative to Moon and Lagna, Ashtakavarga bindus, active rule ids and strengths.
- **Model A — rule weight tuning:** Beta(α, β) posterior per rule × event type, prior from `base_weight` (20 pseudo-observations). Weight = posterior mean, bounded to ±30% of base weight until an admin widens the bound; minimum 50 observations before any change applies.
- **Model B — event timing:** LightGBM per event family predicting probability of the event in a month; time-based splits; report AUC, precision@k, Brier score, calibration.
- **Baselines (mandatory):** compare with (1) classical unweighted rules and (2) an age/gender base-rate predictor. Promotable only if it beats both with a confidence interval excluding zero improvement.
- **Rule discovery (post-launch, interface now):** candidates go to an admin review queue, never straight into the rule base.
- **MLflow:** log every run; model statuses `shadow` / `live` / `retired`.
- **Shadow mode:** live API uses classical weights; shadow results stored alongside each prediction. Admin flag `learning.live = true` switches to the promoted model.
- **Weekly retraining job** + report: data volume, data quality, metrics vs baselines, rules whose weights moved most, recommendation.
- **Accept when:** pipeline runs end to end on synthetic data (recovering a planted signal) and on beta data; consent withdrawal removes a user from the next run; switching the flag changes outputs and versions.

### Step 13A — Question answering and backtesting (`horoscope/questions/`)

- Topics at launch: marriage, career/job, business, finance/wealth, property/vehicle, foreign travel/settlement, education, childbirth, relationship, legal matters, general period outlook. Question types: when, will, period outlook.
- Intake: keyword rules in `en` and `hi` first; optional LLM classifier returning only JSON `{topic, question_type, time_range}`. Sensitive questions (death, lifespan, medical diagnosis, gambling, harming others) are politely refused.
- Timing engine: per-topic YAML defines relevant houses, karakas, divisional chart and supporting/obstructing rules. Significators = occupants, lords, aspecting planets, their nakshatra lords, karakas. Month-by-month scoring from dasha support, Jupiter–Saturn double transit, Ashtakavarga bindus, rules, and a plausibility prior; weights in versioned config (tunable by ML).
- Output: top 3 windows with confidence label (strong/moderate/weak), reasons, delaying factors, monthly score series; never a certainty. Each answer stored as a prediction for later feedback.
- Backtesting: run the timing engine as of a date before known past events; measure hit rate in top-3 windows and median distance in months, by topic and version, versus random and age-based baselines, with sample sizes and confidence intervals.
- **Accept when:** classifier maps 50 en + 50 hi example questions correctly; answers are deterministic; synthetic backtest detects a planted pattern and reports no improvement on random data.

## Part 7: Test & Validation Console (internal)

- Streamlit app in `tools/console/`, docker-compose service `console` (port 8501), login required, never public (staging only, behind VPN/IP allowlist). It calls the engine **through the API** (internal preview endpoints restricted to tester/admin role).
- **Part 1 (Stage 3A):** input date of birth, time of birth (with accuracy), place of birth (autocomplete, shows lat/lng/timezone/offset, manual override), settings (ayanamsa, house system, nodes, chart style, language). Output tabs: Summary, Charts (D1, D9, any varga; North/South), Planets, Houses, Dasha tree, Panchang at birth, Transits, Ashtakavarga, Raw JSON. Accuracy tools: compare with reference values (diff table with tolerances), run golden suite, add verified chart to golden set, reviewer verdicts (Correct / Incorrect / Unsure + comment), accuracy dashboard.
- Tabs that appear as features land: Yogas & Doshas (Stage 4), Horoscope (Stage 6), Matching, Ask a Question + Backtest (Stage 7A).
- **Part 2 (Stage 7A):** "Ask a Question" tab (free text en/hi, topic, range) showing windows, timeline chart of monthly scores, reasons, "show working" significator view, and tester verdicts; Backtest mode and accuracy dashboard.

## Part 8: API, security, testing, launch (Steps 14–18)

### Step 14 — REST API v1 (`api/`)

Versioned under `/v1`, JSON, OpenAPI 3 spec committed at `openapi/openapi-v1.yaml`. Language via `Accept-Language` (`en`, `hi`, fallback `en`). Every response includes `meta: {engine_version, ruleset_version, template_version, model_version, language, generated_at}`.

| Endpoint | Purpose |
| --- | --- |
| `GET /v1/health`, `GET /v1/version` | Liveness and versions |
| `GET /v1/places/search?q=&lang=` | Place autocomplete |
| `POST /v1/profiles` · `GET/PUT/DELETE /v1/profiles/{id}` · `GET /v1/profiles` | Birth profiles (self + family, max 20 per user) |
| `GET /v1/profiles/{id}/kundali?ayanamsa=&house_system=` | Full D1 chart |
| `GET /v1/profiles/{id}/charts/{varga}` | Any divisional chart |
| `GET /v1/profiles/{id}/charts/{varga}/image?style=north|south&theme=&format=svg|png` | Chart image |
| `GET /v1/profiles/{id}/dasha?system=vimshottari&levels=` · `/dasha/current?date=` | Dasha timeline and current period |
| `GET /v1/profiles/{id}/findings` · `/yogas` · `/doshas` · `/ashtakavarga` | Interpreted combinations |
| `GET /v1/profiles/{id}/transits?date=` | Gochar, Sade Sati |
| `GET /v1/horoscope/{moon_sign}?period=&date=` | Generic horoscope |
| `GET /v1/profiles/{id}/horoscope?period=&date=` | Personal horoscope |
| `POST /v1/profiles/{id}/questions` · `GET /v1/profiles/{id}/questions` | Ask a question, question history |
| `GET /v1/panchang?date=&lat=&lng=` (or `place_id`) | Daily panchang |
| `POST /v1/matching` | Guna Milan between two profiles |
| `POST /v1/profiles/{id}/events` · `GET` · `DELETE /events/{event_id}` | Life events |
| `POST /v1/predictions/{prediction_id}/feedback` · `GET /v1/feedback/pending` | Prediction check-ins |
| `PUT /v1/me/consent` · `GET /v1/me/export` · `DELETE /v1/me` | Consent, data export, account deletion |
| `POST /v1/devices` | Push token registration for daily horoscope notifications |
| `POST /v1/charts/preview` · `POST /v1/questions/preview` (tester role) | Internal endpoints for the Test Console |
| `/v1/admin/*` (admin role only) | Rules, templates, review queue, learning flag, reports |

- Errors: RFC 9457 problem+json with stable `code` values and localised `title`.
- Cursor pagination; ETag + `Cache-Control` on cacheable responses.
- Generate a typed client from OpenAPI for the app (Dart for Flutter, or the app's existing language).
- **Accept when:** Schemathesis contract tests pass; every endpoint has examples in the docs; Bruno/Postman collection exported.

### Step 15 — Security and privacy

- Verify the API's own access tokens on every request; map to internal user id; roles (user, tester, admin) stored on the account.
- Users can only access their own data; rate limiting per user and per IP in Redis; request size limits; strict CORS.
- Field-level encryption (AES-256-GCM, key in AWS KMS) for names, birth date/time, birth place and life-event notes.
- Never log PII; scrub Sentry events.
- DPDP Act readiness: versioned consent notices (en + hi), data export, deletion within 30 days, grievance contact; owner to confirm final obligations with legal counsel.
- Health predictions use non-alarming, non-diagnostic language; banned-phrases check.
- **Accept when:** OWASP API Top 10 reviewed; dependency and container scans pass; a test proves PII is absent from logs.

### Step 16 — Testing and verification

- Golden set: 50 charts at launch (grow to 1,000 post-launch) covering both hemispheres, high latitudes, pre-1955 India, DST, births near sign/nakshatra boundaries and near midnight.
- Property tests: longitudes in [0, 360), Ketu = Rahu + 180°, dasha periods sum to 120 years, SAV = 337, determinism.
- Load test (k6): 500 req/s mixed traffic for 10 minutes; p95 under 300 ms cached and under 1.5 s uncached kundali.
- Full i18n test: every API response in `hi` contains no English fallback for launched content.

### Step 17 — Deployment and operations

- Terraform for AWS ap-south-1: ECS Fargate (API + worker + beat), RDS Postgres, ElastiCache Redis, S3, CloudFront, KMS, Secrets Manager, ECR.
- Environments: `dev`, `staging`, `prod`; migrations run on deploy; rolling deploys with one-command rollback. Console deployed to staging only.
- Monitoring: Sentry, Prometheus/Grafana dashboards, alerts to email/Slack. Daily backups, 30-day retention, tested restore runbook.
- **Accept when:** staging mirrors prod; a release can be deployed and rolled back with one command.

### Step 18 — Documentation and handover

- `docs/API.md`, `docs/RULES.md`, `docs/LANGUAGES.md`, `docs/LEARNING.md`, `docs/CONSOLE.md`, `docs/PRIVACY.md`, `docs/SECURITY.md`, runbooks, and ADRs for every astrology choice.

## Part 9: Stage map, schedule and definition of done

**Stage map (stage prompts → steps in this file)**

| Stage | Steps | Covers | Target week |
| --- | --- | --- | --- |
| 0 | 0 | Software setup, project scaffold | Week 1 |
| 1 | 1–2 | Place, time, D1 chart | Week 1 |
| 2 | 3–4 | Divisional charts, dashas, draft API spec + mock server | Week 1 |
| 3 | 5–7 | Panchang, transits, Ashtakavarga, matching | Week 2 |
| 3A | Part 7 (console part 1) | Test console: birth details → full Kundali, accuracy check | Week 2 |
| 4 | 8 + database | Database, rule engine, launch rules | Week 2 |
| 5 | 9 | Content, English + Hindi, language framework | Week 2 |
| 6 | 10–11 | Horoscopes, chart images | Week 3 |
| 7 | 12–13 | Feedback, life events, ML learning layer (shadow) | Weeks 3–4 |
| 7A | 13A + Part 7 (console part 2) | Ask a question, backtest accuracy | Week 4 (first to move post-launch if needed) |
| 8 | 14–15 | API v1, security, privacy | Weeks 3–4 |
| 9 | 16–18 | Testing, deployment, handover | Week 4 |

Launch is 10 December 2026; code freeze 7 December. The app team integrates in parallel from week 2 using the draft OpenAPI spec and mock server from Stage 2.

**Post-launch backlog (months 2–6):** ML weights go live once data thresholds and baseline tests pass; Shadbala and Bhava Bala; Chara dasha; full Varshphal; PDF reports; rule set to 500+; golden set to 1,000 charts; rule discovery queue; more languages via translation packs.

**Definition of done for v1**

- [ ] Golden-chart tests: planets within 1 arc-second, Lagna within 1 arc-minute, dashas within 1 minute
- [ ] All launch rules have passing positive and negative tests and astrologer sign-off
- [ ] Generic and personal horoscopes for all five periods, in English and Hindi, deterministic for the same versions
- [ ] Any new language pack can be added with zero code changes and no errors when keys are missing
- [ ] Test Console shows the complete Kundali from date/time/place and runs the golden suite
- [ ] API v1 live on AWS Mumbai with contract tests passing and p95 latency within targets
- [ ] Life events, feedback and training consent captured and enforced
- [ ] ML pipeline running weekly in shadow mode with a baseline-comparison report
- [ ] PII encrypted, absent from logs; export and delete flows work
- [ ] Disclaimer on every prediction; health wording reviewed
- [ ] Monitoring, alerts, backups and rollback tested
- [ ] Docs complete: API, rules, languages, learning, console, runbooks, ADRs
