Read docs/BUILD_PROMPT.md and docs/PROGRESS.md. This is STAGE 7: feedback and life-event capture, and the ML learning layer running in SHADOW MODE. Stages 0-6 and 3A are complete. Do only this stage. Before starting, save this exact prompt to docs/prompts/stage-7.md. The ML layer must never change astronomical calculations; it only learns rule weights and the horoscope factor weights from Stage 6.

TASK 1 - LIFE EVENTS AND FEEDBACK
- Life event taxonomy (enum + en/hi names): marriage, engagement, divorce, childbirth, first_job, job_change, promotion, job_loss, business_start, relocation, foreign_travel, property_purchase, vehicle_purchase, education_milestone, major_illness, surgery, accident, death_of_parent, financial_gain, financial_loss, legal_case, spiritual_initiation, other.
- Event fields: type, date, date_precision (day/month/year), optional encrypted note, source (user, astrologer, import), verified flag.
- Onboarding support: batch submission of 3-5 past events.
- Prediction check-ins: after a prediction's window ends it becomes pending; answers: happened, partly, did_not_happen, not_sure. Thumbs up/down on horoscopes is stored separately as engagement and never used as an accuracy label.
- Consent: training_consent with timestamp and consent-text version; withdrawal excludes the user from the next and all future training runs.
- Internal endpoints for the console (events, feedback, consent); full user-facing API comes in Stage 8. Update openapi-v1.yaml and the mock.

TASK 2 - DATA IMPORT (my own data sheet)
- I am collecting data in a spreadsheet. Create tests/golden/training_import_template.csv with columns: person_ref (private id, never a name), date_of_birth, time_of_birth, place, lat, lng, tz, time_accuracy (birth_certificate / hospital_record / family_memory / estimate), rodden_rating (AA, A, B, C, DD; optional), gender (optional), event_type, event_date, event_date_precision, consent_training (yes/no), source (beta_user / astrologer_case / other). One row per event; a person with several events has several rows.
- scripts/import_training_data.py <file.csv>: validates every row with clear errors (row number, column, problem), creates console test profiles + events, skips rows without consent, and prints a summary. Only AA/A or birth_certificate/hospital_record times are used for training by default.
- Also accept the same format for astrologer case files.

TASK 3 - DATA PIPELINE (learning/pipeline.py, nightly Celery job)
- Export only consented people. Pseudonymise: random training id, no names, place rounded to district centroid, birth time kept. Write Parquet snapshots to data/training/ (S3 in production) with a content hash.
- Data validation report: excluded charts (time accuracy too low), events with year-only precision excluded from monthly models, duplicates, impossible dates.

TASK 4 - FEATURES (learning/features.py)
- One row per (person, month) from birth to the present: Maha/Antar/Pratyantar lords and their house lordships and placements; strength indicators; transits of Jupiter, Saturn, Rahu, Ketu and Mars from Moon and Lagna; Ashtakavarga bindus for those transits; active rule ids with strengths; age and gender (for the base-rate baseline only); label columns per event family.

TASK 5 - MODELS (learning/models/)
- Model A, rule weights: Beta(alpha, beta) per rule x event family, prior from base_weight with 20 pseudo-observations. Event inside an activation window -> alpha += 1; activation window confirmed with no such event -> beta += 1. Weight = posterior mean, bounded to +/-30% of base_weight, applied only after 50+ observations.
- Model B, event timing: LightGBM per event family predicting the probability of the event in a month. Time-based train/test split. Metrics: ROC-AUC, precision@k, Brier score, calibration curve.
- Also tune the Stage 6 horoscope factor weights within safe bounds, the same way.
- Baselines (mandatory): (1) classical unweighted rules; (2) a base-rate model using only age and gender. A model is promotable only if it beats both on held-out data with a bootstrap 95% confidence interval above zero improvement.
- Rule discovery: interface + admin review queue only (post-launch implementation).

TASK 6 - REGISTRY, SHADOW MODE, REPORTS
- Log every run to MLflow: data snapshot hash, parameters, metrics, baseline comparison. Model statuses: shadow, live, retired.
- Shadow mode: live responses use classical weights; shadow weights and shadow scores are stored next to each prediction for comparison. Admin flag learning.live switches to the promoted model and updates model_version
