# Kundali Engine API v1: guide for the app team

**Contract:** [`openapi/openapi-v1.yaml`](../openapi/openapi-v1.yaml) (OpenAPI 3.1,
43 operations). It is generated from the server code by
`scripts/export_openapi.py`, and CI fails if it drifts from the code.

## Mock server (use it now)

```bash
docker compose up -d mock          # http://127.0.0.1:4010
curl -H 'Authorization: Bearer test' http://127.0.0.1:4010/v1/profiles
curl -H 'Authorization: Bearer test' -H 'Prefer: example=hi' \
     'http://127.0.0.1:4010/v1/horoscope/leo?period=daily'
```

- Every operation returns its documented example: English by default, Hindi
  with `Prefer: example=hi`.
- Any non-empty `Authorization: Bearer …` header is accepted. Without one, you
  get `401`.
- The mock validates your requests against the schema (bad input → `422`), so
  it catches contract mistakes early.
- To run the mock without this repo:
  `docker run -p 4010:4010 -v $PWD/openapi:/o stoplight/prism:5.14.1 mock -h 0.0.0.0 /o/openapi-v1.yaml`.

## Conventions

| Topic | Rule |
| --- | --- |
| Base path | `/v1` |
| Success body | `{"data": …, "meta": {engine_version, ruleset_version, template_version, model_version, language, generated_at}}` |
| Errors | RFC 9457 `application/problem+json`: `{type, title, status, code, detail?, instance?, errors?}`. Branch on `code` (stable), show `title` (localised). |
| Language | `Accept-Language` picks any served language (`en`, `hi` at launch; exact tag, then base language, then `en`). `meta.language` says what you got; `meta.template_version` which interpretation templates produced the text. See `docs/LANGUAGES.md`. |
| Auth | `Authorization: Bearer <Firebase ID token>`; only `/v1/health` and `/v1/version` are public. |
| Engine keys | Planets (`sun` … `ketu`), signs `1-12` (Aries = 1), nakshatras `1-27` and dasha lords are language-neutral keys. Responses keep these keys and add text next to them: findings carry `name`, `interpretation`, `timing`, `reason_texts`, `cancellation_texts`, `life_areas[].text`, remedy `text`; matching carries `text` (koota names and explanations, verdict, flags, Manglik). Reasons also stay as `{key, args}` messages for audit. |
| Dates | ISO 8601. Datetimes are UTC (`Z`) unless the field is local, e.g. panchang times carry their offset. |
| Regions | `PlaceResult.region` (e.g. `IN.36`) from place search should be sent back as `birth.place.region`; it selects the Purnimanta/Amanta month. Both month names are always returned. |
| Durations | `utc_offset` in charts is an ISO 8601 duration (`PT5H30M`); in requests, send `"+05:30"`. |
| Pagination | `?cursor=&limit=`; the response has `data.next_cursor` (null on the last page). |
| Status | `x-status: live` operations work on the real server today. `x-status: draft` operations return `501 not_implemented` until their stage lands. |

## Live today (real server, `docker compose up api`)

| Endpoint | Notes |
| --- | --- |
| `GET /v1/health`, `GET /v1/version` | public |
| `GET /v1/places/search?q=&lang=&limit=` | English or Hindi query and display; old names (Bombay) work; `"Lucknow, Uttar"` narrows by state |
| `POST /v1/charts/preview` | **Internal (tester role)**, not for the app. D1 + 16 vargas + current Vimshottari/Yogini dasha + panchang at birth + transits (Sade Sati/Dhaiya) at `at` + Ashtakavarga; nothing is stored. In local dev, send `X-Dev-Role: tester`. |
| `POST /v1/matching/preview` | **Internal (tester role).** Guna Milan (8 kootas, explanation keys) + Manglik for two births; nothing is stored. |
| `GET /v1/horoscope/{moon_sign}?period=&date=` | **Public.** Generic horoscope (Moon sign as Lagna, transits only), pre-generated nightly and served from the cache; `Cache-Control: public, max-age=` until the period ends. Text in the `Accept-Language` language. |
| `GET /v1/horoscope/{moon_sign}/preview` | **Internal (tester role).** Same, computed fresh. |
| `POST /v1/horoscope/preview` | **Internal (tester role).** Personal horoscope for unsaved birth details (dasha, transits from Moon and Lagna, Ashtakavarga, active yogas; yearly = Varshphal year). |
| `POST /v1/charts/preview/image` | **Internal (tester role).** Production chart image: North/South Indian, any varga, light/dark, degrees, SVG or PNG (1x/2x/3x; 503 `png_unavailable` without Cairo). Version headers `X-Engine-Version` etc. |

Horoscope fields: `overall_score`, `areas[]` (score, band, text, `drivers`),
`summary`, `key_dates[]`, `events[]`, `lucky` (colour, number, hora window,
rule), `dos`, `donts`, `remedies` + `remedies_disclaimer`, `predictions[]`
(`prediction_id`, area, kind, window, `rule_ids`), `dasha`, `varshphal`,
`versions` (incl. `scoring_version`) and `disclaimer`. Rules: ADR 0007.
`GET /v1/profiles/{id}/horoscope` and `/charts/{varga}/image` use the same
builders once profiles are stored (Stage 8).

## Stage 7: life events, check-ins, consent, learning

**For the app (contract only, live in Stage 8).** The drafts are updated:
- `POST /v1/profiles/{id}/events` (month/year precision: send the first day)
- `POST /v1/profiles/{id}/events/batch`: onboarding, 3-5 past events, all or
  nothing
- `GET /v1/feedback/pending`: items now carry `area` and `kind`
- `POST /v1/predictions/{id}/feedback`: allowed only after the window ends;
  409 `feedback_not_due` before
- `POST /v1/horoscope/reactions`: thumbs up/down, engagement only, never an
  accuracy label
- `PUT /v1/me/consent`: `consent_text_version` `2026-11-v1`; the text is the
  i18n key `consent.training.v1` (en + hi)

Life events now return `source` (`user` / `astrologer` / `import`). New
error codes:
- `event_in_future`, `event_before_birth`, `duplicate_event` (409)
- `event_batch_size`, `feedback_not_due` (409)
- `unknown_consent_version`

**Live now, internal only (Test Console, tester role).** All under
`/v1/console/`:
- `subjects`: enable events for a saved test profile
- `profiles/{id}/events` (+ `/batch`, `PATCH` verified, `DELETE`)
- `profiles/{id}/consent`
- `profiles/{id}/horoscope`: generate and store, with live and shadow
  scores
- `profiles/{id}/predictions`
- `profiles/{id}/feedback/pending`
- `predictions/{id}/feedback`
- `profiles/{id}/reactions`
- `learning`

These endpoints refuse app users' profiles (404).

**Live, admin only.**
- `GET/PUT /v1/admin/learning`: the `learning.live` flag; 409
  `no_live_model`
- `GET /v1/admin/models`, `POST /v1/admin/models/{id}/promote` (409
  `model_not_promotable`) and `/retire`
- `GET /v1/admin/reports/learning`
- `GET /v1/admin/review-queue`, `POST /v1/admin/review-queue/{id}/decision`

`meta.model_version` is `none` while learning is in shadow mode. It becomes
the promoted model's id only after an admin switches `learning.live` on.
See `docs/LEARNING.md`.

## Stage 7A: questions ("When will I get married?") and backtests

**For the app (contract final, live with Firebase auth in Stage 8).**
- `POST /v1/profiles/{id}/questions` with `{"text": "मेरी शादी कब होगी?"}`
  (English or Hindi), or `{"topic": "marriage", "question_type": "when",
  "range_months": 60}` after the user picked a topic.
- `GET /v1/profiles/{id}/questions`: history, newest first
  (`{question_id, created_at, answer}`).
- Until Stage 8 the real server returns 501; the mock server returns the en
  and hi examples.

The answer object (`data`):

| Field | Meaning |
| --- | --- |
| `intake` | `topic`, `topic_name`, `question_type` (`when` / `will` / `period_outlook`), `time_range_months`, `confidence` (`high` / `low`), `source` (`keywords` / `llm` / `user`), `needs_topic` |
| `topic_choices` | When `intake.needs_topic` is true: show this list and ask again with `topic` |
| `refused`, `refusal_key`, `refusal` | Sensitive or out-of-scope questions are refused with a polite message: death, lifespan, specific diseases / diagnosis / surgery, lottery/betting, harming others, and another person's life when asked on the user's own profile. No windows. |
| `about` | `self`, or `family` when asked on one of the user's saved family profiles. Ask about a family member from **their** profile: there, "When will my son get married?" is answered. Same rules and disclaimer. |
| `summary` | One templated sentence |
| `likelihood` | `label` strong / moderate / weak and its text. **Never a percentage.** |
| `windows[]` (max 3) | `rank`, `start`/`end` (first/last day), `start_month`/`end_month`, `period` (localised), `score` (relative, 50 = typical month), `confidence` + `confidence_label` ("Strong indicators"), `reasons[]` (`key`, `text`), `prediction_id` |
| `delaying_factors[]` | `key`, `text` |
| `monthly_scores[]` | `month` (`YYYY-MM`), `score`, `window` (rank or null): draw the timeline |
| `prediction_ids` | One per window; check-ins appear in `GET /v1/feedback/pending` after the window ends |
| `versions` | engine, ruleset, template, model, `timing_version`, `topics_version`, `intake_version` |
| `disclaimer` | Always present |

A general **wellbeing outlook** ("How will my health be next year?",
"अगले साल मेरा स्वास्थ्य कैसा रहेगा?") is answered with gentle wording. The
`summary` always ends with a note to see a doctor for any concern.

Timings come only from engine calculations (ADR 0009). An optional LLM may
only classify the text, and is off by default.

**Live now, internal only (tester role).**
- `POST /v1/questions/preview`: birth details + `question`, with optional
  `as_of`, `karaka_mode` (`neutral` / `traditional`), `gender`, `working`
  and `relation` (`self` / `family`). Adds `working`: significators with roles, afflicting planets,
  dasha periods in the range, double-transit months, and factor
  contributions per window.
- `POST/GET /v1/console/profiles/{id}/questions`: ask for a console subject
  and store the answer and window predictions (idempotent); history.
- `POST /v1/console/backtests` (`years_before` 2 or 5, `topic`,
  `include_undocumented_times`), `GET /v1/console/backtests` and
  `GET /v1/console/backtests/{run_id}`. Each run gives a summary (overall,
  by topic, by version: top-3 hit rate with 95% interval, top-1, median
  distance, random and age baselines, improvement intervals, `reliable` at
  30+ events) and per-event rows.

## Questions or changes

Propose contract changes before building against a new shape. Draft
operations may still change until their stage is done; live ones change only
with a version bump.
