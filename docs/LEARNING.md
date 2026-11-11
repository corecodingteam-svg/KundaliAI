# Learning layer: how to run it

The learning layer runs in **shadow mode** at launch. It learns from life
events and prediction check-ins, compares itself with baselines and
reports. Live results don't change until an admin promotes a model and
switches `learning.live` on. Design choices: `docs/adr/0008-learning-layer.md`.

## Data in

| Source | How |
| --- | --- |
| Owner's spreadsheet / astrologer case files | `uv run python scripts/import_training_data.py my.csv --dry-run`, then without `--dry-run` |
| Console testers | **Events & feedback** page: life events, 3-5 event onboarding batch, consent, stored horoscopes, check-ins |
| App users | Stage 8 user-facing endpoints (`/v1/profiles/{id}/events`, `/v1/predictions/{id}/feedback`, `/v1/me/consent`) |

**Spreadsheet.**
- Copy `tests/golden/training_import_template.csv`, one row per event.
- `person_ref` is a private id such as `P0001`, never a name.
- Leave `lat`/`lng`/`tz` empty to look the place up offline.
- Only people with `consent_training = yes` are imported.
- Only Rodden AA/A or birth-certificate / hospital-record times are used
  for training.

**Check-ins.**
- A prediction becomes *pending* the day after its window ends.
- Answers: happened / partly / did_not_happen / not_sure. They can be
  revised.
- Thumbs up/down are stored separately and never used as accuracy labels.

**Questions and backtests (Stage 7A).**
- Each question window is a prediction (`source=question`). Its check-ins
  are exported to `question_feedback.parquet`, separate from horoscope
  check-ins, so horoscope factor tuning never sees them.
- The newest backtest result per consented person is exported to
  `backtests.parquet` (topic, event month, rank, top-1/top-3, distance,
  baselines, versions; no names).
- Both tables are labelled data for tuning the question timing weights
  (`horoscope/questions/config/timing_v1.yaml`) once there is enough data
  (ADR 0009 §7).
- Run backtests with `scripts/run_backtest.py` or the console Backtest page.

## Jobs (Celery Beat, Asia/Kolkata)

| Job | When | What |
| --- | --- | --- |
| `workers.tasks.training_export` | daily 02:30 | Consented, pseudonymised snapshot in `data/training/snapshots/<date>-<hash>/` + `validation_report.json` |
| `workers.tasks.weekly_retrain` | Sunday 03:30 | Fresh export → features → Model A + factor weights + Model B → held-out comparison with both baselines → MLflow run → shadow models in the registry → shadow scores for recent predictions → report in `data/training/reports/<date>.md` and `GET /v1/admin/reports/learning` |

Run one by hand:

```bash
docker compose exec worker python -c "from workers.tasks import weekly_retrain; print(weekly_retrain.apply().get())"
```

MLflow UI: http://127.0.0.1:15000 (experiment `kundali-learning`).

## Reading the report

- **Data quality:**
  - people excluded (time not documented, no birth time)
  - duplicates and impossible dates removed
  - year-only events (not used by monthly models)
  - how places were rounded
- **Rule weights:** held-out AUC of the learned rule score per family,
  against classical unweighted rules and an age/gender base rate (95% CI),
  plus the rules whose weights moved most.
- **Factor weights:** horoscope factor changes and their check-in
  evaluation.
- **Event timing:** LightGBM AUC, precision@50, Brier, calibration per
  family, and whether it beats both baselines.
- **Recommendation:** `insufficient_data`, `keep_shadow` or `promote`.

## Promoting (admin)

1. `GET /v1/admin/models`. Pick a `weights-…` model with `promotable: true`.
2. `POST /v1/admin/models/{id}/promote`. The previous live model is retired.
3. `PUT /v1/admin/learning {"live": true}`. Responses now report that
   model's id as `model_version`.
4. To undo: `PUT /v1/admin/learning {"live": false}` (classical weights at
   once), or `POST /v1/admin/models/{id}/retire`.

Every change is in `audit_log`. Until Stage 8, admin endpoints accept
`X-Dev-Role: admin` in dev only.

## Tuning knobs

`learning/config/learning_v1.yaml`:
- eligibility
- event families and age ranges
- prior strength (20), bound (±30%), minimum observations (50)
- lift vs literal posterior
- test years
- LightGBM parameters
- bootstrap size

Changing it changes the next run, never past ones.

## Tests

- `tests/learning/test_learning_core.py`: pure Python.
- `test_learning_ml.py`: synthetic data with a planted signal and with no
  signal; LightGBM parts need libgomp/libomp.
- `test_learning_db.py`: PostgreSQL. Covers events, check-ins, consent
  withdrawal, import, the live switch and the weekly job with an MLflow
  file store.
- On macOS, LightGBM needs `brew install libomp`. On this Mac, scikit-learn's
  SciPy build also fails to load, so the Model B tests run in the Linux
  container.
