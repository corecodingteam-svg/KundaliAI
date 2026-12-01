# Progress

Launch: **10 December 2026** · Code freeze: 7 December 2026 · Stage map: `CLAUDE.md` Part 9.

| Stage | Steps | Status | Date |
| --- | --- | --- | --- |
| 0 | 0: software setup, project scaffold | ✅ Done | 2026-11-10 |
| 1 | 1–2: place, time, D1 chart | 🟡 Built and tested; **independent golden references pending** (owner) | 2026-11-10 |
| 2 | 3–4: vargas, dashas, draft API spec + mock | 🟡 Built and tested; **independent golden references pending** (owner) | 2026-11-10 |
| 3 | 5–7: panchang, transits, Ashtakavarga, matching | 🟡 Built and tested; **independent golden references pending** (owner) | 2026-11-10 |
| 3A | Console part 1: test and validation console | ✅ Done (accuracy tools await independent references) | 2026-11-10 |
| 4 | 8 + database: rule engine, launch rules | 🟡 Built and tested; **astrologer review and references pending** | 2026-11-10 |
| 5 | 9: content, en + hi, i18n framework | 🟡 Built and tested; **native-speaker and astrologer review pending** | 2026-11-10 |
| 6 | 10–11: horoscopes, chart images | 🟡 Built and tested; **astrologer review of horoscopes pending** | 2026-11-11 |
| 7 | 12–13: feedback, life events, ML (shadow) | 🟡 Built and tested; **owner decisions + real data pending** | 2026-11-11 |
| 7A | 13A + console part 2: questions, backtest | 🟡 Built and tested, owner decisions applied; **astrologer check of topics + real events pending** | 2026-11-11 |
| 8 | 14–15: API v1, security, privacy | 🟡 Built and tested; **owner inputs pending** (service-account path, console web API key, grievance contact, lawyer review) | 2026-11-11 |
| 9 | 16–18: testing, deployment, handover | Not started | |




---

## Next: 4-day accuracy plan, then Stage 9 (agreed 2026-11-17)

Owner approved, before real people and astrologer input. Framed as
**measurement, not a promised improvement**: no accuracy percentage is
quoted until it is measured.

1. **Days 1-2, prediction checks without ground truth**
   - birth-time stability (shift the time ±5/15/60 min; how far windows move)
     and use it in the confidence label
   - 10,000 random births: age-prior dominance, how often "strong" appears,
     top-3 window coverage
   - how often each rule fires vs classical expectations; flag loose rules
   - factor ablation (dasha, double transit, bindus, rules, prior);
     horoscope variety and determinism
2. **Days 3-4, public data and the scorecard (Step 3)**
   - Wikidata (CC0) import: birth date/place + dated events (no birth
     time, so the "not measured" group); Astro-Databank only with
     Astrodienst's permission (owner may ask); no scraping; case books only
     with permission
   - Benchmark C: classical rules of thumb as a baseline
   - frozen held-out test set and fixed metrics (top-3 hit rate, distance,
     95% CIs, lift over random / age / classical) before any tuning
3. **Stage 9** starting by about 2026-11-23 (code freeze 2026-12-07).
4. Then real people (sheet, invite links) and the astrologer, measured
   with the same scorecard. Step 4 (blind astrologer) after launch unless
   time allows.




---

## Birth-chart reports (2026-11-18)

**Done.** Owner request: reports under the birth chart (7B part 1, in the
current system). ADR 0011 records the standards chosen.

- Rules 1.2.0 (329): Angarak, Vish, Gandmool, Paap Kartari (Lagna, Moon),
  Parivartana (Maha, Khala, Dainya); new rule conditions `nakshatra_in`,
  `parivartana`; texts and templates in en + hi.
- `engine/lifetime.py`: every Sade Sati cycle and phase, Dhaiya, and key
  events (dasha changes, returns, transits and eclipses on natal points).
- `content/reports/birth.py`: the report; `GET /v1/profiles/{id}/report`,
  `POST /v1/charts/preview/report` (tester); spec, Dart SDK, Bruno.
- Console: Kundali → **Reports** tab (Doshas, Yogas, Sade Sati & Dhaiya,
  Key events), en + hi.
- Tests: 1,502 passed (new rule, lifetime, report, API and console tests).
- For the astrologer: the new rules, the "notable" threshold and the
  choices in ADR 0011.

---

## Accuracy plan, days 3-4: scorecard and public cases (2026-11-17)

**Done.** Findings: `docs/reports/scorecard-findings.md`.

- `scripts/scorecard.py` + `horoscope/questions/scorecard.py`: engine vs
  A random, B age, C classical rules of thumb (`classical_v1.yaml`), by
  topic and birth-time group, 95% bootstrap intervals; fixed 70/30 dev/test
  split by person (test runs logged); planted-signal and pure-noise sanity
  checks; `--db` for collected people.
- Method flaw found and fixed: the event-centred backtest always puts the
  event mid-range, which handicaps the age baseline. New fair protocol
  `run_from_age` (asked from the start of plausible ages, 15 years).
- `scripts/fetch_wikidata_cases.py`: 50,802 public events (first marriage,
  first child; 46 countries; CC0; no names kept; local only).
- **Result** (no birth times): engine 8% vs random 7%, age guess 10%,
  classical 7%. At chance and below the age guess; test split agrees.
  Sanity checks pass. Accuracy with documented birth times is still
  unmeasured. Nothing tuned.
- Tests: 1,470 passed.

### Next

Stage 9 (deployment) from 2026-11-23. Owner decisions pending: whether to
give the age prior more weight (dev split only, confirm once on test), and
asking Astrodienst for Astro-Databank access (documented birth times).

---

## Accuracy plan, days 1-2: prediction audit and timing-2 (2026-11-17)

**Done.** `scripts/prediction_audit.py` (10,000 random births, 1,000 deep;
`horoscope/questions/audit.py`). Findings: `docs/reports/prediction-audit-findings.md`.

- Sound: answers are not just the age guess; dasha and the double transit
  drive them; house placements are even; no dead rules; daily horoscopes
  vary and are repeatable.
- Fixed in **timing-2** (weights unchanged): labels recalibrated (were 33%
  strong / 3% weak windows; now 20% / 30%); labels capped by birth-time
  accuracy (±15 min moves the best window by over a year in 25–29% of
  answers); windows within 2 points of the best are marked `close_to_best`
  (52% of answers), with a sentence in the answer (en + hi).
- For the astrologer: 98% of charts have a Dhana yoga, 87% a Raja yoga,
  52% a Pancha Mahapurusha yoga (counted from the Moon too); no definition
  changed.
- Tests: 1,466 passed (10 new audit tests). Spec, Dart SDK and Bruno
  regenerated (`close_to_best` on answer windows).

---

## Accuracy programme, Step 2: data collection (2026-11-16)

**Built and tested.** Owner decisions (ADR 0009, Step 2 addendum): our own
participant link page (no outside service); participant entries are
reviewed before they count; team entries count at once.

### Built

- Console **Data collection** page (en + hi): Progress, Quick entry, Import
  a sheet, Invite links, Review.
- 9 new console operations (`/v1/console/people`, `/imports`, `/invites`,
  `/submissions`, `/collection`) with en + hi examples; Dart SDK and Bruno
  regenerated.
- Participant page `/p/<token>` (en + hi): no JavaScript, no outside
  resources, strict CSP, one-time hashed tokens kept out of logs and Sentry,
  rate-limited; place chosen from a list; privacy and training consent with
  notice versions.
- Pending submissions are excluded from training exports and backtests;
  approval verifies and checks blind; rejection deletes.
- Importer: friends-and-family source, translatable row errors,
  `--verified` on the command line, birth key and source on imported people.
- Migration `a1b2c3d4e5f6` (`participant_invites`; `test_profiles.source`,
  `review_status`).

### Before sending links to people outside the team

- Set the **grievance contact** shown in the privacy notice
  (`KUNDALI_GRIEVANCE_CONTACT`; still the placeholder).
- Links work only on this computer or network until the staging server is
  deployed (Stage 9); set `KUNDALI_PARTICIPANT_BASE_URL` then.

---

## Accuracy programme, Step 1: blind checks on past events (2026-11-13)

**Built and tested.** Owner decisions recorded in ADR 0009 (addendum):
data from friends/family, astrologer cases and beta users (100+ people);
train on documented birth times only, measure documented and family-memory
times separately; first topics marriage, job, childbirth, relocation,
property; benchmarks A–D.

### Built

- `POST` / `GET /v1/console/profiles/{id}/validations` (tester role): the
  engine predicts blind as of 2 or 5 years before a past event, then the
  real month is scored (rank, hit in top 3, distance, random and age
  baselines, birth-time group). The event is saved as a life event, and the
  check as a validation result. Errors: `event_not_timeable`,
  `event_too_early` (en + hi).
- Intake **intake-2**: past-tense questions are flagged (`intake.past`).
- Console Ask tab: **Check a past event (blind)** mode with the result, the
  real month marked on the timeline and the person's history (en + hi).
- Training export: a person's validations are added to their latest batch
  backtest results (a single check no longer hides them).
- `scripts/i18n_check.py` now fails when a translation file has a YAML
  error. Before this, the file was skipped silently and the check passed.
  Found while adding this step: two error titles needed quoting.

### Next steps of the programme

- Step 2: data-collection tools (participant form/link, bulk entry).
- Step 3: accuracy scorecard with benchmarks A–C by topic and birth-time
  group.
- Step 4: blind astrologer comparison (benchmark D).

---

## Stage 8: API v1, authentication, security and privacy (2026-11-12)

**Built and tested; owner inputs pending.** Prompt: `docs/prompts/stage-8.md`.
Design decisions: ADR 0010. Setup from the owner: Firebase project
**`kundalipro`**, app built with **Flutter** (Dart SDK generated), service
account at a path outside the repo (set as `KUNDALI_FIREBASE_CREDENTIALS` in
the git-ignored `.env`; tests blank it so they never reach Firebase).

### Built

- **All 78 operations live** (`x-status: live`; none returns 501):
  - profiles CRUD (max 20, one `self`, `birth_time_source`)
  - kundali, D1-D60, SVG/PNG chart images
  - dasha timeline (cursor pages) + current (Vimshottari, Yogini)
  - findings, yogas, doshas, Ashtakavarga, transits
  - personal horoscope (computed once per period, stored with its
    predictions, cached encrypted until the period ends); generic horoscope
  - questions + history, including family profiles and the health outlook
    (Stage 7A decisions)
  - panchang (lat/lng or GeoNames `place_id`), matching
  - life events + onboarding batch, check-ins + pending, reactions
  - `GET /v1/me`, `GET /v1/notices`, `PUT /v1/me/privacy`,
    `GET/PUT /v1/me/consent`, `GET /v1/me/export`, `DELETE /v1/me`
  - devices (`POST`, `GET`, `DELETE`)
  - admin rules (list, enable/disable, reweight: new `ruleset_version`
    that live results use within 30 s) and templates
- **Conventions:** `Accept-Language` (en, hi, fallback en); `meta` on
  every response; disclaimer on all prediction content; RFC 9457 problems
  with stable codes and localised titles (12 new codes, en + hi); cursor
  pagination; weak ETags + `Cache-Control` + 304; brotli/gzip; routers stay
  thin (`api/user_services.py`, `api/account_services.py`).
- **Auth** (`api/auth.py`): Firebase ID tokens via firebase-admin; user
  created on the first call (atomic); `role` custom claim (tester/admin);
  `scripts/set_role.py <email-or-uid> <tester|admin|none>`. Dev-only
  shortcuts (`X-Dev-User`, `X-Dev-Role`, `X-Console-Token`) ignored outside
  `KUNDALI_ENV=dev`. Tester endpoints 404 in prod. Every foreign id → 404.
- **Console** signs testers in with Firebase in staging
  (`tools/console/firebase_auth.py`, tester/admin claim checked via
  `/v1/me`); env logins remain for local development only.
- **Hardening** (`api/middleware.py`, `api/ratelimit.py`): Redis rate
  limits per IP / user / heavy operation; 64 KB bodies; strict CORS list;
  security headers; date inputs limited to 1800-2399; database outage →
  503 `database_unavailable`; the API runs under gunicorn with uvicorn
  workers (120 s worker timeout).
- **Encryption keys** (`db/crypto.py`): AWS KMS envelope encryption in
  staging/prod (one KMS call at start-up, rotation by key id),
  `scripts/kms_data_key.py`; local key in dev; tested with a local KMS mock.
- **No PII in logs** (`api/observability.py`): structlog JSON; route
  templates only; key and pattern scrubbers; third-party log arguments and
  exception messages dropped; SQL parameters hidden; uvicorn access log off;
  Sentry `before_send` scrubber; Celery workers use the same pipeline.
- **Privacy:** versioned notices in en + hi (privacy + training consent),
  audit-logged consent changes, full JSON export, immediate hard deletion
  (cascades + per-profile cache registry), training snapshots pruned after
  30 days. `docs/PRIVACY.md`: DPDP readiness checklist and breach process
  (**to be confirmed with a lawyer**).
- **Output guard** (`api/output_guard.py`): banned-phrase / health-wording
  check on every prediction response at runtime.
- **SDK and collection:** Dart client `clients/dart/kundali_api`
  (`scripts/generate_sdk.py`, compiles with `dart analyze`: no issues);
  Bruno collection `clients/bruno` (82 requests: every app operation in en
  and hi; `local` and `staging` environments).
- **Docs:** `docs/API.md` (integration guide: Firebase sign-in, dev
  sign-in, onboarding flow, examples for every endpoint, error codes,
  caching), `docs/PRIVACY.md`, `docs/SECURITY.md` (OWASP API Top 10
  review), `docs/CONSOLE.md`, ADR 0010, `clients/README.md`.
- **Dependencies** (security upgrades, pip-audit): FastAPI 0.162 /
  Starlette 1.10, cryptography 50, Pillow 13, CairoSVG 2.9.1, Streamlit
  1.67, timezonefinder 9.2, pytest 9.2, pytest-benchmark 5.3.1, black 26,
  pre-commit 4.7; new: firebase-admin, structlog, sentry-sdk, brotli,
  boto3, schemathesis, pip-audit. Images now on Debian 13
  (`python:3.12.15-slim-trixie`) with `apt-get upgrade`.

### Found and fixed by the new tests

- Parallel first requests of a new user → 500 (unique-key race): atomic
  insert.
- Far-future dates (e.g. year 7853) → 500 after seconds of work: all dates
  range-checked.
- Database pool exhausted under load → 500: now 503 with `Retry-After`.
- uvicorn's supervisor killed busy workers (5 s ping) → dropped requests:
  gunicorn with a 120 s timeout.
- Log leaks closed: uvicorn access log (query strings), exception messages
  (Postgres `DETAIL` quotes key values), library log arguments.
- Spec corrections: 400 for malformed JSON, 404 for profile ids in bodies,
  naive local times and signed offsets.
- Reserved uid prefixes could have let a token impersonate internal users;
  emulator variable outside dev now refuses all tokens.

### Acceptance results

| Check | Result |
| --- | --- |
| Mac, full suite (incl. 2 browser tests) | ✅ **1374 passed**, 8 skipped (ML libraries that do not load on the Mac, as before), 0 failed |
| Linux CI-like container (Debian 13), 8 chunks + static checks | ✅ **1212 passed**, 11 skipped (`.gitignore` checks need a git checkout), 0 failed; ruff, black, mypy, `mypy --strict engine`, i18n (1550/1550 en + hi), hard-coded text, OpenAPI drift: all clean |
| Linux browser tests (Playwright → console container) | ✅ 2 passed |
| Schemathesis contract (Docker API, all 78 operations, ~6,200 generated cases: examples, coverage, fuzzing) | ✅ passed: no 5xx, every status documented, every response matches its schema |
| Firebase token tests (mocked RS256 tokens, real firebase-admin verification) | ✅ valid, expired, future, wrong project, wrong issuer, forged, unknown key, malformed, missing, wrong role, reserved uid, key endpoint down, emulator outside dev |
| User A vs user B on every user endpoint (discovered from the app) + lists, export, matching, reactions | ✅ always 404, nothing changed |
| PII in logs (full request set with distinctive birth data, DEBUG level) and Sentry scrubber | ✅ nothing found |
| Export and delete end to end | ✅ export complete; every row gone after delete; audit kept |
| pip-audit | ✅ runtime (API image) dependencies: **no known vulnerabilities**. All groups: 8 advisories in `virtualenv` 21.14.5 (dev-only, via pre-commit; fix needs `packaging>=26.3`, blocked by MLflow 2.22): **owner decision** |
| Trivy (api, worker, console images) | ✅ **0 CRITICAL, 0 fixable HIGH**; Python packages: 0. 54 HIGH (16 Debian 13 CVEs) have **no fix released** (util-linux mount tools, X11 libs pulled in by Cairo, sqlite, ncurses, systemd-homed, expat, perl Archive::Tar): none reachable (non-root, no mounts, no X server, no sqlite, no untrusted XML); re-scan weekly |
| Dart SDK | ✅ `dart analyze`: no issues; README example compiles |
| Docker memory | 8 GB shared with other projects was not enough for parallel heavy runs (Docker hung once). **Recommend 12 GB** in Docker Desktop. |


### Owner decisions and inputs

1. **Enable Firebase Authentication** for `kundalipro` (console → Build →
   Authentication → Get started) and the sign-in providers: Email/Password
   (testers) plus the app's (Phone / Google). Today Firebase answers
   `CONFIGURATION_NOT_FOUND`, so no one can sign in yet.
2. **Firebase Web API key** (Project settings → General) for the staging
   console's sign-in (`KUNDALI_FIREBASE_WEB_API_KEY`).
3. **Tester/admin accounts:** send their emails; roles via
   `scripts/set_role.py` (service account now configured).
4. **Grievance officer contact** for the privacy notice (placeholder now).
5. **Lawyer review** of the privacy and consent notices (en + hi) and the
   DPDP items in `docs/PRIVACY.md`: children's profiles, breach timelines,
   sub-processors (Firebase, Sentry region, AWS).
6. **Web origins** for CORS (`KUNDALI_CORS_ORIGINS`) when the web app has
   a domain.
7. **Limits:** 600 req/min per IP, 300 per user, 30 heavy per user: OK?
8. **Revocation check** (`KUNDALI_FIREBASE_CHECK_REVOKED`): off by default
   (one extra Firebase call per request); tokens expire within an hour.
9. **Deletion** is immediate (no grace period) and training snapshots are
   kept 30 days: confirm.
10. **virtualenv** dev-only advisory: accept until the MLflow 3 upgrade, or
    schedule that upgrade.
11. **Sentry:** DSN and data region, when you want error reporting.

### Next stage

**Stage 9 (Steps 16-18):** testing (golden set, load), deployment (AWS
ap-south-1, Terraform, KMS, Secrets Manager), monitoring and handover.

---

## Stage 7A owner decisions (2026-11-11)

Applied in "Stage 7A: apply owner decisions". Details: ADR 0009 §10.

1. **Topic definitions, karakas, vargas, age ranges, cut-offs:** defaults
   kept. The astrologer reviews ADR 0009 and sends changes later.
2. **Health outlook:**
   - New topic `health_wellbeing`: 1st and 6th houses and their lords.
     No karaka, varga, age prior or delay checks; never backtested.
   - Gentle templates (`summary.health`, en + hi). Every health answer
     ends with "…not medical advice. For any health concern, please see a
     doctor."
   - Still refused: specific diseases, diagnosis, treatment, surgery
     outcomes, "will I fall ill", death and lifespan.
3. **Family profiles:**
   - A question about another person is answered only when asked on one of
     the user's saved family profiles (`relation != self`; tester preview
     `relation: family`). On the user's own profile it is refused, asking
     them to select the family profile.
   - Same refusals and disclaimer apply; answers carry `about: family`.
   - The console Ask tab has a "whose chart" choice.
   - "son"/"daughter" are no longer childbirth keywords.
4. **Backtests** keep documented birth times only: approved.
5. **Timing-weight learning** in shadow mode from 50+ check-ins or backtest
   events per topic: approved.
6. **Classifier examples** are marked SELF-WRITTEN in
   `tests/questions/questions_en_hi.yaml`; real questions to follow.

Also:
- The "ask a question for a saved profile" browser test now uses
  240-second timeouts.
- Tag `stage-7` added on `a014c6e`.
- Versions: topics **1.1.0**, template set **1.3.0**.

New tests:
- health questions answered (3 en + 3 hi) and specific medical ones refused
  (3 en + 2 hi)
- every health answer carries the doctor note and has no disease wording or
  banned phrases
- family questions (3 en + 3 hi): refused on the user's own profile,
  answered on a family profile with `about: family`; sensitive questions
  stay refused on family profiles
- API preview with `relation`

Results:

| Check | Mac | Linux (CI-like container) |
| --- | --- | --- |
| ruff, black, mypy --strict engine, mypy ., i18n (1,529 keys, 0 missing), hard-coded text, OpenAPI current | ✅ | ✅ |
| Full suite (`-m "not network"`) | ✅ **1271 passed**, 8 skipped (as before), **0 failed**, including both browser tests in the full run | ✅ **1129 passed**, 3 skipped (7 chunks, as before) |
| Playwright (incl. ask a question for a saved profile, en + hi) | ✅ | ✅ 2 passed |

---

## Stage 7A: Questions and backtesting (2026-11-11)

**Built and tested.** Prompt saved in `docs/prompts/stage-7a.md`. Choices
and sources: ADR 0009 (for the astrologer).

Stage 7's work was still uncommitted at the start of this stage. It was
committed on its own first ("Stage 7 complete: …"), so this stage's commit
holds only Stage 7A.

**Guarantee.** Timings come only from engine calculations: dasha,
transits, Ashtakavarga and rule findings. The optional LLM (off by default)
may only classify the question into `{topic, question_type, time_range}`
from fixed lists. A test checks that anything else it returns is discarded.

### Built

- **Intake (Task 1)**, `horoscope/questions/intake.py`, config
  `intake_v1.yaml`.
  - 11 topics; types when / will / period_outlook; ranges such as "next 2
    years", "इस साल", "by 2029" (native digits too).
  - Keyword and phrase rules in en, hi and romanised Hindi. The general
    outlook topic is a fallback.
  - Low confidence → `needs_topic` with the topic list.
  - Polite refusals (en + hi) for death, lifespan, health/medical,
    lottery/betting, harming others and questions about another person.
- **Topics (Task 2)**, `rules/library/questions/*.yaml` (`topics 1.0.0`).
  Each topic has houses with relevance, karakas (neutral, plus traditional
  gender-specific as a setting), a varga, supporting/obstructing rule ids,
  delay checks, an age prior and the life-event types for backtests.
  Sources per topic: ADR 0009 §3.
- **Timing engine**, `horoscope/questions/timing.py`, config
  `timing_v1.yaml` (`timing-1`).
  - Significators ranked by role × relevance × strength.
  - Month-by-month scores over 1-180 months (default 60): dasha
    (Maha/Antar/Pratyantar significators, affliction), Jupiter–Saturn
    double transit from Lagna and Moon, Ashtakavarga bindus, rule
    activation windows, and an age prior that is never decisive on its own.
  - Factors are centred, so 50 is a typical month for that chart.
  - Top 3 windows (max 6 months each) with strong / moderate / weak
    indicators, template reasons and delaying factors.
  - About 30 ms for 5 years and 40 ms for 15 years.
- **Answers**, `horoscope/questions/answer.py`.
  - All text from templates (`content/templates/{en,hi}/questions.yaml`, 3
    variants each; template set **1.2.0**) and i18n
    (`content/i18n/{en,hi}/questions.yaml`).
  - Deterministic ids. Likelihood labels, never percentages. Disclaimer
    always. Optional "working" block.
- **Storage.**
  - Migration `d8e9f0a1b2c3`: `questions` (text and payload encrypted),
    `predictions.question_id` + `topic`, `backtest_runs`,
    `backtest_results`.
  - Every stored answer adds one prediction per window. Check-ins ask "Did
    anything happen about {topic} between … and …?".
- **API (Task 3).**
  - Live, tester role:
    - `POST /v1/questions/preview`
    - `POST/GET /v1/console/profiles/{id}/questions`
    - `POST/GET /v1/console/backtests`, `GET /v1/console/backtests/{id}`
  - `POST/GET /v1/profiles/{id}/questions` have their final contract, with
    examples, and return 501 until Firebase auth (Stage 8), like the other
    user endpoints.
  - OpenAPI re-exported with engine-computed en + hi examples (1247 KB);
    `docs/API.md` updated.
- **Console (Task 4).** Ask a Question tab:
  - question box, topic/type/range/as-of/karaka settings
  - detected topic, window cards, Altair timeline with windows coloured,
    reasons, delaying factors, versions and raw JSON
  - **Show working**: significators, afflictions, dasha periods,
    double-transit months, factor contributions per window
  - optional "save as prediction" for console subjects
  - Agree/Disagree/Unsure verdicts saved to `review_notes` (agree counts as
    correct on the dashboard)
- **Backtest (Task 5).**
  - `horoscope/questions/backtest.py` (pure Python): rank, top-1/top-3,
    distance, random and age-based baselines, Wilson and bootstrap
    intervals, "not yet reliable" under 30 events.
  - Console **Backtest** page.
  - `scripts/run_backtest.py` writes an HTML report and stores the run.
    `--synthetic planted|null` is a self-check.
  - Results and question check-ins flow into the training export as
    separate tables (`backtests.parquet`, `question_feedback.parquet`),
    consented people only. The shadow re-scorer skips question predictions.

### Tests

| Check | Mac | Linux (CI-like container) |
| --- | --- | --- |
| ruff, black, mypy --strict engine, mypy . | ✅ | ✅ |
| i18n (1,523 keys en + hi, 0 missing), hard-coded text, OpenAPI current | ✅ | ✅ |
| Full suite (`-m "not network"`) | **1259 passed**, 8 skipped (as Stage 7: empty golden sets, no Cairo, no libomp), **1 failed**: the new browser test (see note) | ✅ **1118 passed**, 3 skipped (mock/browser tests deselected as before; run in 7 chunks because of Docker memory) |
| Classifier: 50 en + 50 hi questions → right topic and type; 10 + 10 sensitive refused; unclear ones ask for a topic; LLM output strictly validated | ✅ | ✅ |
| Determinism: same chart, question, versions → byte-identical answer (same process and a fresh process) | ✅ | ✅ |
| Answer text: no banned phrases, no percentages, disclaimer always (11 topics × 3 types × en/hi) | ✅ | ✅ |
| Synthetic backtest, planted pattern: better than random and age baselines (both 95% intervals > 0) | ✅ | ✅ |
| Synthetic backtest, random events: no improvement (interval includes 0) | ✅ | ✅ |
| DB: stored questions idempotent, window predictions, check-ins, backtest runs, consent withdrawal excludes from the next backtest and export, models match migrations | ✅ | ✅ |
| Console AppTest: Ask a Question (en + hi, show working, verdict saved) and Backtest page (en + hi) | ✅ | ✅ |
| Playwright: saved profile → "When will I get married?" and "मेरी शादी कब होगी?" → windows, reasons, timeline chart | ✅ (see note) | ✅ 2 passed |

**Note on the 1 Mac failure.** The new browser test timed out once at the
very end of the 5-minute full run. That was right after I restarted the
Docker services, so the console was under load. Run on its own it then
passed 5 times in a row, and it passed in the Linux container. I am
reporting it rather than hiding it: if it recurs in a full run, the timeouts
need raising.

### Backtest on real data

Ran `scripts/run_backtest.py` (5 and 2 years before) against the local
database on 2026-11-11.

- **Result: 0 events.** The database has no imported people, life events
  or consent yet: 0 users, 0 events.
- **Not yet reliable** (fewer than 30 events): no accuracy can be stated.
- Reports: `data/reports/backtest-real-2026-11-11.html` and
  `backtest-real-2y-2026-11-11.html` (git-ignored).
- For comparison, the synthetic self-check
  (`--synthetic planted --synthetic-people 60`) gives:
  - 55 events, top-3 hit rate 34.5% (95% CI 23.4–47.8%)
  - random windows 11.1%, age-based 9.1%: "better than both baselines"
  - this only shows the measurement works; it says nothing about real
    accuracy

### Open issues / owner actions

1. **Astrologer check (ADR 0009):**
   - topic houses and weights, and karakas (Rahu/Moon for foreign travel,
     Mars/Venus for property)
   - D4 for foreign settlement; D1 for legal matters (D6 is not computed)
   - supporting/obstructing rules and age priors
   - the confidence thresholds (calibrated so about 20% of windows are
     "strong")
2. **Decisions (answered 2026-11-11, see "Stage 7A owner decisions"
   above):**
   - **Health questions** are refused as medical. The topic list has no
     health topic. Should "How will my health be next year?" get a
     general, non-diagnostic outlook instead?
   - **Questions about another person** are refused, and the user is asked
     to use that person's profile. Should the app instead let them pick a
     family profile, which the API already supports (max 20 profiles)?
   - **Backtest birth times:** the default is training-eligible times only
     (Rodden AA/A or documented). Keep it?
   - **Timing-weight learning:** train once there are 50+ check-ins or
     backtest events per topic?
   - **Classifier examples:** the 50 + 50 test questions were written by
     me. Please send real user questions (en + hi) so we can measure the
     classifier on an independent set.
3. **Real data:** see "Backtest on real data". Nothing can be said about
   accuracy until 30+ verified events per topic exist.
4. User-facing question endpoints go live with Firebase auth (Stage 8).
5. Docker memory (see the Tests note). Raising Docker Desktop to 12 GB would
   let the Linux suite run in one go.
6. GitHub push still waits for `gh` login and a remote.

**Run the backtest yourself:**

```bash
uv run python scripts/run_backtest.py --years-before 5
uv run python scripts/run_backtest.py --topic marriage --years-before 2
```

The HTML report goes to `data/reports/backtest-<time>.html` (or `--out`).
The run also shows on the console Backtest page.

**Next:** Stage 8 (API v1, security, privacy).

---

## Stage 7: Life events, check-ins and the learning layer, shadow mode (2026-11-11)

**Built and tested.** Prompt saved in `docs/prompts/stage-7.md`.

**The pasted prompt was cut off** mid-sentence in Task 6, after "updates
model_version". The rest was taken from CLAUDE.md Step 13: the weekly
retraining report and the acceptance criteria. Please check nothing else was
intended.

Choices: ADR 0008. Runbook: `docs/LEARNING.md`.

**Guarantee.** Learning never changes astronomical calculations. It only
proposes rule weights and Stage 6 horoscope factor weights, by rescaling
stored score contributions. A test shows this equals a full recomputation
with the tuned config, with an identical sky.

### Built

- **Life events and check-ins (Task 1).**
  - Taxonomy: 23 types, en + hi names.
  - Event fields:
    - type and date
    - precision (day/month/year; stored as the first day)
    - encrypted note
    - **source** (user/astrologer/import)
    - verified
  - Onboarding batch of 3-5 events, all or nothing.
  - Future dates, dates before birth and duplicates are refused, compared at
    the event's own precision.
  - **Check-ins.**
    - A prediction becomes pending once its window has ended; earlier
      answers get 409 `feedback_not_due`.
    - Answers: happened, partly, did_not_happen, not_sure. They can be
      revised.
  - **Thumbs up/down.** Stored in their own table (`horoscope_reactions`)
    and never exported or used as labels.
  - **Consent.** Flag, timestamp, text version `2026-11-v1` (text in en +
    hi), audited. Read at run time, so a withdrawal excludes the person
    from the next and every later run (tested).
  - Migration `c7d8e9f0a1b2`. A new test checks the models match the
    migrations.
- **Internal console API (live, tester role).** 15 operations under
  `/v1/console/` for subjects, events, batch, verify, delete, consent,
  stored horoscopes, predictions (live + shadow score), pending check-ins,
  feedback, reactions and the learning summary. They refuse app users'
  profiles.
- **Admin API (live).**
  - `learning.live` flag (409 without a live model)
  - model registry list / promote (409 unless promotable) / retire
  - weekly report
  - review queue list and decide
- **User-facing drafts (Stage 8).** Events batch and horoscope reactions
  are new; feedback and consent descriptions are updated.
- **OpenAPI.** Re-exported with en + hi examples for every new operation.
  Spec 1079 KB; mock serves all 135 examples. Stage 6's horoscope and
  image endpoints were still marked `draft`; they are now `live`, and the
  tester-only previews are `x-internal`.
- **Import (Task 2).**
  - `tests/golden/training_import_template.csv` and
    `scripts/import_training_data.py`.
  - Every row validated with `row N, column C: problem`; nothing is written
    if any row fails (or use `--skip-invalid`).
  - Rows without consent are skipped, and withdraw consent for people
    imported earlier.
  - Creates console test profiles + birth profiles + events; re-runs are
    idempotent.
  - Places are resolved offline when lat/lng/tz are empty.
  - Same format for astrologer case files. Only AA/A or certificate/hospital
    times count for training.
- **Pipeline (Task 3)**, `learning/pipeline.py`, nightly 02:30 IST.
  - Consented people only.
  - Random training id per snapshot; no names, notes or prediction ids.
  - Place rounded to the GeoNames district centroid
    (`scripts/build_district_index.py`; 36,188 districts), 0.25° grid
    fallback.
  - Birth time kept as UTC.
  - Parquet with SHA-256 content hash, verified on load.
  - Validation report: people excluded (by reason), duplicates and
    impossible dates removed, year-only events excluded from monthly
    models, check-ins without an answer.
- **Features (Task 4)**, `learning/features.py`. One row per person-month,
  about 750 rows per person in under a second. Columns:
  - Maha/Antar/Pratyantar lords, their houses, strength and lordships
  - transits of Jupiter/Saturn/Rahu/Ketu/Mars from the Moon and the Lagna,
    with BAV/SAV bindus
  - active rules with strengths
  - age and gender (baseline only)
  - label and mask per event family (14 families, config file)
- **Models (Task 5)**, `learning/models/`.
  - **Model A:** Beta-Binomial per rule × family over Maha-Antar activation
    windows; prior from base_weight with 20 pseudo-observations, ±30%,
    ≥ 50 observations.
  - **Factor weights:** tuned the same way from check-ins.
  - **Model B:** LightGBM per family, time-based split (last 3 years held
    out). ROC-AUC, precision@50, Brier, calibration curve.
  - **Baselines:** classical unweighted rules and an age/gender base rate.
    The gate is a person-level bootstrap 95% CI above zero against both.
  - **Rule discovery:** interface plus review queue only.
- **Registry and shadow mode (Task 6).**
  - Every run is logged to MLflow: snapshot hash, parameters, metrics,
    baseline comparison, report.
  - Models are `shadow` / `live` / `retired`.
  - The newest shadow model's score is stored next to every prediction
    (back-filled weekly).
  - `learning.live` + a promoted model switch horoscopes and findings to
    the learned weights and set `model_version`. The state is cached 30 s
    and falls back to classical if the database is down.
  - Weekly job Sunday 03:30 IST writes the report to
    `data/training/reports/<date>.md` and the admin endpoint.
- **Console.** New **Events & feedback** and **Learning** pages, en + hi.
- **Infra.**
  - Worker writes to `data/training` (compose volume).
  - CI installs the `ml` extra and `libgomp1`.
  - mypy ignores untyped sklearn/lightgbm/mlflow.
  - A test proves the API never imports numpy, polars, sklearn, lightgbm or
    mlflow (the API image has no ML extra).

### Tests

| Check | Mac | Linux (CI container) |
| --- | --- | --- |
| ruff, black, mypy --strict engine, mypy . | ✅ | ✅ |
| i18n (1,375 keys en + hi), hard-coded text, generated files, OpenAPI current | ✅ | ✅ |
| Full suite (`-m "not network"`) | ✅ **1185 passed**, 8 skipped (2 empty golden sets, 4 PNG: no Cairo, **2 LightGBM: no libomp**) | ✅ **1055 passed**, 2 skipped (mock and browser tests deselected, as before; **LightGBM tests ran**) |
| Synthetic data, planted signal: Model A raises the planted rule to the +30% bound, the largest relative rise | ✅ | ✅ |
| Synthetic data, planted signal: LightGBM beats both baselines (CI > 0), report deterministic | skipped | ✅ |
| Null data: nothing promotable; planted rule moves about 6% | ✅ (Model A) | ✅ (all) |
| Factor weights follow planted check-in signal, stay within ±30%, nothing below 50 observations | ✅ | ✅ |
| Export: no names, place rounded, UTC birth time, random ids per run, validation counts, hash tamper detected | ✅ | ✅ |
| Consent withdrawal removes the person from the next export (API + repo) | ✅ | ✅ |
| Switching `learning.live` changes scores and `model_version` (meta, versions, /v1/version); off restores identical output; same sky | ✅ | ✅ |
| Events/batch/check-in rules, reactions kept apart, importer idempotent + withdrawal, console refuses app users | ✅ | ✅ |
| Weekly job end to end (registry, MLflow file store, report, shadow back-fill, admin report) | ✅ | ✅ |
| Real worker container: export + weekly retrain against the compose MLflow server and `data/training` | ✅ (empty data → `insufficient_data`) | n/a |
| Mock server: all examples en + hi | ✅ 135 | n/a |
| Console AppTest (Events & feedback, Learning; en + hi, no missing keys); Playwright smoke | ✅ | not rerun |

### Open issues / owner actions

1. **Decisions needed** (ADR 0008):
   - **Lift vs literal posterior.** Taken literally, "weight = posterior
     mean" sends every rule weight to the −30% floor: hit rates (5-30%)
     are far below base weights (0.5-0.8). The planted signal then can't be
     recovered (a test documents this). Lift mode is the default; the
     literal reading is one setting away. Please confirm.
   - **App users with a self-reported "exact" time** and no stated source
     are excluded from training by default. Should they count?
   - **Rodden C/DD** are excluded even with a claimed certificate. OK?
   - **Import consent version** `import-2026-11-v1`: keep the wording you
     used when collecting the sheet.
   - **Event families and age ranges** in `learning/config/learning_v1.yaml`
     (e.g. engagement counted with marriage).
2. **Real data.** Nothing is learned yet. The first real report will say
   `insufficient_data` until about 20+ events per family exist before the
   held-out period.
3. **macOS host.** LightGBM needs `brew install libomp`. On Darwin 27,
   SciPy's compiled module also fails to load (dyld error), so scikit-learn
   doesn't import on the host. Model B tests run in the Linux container and
   in CI.
4. **Production storage.** Snapshots go to `data/training/`. S3 upload and
   deleting old snapshots for withdrawn or deleted users are Stage 8/9.
5. **Admin identity.** Admin endpoints still use `X-Dev-Role: admin` (dev
   only); audit entries say `admin` until Firebase claims (Stage 8).
6. **Docker memory.** The Linux full run was OOM-killed twice while other
   projects' stacks were up. It passed after stopping this project's idle
   services.
7. GitHub push still waits for `gh` login and a remote.

**Next:** Stage 7A (question answering, backtesting, console part 2) or
Stage 8 (API v1, security, privacy).

---

## Stage 6: Horoscopes and chart images (2026-11-11)

**Built and tested.** Prompt saved in `docs/prompts/stage-6.md`. Choices:
ADR 0007. Review file: `docs/review/horoscopes_review.md`.

### Built

- **Period scoring** (`horoscope/scoring.py`): 0–100 per life area for daily,
  weekly (Sunday–Saturday), monthly, quarterly and yearly periods. Factors:
  - gochar from the Moon (and Lagna), centred so a neutral sky scores 50
  - Ashtakavarga bindus
  - Maha/Antar/Pratyantar lords (strength, lordship, placement)
  - yogas and doshas whose activation windows overlap the period
  - Sade Sati / Dhaiya, retrogrades, eclipses, Chandrashtama

  Each contribution keeps a factor id (e.g. `gochar.jupiter`,
  `dasha.2.venus`, `rule.yoga.gaja_kesari`). Weights live in the versioned
  `horoscope/config/scoring_v1.yaml` (`scoring-1`), ready for Stage 7 tuning.
- **Key dates** (weekly and longer): best and most challenging day per area
  (Moon house, tithi, tara), plus ingresses, stations and eclipses.
- **Generic** = Moon sign as Lagna, transits only. **Personal yearly** =
  Varshphal-lite: `engine/varshphal.py` (sidereal solar return, annual chart,
  Muntha). Engine **0.4.0**.
- **Builder** (`horoscope/builder.py`): every output field the prompt lists.
  - Lucky colour, number and hora window follow documented rules (ADR 0007 §4).
  - All text comes from templates (template set **1.1.0**, new
    `horoscope.yaml`, en + hi, 3+ variants, deterministic).
  - Predictions use deterministic uuid5 ids and carry the factor/rule ids
    behind them.
- **LLM rephrasing** (`horoscope/llm.py`): off by default. A guard rejects
  added numbers, months, planets, signs and life-area terms, wrong script,
  banned phrases and over-long replies, then falls back to the template.
  Rejection rate is logged. Model `claude-opus-5-5` (optional extra `llm`).
- **Persistence**:
  - migration `b6c1d2e3f4a5` adds `scoring_version` and a unique horoscope
    identity index
  - `HoroscopeRepo` (idempotent)
  - `PredictionRepo.save_from_horoscope` (idempotent)
- **Workers**:
  - Beat in IST: daily 21:00, Saturday 21:00, 25th, quarterly 7 days ahead,
    15 Dec, watchdog 23:00
  - generation is idempotent, retries 5 times, and caches in Redis until the
    period ends plus a DB row
  - watchdog logs an error and increments a Redis metric
  - personal cache is encrypted, keyed by subject + period + language +
    all versions
- **API**:
  - `GET /v1/horoscope/{moon_sign}` is now live (served from cache, CDN headers)
  - internal endpoints: `GET /v1/horoscope/{moon_sign}/preview`,
    `POST /v1/horoscope/preview`, `POST /v1/charts/preview/image`
  - en + hi examples are computed by the engine; spec 959 KB
- **Chart images** (`render/`):
  - North Indian and South Indian, any varga, light/dark, optional degrees
  - markers for retrograde, combust, exalted (+) and debilitated (−);
    Lagna marked
  - embedded Noto WOFF subsets chosen from the language metadata
  - English SVG ~9 KB, Hindi ~27 KB
  - PNG at 1×/2×/3× via CairoSVG, with labels shaped by HarfBuzz and drawn
    as outlines (Cairo cannot shape Devanagari)
- **Console**:
  - Horoscope tab: generic and personal side by side, area chart, key dates,
    lucky factors, do's/don'ts, remedies, predictions with verdicts,
    versions, raw JSON
  - Charts tab uses the production renderer via the API, with SVG/PNG
    download
- **Dependencies (owner-approved)**:
  - `fonttools==4.58.4` (dev only, builds font subsets)
  - `uharfbuzz==0.50.2` (extra `render`)
  - API and console images: `libcairo2` and the `render` extra
  - CI installs both

### Tests

| Check | Mac | Linux (CI container) |
| --- | --- | --- |
| ruff, black, mypy --strict engine, mypy . | ✅ | ✅ |
| Full suite (`-m "not network"`) | ✅ **1060 passed**, 6 skipped (2 empty golden sets, 4 PNG tests: no Cairo on the Mac) | ✅ **970 passed**, 96 skipped (mock and browser tests are off in this command, as before; PNG tests ran) |
| Determinism: byte-identical horoscope JSON (same process and a fresh process); review file identical on Mac and Linux | ✅ | ✅ |
| All generic horoscopes for one day (120 = 12 signs × 5 periods × 2 languages) < 60 s | ✅ ~3–4 s | ✅ |
| Personal daily, uncached < 500 ms | ✅ ~0.2 s | ✅ |
| LLM guard rejects added date, number, month, planet, sign, area, wrong script, banned phrase, empty, too long, API error | ✅ | ✅ |
| Banned phrases absent from all generated horoscopes (60 generic + 5 personal per language) | ✅ | ✅ |
| Beat jobs at the right IST times; jobs-due calendar; generation idempotent (24 generated, then 24 skipped); watchdog alerts | ✅ | ✅ (real worker: 24 generated, rerun 0, DB 12 + 12 rows) |
| SVG snapshots (North/South × en/hi × light/dark); every SVG < 30 KB; Hindi glyphs covered by the embedded fonts; outline shaping of conjuncts | ✅ | ✅ |
| PNG 1×/2×/3×; Hindi PNG checked visually (conjuncts and vowel signs correct) | skipped | ✅ |
| Console AppTest (Horoscope tab, en + hi, no missing keys) and Playwright (Horoscope tab, en + hi) | ✅ | ✅ |
| DB: horoscope save idempotent, predictions stored once with versions | ✅ | ✅ |

### Open issues / owner actions

1. **Astrologer review** of `docs/review/horoscopes_review.md`, which shows
   5 charts × 5 periods × en/hi plus the 12 generic daily horoscopes. The
   weights are a first, classical-table calibration and will be tuned in
   Stage 7.
2. **Decisions needed**:
   - **Lucky planet rule:** the Mahadasha lord can win for personal
     horoscopes. Rahu/Ketu then give grey/brown and fall back to the day
     lord's hora. Is that acceptable?
   - **Prediction thresholds:** positive ≥ 65 and caution ≤ 38. A daily
     horoscope often has 2–4 predictions. Fewer, stronger ones?
   - **Personal lucky time** uses the birth place. Should it use the
     current place once the app sends it?
3. **Not yet modelled:** Vedha, Tajika aspects, Varshesha, Mudda dasha
   (post-launch, ADR 0007).
4. Personal `GET /v1/profiles/{id}/horoscope` and the profile chart image
   endpoint need stored profiles (Stage 8). The builders and cache are
   ready.
5. **Monitoring:** the watchdog metric is a Redis counter for now.
   Prometheus export comes in Stage 9.
6. **Docker memory** is still tight for the Linux browser test. Raising
   Docker Desktop to 12 GB would remove the need to stop services.
7. **GitHub push** still waits for `gh` login and a remote.

**Next:** Stage 7 (feedback, life events, ML learning layer in shadow mode).

---

## Stage 5: Content and languages (2026-11-10)

**Built and tested.** English and Hindi are complete; any other language is
added with files only and runs with English fallback. Translator guide:
`docs/LANGUAGES.md`. Choices: ADR 0006.

### Built

- **i18n framework** (`content/i18n.py`, `content/icu.py`, `content/text.py`):
  - packs per language in `content/i18n/<code>/*.yaml` (1,158 keys each in
    `en` and `hi`)
  - fallback exact tag → base language → English; each miss logged once and
    kept in a missing-translations report; never raises (broken ICU or an
    unreadable pack file included)
  - ICU MessageFormat (plural, selectordinal, select, number) on Babel's
    CLDR rules; locale dates and lists; Hindu date ("कार्तिक शुक्ल प्रतिपदा")
  - script safety: NFC everywhere, grapheme-safe truncation (Devanagari
    conjuncts, emoji, Urdu), RTL flag, Latin or native digits
  - metadata for all 22 scheduled languages + Nepali in
    `content/i18n/languages.yaml` (native name, script, direction, Noto font,
    numerals, status)
- **Names translated**: 12 signs, 9 planets (+ outer), 27 nakshatras, 30
  tithis, 27 yogas, 11 karanas, weekdays, lunar months, 12 houses (ordinals,
  named lords लग्नेश … द्वादशेश, topics), life areas, every yoga and dosha
  (321 rules, incl. 252 generated lordship/placement names), koota names and
  values, Manglik severity, 23 life-event types, errors, disclaimers.
- **No hard-coded text left.** Rule reasons are now messages
  (`rules.models.Msg`: key + typed arguments), rendered per language by
  `content/messages.py`. Remedies, dosha wording, matching explanations,
  error titles, disclaimer and every console label go through i18n.
  `scripts/check_hardcoded_text.py` (CI) fails on English prose in code.
- **Templates** (`content/templates/<lang>/`, Jinja2 in YAML, version 1.0.0):
  107 entries / 321 variants per language. Rule text = rule meaning wrapped
  in a strength frame (strong / moderate / weak / cancelled). Also life-area
  summaries (4 score bands) and period openings (daily … yearly, for Stage 6).
  Deterministic variant from sha256(user id or Moon sign + date + key).
  Sandbox rendering; variables checked statically.
- **Safety**: banned phrases per language (`content/safety/banned_phrases.yaml`,
  e.g. guaranteed, definitely will, death; निश्चित रूप से, मृत्यु; allows
  महामृत्युंजय). Health summaries always add "please see a doctor". Remedies
  carry their own disclaimer.
- **Hindi quality**: glossary `content/i18n/glossary_hi.yaml` (42 terms +
  words to avoid). Hindi place names: **59 overrides** (50 cities, incl. 3 from Stage 1; 9
  states/UTs), reviewed against GeoNames for every state/UT capital and the
  100 most populous Indian places. Overrides are now searchable (प्रयागराज
  and इलाहाबाद both find Prayagraj). Index rebuilt.
- **Tooling**: `scripts/i18n_check.py` (missing/extra keys, untranslated
  strings, ICU arguments vs English, templates, banned phrases; CI gate),
  `scripts/new_language.py <code>` (pack + template folder + metadata),
  `scripts/generate_content_review.py`.
- **API**: preview endpoints return all text in the `Accept-Language`
  language (any served language). `meta.language` and
  `meta.template_version` (1.0.0) are filled. Findings add `name`,
  `interpretation`, `timing`, `reason_texts`, `cancellation_texts`,
  `life_areas[]`, remedy text; matching adds `text`. Keys stay alongside.
  Spec re-exported (858 KB; examples trimmed to stay under 1 MB).
- **Console**: every label, header, finding, interpretation, remedy and
  matching explanation switches to Hindi; language list shows native names;
  sidebar choices survive a language switch.
- **CI / pre-commit**: i18n check, hard-coded text check and review-file
  freshness added.

### Tests

| Check | Mac | Linux (CI container) |
| --- | --- | --- |
| ruff, black, mypy --strict engine, mypy . | ✅ | ✅ |
| Full suite (`-m "not network"`) | ✅ **948 passed**, 2 skipped (empty golden sets) | ✅ **860 passed**, 90 skipped (mock and browser tests are off in this command, as before) |
| Every key and template exists in en and hi (CI fails otherwise) | ✅ 1,158/1,158 keys, 107/107 template entries, 0 untranslated | ✅ |
| Fake language with 50% of keys and templates missing: every key, every template, every rule × level renders with English fallback, zero exceptions | ✅ | ✅ |
| Scaffold `ta` and `ur`, render a sample; Urdu marked rtl | ✅ | ✅ |
| Template variables only reference engine fields (static check; an injected `{{ user_name }}` fails) | ✅ | ✅ |
| Banned phrases pass in en and hi (an injected phrase fails) | ✅ | ✅ |
| Determinism: same input, date and versions → identical text; days differ | ✅ | ✅ |
| No hard-coded user-facing text (and the check catches planted prose) | ✅ | ✅ |
| API: Hindi text in every finding, reason, life area, remedy, matching koota; meta.language and template_version | ✅ | ✅ |
| Console AppTest in Hindi: no missing keys | ✅ | ✅ |
| Console Playwright, en + hi | ✅ | ✅ (after stopping this project's idle mlflow/mock/worker/beat: Chromium crashed for lack of Docker memory; restarted afterwards) |

New tests: `tests/content/test_i18n.py`, `tests/content/test_content.py`,
plus language tests in `tests/api/test_api_live.py` and the console tests.

### Review file

`docs/review/content_hi_review.md`: 40 samples side by side (10 yogas, 8
doshas, 6 cancelled cases, 4 house lords, 4 planets in houses, 8 life areas),
one Guna Milan pair, and every Hindi place-name override with its reason.

### Open issues / owner actions

1. **Native-speaker and astrologer review** of `docs/review/content_hi_review.md`
   and the glossary. Content stays 1.0.0 until then.
2. **Decisions needed** (ADR 0006): native Hindi digits (१२३) on or off
   (off now); rename Aurangabad → Chhatrapati Sambhajinagar and Port Blair →
   Sri Vijaya Puram in both languages?
3. **Wording changes in Stage 4 text**: reasons now read "Lagna (house 8) and
   Venus (house 12)" instead of "lagna (house 8), venus (house 12)";
   `findings_review.md` regenerated (wording only).
4. **Golden-diff item ids** in the console compare tables stay English
   (they match reference CSV fields); marked in the hard-coded-text check.
5. **Docker memory** is still tight for browser tests (other projects' stacks
   use ~3 GB). Raising Docker Desktop to 12 GB avoids stopping services.
6. GitHub push still waits for `gh` login and a remote.

**Next:** Stage 6 (horoscopes, chart images).

---

## Stage 3A: Test & Validation Console (2026-11-10)

**Done.** Internal Streamlit console in `tools/console/`, served by the compose
service `console` on http://127.0.0.1:8501. How to use it: `docs/CONSOLE.md`.

### Built

- **API path only.** The console calls `POST /v1/charts/preview`,
  `POST /v1/matching/preview`, `GET /v1/places/search` and `GET /v1/version`.
  It never imports `engine/`.
- **Preview response extended:**
  - `dasha.vimshottari_tree` (Maha › Antar › Pratyantar)
  - `dasha.yogini_tree` and `dasha.yogini_mahadashas`
  - request flag `include_dasha_tree`
  - OpenAPI spec re-exported and the mock restarted
- **Internal endpoint auth:**
  - `X-Console-Token` (shared secret `KUNDALI_CONSOLE_API_TOKEN`) grants the tester role, in dev and staging only
  - `X-Dev-Role` is now dev-only
  - prod always returns 401
  - Firebase claims replace this in Stage 8
- **Login:**
  - tester accounts from `KUNDALI_CONSOLE_USERS` (PBKDF2-SHA256, 240k iterations; `scripts/console_user.py`)
  - session locked after 5 failures
  - the console refuses to start unless `KUNDALI_ENV` is dev or staging
- **Sidebar:**
  - name
  - date picker 1800–2100 or typed DD-MM-YYYY
  - HH:MM[:SS]
  - accuracy
  - place autocomplete in en and hi, with lat, lng, zone and the **UTC offset actually used**, plus time flags; manual lat/lng/zone/offset override
  - ayanamsa, house system, node, N/S style, month system (by region / amanta / purnimanta), transit date
  - save/load test profiles (`test_profiles`, encrypted)
- **Tabs:**
  - Summary
  - Charts: D1 + D9 side by side, any varga D1–D60, simple SVG
  - Planets
  - Houses: lord placement, occupants, aspects received
  - Dasha: expandable tree, current period highlighted; Yogini below
  - Panchang: both month systems
  - Transits: Sade Sati / Dhaiya sub-periods
  - Ashtakavarga: BAV + SAV with the 337 check
  - Yogas & Doshas: strength, reason, present-but-cancelled, activation windows, source + unverified flag, Manglik severity, remedies with disclaimer, life-area chart
  - Matching: raw / after-cancellation, Nadi/Bhakoot flags, Manglik comparison, verdict band
  - Raw JSON: download
  - placeholders for Horoscope (Stage 6) and Ask a Question (Stage 7A)
- **Accuracy tools:**
  - compare with reference CSV (chart + dasha, or panchang): colour-coded diff with tolerances planets 1″, Lagna 1′, dasha 1 min, panchang 2 min
  - add matching cases to the golden set
  - golden suite through the API, with self-generated cases labelled and runs saved in `golden_runs`
  - verdicts (Correct/Incorrect/Unsure + comment) on every tab and every yoga/dosha, saved in `review_notes` with chart input (encrypted), tab, finding id, versions and tester
  - accuracy dashboard: pass rate per engine version, independent vs self-generated counts, notes by tab and by rule with % correct, rules marked incorrect, CSV export
- **Database:**
  - migration `20261110_aeb9e974b942`: `test_profiles`, `golden_runs`, new `review_notes` columns
  - one-shot compose service `migrate` runs `alembic upgrade head` before `api` and `console`
- **Dependencies (owner-approved):** `streamlit==1.45.1` and `playwright==1.52.0`, dev group only. The `kundali-console` image adds the `console` extra; the API image has neither (checked).
- **Fixed on the way:**
  - `meta.ruleset_version` and `/v1/version` reported the settings default `0.0.0` instead of the loaded rule library (`1.1.0`). They now report the library version unless `KUNDALI_RULESET_VERSION` pins one. Test added.
  - The console turns API transport failures into readable errors instead of tracebacks.

### Tests

| Check | Mac | Linux (CI container) |
| --- | --- | --- |
| ruff, black, mypy --strict engine, mypy . | ✅ | ✅ |
| Full suite (`-m "not network"`) | ✅ 898 passed, 2 skipped (empty golden sets) | ✅ 811 passed, 89 skipped (mock tests off by design in this command) |
| `docker compose up` starts console (healthy) and login works | ✅ | (compose runs on the Docker Linux VM) |
| Playwright smoke: log in, Lucknow 15-08-1990 10:30; Lagna (Libra / तुला), charts, planets, yogas render with no errors, en + hi | ✅ | ✅ |
| Matching returns a score | ✅ AppTest | ✅ |
| Preview endpoints refuse requests without the tester role (no token, wrong token, dev header in staging, prod) | ✅ | ✅ |
| Golden runner through API = pytest golden (same cases, all pass; a 6′ error is caught) | ✅ | ✅ |
| Verdict saves, appears in dashboard ("rules marked incorrect") and CSV | ✅ | ✅ |
| Console refuses prod; wrong password refused; profile save/load | ✅ | ✅ |

New test files:

- `tests/console/test_console_unit.py`
- `test_console_golden.py`
- `test_console_app.py`: Streamlit AppTest + live uvicorn thread + throwaway DB
- `test_console_playwright.py`: marker `console`; skips if :8501 is down, so it is skipped in GitHub Actions

### Open issues

- **Accuracy tools have no independent data yet.** All 11 golden cases are
  self-generated, so they check our code, not astrology correctness. The
  console's compare and golden pages are ready for JHora / Drik / AstroSage values.
- **Docker memory.** The Linux browser test first failed: the Docker VM (8 GB)
  ran out of memory and the kernel killed Chromium. Containers from other
  projects (Supabase "aria" and "cricket_academy", garment-erp) use about 3 GB.
  It passed after pausing this project's idle mlflow, mock, worker and beat
  services, which were then started again. Suggest raising Docker Desktop memory
  to 12 GB or stopping unused stacks while testing.
- **Hindi rule names and remedies** fall back to English until Stage 5 (logged as missing translations, never an error).
- The dev login (`tester` / `kundali-tester-dev`) and token `dev-console-token` are local defaults. Staging must set its own via Secrets Manager (docs/CONSOLE.md).
- The chart SVG is a simple console renderer. The production renderer (themes, fonts, < 30 KB) is Stage 6.

**Next:** Stage 5 (content, en + hi, language framework).

---

## Stage 4 owner decisions (2026-11-10)

Rule library **1.1.0** (321 rules). Every changed rule is now `version: "2"`.
All decisions are recorded in ADR 0005 §4.

| # | Decision | Implemented |
| --- | --- | --- |
| 1 | Whole-sign houses for rules | ✅ approved |
| 2 | Mahapurusha from the Moon at 0.5 strength, labelled, default on | ✅ 5 `*_from_moon` rules (`strength_factor: 0.5`; only when not already from the Lagna) |
| 3 | 4th sambandha; all Dhana pairs of lords of 1, 2, 5, 9, 11 | ✅ `placement_aspect` relation; 10 Dhana rules |
| 4 | Viparita strength reduced by association with Lagna/non-dusthana lords | ✅ −0.25, recorded in reasons |
| 5 | Neecha Bhanga: exalted-in-sign planet in kendra; aspect by dispositor; exchange | ✅ |
| 6 | Adhi full (3 benefics, no malefic) / partial | ✅ `yoga.adhi` + `yoga.adhi_partial` (0.6) |
| 7–8 | Budha-Aditya, Lakshmi | ✅ approved |
| 9 | Kemadruma present-but-cancelled with the factor | ✅ `cancellation_reasons`; cancelled yogas included in the yoga lists |
| 10 | Kaal Sarp (Rahu→Ketu) vs Kaal Amrit (Ketu→Rahu); partial setting off | ✅ new `dosha.kaal_amrit` (milder) |
| 11 | Pitra narrow by default, wide as a setting | ✅ `pitra_wide` |
| 12 | Mercury by association; Moon waxing, Ashtami option | ✅ `moon_benefic` setting |
| 13 | Life-area mapping aligned to the owner's house topics | ✅ differences listed in ADR 0005 §4. Houses 4, 5, 6, 7, 9 and 12 gain areas; the 8th becomes wealth + education (never health, so no death/lifespan readings, tested). |
| 14 | Scoring provisional until Stage 7 | ✅ approved |

**Review file:** regenerated. Yogas and doshas are now listed in a table per
chart, with **Source confirmed?** and verdict columns. Cancelled findings show
their cancelling factor. Reasons read naturally (e.g. "strength reduced by
0.20: Mercury is combust"). All sources remain `verified: false` (tested).

**Tests:**
- New `tests/rules/test_owner_decisions.py` covers every change on hand-worked
  charts.
- **macOS:** **867 passed**, 2 skipped. **Linux container (as CI, with
  Postgres/Redis):** 780 passed, 89 skipped.
- Lint, `mypy --strict engine` and `mypy .` are clean; the library is valid
  and the generated files are current.

---

## Stage 4: Database and rule engine (2026-11-10)

### Done

- **Database** (`db/`): SQLAlchemy 2.0 models and an initial Alembic migration
  for 14 tables:
  - users (Firebase uid, language, roles, consent flags with versions and
    timestamps), birth_profiles, computed_charts (JSONB)
  - rules, ruleset_versions, templates, horoscopes, predictions (all version
    fields)
  - life_events, prediction_feedback, model_versions, devices, review_notes,
    audit_log

  Repository layer (`db/repositories.py`): no SQL in routers or services.
- **Field-level encryption** (`db/crypto.py`): AES-256-GCM, column-bound
  associated data, key id prefix. Encrypted: names, birth date and time, place
  name, event notes, feedback comments, device tokens. The key comes from
  `KUNDALI_FIELD_ENCRYPTION_KEY` (KMS in Stage 9); dev/test fall back to a dev
  key with a warning.
- **Redis chart cache** (`db/cache.py`): key = sha256(birth + settings +
  engine_version), value encrypted.
- **Rule DSL** (`rules/dsl.py`): 20 predicates plus `all`/`any`/`none`, and
  `lord_of_<n>` planet tokens. Load-time validation names the file, rule id
  and field; `scripts/validate_rules.py` fails CI.
- **Evaluator / findings** (`rules/findings.py`): per matched rule it returns
  strength 0–1 (dignity, combustion, Navamsa support, modifiers), the planets
  involved, plain-English reasons, cancellations and Vimshottari activation
  windows. `build_findings()` adds life-area scores, a dosha summary with
  Manglik severity, and remedies (always flagged for the disclaimer).
  **About 1 ms per chart.**
- **Launch library 1.0.0: 311 rules**, plus 36 remedies with English texts:
  - 5 Pancha Mahapurusha, 8 Raja, 7 Dhana, 3 Viparita, 7 Neecha Bhanga, and
    Gaja Kesari, Budha-Aditya, Chandra-Mangal, Adhi, Amala, Saraswati, Lakshmi,
    Sunapha/Anapha/Durudhara, Kemadruma (with cancellations) and Shakata
  - doshas: Manglik (Stage 3 logic), 12 Kaal Sarp types (partial as a
    setting), Pitra, Grahan, Shrapit, Guru Chandal (Ketu as a setting)
  - 144 lordship and 108 placement rules, generated by
    `scripts/generate_rule_library.py`
- **Admin services** (`admin/rules_service.py`): sync library, list rules,
  enable/disable, change weight. Each change creates a new ruleset version
  `1.0.0+r<n>` and an audit entry.
- **API:** `POST /v1/charts/preview` now includes `findings` (all active
  rules, yogas, doshas, life-area scores, remedies, ruleset version) and a
  localised `disclaimer`. The draft findings, yogas and doshas endpoints use
  the rule models, with engine-computed examples. The spec is still valid
  (now 828 KB, because the preview examples contain full findings).
- **Review file:** `docs/review/findings_review.md` covers 5 sample charts.
  For each it lists key placements and every yoga and dosha with the reason
  it triggered, plus correct/incorrect/unsure checkboxes. Regenerate with
  `scripts/generate_findings_review.py`.
- **ADR 0005** records every definition choice. English names exist for all
  yogas, doshas and remedies.
- **Dependency:** `cryptography==46.0.0` is now pinned directly. It was already
  in the lock file as a transitive dependency, so no new package was added.
- **CI:** the test job runs Postgres and Redis service containers, validates
  the rule library and generated files, applies migrations, then runs pytest
  (database tests included).

### Test results

- **macOS (mock + Postgres + Redis running):** **842 passed**, 2 skipped (empty matching and BAV reference sets).
- **Linux container (as CI, attached to Postgres/Redis):** 755 passed, 89
  skipped (85 mock + 4 data); database tests ran.
- ruff, black, `mypy --strict engine` and `mypy .` (109 files) are clean; the
  rule library is valid and the generated files are current.

| Requirement | Result |
| --- | --- |
| Every rule has a triggering and a non-triggering chart | ✅ 311/311 over a pool of 3,000 real charts (fixed seed); the rarest are the Kaal Sarp types (12–20 hits) |
| Hand-checked yogas | ✅ Ruchaka, Mahapurusha-from-Moon setting, Gaja Kesari (and its strength modifier), Kemadruma and each cancellation, Kaal Sarp type and the partial setting, Neecha Bhanga, yogakaraka Raja yoga, Guru Chandal Ketu setting, Sunapha/Anapha/Durudhara, Lakshmi |
| Broken rule file → clear error, CI fails | ✅ 7 error kinds plus duplicate id, unknown remedy, bad YAML, missing manifest; the validate script exits 1 |
| Migrations upgrade/downgrade on an empty database | ✅ upgrade → downgrade → upgrade on a throwaway database; `alembic check` shows no drift |
| Encryption round trip; columns not plaintext in the database | ✅ raw SQL shows no plaintext in any encrypted column (including Hindi); tampering, the wrong column or the wrong key fail |
| Findings deterministic | ✅ |
| Admin change → new ruleset version and audit entry; findings honour overrides | ✅ |
| Mac + Linux | ✅ both green |

### Open issues / owner actions

1. **Astrologer review:** mark `docs/review/findings_review.md`.
2. ~~Astrology choices to confirm~~ **Closed 2026-11-10** (see "Stage 4 owner decisions").
3. **Rule sources:** all `verified: false` (chapters named by topic; verse
   numbers for the astrologer).
4. **Hindi names** for rules and remedies arrive in Stage 5 (English
   fallback now). Lordship and placement display names are generated in
   Stage 5.
5. **First preview request is slow** (~2 s: the place index and rule library
   load). Warm-up at startup can be added in Stage 8.
6. **GitHub push** still waits for `gh` login.

### Next stage

**Stage 3A** (Test & Validation Console, which the owner deferred) or
**Stage 5** (content and languages), as the owner chooses.

---

## Stage 3 owner decisions (2026-11-10)

**Guiding principle:** match the software users trust. That means Jagannatha
Hora for chart, dashas and Ashtakavarga; Drik Panchang for panchang; AstroSage
for matching. This is recorded in ADR 0004.

| # | Decision | Implemented |
| --- | --- | --- |
| 1 | Sunrise: upper limb + refraction (Drik) | ✅ approved, unchanged |
| 2 | Month system by region (Purnimanta in 12 North Indian states, Amanta elsewhere); user preference overrides; both names returned | ✅ `month_system="auto"`; `engine/tables/month_system_regions.yaml`; `Panchang.month`, `month_amanta`, `month_purnimanta`, `month_system_reason`, `region`. Places carry `region` (e.g. `IN.36`); the API uses `birth.place.region` or the nearest indexed place. |
| 3 | Abhijit not auspicious on Wednesday (Drik), setting, default on | ✅ `abhijit_auspicious`, `abhijit_wednesday_exception` |
| 4 | Brahma muhurat as implemented | ✅ approved, unchanged |
| 5 | Sade Sati: keep merging gaps < 3 years, also return the retrograde sub-periods | ✅ `segments` (sign stays, gaps outside, retrograde re-entries) and `retrograde_periods` on every merged Sade Sati/Dhaiya period |
| 6 | Ashtakavarga: BPHS is the source of truth; list differences with Raman; BAV template for 5 JHora charts | ✅ `tests/golden/ashtakavarga_reference_template.csv` + `--ashtakavarga` import. ⚠️ **Differences not listed:** I could not compare the BPHS verses with Raman's book here and won't guess. The 5 JHora charts will show any difference cell by cell (ADR 0004 §3). |
| 7 | Vashya, Yoni, Gana tables as versioned data files, with sources noted | ✅ `engine/tables/matching_v1.yaml` (`matching-tables-1`, reported as `tables_version`). Sources are noted in the file and the ADR; none is verified against AstroSage yet. |
| 8 | Cancelled Nadi/Bhakoot: return raw and after-cancellation scores plus the rule; display raw | ✅ `raw_score`, `score_after_cancellation`, `cancellation_keys`, `total_raw`, `total_after_cancellation`; `display_score="raw"` default |
| 9 | Manglik severity none/mild/strong, cancellations listed, calm wording | ✅ `severity`, `status_key` (`manglik.status.*`), with calm English and Hindi texts in `content/i18n` |
| 10 | Verdict bands approved; always flag an uncancelled Nadi/Bhakoot dosha | ✅ `flags` (`matching.flag.nadi_dosha` / `bhakoot_dosha`), with calm English and Hindi texts |

**Git:**
- All 5 local commits were rewritten to author and committer **Core Coding
  Team <corecodingteam@gmail.com>**. The `stage-2` and `stage-3` tags were
  recreated on the rewritten commits; `stage-3` now points at "Stage 3: apply
  owner decisions".
- Repo `git config user.name/email` is set to the same identity.
- A backup bundle of the pre-rewrite history is in the session scratchpad.

**Contract changes (draft or internal endpoints):**
- `BirthPlace.region` and `PlaceResult.region` added.
- Panchang gains `month_purnimanta`, `month_system_reason`, `region` and
  `abhijit_auspicious`; `PanchangSettings.month_system` defaults to `"auto"`.
- `KootaResult` gains `raw_score`/`score_after_cancellation`;
  `MatchingSettings.restore_points_on_cancellation` is replaced by
  `display_score`.
- `MatchingResult` gains `total_raw`, `total_after_cancellation`, `flags` and
  `tables_version`.
- `ManglikResult` gains `severity` and `status_key`.
- `SaturnPhase` gains `segments` and `retrograde_periods`.

**Tests after the decisions:**
- **macOS (mock running):** **487 passed**, 2 skipped (empty matching and BAV
  reference sets).
- **Linux container (as CI):** 400 passed, 89 skipped.
- ruff, black and both mypy runs are clean; Redocly lint is valid.
- The real Docker API returns the new fields (the region was found from the
  nearest place, giving Purnimanta Jyeshtha for Lucknow 1990).

The OpenAPI drift check now also compares ISO datetimes within 5 s. Saturn
station times move by up to ~0.5 s between the macOS and Linux Swiss
Ephemeris builds.

---

## Stage 3: Panchang, transits, Ashtakavarga, matching (2026-11-10)

### Done

- **`engine/panchang.py`**:
  - `panchang(date, lat, lng, tz, settings)` covers the Hindu day (sunrise to
    sunrise). It returns every tithi, nakshatra, yoga and karana span with start
    and end times (first = prevailing at sunrise; kshaya/vriddhi handled), plus
    paksha and vara.
  - Lunar month: amanta or purnimanta, with **adhika** detection.
  - Sunrise, sunset, moonrise and moonset; Rahu Kaal, Yamaganda, Gulika;
    Abhijit and Brahma muhurat.
  - Sunrise definition is configurable (`upper_limb` default, `disc_center`, `hindu`).
  - **0.4 ms per panchang** (budget 50 ms).
- **`engine/transits.py`**:
  - `transit_positions()`; `transits_on_natal()` gives houses from the Lagna and
    Moon, plus Sade Sati (phases 1/2/3) and Dhaiya (Kantaka/Ashtama) with
    start/end dates and the next period if none is active.
  - `ingress_dates()` (including retrograde re-entries), `stations()`, `eclipses()`.
  - `daily_positions()`: **one year in ~6 ms** (budget 1 s).
- **`engine/strength/ashtakavarga.py`**: BAV for 7 planets (BPHS tables),
  SAV, `transit_bindus()`. Shadbala and Bhava Bala are interface only
  (`engine/strength/shadbala.py`).
- **`engine/matching.py`**:
  - Ashtakoota (8 kootas, 36 points), each with an i18n `explanation_key` and
    key-only `params`.
  - Configurable Nadi and Bhakoot dosha cancellations, with an option to
    restore points.
  - Manglik from Lagna, Moon and Venus with a configurable house set and
    cancellations, plus both-Manglik cancellation; verdict bands.
- **Engine 0.3.0.** All Swiss Ephemeris access goes through
  `ephemeris.session()` (lock plus per-thread init), and all new modules have
  threaded tests. **ADR 0004** records every method choice.
- **API:**
  - `POST /v1/charts/preview` now also returns `panchang_at_birth`,
    `transits` (at `at`, which the server fills in when omitted) and
    `ashtakavarga`.
  - New internal `POST /v1/matching/preview` (tester role).
  - The draft panchang, transits, Ashtakavarga and matching endpoints now use
    the real engine models. Their examples are computed by the engine, and the
    matching example carries a disclaimer.
  - Spec: **43 operations**, Redocly valid with 0 warnings.
  - ⚠️ **Contract changes for the app team** (draft endpoints only):
    - `POST /v1/matching` body is now `{bride_profile_id, groom_profile_id}`.
    - Panchang responses use `tithis`/`nakshatras`/`yogas`/`karanas` span lists
      with i18n keys.
    - Transits responses use the engine `TransitReport` shape.
- **Golden data:**
  - New templates: `panchang_reference_template.csv` and
    `matching_reference_template.csv`.
  - The chart template gains `sav` and `bav_*` columns.
  - The importer supports `--panchang` and `--matching`, parses
    tithi/yoga/karana names and "+1" next-day times, and handles
    yes/no Manglik values.
  - **6 self-generated panchang cases** (an independent scan-and-bisect
    implementation): ⚠️ **not independent verification**.
  - Matching and BAV have **no** self-generated cases, since they would only
    repeat the same tables. They rely on hand-checked textbook tests until you
    add references.

### Test results

- **macOS, mock running:** **466 passed**, 2 skipped (matching and BAV golden
  sets are empty).
- **Linux container (as CI):** 379 passed, 89 skipped (85 mock + 4 data-dependent).
- ruff, black, `mypy --strict engine` (18 files) and `mypy .` (86 files) are clean.
- Redocly: valid. The real Docker API serves repeated chart and matching
  previews (10/10 → 200, about 0.1 s each).

| Requirement | Result |
| --- | --- |
| Panchang times within 2 min; names exact | ✅ on 6 **self-generated** cases. **0 independent.** Also checked against known calendar facts: Kartika Shukla Pratipada after Diwali 2026; Chaitra 2026 kshaya Pratipada; Holi Purnima 2026; Adhika Shravana 2023; Adhika Jyeshtha 2026. |
| Sade Sati dates for test charts | ✅ Sagittarius Moon 2014-11-02 → 2023-01-17 (phases 2017-01-26, 2020-01-24); Capricorn Moon 2017-01-26 → 2025-03-29; Dhaiya (Sagittarius) from 2025-03-29. These match published dates. |
| Ingress / station / eclipse dates | ✅ Saturn → Pisces 2025-03-29; Jupiter 2025 (Gemini, Cancer, back to Gemini); Sankrantis 2026; Saturn stations 2025-07-13 / 11-28; 2024-04-08 total solar eclipse (±2 min); all four 2026 eclipses. |
| SAV = 337 for every chart (property) | ✅ 60 random charts 1800–2399, plus fixed BAV row totals |
| BAV matches reference | ⏳ no reference yet; hand-checked bindu counts and rotation invariance pass |
| Matching per-koota textbook examples | ✅ all 8 kootas, both cancellation types, restore option, Manglik rules, verdict bands. Yoni matrix symmetric, with exactly the 7 classical sworn-enemy pairs. |
| Matching matches reference | ⏳ no reference yet |
| Benchmarks | ✅ panchang p95 < 50 ms (actual ~0.4 ms); one year of daily positions < 1 s (actual ~6 ms) |
| Mac + Linux container | ✅ both green |

### Open issues / owner actions

1. **Independent references:** panchang (Drik), matching (AstroSage/Drik)
   and BAV/SAV (JHora), in addition to the D1/varga/dasha references.
   See `docs/GOLDEN_CHARTS.md`.
2. ~~Astrology choices to confirm~~ **Closed 2026-11-10** by the owner's
   decisions (see "Stage 3 owner decisions" below). Two small follow-ups remain:
   Chandigarh/Ladakh month system, and whether Manglik severity should weight
   the Lagna.
3. **GitHub push:** commit authors were rewritten to Core Coding Team
   <corecodingteam@gmail.com> (see below). The owner will install and log in to
   `gh`. Then: create private repo `kundali-engine`, push commits and tags, and
   run Actions.
4. Matching i18n texts (`matching.*`, `manglik.cancel.*`, `masa.*`,
   `tithi.*` …) are keys only; texts arrive in Stage 5.

### Next stage

**Stage 3A:** Test & Validation Console part 1 (Streamlit): birth details →
full Kundali, with accuracy-check tools.

---

## Owner decisions (2026-11-10)

All open method choices are **closed** and marked "Approved by owner" in the ADRs.

| ADR | Decision |
| --- | --- |
| 0002 | Equal houses: the Lagna is the middle (madhya) of house 1 |
| 0002 | Moon/Mercury exaltation: BPHS degree split (Moon 0–3° Taurus, Mercury 0–15° Virgo) |
| 0002 | Rahu/Ketu exaltation: Taurus/Scorpio by default; `gemini`/`none` stay configurable |
| 0002 | Moon combustion: included, 12° orb |
| 0002 | Graha yuddha: the five planets Mars–Saturn, within 1°; winner = more northern latitude |
| 0002 | KP ayanamsa: original KP (`SE_SIDM_KRISHNAMURTI`) |
| 0003 | D2, D3, D30: BPHS Parashari by default; parivritti stays an option |
| 0003 | D60: counted from the sign itself |
| 0003 | Dasha year: 365.25 days by default; golden comparisons use each reference's own `dasha_year_days` (tested) |
| 0003 | Yogini antars start from the Mahadasha's own yogini |

Alternatives that were already configurable stay so (`node_exaltation`,
`node_aspects`, `VargaMethods`, `DashaSettings.year_days`, ayanamsa, node
type, house system). No new options were added.

---

## Stage 2: Divisional charts, dashas, draft API contract (2026-11-10)

### Done

- **`engine/vargas.py`**: D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27,
  D30, D40, D45, D60 using BPHS Parashari rules. `varga_chart()` gives each
  planet's and the Lagna's sign, whole-sign house from the varga Lagna, and sign
  lord. Vargottama detection on D9 plus `vargottama_bodies()`. `VargaMethods`
  makes D2, D3 and D30 configurable (`parashari` default, `parivritti`
  alternative). Vimshopaka bala is an interface only, with the BPHS weight
  tables included (post-launch).
- **`engine/dasha/`**:
  - `vimshottari.py`: balance from the Moon's nakshatra, 120-year cycle, 365.25-day
    year (configurable), 5 levels; `current_periods()`, `sub_periods()`, and
    `dasha_timeline()` (depth-first, for pagination).
  - `yogini.py`: 8 yoginis, 36-year cycle, 2 levels.
  - `chara.py`: interface only (post-launch).
  - All boundaries use integer microseconds, so sub-periods tile their parent
    exactly.
- **Engine version 0.2.0.** ADR 0003 records every method choice and its source.
- **Draft API contract** `openapi/openapi-v1.yaml` (OpenAPI 3.1):
  - Covers **42 operations**: every endpoint in Step 14, plus 7 admin operations.
  - Generated from the FastAPI routes and Pydantic models
    (`scripts/export_openapi.py`); a test fails if the file drifts from the code.
  - Includes the meta envelope, RFC 9457 problem responses with localised
    titles, Firebase bearer security, the `Accept-Language` header, and
    `x-status: live|draft` / `x-internal` markers.
  - English and Hindi examples for every operation. Chart, varga, dasha,
    transit and place examples are computed by the engine; the rest are
    hand-written.
  - Redocly lint: valid, 0 warnings.
- **Mock server:** docker compose service `mock` (Prism 5.14.1) at
  **http://127.0.0.1:4010**. Hindi via `Prefer: example=hi`. Guide for the app team:
  `docs/API.md`.
- **Live endpoints:**
  - `GET /v1/places/search` (en/hi, `lang=` or Accept-Language).
  - `POST /v1/charts/preview`: D1, 16 vargas, vargottama, current Vimshottari
    (5 levels) and Yogini (2 levels), and the Mahadasha list. Nothing is stored.
    **Tester role only**: until Firebase lands in Stage 8, roles are accepted
    only in `KUNDALI_ENV=dev` via the `X-Dev-Role` header; every other
    environment returns 401.
  - The other 38 operations return `501 not_implemented` problems.
- **Error handling:** problem+json for validation, 404/405, API errors and
  unhandled errors (the latter never echo internals). Titles come from
  `content/i18n/{en,hi}.yaml` with English fallback (minimal loader; Stage 5
  replaces it).
- **Golden data:**
  - The chart CSV gains `*_d9_sign`, `*_d10_sign` and `dasha_year_days` columns.
  - A new `tests/golden/dasha_reference_template.csv` takes Maha/Antar start dates.
  - The importer supports `--dashas` and Sanskrit planet names; schema v2 (v1
    files still load).
  - The 5 **self-generated** cases now also carry all 16 varga signs and
    27 dasha dates each. The generator uses separately written formulas, but
    ⚠️ these cases are still **not independent verification**.
- **Place search fix:** Hindi display overrides for Bengaluru (बेंगलुरु),
  Varanasi (वाराणसी) and Rajkot (राजकोट), found while testing the real index.
- **CI:** new `openapi` job (Redocly lint). The `docker` job now also runs the mock
  contract test against the running mock.

### Test results

- **macOS, mock running:** `uv run pytest` → **391 passed**.
- **Linux container (as CI):** 306 passed; the 85 mock tests are skipped
  because no mock runs there.
- ruff, black, `mypy --strict engine` and `mypy .` (74 files) are clean.
- Redocly lint: valid, 0 warnings.

**Bug found by the Linux run and fixed:** pyswisseph on Linux keeps Swiss
Ephemeris settings **per thread** (thread-local storage). The API's worker
threads after the first had no ephemeris path, so every preview after the
first request returned 503 (internally, the Moshier-fallback guard fired).
Each thread now sets the path on first use, and a multi-threaded regression
test covers it. The real container now serves repeated previews (6/6 → 200).

**Cross-platform note:** macOS and Linux Swiss Ephemeris builds differ in the
last digits of some floats (mostly speeds, up to ~1e-8 relative). Results stay
byte-identical on one platform; **Linux (Docker) is the reference platform**.
The OpenAPI drift check compares with a 1e-6 float tolerance (raised from 1e-9 in Stage 3).

| Requirement | Result |
| --- | --- |
| Hand-checked textbook positions for every varga formula | ✅ 55 cases (D2–D60, including all 10 D30 segments and vargottama navamsas) + parivritti variants + boundaries |
| Golden: every varga, Maha/Antar dates within 1 minute | ✅ on 5 **self-generated** cases (16 vargas × 10 bodies; 27 dasha dates each). **0 independent references.** |
| Property: Vimshottari Mahas sum to 120 years | ✅ exact to the microsecond |
| Property: sub-periods tile their parent exactly | ✅ random paths down to Prana (Vimshottari), all Yogini antars |
| Property: Yogini cycle = 36 years | ✅ |
| OpenAPI validates | ✅ Redocly 1.34.3 + committed file == generated |
| Mock returns the example for every endpoint | ✅ 42 operations × en/hi = 84 checks, plus a 401-without-auth check |
| `/v1/charts/preview` valid for a Lucknow birth | ✅ in-process tests + real Docker container (`docker compose up`) |
| Every example matches its Pydantic schema | ✅ (requests and responses) |

### Open issues / owner actions

1. **Independent golden references (blocking Steps 2–4 acceptance):** fill
   the extended `reference_template.csv` (D1 + D9/D10) and
   `dasha_reference_template.csv`. See `docs/GOLDEN_CHARTS.md`.
2. ~~Astrology choices to confirm~~ **Closed 2026-11-10:** the owner approved
   every open choice in ADR 0002 and ADR 0003 (see "Owner decisions" below).
3. **Hindi place names:** GeoNames sometimes has no Hindi name or an outdated
   one. I fixed 3 of the top 40 cities. A content review of the top ~500
   Indian places belongs in Stage 5.
4. **Auth:** places search does not verify tokens yet (Stage 8). Internal
   endpoints are closed outside `dev`.
5. The spec is 429 KB, because chart-preview examples include all 16 vargas
   in two languages. That's fine for Prism and code generators.

### Next stage

**Stage 3 (Steps 5–7):** panchang, transits (Sade Sati, ingresses),
Ashtakavarga, Ashtakoota matching.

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
2. ~~Astrology choices to confirm~~ **Closed 2026-11-10:** all approved by the
   owner (ADR 0002).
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

## 2026-11-30: Firebase removed, own email + password accounts (ADR 0012)

Owner decision: no Firebase anywhere. The API now issues its own tokens.

- **API:** `POST /v1/auth/register | login | refresh | logout | password`
  (`api/accounts.py`, `api/auth_services.py`, `api/routers/auth.py`). Access tokens 15 min,
  refresh tokens 30 days, revoked by sign-out and password change. Passwords PBKDF2-SHA256
  (600 000 iterations); emails encrypted and found by an HMAC index. New settings
  `KUNDALI_AUTH_SECRET`, `KUNDALI_EMAIL_INDEX_KEY` (required outside dev), and
  `KUNDALI_INTERNAL_ENDPOINTS_IN_PROD` (self-hosted console).
- **Database:** migration `b2c3d4e5f6a7`: `users.firebase_uid` -> `users.uid`; new `email`,
  `email_index`, `password_hash`, `token_version`, `last_login_at`.
- **Removed:** firebase-admin (and its Google dependencies), Firebase settings, Firebase token
  checks, Firebase-user deletion (`AccountDeleted.firebase_user_deleted` is gone from the API).
- **Console:** account sign-in (`tools/console/account_auth.py`) instead of Firebase.
- **scripts/set_role.py:** sets roles by email; `--create` makes an account, `--password`
  resets one.
- **Clients:** OpenAPI spec, Dart SDK (new `AuthApi`) and Bruno collection regenerated.
- **Tests:** Firebase token tests replaced by `tests/security/test_account_auth.py` and
  `tests/api/test_auth_db.py`.
- Earlier entries in this file that mention Firebase describe the system as it was then.

## 2026-12-01: Multi-tenant API keys (ADR 0013)

Owner request: other applications (first the GrahVarta backend, for "Open Kundli" in astrologer
chats) use the engine with their own data kept apart.

- **Tenants:** `tenants` table (migration `c3d4e5f6a7b8`), SHA-256-hashed API keys,
  `scripts/tenant.py create | list | rotate | disable | enable` (audit-logged).
- **Auth:** `X-Api-Key` (+ optional `X-Tenant-User`) → caller `tenant:<slug>:<user>`, role
  `user`/`tester` (never admin), per-tenant rate limit; `users.tenant_id` set on first use, so
  stored profiles/charts are separate per tenant and from own-app accounts. Key not in CORS.
- **Endpoints:** `GET /v1/tenant/me`, `POST /v1/tenant/kundli` (chart, vargas, dashas, panchang,
  transits, Ashtakavarga, findings + birth report; nothing stored), `POST /v1/tenant/kundli/image`.
- **Clients:** OpenAPI spec, Dart SDK (`TenantApi`) and Bruno collection regenerated.
- **Tests:** `tests/api/test_tenants.py` (11 pass). `tests/api` 249 pass; the 2 failures
  (`test_chart_image_preview[en|hi]`) are the local `uharfbuzz` import missing from this
  machine's environment, unrelated to this change. Isolation was also checked against a live
  Postgres (two tenant users and an own-app user see only their own profiles).

## 2026-12-01: Tenants page in the console, Client ID + Client Secret

Owner request: manage tenants from console-kundlipro, hand out a Client ID and Client Secret,
enable/disable a tenant's API access, register tenants; drop `X-Api-Key`.

- **API:** `GET/POST /v1/admin/tenants`, `PATCH /v1/admin/tenants/{slug}` (enable/disable, name,
  role, rate limit), `POST /v1/admin/tenants/{slug}/rotate` (admin role, audit-logged;
  `api/tenant_admin.py`). Tenants authenticate with `X-Client-Id` + `X-Client-Secret`; `X-Api-Key`
  is no longer read. No migration: the Client ID is the stored key prefix.
- **Console:** `tools/console/tenant_pages.py`, a **Tenants** page in the left menu for admins only;
  the secret is shown once after register/rotate. Strings in `content/i18n/{en,hi}/tenants.yaml`.
- **CLI:** `scripts/tenant.py` prints Client ID + Client Secret.
- **Tests:** `tests/api/test_tenants.py` (15) and `tests/api/test_tenant_admin_db.py` (6, Postgres).
- **Usage analytics (same day):** `tenant_usage` table (migration `d4e5f6a7b8c9`), counted in the
  request-log middleware, buffered and upserted every 10 s; admin endpoints
  `/v1/admin/tenants/usage` and `/v1/admin/tenants/{slug}/usage`; console Tenants > **API usage**
  tab (calls, success rate, 4xx/5xx, rate-limited, response times, calls per day, per API, per
  status). Tests: 17 in `test_tenants.py`, 7 in `test_tenant_admin_db.py`.
