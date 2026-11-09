# Progress

Launch: **10 December 2026** · Code freeze: 7 December 2026 · Stage map: `CLAUDE.md` Part 9.

| Stage | Steps | Status | Date |
| --- | --- | --- | --- |
| 0 | 0: software setup, project scaffold | ✅ Done (awaiting owner review) | 2026-11-10 |
| 1 | 1–2: place, time, D1 chart | ⏳ Next | |
| 2 | 3–4: vargas, dashas, draft API spec + mock | Not started | |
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

1. **Host tools not installed yet** (the owner installs them). Needed on the Mac:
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
