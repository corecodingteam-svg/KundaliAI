# Kundali Engine

Private Python backend for the Astro app: Vedic chart computation, rule engine,
horoscopes, question timing and a shadow-mode learning layer. The full brief is
in [`CLAUDE.md`](CLAUDE.md) (copy at [`docs/BUILD_PROMPT.md`](docs/BUILD_PROMPT.md));
stage status is in [`docs/PROGRESS.md`](docs/PROGRESS.md).

## Prerequisites

- Docker Desktop (with Compose v2)
- [uv](https://docs.astral.sh/uv/) 0.7+ (installs Python 3.12 for you)
- git

## Quick start

```bash
uv python install 3.12
uv sync                          # creates .venv with runtime + dev deps
uv tool install pre-commit && pre-commit install

python3 scripts/fetch_data.py    # Swiss Ephemeris + GeoNames into data/ (~1 GB)
uv run python scripts/build_place_index.py   # place-search index (en + hi), ~10 s
docker compose up --build        # postgres, redis, mlflow, api, worker, beat
```

| Service | URL |
| --- | --- |
| API | http://127.0.0.1:8000/v1/health · docs at `/v1/docs` |
| MLflow | http://127.0.0.1:15000 |
| Postgres | `127.0.0.1:15432` (local-dev credentials in `docker-compose.yml`) |
| Redis | `127.0.0.1:16379` |

## Checks (same as CI)

```bash
uv run ruff check . && uv run black --check .
uv run mypy --strict engine && uv run mypy .
uv run pytest
```

## Golden reference charts

See `docs/GOLDEN_CHARTS.md` for how to fill `tests/golden/reference_template.csv`
and import it with `scripts/import_reference_csv.py`.
