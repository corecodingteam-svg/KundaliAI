# Progress

Launch: **10 December 2026** · Code freeze: 7 December 2026 · Stage map: `CLAUDE.md` Part 9.

| Stage | Steps | Status | Date |
| --- | --- | --- | --- |
| 0 | 0: software setup, project scaffold | ✅ Done | 2026-11-10 |
| 1 | 1–2: place, time, D1 chart | 🟡 Built and tested; **independent golden references pending** (owner) | 2026-11-10 |
| 2 | 3–4: vargas, dashas, draft API spec + mock | ⏳ Next | |
| 3 | 5–7: panchang, transits, Ashtakavarga, matching | Not started | |
| 3A | Console part 1 | Not started | |
| 4 | 8 + database: rule engine, launch rules | Not started | |
| 5 | 9: content, en + hi, i18n framework | Not started | |
| 6 | 10–11: horoscopes, chart images | Not started | |
| 7 | 12–13: feedback, life events, ML (shadow) | Not started | |
| 7A | 13A + console part 2: questions, backtest | Not started | |
| 8 | 14–15: API v1, security, privacy | Not started | |
| 9 | 16–18: testing, deployment, handover | Not started | |

---

## Stage 1: Place/time resolution and D1 chart (2026-11-10)

### Done

- **`engine/geo.py`**
  - `resolve_birth_moment()`: local time → UTC → JD (UT1) via tzdata 2025.2.
    Flags `dst_ambiguous`, `dst_nonexistent`, `historical_offset_used`,
    `manual_offset_used`, plus `india_local_time_warning` (pre-1955 Bombay/Calcutta
    time). Ambiguous and skipped times also give the other valid reading.
  - `search_places()` / `PlaceIndex`: in-memory prefix index over GeoNames
    cities500 (236,971 places) with English, Hindi and historic names (Bombay,
    Calcutta, Banaras). Ranking: exact → prefix → word match → population.
    Supports `"City, State"` qualifiers. Time zone via timezonefinder. Results are
    localised (Hindi names, states and countries) with English fallback.
  - `scripts/build_place_index.py` builds `data/places/places_index.jsonl.gz`
    (8.7 MB, about 10 s); `--langs` adds languages with no code change.
  - `BirthTimeAccuracy` enum: exact, approx_15min, approx_1hr, unknown.
- **`engine/ephemeris.py`**: thread-safe pyswisseph wrapper. Ayanamsas lahiri
  (default), raman, kp and true_chitra. Mean or true node, with Ketu = Rahu + 180°.
  Optional Uranus, Neptune and Pluto. **Raises instead of silently falling back
  to the Moshier model** when ephemeris files are missing or the date is outside
  1800–2399. Lagna plus whole_sign, equal and sripati house frames (sandhi + madhya).
- **`engine/chart.py`, `engine/models.py`, `engine/constants.py`**:
  `build_chart(BirthInput, ChartSettings) -> Chart`. For the Lagna and each
  planet: sign, degree, nakshatra, pada, lords and house. Dignity (exalted,
  debilitated, moolatrikona, own sign, five-fold relationship), the 42-pair
  natural/temporal/compound friendship table, combustion (separate retrograde orbs
  for Mercury and Venus), graha yuddha, Parashari sign aspects (nodes 5/7/9,
  configurable), conjunctions by sign, and house cusps and occupants. Every chart
  carries `engine_version` (now **0.1.0**) and the settings used.
- **ADR 0002** (`docs/adr/0002-d1-chart-methods.md`): every method choice and its source.
- **Golden-reference setup**: `tests/golden/schema.py` (Pydantic schema + loader),
  `charts_d1.schema.json`, `reference_template.csv`,
  `scripts/import_reference_csv.py` (tolerant parsing, line-numbered errors, merge
  by id), how-to in `docs/GOLDEN_CHARTS.md`.
- **5 SELF-GENERATED sample charts** (`scripts/generate_sample_golden.py`): computed
  with raw pyswisseph calls, independently of `engine/`. They cover Lucknow
  (Lahiri), Mumbai (True Chitra + true node), Chennai (Raman), Kolkata 1942 war
  time, and New York in EDT (KP). ⚠️ **They are not independent verification**:
  both sides use Swiss Ephemeris. The pytest summary says so on every run.
- CI test job now downloads the 2 MB ephemeris files (cached). Place tests use a
  committed 48-place fixture (`tests/fixtures/places_sample.jsonl.gz`).

### Test results

`uv run pytest`: **108 passed** on macOS (full place index present). Linux/CI
container: 107 passed, 1 skipped (full-index test; CI has no GeoNames data).
ruff, black, `mypy --strict engine` and `mypy .` are all clean.

| Requirement | Result |
| --- | --- |
| Lucknow, Mumbai, Chennai, Kolkata (IST) | ✅ |
| Kathmandu UTC+5:45 (and +5:30 before 1986, flagged historical) | ✅ |
| New York summer (EDT −4) and winter (EST −5) | ✅ |
| 1942 India war time (+6:30, flagged); mid-1942 IST gap in tzdata | ✅ |
| DST gap (flagged, both readings given) and DST overlap | ✅ |
| Manual offset (Bombay Time +4:51) | ✅ |
| Place search en/hi, historic names, ranking, qualifiers, fallback | ✅ (13 tests) |
| Golden charts: planets ≤ 1″, Lagna ≤ 1′, nakshatra/pada exact | ✅ on 5 **self-generated** cases. **0 of 50 independent references so far.** |
| Property tests (hypothesis, 1800–2399, all ayanamsas/houses/nodes): longitudes in [0, 360), Ketu = Rahu + 180°, nakshatra consistency, determinism | ✅ (190 examples) |
| `build_chart` < 20 ms | ✅ median **0.12 ms** (pytest-benchmark, 1,223 rounds) |
| Engine purity guard | ✅ |

Bug found and fixed by tests: nakshatra division at exact boundaries (0° Leo
was placed in Ashlesha instead of Magha). The code now multiplies before dividing.

### Open issues / owner actions

1. **Independent golden references (blocking Step 2 acceptance):** fill
   `tests/golden/reference_template.csv` for 50 charts from JHora, Drik Panchang
   or AstroSage (public figures or made-up data only). See `docs/GOLDEN_CHARTS.md`.
2. **Astrology choices to confirm** (ADR 0002, marked [CONFIRM]):
   equal-house definition; BPHS degree split for Moon (Taurus) and Mercury
   (Virgo) exaltation; Rahu/Ketu exaltation scheme; Moon combustion; planetary-war
   participants and winner rule; KP ayanamsa variant.
3. Place index loads in about 1.5 s on first use (once per process). That's fine
   for the API; revisit only if worker cold starts matter.
4. `pre-commit` and `gh` are still not installed on the host
   (`uv tool install pre-commit && pre-commit install`).

### Next stage

**Stage 2 (Steps 3–4):** divisional charts D1–D60, Vimshottari (5 levels) and
Yogini dashas, draft OpenAPI spec and mock server.

---

## Stage 0: Project setup (2026-11-10)

### Done

- **Repository structure** from Part 2: all packages (`engine/`, `rules/`,
  `content/`, `horoscope/`, `render/`, `learning/`, `api/`, `db/`,
  `workers/`, `admin/`, `tools/console/`), plus `openapi/`, `infra/terraform/`,
  `tests/{unit,golden,api,console,load}/`, `scripts/`, `data/` (git-ignored)
  and `docs/adr/`. `Docs/` renamed to `docs/`.
- **`pyproject.toml`**: Python 3.12, every dependency pinned exactly; `uv.lock`
  (132 packages). Optional extras: `ml`, `render`, `llm`, `console`. Dev group
  covers pytest, hypothesis, pytest-benchmark, ruff, black, mypy, pre-commit.
- **Quality**: ruff (lint, including the security `S` and timezone `DTZ`
  rules), black (format), mypy (`--strict` on `engine/`, typed defs everywhere
  else). `.pre-commit-config.yaml` runs all of them.
- **docker-compose**: `postgres` 16.9, `redis` 7.4.4, `mlflow` 2.22.0, `api`
  (FastAPI/uvicorn), `worker` (Celery + ML extras), `beat` (Celery Beat with a
  5-minute heartbeat). Healthchecks on everything except beat. Ports bound to
  127.0.0.1. App containers run as a non-root user.
- **API skeleton**: `GET /v1/health`, `GET /v1/version` (engine, ruleset,
  template and model versions), OpenAPI at `/v1/openapi.json`.
- **GitHub Actions CI** (`.github/workflows/ci.yml`): `lint`, `typecheck`,
  `test`, plus a `docker` job that builds the images, brings the stack up with
  `--wait` and smoke-tests the API.
- **`scripts/fetch_data.py`**: standard library only. Downloads Swiss Ephemeris
  `sepl_18`/`semo_18`/`seas_18` (1800–2399 CE) and `sefstars.txt`, with
  GitHub as primary source and astro.com as fallback. Also downloads GeoNames
  `cities500`, full `alternateNamesV2`, `admin1`/`admin2` codes and
  `countryInfo`. Downloads are atomic; zip extraction keeps only expected
  members; size floors and SHA-256 hashes are recorded in `data/MANIFEST.json`;
  reruns are idempotent; `--verify` mode.
- **Tests (10)**: health/version/OpenAPI endpoints; Celery heartbeat and beat
  schedule; fetch-script helpers (offline: zip-member filtering and traversal
  guard, manifest, verify); an **engine purity guard** that fails if `engine/`
  imports DB, web, network or random modules or reads the clock (rule 3).
- **Docs**: `docs/adr/0001-fixed-decisions.md` (Part 1 decisions + Stage 0
  tooling notes), this file, and a short `README.md`.
- Local git repository initialised (no remote yet, per the owner).

### Acceptance results

| Criterion | Result |
| --- | --- |
| `docker compose up` starts everything | ✅ All 6 services up; postgres, redis, mlflow, api and worker report **healthy**; beat running. Verified API → Postgres 16.9, Redis ping, MLflow `/health`; Celery task sent via the Redis broker and executed by the worker; worker imports lightgbm 4.6.0, scikit-learn 1.7.0, mlflow 2.22.0. |
| CI passes | ✅ **Run locally** in a Linux container with the same commands as CI: `ruff check` clean, `black --check` clean, `mypy --strict engine` clean, `mypy .` clean (27 files), `pytest` **10 passed**. ⚠️ Not yet run on GitHub Actions, because there's no remote (owner's choice). |
| Data script runs | ✅ Exit 0. `ephe/` 4 files (2.1 MB); `geonames/` cities500 39.8 MB, alternateNamesV2 750.7 MB, plus admin1, admin2, countryInfo and iso-languagecodes. Cross-check: pyswisseph with these files gives Lahiri ayanamsa at J2000 = 23.857092°, which matches the published value (about 23°51′). |

### Open issues / notes for the owner

1. ~~Host tools not installed~~: uv 0.13.7 and Python 3.12.16 were installed by the owner before Stage 1. Needed on the Mac:
   `curl -LsSf https://astral.sh/uv/install.sh | sh`, then
   `uv python install 3.12`, `uv sync`,
   `uv tool install pre-commit && pre-commit install` (after the first
   commit). Optional: `gh` for GitHub. Until then, all checks were run inside
   Docker.
2. **Swiss Ephemeris licence**: AGPL vs commercial, owner to decide (ADR 0001).
3. **GitHub remote**: push to a private repo to get the first real CI run.
   The `docker` CI job builds the worker image with ML extras, which takes a
   few minutes.
4. `pyswisseph` 2.10.3.2 has no Linux ARM64 wheel, so it compiles from source
   in Docker (`build-essential` is in the builder stage). On macOS it needs the
   Xcode command-line tools if no wheel matches.
5. Deferred dependencies (listed in Part 2 and pinned when their stage starts):
   `firebase-admin`, `sentry-sdk`, `prometheus-client` (Stage 8/9);
   `schemathesis` (Stage 8); `playwright` (Stage 3A); k6 (Stage 9, a binary,
   not pip).
6. The Starlette test client emits one `DeprecationWarning` (anyio alias).
   Harmless; it goes away with a future FastAPI/Starlette bump.

### Next stage

**Stage 1 (Steps 1–2):** `engine/geo.py` (place search in en/hi, historical
time zones, pre-1955 India offsets) and the D1 chart (`engine/ephemeris.py`,
`engine/chart.py`), validated against 50 golden charts.
