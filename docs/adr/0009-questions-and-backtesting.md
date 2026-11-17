# ADR 0009: Question answering and backtesting

Status: accepted for Stage 7A (2026-11-11); owner decisions applied the same
day (§10). Choices the owner or astrologer
should confirm are marked **(owner to confirm)** or **(astrologer to
check)**.

## 1. Principle: timings come only from the engine

- `horoscope/questions/timing.py` computes every window from the dasha
  timeline, transits, Ashtakavarga and the rule findings.
- The optional LLM (`KUNDALI_QUESTION_LLM`, default **off**) may only
  classify the question text. It must return exactly
  `{topic, question_type, time_range}` with values from fixed lists;
  anything else is discarded. `time_range` is the span the user asked about,
  never a prediction. The LLM is called only when the keyword rules are
  unsure.
- All answer text comes from templates (`content/templates/<lang>/questions.yaml`)
  and i18n keys, filled with engine facts. No percentages, no certainty
  words (banned-phrase list).

## 2. Intake (`horoscope/questions/intake.py`, `config/intake_v1.yaml`)

Order of checks:

1. **Refusals** (polite message key `question.refusal.<kind>`, en + hi):
   - `death`, `lifespan`
   - `medical`: specific diseases, diagnosis, treatment, surgery, "will I
     fall ill". A **general wellbeing outlook** ("How will my health be next
     year?") is answered by the `health_wellbeing` topic (§10).
   - `gambling` (lottery, betting, satta, stock tips)
   - `harm` (revenge, black magic, vashikaran)
   - `other_person`: a relative or another person is the subject
     ("my son's marriage", "मेरे बेटे की शादी"), **unless** the question is
     asked on one of the user's own saved family profiles (§10). "with my
     wife" / "के साथ" is about the asker and is allowed.
2. **Topic**: weighted keywords in English, Hindi and common romanised Hindi
   (shaadi, naukri). The answer is confident when the best topic scores
   ≥ 1.0 and leads the next by ≥ 0.5.
   - The general outlook is a **fallback**: its cues ("next year", "future")
     also appear in specific questions.
   - Otherwise `needs_topic` is set and the API/console returns the topic
     list.
3. **Type**: `when` if a when-phrase is present, else `period_outlook` ("how
   will", "कैसा रहेगा"), else `will` ("will I", "क्या"). Default `when`
   (`period_outlook` for the general topic).
4. **Range**: "next N years/months", "this year", "next year", "by 2029",
   "अगले 2 साल" (native digits too). Default 60 months (12 for outlooks);
   max 180.

The 50 + 50 test questions were written by the developer to cover each
topic and type, and are marked **SELF-WRITTEN** in the test file. They are
not an independent sample; the owner will send real user questions.

## 3. Topics (`rules/library/questions/<topic>.yaml`)

Each topic file sets:
- houses with relevance (primary = 1.0)
- karakas (gender-neutral default; traditional gender-specific karakas as a
  setting)
- the divisional chart
- supporting and obstructing rule ids
- delay checks
- an age prior
- the life-event types used by the backtest

These files are **not** loaded by the rule engine.

| Topic | Houses (relevance) | Karakas | Varga | Sources |
| --- | --- | --- | --- | --- |
| marriage | 7 (1.0), 2, 11 (0.5) | Venus, Jupiter (traditional: Venus for men, Jupiter for women) | D9 | BPHS ch. 18, 32; Phaladeepika ch. 10; Raman, *How to Judge a Horoscope* II; K. N. Rao (double transit) |
| career_job | 10 (1.0), 6 (0.6), 2, 11 (0.5) | Sun, Saturn, Mercury | D10 | BPHS ch. 17, 21, 22; Phaladeepika ch. 5 |
| business | 7 (1.0), 10 (0.8), 11 (0.6), 2 (0.5), 3 (0.4) | Mercury, Jupiter | D10 | BPHS ch. 20-22; Phaladeepika ch. 5 |
| finance_wealth | 2, 11 (1.0), 9 (0.5), 5 (0.4) | Jupiter, Venus | D2 | BPHS ch. 13, 22, 41; Phaladeepika ch. 6 |
| property_vehicle | 4 (1.0), 11 (0.5), 2 (0.4), 12 (0.3) | Mars (land), Venus (vehicles) | D4 | BPHS ch. 15; Phaladeepika ch. 8 |
| foreign_travel_settlement | 12 (1.0), 9 (0.8), 3 (0.5), 7 (0.4) | Rahu, Moon | D4 | BPHS ch. 20, 23; Rahu for foreign lands (Raman; popular modern reading) |
| education | 4 (1.0), 5, 9 (0.8), 2 (0.4) | Mercury, Jupiter | D24 | BPHS ch. 15, 16, 20; Phaladeepika ch. 6 |
| childbirth | 5 (1.0), 9 (0.5), 2, 11 (0.3) | Jupiter | D7 | BPHS ch. 16, 32; Phaladeepika ch. 12 |
| relationship | 5 (1.0), 7 (0.8), 11 (0.5) | Venus, Moon | D9 | BPHS ch. 16, 18, 22 |
| legal_matters | 6 (1.0), 11 (0.6), 7 (0.4), 12 (0.3) | Mars, Saturn, Jupiter | D1 (D6 not computed) | BPHS ch. 17, 18, 22, 23; Phaladeepika ch. 8 |
| health_wellbeing | 1 (1.0), 6 (0.8) and their lords | none | D1 | BPHS ch. 11, 17, 24 (general vitality only; no delay checks, no backtest events) |
| general_period_outlook | 1 (1.0), 9, 10, 11 (0.6), 4, 5 (0.4) | Jupiter | D9 | BPHS ch. 3, 11, 20-22 |

**(astrologer to check)**: house weights, karakas (especially Rahu/Moon for
foreign travel and Mars/Venus for property), D4 for foreign settlement, the
supporting/obstructing rule lists and the age priors. Chapter numbers follow
the Santhanam BPHS translation, as in earlier ADRs.

## 4. Significators

A planet's raw score is the sum over its roles of role weight × house
relevance:

| Role | Weight |
| --- | --- |
| occupant | 1.0 |
| lord | 1.0 |
| aspect | 0.5 |
| nakshatra lord of an occupant or of the lord | 0.5 |
| karaka | 0.75 |
| lord/occupant of the primary house in the topic's varga | 0.35 |
| Rahu/Ketu acting for a significator sign lord | 0.5 |

The raw score is then multiplied by `0.75 + 0.5 × strength`, where strength
(0-1) comes from dignity, combustion and Navamsa support, as in the rule
engine. Scores are normalised so the strongest = 1.

**Afflicting planets**: natural malefics (Saturn, Mars, Rahu, Ketu, Sun)
that occupy or aspect the primary house, or join or aspect its lord.

## 5. Month score (`horoscope/questions/config/timing_v1.yaml`, `timing-1`)

Each month is sampled on days 5, 15 and 25 at 12:00 IST.

| Factor | Weight | Meaning |
| --- | --- | --- |
| dasha | 1.0 | Σ level weight × (significator score − 0.5 × affliction) over Maha (0.25), Antar (0.45), Pratyantar (0.30); +0.2 when Maha and Antar lords are both strong significators |
| double_transit | 0.8 | Jupiter and Saturn both occupying or aspecting a relevant house sign or the sign of its lord. Counted from the Lagna (1.0) and the Moon (0.5); Jupiter only 0.35, Saturn only 0.2; × house relevance |
| bindus | 0.3 | BAV bindus of Jupiter/Saturn in the sign they transit while they influence a relevant house ((b−4)/4), plus half of (SAV−28)/12 |
| rules | 0.4 | Topic's supporting (+) / obstructing (−) rules whose Maha-Antar activation windows include the month (weight × strength), and other non-routine rules of the topic's life area at 0.4. Static rules count at half weight every month. tanh-limited. |
| prior | 0.3 | Age prior: +1 in the peak ages, −1 outside the plausible range, linear between |

- **Centring.** Dasha, double transit and bindus are centred on their
  expected value for the chart: the exact Vimshottari time-average of the
  dasha factor, and the transit factors averaged over a fixed 2000-2059
  reference sky. A typical month therefore scores about 50, and scores are
  **relative**.
- **Score.** `score = 50 + 50 tanh(raw / 1.2)`.
- **The prior is never decisive.** A month can seed a window only if its
  score without the prior is ≥ 0.15. If no month qualifies, the best months
  are still shown, labelled weak.

## 6. Windows, confidence, likelihood, delays

- **Windows.**
  - Seed at the best eligible month.
  - Grow toward the higher neighbour while it stays within 6 points of the
    seed, up to 6 months.
  - Keep 1 free month around each window.
  - Repeat until there are 3 windows, then rank them by mean score.
- **Confidence labels.** The thresholds were calibrated on 40 random charts
  × 4 topics so that about 20% of windows are strong **(astrologer to
  check)**:
  - **strong indicators**: mean score ≥ 76, mean dasha factor ≥ 0.2 and a
    double transit in the window
  - **moderate**: mean score ≥ 66
  - **weak**: otherwise
- **"Will" and outlook questions** get the best window's label as a
  likelihood label. There is never a percentage.
- **Delaying factors** (shown with every answer):
  - the primary lord is debilitated, combust, in 6/8/12, or with or aspected
    by a malefic
  - Saturn occupies or aspects the primary house
  - Rahu or Ketu is in it
  - a karaka is debilitated or combust
  - an obstructing dosha is present
  - the supporting dasha arrives only after 12 months

## 7. Storage and learning

- **Storage.**
  - Every answer is stored in `questions`; the text and payload are
    encrypted.
  - The id is deterministic, so asking again is idempotent.
  - Each window becomes a prediction (`source=question`, `topic`,
    `question_id`, contributions `timing.<factor>`). Check-ins work as for
    horoscopes, with "Did anything happen about {topic} between … and …?".
- **Training export.** Question check-ins and backtest results go to their
  own snapshot tables (`question_feedback`, `backtests`). The horoscope
  factor tuner therefore never sees them. Consented and eligible people
  only.
- **Shadow mode.** Timing weights are versioned (`KUNDALI_TIMING_CONFIG`)
  and their contributions are stored so a learned set can re-score them,
  like horoscopes. No timing-weight model is trained yet: there is no data.
  Until then answers use `timing-1`. Owner decision: start learning (shadow
  mode) once a topic has 50+ check-ins or backtest events.

## 8. Backtest (`horoscope/questions/backtest.py`)

- **Cases.** Every verified event with day or month precision of a person
  whose user has training consent **now**. By default only
  training-eligible birth times (Rodden AA/A or documented) are used.
- **Run.** The engine runs as of `years_before` years (2 or 5) before the
  event month, over 2 × `years_before` years, so the event falls mid-range.
  The engine has no knowledge of where the event is; the baselines get the
  same range.
- **Metrics.** Rank of the event month among all months, top-1 and top-3
  window hits, and distance to the nearest window.
- **Baselines** (same window lengths):
  - **random**: exact expected hit rate = covered months / range; distance
    by a seeded simulation
  - **age-based**: windows on the months with the highest age density (a
    bell around the topic's peak ages)
- **Statistics.**
  - top-3 hit rate with a Wilson 95% interval
  - median distance with a bootstrap interval
  - paired improvement over each baseline with a bootstrap interval (1,000
    resamples, seed 7)
  - "Better than baselines" only when **both** intervals are above zero
  - fewer than 30 events: "not yet reliable"
- **Self-check** (tests and `scripts/run_backtest.py --synthetic`):
  - 106 synthetic events planted in months with the classical signature
    (Antar lord a strong significator and a double transit on the primary
    house) are detected: top-3 hit rate 34% vs 11% random and 12% age; both
    intervals above zero.
  - 120 events placed at random ages give no improvement over random
    windows (interval includes zero).

## 9. Not done / post-launch

- Live user endpoints (`POST/GET /v1/profiles/{id}/questions`) wait for
  Firebase auth in Stage 8; the services and storage are done.
- KP sub-lords, Chara dasha timing, Tajika/Varshphal confirmation and D6
  are not used.
- Learned timing weights (see section 7).

## 10. Owner decisions (2026-11-11)

1. **Topic definitions, karakas, vargas, age ranges, confidence
   cut-offs**: keep the defaults; the astrologer reviews this ADR and sends
   changes later.
2. **Health**:
   - A general, **non-diagnostic** wellbeing outlook is answered.
     - Topic `health_wellbeing`: 1st house (1.0) and 6th house (0.8) and
       their lords, through the significators.
     - No karaka, divisional chart, age prior or delay checks; never
       backtested.
   - Its own gentle templates (`summary.health`), and every answer ends with
     `question.health_note` ("…not medical advice. For any health concern,
     please see a doctor.").
   - Specific diseases, diagnosis, treatment, surgery outcomes, "will I fall
     ill", death and lifespan stay refused.
3. **Other people**:
   - A question about a person is answered only when it is asked on one of
     the user's own saved **family profiles**:
     - `relation != self` on the profile
     - `relation: family` on the tester preview
   - On the user's own profile it is refused, asking them to select the
     family profile.
   - Family answers follow the same rules (all other refusals still apply)
     and carry the same disclaimer; the answer says `about: family`.
   - "son"/"daughter" are no longer childbirth keywords: they name the
     subject, not the topic.
4. **Backtests** use documented birth times only by default: approved.
5. **Timing weights** start learning, in shadow mode, once a topic has 50+
   check-ins or backtest events: approved (§7).
6. **Real user questions** come later; the current 100 are marked
   self-written.

Versions: topics **1.1.0**, template set **1.3.0**.

## Addendum (2026-11-13): past-event validation (accuracy programme, Step 1)

Owner decisions:

- **Data sources**: friends and family (40–60 people), astrologer case
  files (30–50) and beta users (50+), more where possible. Entry by the
  team in the console and, later, by participants through a form.
- **Birth-time rule**: train on **documented** birth times only (birth
  certificate, hospital record). Measure accuracy for documented and for
  **family-memory** times **separately**. Estimates are stored but not
  measured.
- **First topics**: marriage, job, childbirth, relocation, property.
- **Benchmarks**: A (random windows), B (age-based windows), C (classical
  rules of thumb), D (blind astrologer); E/F optional.

Method (`POST /v1/console/profiles/{id}/validations`):

- The engine answers "when?" as of `years_before` (2 or 5) years before the
  event month, minus one month, from the birth chart only. The real date is
  never an input to the prediction. Scoring is the backtest scoring
  (`horoscope/questions/backtest.py`): rank, top-1/top-3, distance,
  random-window and age baselines.
- Only day- or month-precision dates are accepted; a year-only date cannot
  be scored by month.
- The event is stored as a user-entered, unverified life event (no
  duplicates). The result is stored as a backtest run with
  `params.mode = validation`, kept out of the batch backtest list. The
  training export adds a person's validations to their latest batch
  results; the usual consent and birth-time eligibility rules apply.
- Intake **intake-2** flags past-tense questions (`past_markers`, en + hi)
  so the console can offer the blind check.

## Addendum (2026-11-15): data collection (accuracy programme, Step 2)

Owner decisions:

- **Participants**: our own one-time link page, served by the API
  (`/p/<token>`), no outside service (a Google Form was declined: personal
  data would sit outside our India-only storage). Until the staging
  deployment, friends and family fill the template sheet and the team
  imports it.
- **Review first**: participant submissions wait for a team member's
  approval before they count for accuracy or training; team entries (quick
  entry, sheet import) count at once.

Method:

- People are console test profiles in the creating tester's private list
  (one per birth), backed by a birth profile under an internal `console:`
  user, with `source` (friends_family / astrologer_case / beta_user /
  other) and `review_status` (null = team entry, `pending`, `approved`).
- "Counts" means the events are `verified` (backtests use verified events)
  and the person is not pending (`pending_profile_ids` excludes pending
  people from the training export and from backtests, whatever their
  events say). Approval verifies the events and runs the blind checks;
  rejection deletes the person.
- Quick entry and approval run the Step 1 blind check for every timeable
  event (default 2 years before). Sheet imports do not (hundreds of
  events); the batch Backtest page covers them.
- Training consent: participants tick it on the page (notice versions
  recorded); for team entries the tester confirms the person agreed
  (`team-2026-11-v1`); sheet rows carry `consent_training`.
- Importer errors are codes with English and Hindi messages
  (`import_error.*`); the command line prints the English.

## Addendum (2026-11-17): timing-2 after the prediction audit

`scripts/prediction_audit.py` (no ground truth, 10,000 random births;
findings in `docs/reports/prediction-audit-findings.md`) showed inflated
labels, strong sensitivity to the birth time, and near-equal top windows.
timing-2 keeps every timing-1 weight and changes only the labels:

- Cut-offs recalibrated (seed 424242, 3,000 births, 44,666 windows) to
  20% strong / 50% moderate / 30% weak windows: strong ≥ 81.2 (with the
  dasha and double-transit conditions), moderate ≥ 74.5. Labels are
  relative ("among the best-supported windows across many charts"), never
  probabilities. Recalibrate with `--calibrate` whenever weights change.
- `confidence.time_cap`: highest label per birth-time accuracy (exact:
  strong; ±15 min: moderate; ±1 hour / unknown: weak); the answer adds a
  sentence saying why.
- `confidence.tie_margin: 2.0`: windows within 2 points of #1 get
  `close_to_best`, and the answer says their order means little.
- No yoga definitions changed; prevalence questions are listed for the
  astrologer (classical sources disagree; CLAUDE.md rule 2).

## Addendum (2026-11-18): accuracy scorecard (Step 3) and public cases

- **Benchmark C, classical rules of thumb** (`classical_v1.yaml`): a month
  supports the event when its Maha or Antar lord is the topic-house lord, a
  planet in that house, or the topic karaka, and when Jupiter transits or
  aspects the house (from the Lagna). No strengths, vargas, Ashtakavarga,
  yogas or age prior. Its windows take the engine's top-3 lengths; ties are
  broken at random per case (dasha periods share one value).
- **Two protocols.** *Event-centred* (2 or 5 years before; the existing
  backtest): the event always sits mid-range, which handicaps the age
  baseline (it is pulled toward typical ages, away from the middle).
  *From age* (`years_before = 0`, `run_from_age`): asked from the topic's
  age-prior minimum, 15 years searched, the event wherever it falls (events
  outside the range are skipped). "From age" is the fair comparison for B
  and matches how users ask.
- **Dev / test split** by a hash of the person (30% test). Tuning looks at
  dev only; `--test` reports the test split and appends to
  `docs/reports/scorecard-test-runs.log`.
- **Sanity checks** run with every scorecard: a planted signal must be
  found, pure noise must show no gain.
- **Public cases**: Wikidata (CC0), first marriage and first child, dated
  to the month or day, for people with an exact date of birth and a
  birthplace with coordinates (`scripts/fetch_wikidata_cases.py`). No birth
  times: noon charts, accuracy "unknown", group "not measured". These test
  the method and the date-level factors; they cannot show accuracy with
  documented birth times. Astro-Databank (documented times) only with
  Astrodienst's permission.

