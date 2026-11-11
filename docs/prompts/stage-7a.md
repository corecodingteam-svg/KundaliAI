Read docs/BUILD_PROMPT.md and docs/PROGRESS.md. This is STAGE 7A: question answering ("When will I get married?", "When will I get a job?") and backtesting to measure prediction accuracy. Stages 0-7 and 3A are complete. Do only this stage. Before starting, save this exact prompt to docs/prompts/stage-7a.md. Answers must come only from engine calculations; an LLM must never invent timings.

TASK 1 - QUESTION UNDERSTANDING (horoscope/questions/intake.py)
- Topics at launch: marriage, career_job (new job, job change, promotion), business, finance_wealth, property_vehicle, foreign_travel_settlement, education, childbirth, relationship, legal_matters, general_period_outlook.
- Question types: when (timing), will (likelihood within a period), period_outlook (how will the next year be for X).
- Classifier: keyword and phrase rules in en and hi first (e.g. शादी, विवाह, नौकरी, प्रमोशन, विदेश, संतान, घर, व्यापार). Optional LLM classifier (config flag, default OFF) that returns ONLY JSON {topic, question_type, time_range}; if confidence is low, the console and API ask the user to pick the topic from a list.
- Sensitive or out-of-scope questions (death, lifespan, medical diagnosis, lottery/gambling/betting, harming others, questions about another person without their chart) return a polite refusal message key in en/hi, never a prediction.

TASK 2 - TIMING ENGINE (horoscope/questions/timing.py)
- Per-topic YAML in rules/library/questions/: relevant houses, karaka planets, relevant divisional chart, supporting and obstructing rules. Examples: marriage = houses 7 (primary), 2, 11; karakas Venus and Jupiter (gender-neutral default, traditional gender-specific karaka as a setting); D9 confirmation; afflicted 7th lord or Saturn/Rahu affliction as delay factors. Career = houses 10, 6, 2, 11; karakas Sun, Saturn, Mercury; D10. Define all launch topics and record the sources in an ADR for my astrologer to check.
- Significators: occupants of the relevant houses, their lords, planets aspecting them, nakshatra lords of those planets, and karakas, ranked by strength.
- Month-by-month scoring over the requested range (default next 5 years, max 15):
  1) dasha support: Maha/Antar/Pratyantar lords that are significators (strongest weight);
  2) double transit: Jupiter and Saturn both aspecting or occupying the relevant house or its lord, from Lagna or Moon;
  3) Ashtakavarga bindus for the transiting planets in the relevant signs;
  4) supporting/obstructing rules from the findings;
  5) a plausibility prior (e.g. typical age range for the event), configurable and never decisive on its own.
  All weights in a versioned config that the Stage 7 learning layer can tune (shadow mode applies here too).
- Output: top 3 windows (start and end month) with a relative score and confidence label (strong / moderate / weak indicators); reasons for each window in plain language from templates (en/hi); delaying factors; the monthly score series. "Will" questions get a likelihood label with the same reasons. Never a certainty or a percentage that implies certainty.
- Every answer is saved as a prediction (question text, topic, windows, all versions, prediction ids), so the user can give feedback when the window passes. The disclaimer is always attached.

TASK 3 - API
- POST /v1/profiles/{id}/questions (question text, or topic + type + optional range) -> answer object.
- GET /v1/profiles/{id}/questions (history).
- POST /v1/questions/preview (internal, tester role) with birth details in the body, for the console.
- Update openapi-v1.yaml, the mock examples (en and hi) and docs/API.md.

TASK 4 - CONSOLE: "ASK A QUESTION" TAB
- Free-text question box (en/hi) + topic dropdown + range selector.
- Shows: detected topic and type, top windows as cards, a timeline chart of monthly scores with the windows highlighted, reasons per window, delaying factors, versions, raw JSON.
- "Show working" toggle: significators table, dasha periods used, double-transit months, and each factor's contribution to every window's score.
- Reviewer verdicts (Agree / Disagree / Unsure + comment) saved to review_notes.

TASK 5 - BACKTEST (accuracy measurement)
- For each verified past event of a consented person (from the Stage 7 import or the console), run the timing engine as of a date before the event (configurable: 2 or 5 years earlier) and record: rank of the actual event month, whether it fell in the top-1 or top-3 windows, and the distance in months to the nearest window.
- Console Backtest page and an accuracy dashboard: hit rate in top-3 windows and median distance in months, by topic and by engine/model version, compared with (a) random windows of the same total length and (b) age-based base-rate windows. Show sample sizes and confidence intervals, and flag any result with fewer than 30 events as "not yet reliable".
- Script: scripts/run_backtest.py [--topic marriage] [--years-before 5] producing an HTML report.
- Feed backtest results into the Stage 7 learning pipeline as labelled data (consented people only).

TESTS
- Classifier: 50 example questions in en and 50 in hi map to the right topic and type; sensitive questions are refused in both languages.
- Determinism: the same chart, question and versions give identical windows.
- Synthetic backtest with a planted pattern detects better-than-baseline accuracy; with random data it reports no improvement.
- Answer text passes the banned-phrases check and always includes the disclaimer.
- Console Playwright test: ask "When will I get married?" and "मेरी शादी कब होगी?" for a saved test profile and see windows, reasons and the timeline chart.
- Run on both Mac and the Linux CI-like container.

FINISH: run all tests; run the backtest on whatever real imported data exists and include the result (with the honest sample-size warning); update docs/PROGRESS.md and docs/CONSOLE.md; list anything you need me to decide; give me the exact command to run the backtest myself; commit as "Stage 7A complete: questions and backtesting" and tag stage-7a; push to GitHub if the remote is set up; then stop.
