Read docs/BUILD_PROMPT.md and docs/PROGRESS.md. This is STAGE 6: horoscope generation for all periods, and production chart images. Stages 0-5 and 3A are complete. Do only this stage. Before starting, save this exact prompt to docs/prompts/stage-6.md.

TASK 1 - PERIOD SCORING (horoscope/scoring.py)
- For a natal chart and a period (daily, weekly, monthly, quarterly, yearly), score each life area 0-100 from: Maha/Antar/Pratyantar dasha lords (house lordship, placement, strength), transits from Moon and Lagna, Ashtakavarga transit bindus, active rules whose activation windows overlap the period, and special events (Sade Sati phase, retrogrades, eclipses, sign ingresses).
- All factor weights live in a versioned config file so the ML layer (Stage 7) can tune them later.
- Key dates: for weekly, monthly, quarterly and yearly periods, find the best and most challenging days per life area (Moon transits, tithi, nakshatra, ingress dates).
- Generic horoscopes: use the Moon sign as Lagna (Chandra Lagna) with transits only, no dasha.
- Personal yearly: Varshphal-lite (solar return moment + annual transits). Full Tajika is post-launch.

TASK 2 - HOROSCOPE BUILDER (horoscope/builder.py)
- Output per horoscope: overall score; per-area scores with short text; summary paragraph; key dates; lucky colour, number and time window (rule-based from the day lord and favourable planets, with the rules documented in an ADR); do's and don'ts; remedies with the disclaimer; checkable predictions, each with prediction_id, life area, window start/end and the rule ids behind it; all version fields; the disclaimer.
- All text comes from the Stage 5 templates in the requested language (en/hi), with deterministic variants. Add any new keys to both packs and keep the banned-phrases check passing.
- Optional LLM rephrasing (config flag llm.rephrase, default OFF): send only engine facts + template text; reject any output that adds dates, planets, numbers or life areas, or is in the wrong language or script; fall back to the template text and log the rejection rate.
- Save checkable predictions to the predictions table (needed for feedback in Stage 7).

TASK 3 - SCHEDULING AND CACHING (workers/)
- Celery Beat jobs in Asia/Kolkata time: daily generic horoscopes for tomorrow at 21:00; weekly on Saturday 21:00; monthly on the 25th; quarterly 7 days before the quarter starts; yearly on 15 December. Each job generates all 12 signs x all launch languages, is idempotent, retries on failure, and alerts (log + metric) if not complete by 23:00.
- Personal horoscopes: computed on first request, cached in Redis until the period ends, keyed by profile + period + all versions.
- Add internal endpoints for the console: GET /v1/horoscope/{moon_sign}/preview and POST /v1/horoscope/preview (birth details + period + date). Update openapi-v1.yaml and the mock examples (en and hi).

TASK 4 - PRODUCTION CHART IMAGES (render/)
- SVG for North Indian (diamond, houses fixed) and South Indian (signs fixed, Lagna marked) styles, for any varga.
- Planet abbreviations in the chosen language, optional degrees, markers for retrograde, combust, exalted and debilitated; Lagna marker.
- Light and dark themes. Fonts: Noto Sans + Noto Sans Devanagari subset embedded; font chosen from the language metadata so new scripts work later.
- PNG output via CairoSVG at 1x, 2x and 3x.
- Replace the console's temporary SVG renderer with this one.

TASK 5 - CONSOLE
- Turn on the Horoscope tab: pick a period and date, see generic and personal horoscopes side by side, scores per life area as a chart, key dates, predictions, versions, and the raw JSON. Reviewer verdicts (Correct / Incorrect / Unsure + comment) on each horoscope and each prediction.
- Charts tab uses the production renderer, with download as SVG or PNG.

TESTS
- Determinism: the same inputs and versions give byte-identical horoscope JSON.
- Generating all generic horoscopes for one day (12 signs x periods due x 2 languages) completes in under 60 s.
- A personal daily horoscope, uncached, takes under 500 ms.
- LLM guard: unit tests where the rephrased output adds a date or planet are rejected.
- Banned-phrases check passes on generated horoscopes in en and hi.
- Beat schedule test: each job is registered at the right IST time and is idempotent when run twice.
- SVG snapshot tests for both styles, en and hi, light and dark; each SVG under 30 KB; Hindi text renders correctly.
- Console Playwright test covers the Horoscope tab.
- Run on both Mac and the Linux CI-like container.

REVIEW FILE
- Generate docs/review/horoscopes_review.md: 5 test charts x 5 periods x 2 languages, plus the 12 generic daily horoscopes for one date, for owner and astrologer review.

FINISH: run all tests, update docs/PROGRESS.md, list anything you need me to decide, commit as "Stage 6 complete: horoscopes and chart images" and tag stage-6, push to GitHub if the remote is set up, then stop.
