# ADR 0008: Life events, check-ins and the learning layer (shadow mode)

Status: accepted for Stage 7 (2026-11-11). Choices the owner should confirm
are marked **(owner to confirm)**.

## 1. What learning may change

The ML layer **never changes astronomical calculations**. It may only
propose:

- rule weights (the `base_weight` of rules in `rules/library`), and
- horoscope factor weights (`factor_weight` in `horoscope/config/scoring_v1.yaml`).

Each horoscope area score is a sum of contributions keyed by factor id
(`gochar.jupiter`, `dasha.1.saturn`, `rule.<id>` ...). Every contribution is
linear in its factor weight, and `rule.*` contributions are also linear in
the rule weight. A learned weight set therefore re-scores a prediction by
rescaling the stored contributions (`learning/shadow.py`).

A test proves this matches a full recomputation with the tuned config. It
also shows the events, key dates and best day are identical
(`test_rescaling_matches_recomputation_with_tuned_config`). The engine and
the feature builder use the unchanged engine. The learning code has no
access to engine settings.

## 2. Training eligibility

| Birth time | Used for training |
| --- | --- |
| Rodden AA or A | yes |
| Birth certificate or hospital record | yes |
| Rodden C or DD (no source / conflicting data) | **no**, even if a certificate is claimed |
| Family memory, estimate, Rodden B | no |
| Self-reported "exact" with no stated source (app users) | no by default; `eligibility.accept_self_reported_exact` **(owner to confirm)** |
| No birth time | no |

Ineligible people are still imported for the console. The nightly export
counts them in the validation report under `excluded`.

## 3. Spreadsheet and case-file import

Format: `tests/golden/training_import_template.csv`, one row per event.
Script: `scripts/import_training_data.py`.

- **Validation.** Errors are reported as `row N, column C: problem`. If any
  row has an error, nothing is written by default; `--skip-invalid` imports
  only the people whose rows are all valid. A person with one bad row is
  never half-imported.
- **`person_ref`.** Must look like an id (letters, digits, `-` or `_`, at
  least one digit). The internal user id is a SHA-256 hash of it, and the
  console label (encrypted) is the ref itself.
- **Engine time accuracy.**
  - birth certificate / hospital record → `exact`
  - family memory → `approx_15min`
  - estimate → `approx_1hr`
- **Event source.**
  - `astrologer_case` → `astrologer`
  - `beta_user` / `other` → `import`
  - `verified` stays false until a reviewer sets it in the console.
- **Consent.**
  - Rows with `consent_training = no` are not imported.
  - If that person was imported before, their consent is withdrawn.
  - Imported consent is recorded with version `import-2026-11-v1`. The owner
    must keep the consent wording used when collecting the data
    **(owner to confirm)**.
- **Re-runs.** Importing the same sheet again adds nothing.
- **Astrologer case files.** Same format, with `source = astrologer_case`.

## 4. Event families

Models learn per family, not per event type: `learning/config/learning_v1.yaml`.

| Family | Event types | Life areas | Ages |
| --- | --- | --- | --- |
| marriage | marriage, engagement | love_marriage | 18-50 |
| separation | divorce | love_marriage | 18-70 |
| childbirth | childbirth | family, love_marriage | 18-50 |
| career_rise | first_job, job_change, promotion, business_start | career | 16-70 |
| career_setback | job_loss | career | 16-70 |
| relocation | relocation, foreign_travel | travel | 0-90 |
| property | property_purchase, vehicle_purchase | wealth, family | 18-90 |
| education | education_milestone | education | 5-40 |
| wealth_gain / wealth_loss | financial_gain / financial_loss | wealth | 16-90 |
| legal | legal_case | career, wealth | 16-90 |
| spiritual | spiritual_initiation | spirituality | 5-100 |
| health *(never surfaced)* | major_illness, surgery, accident | health | 0-100 |
| bereavement *(never surfaced)* | death_of_parent | family | 0-100 |

`other` is never used. Events with **year precision** are kept in the
snapshot but carry no monthly label. The 12 months of that year are masked
for the family (they can't be placed in a month).

## 5. Model A: rule weights (Beta-Binomial)

- **Prior.** Beta(base × 20, (1 − base) × 20) per rule × family.
- **Observations.** A rule's **Maha-Antar activation windows** (exactly
  those `rules.findings` reports) that:
  - ended before the training cutoff, and
  - lie inside the family's age range.
- **Counting.** An event of the family inside the window: α += 1. None:
  β += 1. A year-precision event counts only if its whole year is inside the
  window; a window that only partly overlaps such a year is skipped.
- **Weight.** Bounded to base × (1 ± 0.30). It applies only after 50
  windows. A rule's single engine weight is the observation-weighted mean
  over its applicable families.

**Lift mode is the default (owner to confirm).** Read literally, "weight =
posterior mean" estimates the *hit rate*: the chance that a 1-3 year window
contains, say, a job change. That rate is typically 5-30%, while base
weights are 0.5-0.8. So the literal posterior pins *every* weight to the
−30% floor. The planted-signal test cannot be passed that way
(`test_model_a_literal_mode_floors_every_weight` documents it).

Lift mode (`calibrate_to_base_rate: true`) works like this:

- It computes the posterior hit rate with a prior centred on the family's
  overall hit rate.
- It sets weight = base × (posterior rate / family rate).
- The prior is therefore still "base_weight with 20 pseudo-observations"
  (lift 1 = base), and the same bounds and minimum apply.
- With it, the planted rule rises to +30% and null data moves it by about
  6%.

Switch it off in the YAML to use the literal reading.

Rules that share the planted rule's dasha planets share its windows, so
they move with it. This is expected: windows, not rules, are what is
observed.

## 6. Horoscope factor weights (from check-ins)

- **Outcomes used.** `happened` = 1, `partly` = 0.5, `did_not_happen` = 0.
  `not_sure` is dropped at export. Thumbs up/down are never exported.
- **Credit.** Each answered prediction credits the factor groups that
  pushed its area score in the prediction's direction, in proportion to
  their share of that push.
- **Fitting.** Per (period, factor): the same Beta prior from the classical
  weight, ±30% bound, 50 observations, and lift mode.
- **Validation split.** Check-ins are split by window end: the earliest 75%
  are for training and the latest 25% are held out.

## 7. Model B: event timing (LightGBM)

- **Model.** One `LGBMClassifier` per family on monthly rows
  (`learning/features.py`), deterministic, single thread.
- **Time split.** Months in the last 3 years before the snapshot are held
  out.
- **Features.**
  - dasha lords, their houses, strength and lordships
  - transits of Jupiter, Saturn, Rahu, Ketu and Mars from the Moon and the
    Lagna
  - BAV/SAV bindus
  - the 40 most frequent active rules (strength) and the family's rule
    scores
- **Not features.** Age and gender are used only by the base-rate baseline.
- **Metrics.** ROC-AUC, precision@50, Brier score, 10-bin calibration
  curve.
- **Minimum data.** A family is fitted only with ≥ 20 train and ≥ 5 test
  positives.

## 8. Baselines and promotion gate

- **Baseline 1: classical unweighted rules.** Σ strength × direction of the
  active rules that bear on the family's areas (benefic +1, malefic −1,
  mixed +0.25; flipped for "bad news" families), all weights equal. For
  Brier and calibration it is turned into a probability by a one-feature
  logistic fit on train.
- **Baseline 2: age and gender base rate.** The monthly event rate by 5-year
  age band × gender on train, smoothed toward the family rate.
- **Gate.** The person-level bootstrap (1,000 resamples, seed 7) 95% CI of
  AUC(model) − AUC(baseline) must be above 0 against **both** baselines.
  People are resampled whole because their months are correlated.
- **Weights model.** Promotable only if something changed and every changed
  part (rule weights per evaluated family, factor weights on held-out
  check-ins) passes.
- **Timing model.** Promotable if every evaluated family passes.
- **Who promotes.** An admin always promotes; the job never does.

## 9. Pseudonymisation and snapshots

- **Training id.** A random id per person **per snapshot**. No mapping is
  stored, so snapshots can't be linked to accounts or to each other.
- **No personal fields.** No names, no notes, no prediction ids (they are
  uuid5 of the profile id).
- **Birth time.** Kept as the UTC instant, with historical offsets resolved
  by the engine.
- **Place.** Rounded to the GeoNames district (admin2) centroid,
  population-weighted, of the nearest populated place within 50 km
  (`scripts/build_district_index.py` → `data/places/districts.json.gz`).
  Otherwise the centre of a 0.25° grid cell (~28 km).
- **Content hash.** SHA-256 of the canonical sorted rows. Loading verifies
  it.
- **Storage.** Snapshots go to `data/training/`. S3 upload comes in Stage 9.
- **Consent timing.** Consent is read at run time, so a withdrawal excludes
  the person from the next run and every later one. Earlier snapshots are
  not rewritten; deleting old snapshots is part of the Stage 8 deletion
  flow.

## 10. Registry, shadow mode and the live flag

- **Model ids.** `weights-YYYYMMDD-<hash8>` and `timing-YYYYMMDD-<hash8>`.
  Statuses: `shadow`, `live`, `retired`. Every run is logged to MLflow
  (snapshot hash, parameters, metrics, baseline comparison, report).
  Weights identical to the classical ones are not registered.
- **Shadow scores.**
  - The newest `shadow` weights model scores every prediction stored from
    then on (`predictions.shadow`: model, score, kind, weights hash).
  - The weekly job back-fills recent classical predictions.
- **The `learning.live` flag** (table `app_flags`, audited):
  - It can be switched on only when a `live` model exists.
  - While it is on, horoscopes and findings use that model's weights and
    report its id as `model_version`.
  - The API reads the state at most every 30 s. On any database error it
    falls back to classical weights.
  - The timing model is reported but not used live (question timing is
    Stage 7A).

## 11. Rule discovery

Interface only (`learning/discovery.py`). Candidates go to the admin review
queue (`review_queue_items`, kind `rule_candidate`). Approving one records
the decision; an astrologer writes any rule into `rules/library` by hand.
