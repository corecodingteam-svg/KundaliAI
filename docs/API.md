# Kundali Engine API v1: integration guide for the app team

Everything the Astro app (Flutter: Android, iOS, web) needs to call the API.

| What | Where |
| --- | --- |
| Contract (source of truth) | [`openapi/openapi-v1.yaml`](../openapi/openapi-v1.yaml): OpenAPI 3.1, 78 operations, en + hi examples for each. Interactive docs: `GET /v1/docs` on any dev/staging server. |
| Dart SDK (Flutter) | [`clients/dart/kundali_api`](../clients/dart/kundali_api): generated, do not edit. Regenerate with `uv run python scripts/generate_sdk.py --check`. |
| Bruno collection | [`clients/bruno`](../clients/bruno): every app operation in English and Hindi, with `local` and `staging` environments. |
| Mock server | `docker compose up -d mock` → `http://127.0.0.1:4010` (returns the spec examples). |

Internal operations (Test Console previews, `/v1/console/*`, `/v1/admin/*`)
are marked `x-internal` and are **not** in the SDK or the Bruno collection.

---

## 1. Signing in (email + password)

The API has its own accounts: an email and a password (at least 10
characters). Sign-up and sign-in return a **session**: an access token
(15 minutes) and a refresh token (30 days). Send the access token on every
call:

```text
Authorization: Bearer <access token>
```

```dart
import 'package:kundali_api/api.dart';

final auth = HttpBearerAuth()..accessToken = () => _session?.accessToken ?? '';
final client = ApiClient(basePath: 'https://kundlipro.advaitamaa.com', authentication: auth)
  ..addDefaultHeader('Accept-Language', 'hi');
final authApi = AuthApi(client);

// Sign up (201) or sign in (200): both return the same Session.
_session = (await authApi.register(RegisterIn(email: email, password: password, language: 'hi')))!.data;
_session = (await authApi.login(LoginIn(email: email, password: password)))!.data;

// Before the access token runs out (expiresIn seconds), or after a 401 token_expired:
_session = (await authApi.refresh(RefreshIn(refreshToken: _session!.refreshToken)))!.data;
```

| Operation | What it does |
| --- | --- |
| `POST /v1/auth/register` | New account; `409 email_taken` if the email has one, `422 invalid_email` / `password_too_short` |
| `POST /v1/auth/login` | `401 invalid_credentials` for a wrong email **or** password (the same answer either way) |
| `POST /v1/auth/refresh` | New access + refresh token pair |
| `POST /v1/auth/logout` | Signs out on **every** device (all refresh tokens stop working) |
| `POST /v1/auth/password` | Change password: signs out every other device, returns new tokens for this one |

- **Store the refresh token securely** (Keychain / Keystore, e.g.
  `flutter_secure_storage`), never in plain preferences. Keep the access token
  in memory.
- **On `401`:** look at `code`:
  - `token_expired`: refresh, then retry **once**.
  - `token_revoked` (from refresh): the user signed out elsewhere or changed the
    password: show the sign-in screen.
  - `invalid_token` / `unauthorized`: sign the user out.
- **`503 auth_unavailable`:** the server's sign-in keys are not configured; retry later.
- **Privacy:** the email is stored encrypted and looked up through a keyed hash;
  the password only as a PBKDF2 hash. `GET /v1/me` shows your own email.
- **Roles:** `user`, `tester` or `admin`, stored on the account (set by the
  backend team with `scripts/set_role.py`) and carried in the access token; a
  change applies at the next refresh. `GET /v1/me` shows the role.
- **No password reset by email yet:** a forgotten password is reset by the
  backend team (`scripts/set_role.py <email> user --password`).

### Signing in during development

| Situation | How |
| --- | --- |
| Local API (`docker compose up api`, `KUNDALI_ENV=dev`) without an account | Send `X-Dev-User: <any name>` instead of a token, e.g. `X-Dev-User: priya-test`. Each name is a separate test user. Add `X-Dev-Role: tester` or `admin` for internal endpoints. **These headers are ignored in staging and prod.** The Bruno `local` environment already does this. |
| Local API with real sign-in | `POST /v1/auth/register` against the local API (dev uses built-in signing keys), or `scripts/set_role.py you@example.com admin --create`. |
| Staging / production | Real accounts only. Testers get the `tester` role with `scripts/set_role.py` (backend team). |

---

## 2. Conventions

| Topic | Rule |
| --- | --- |
| Base path | `/v1`. JSON over HTTPS. Request bodies up to 64 KB (`413 payload_too_large`). |
| Success body | `{"data": …, "meta": {engine_version, ruleset_version, template_version, model_version, language, generated_at}}`. Keep `meta` with anything you store or report as a bug. |
| Errors | RFC 9457 `application/problem+json`: `{type, title, status, code, detail?, instance?, errors?}`. **Branch on `code`** (stable); **show `title`** (already localised). `errors[]` lists bad fields as `{loc, msg}`. |
| Language | `Accept-Language: hi` or `en` (any served language; falls back to `en`). `meta.language` says what you got. |
| Disclaimer | Every prediction (horoscope, findings, yogas, doshas, matching, question answer) carries `disclaimer`: show it. |
| Ownership | A profile, event, question, prediction or device that is not the caller's answers **404** (never 403). |
| Engine keys | Planets (`sun` … `ketu`), signs `1-12` (Aries = 1), nakshatras `1-27`: language-neutral keys next to localised text. |
| Dates | ISO 8601. Instants are UTC (`Z`) unless the field is local; birth `time` is local clock time (`HH:MM:SS`). Supported dates: 1800-01-02 … 2399-12-30. |
| Pagination | `?limit=` and `?cursor=`; responses carry `data.next_cursor` (null on the last page). Cursors are opaque. |
| Compression | Send `Accept-Encoding: br, gzip` (Dart's `http` does gzip by default). |
| IDs | UUIDs. Question and prediction ids are deterministic (asking the same question on the same day returns the same answer). |

---

## 3. Recommended onboarding flow

```mermaid
sequenceDiagram
  participant App
  participant API
  App->>API: GET /v1/notices (public)
  App->>API: POST /v1/auth/register (or /login)
  App->>App: show privacy notice
  App->>API: PUT /v1/me/privacy {privacy_notice_version}
  App->>API: GET /v1/places/search?q=…
  App->>API: POST /v1/profiles (relation self, time accuracy, time source)
  App->>App: optional: training-consent screen (separate, default off)
  App->>API: PUT /v1/me/consent {training_consent, consent_text_version}
  App->>API: POST /v1/profiles/{id}/events/batch (3-5 past events)
  App->>API: POST /v1/devices (push token)
  App->>API: GET /v1/profiles/{id}/horoscope?period=daily
```

1. **Sign up or sign in** (`POST /v1/auth/register` / `login`), then `GET /v1/me`.
2. **Privacy notice:** `GET /v1/notices` returns the current privacy notice
   and training-consent notice in the user's language, with their versions.
   Show the privacy notice and record acceptance with
   `PUT /v1/me/privacy {"privacy_notice_version": "2026-11-v1"}`. When
   `GET /v1/notices` shows a newer version than `GET /v1/me`, show it again.
3. **Birth details:** place search (`GET /v1/places/search?q=लखनऊ`), then
   `POST /v1/profiles` with `relation: self`:
   - `birth.time` (or `null` if unknown) and `birth.time_accuracy` (`exact`,
     `approx_15min`, `approx_1hr`, `unknown`);
   - `birth.place` exactly as returned by place search (keep `geoname_id` and
     `region`: the region selects the lunar month system);
   - `birth_time_source` (`birth_certificate`, `hospital_record`,
     `family_memory`, `estimate`): ask "Where does this time come from?".
     Only documented times are used for learning and backtests.
4. **Training consent (separate, optional):** show the
   `training_consent` notice text with an unticked choice. Send
   `PUT /v1/me/consent {"training_consent": true|false, "consent_text_version": "2026-11-v1"}`.
   Using the app must not depend on it.
5. **3-5 past events:** `POST /v1/profiles/{id}/events/batch` (all or
   nothing) — e.g. first job, marriage, relocation, with `date_precision`
   (`day` / `month` / `year`: send the first day of the month/year). They
   power backtesting and, with consent, learning.
6. **Push:** `POST /v1/devices` with the FCM token.
7. **First horoscope:** `GET /v1/profiles/{id}/horoscope?period=daily`.

### Birth details: field rules for the app screens

Ambiguous input is the most common source of wrong charts. Use these rules
(the Test Console follows them too):

| Field | Show to the user | Send to the API |
| --- | --- | --- |
| **Date of birth** | **DD/MM/YYYY**, typed or from a calendar; allowed 01/01/1800 … 31/12/2399. | `birth.date`: ISO `YYYY-MM-DD` (e.g. `1990-08-15`). |
| **Time of birth** | **12-hour with AM/PM by default**, with a switch to **24-hour** (many certificates use 24-hour). Separate **hour**, **minute** and optional **second** pickers (no free text). Always show the result both ways: "10:30:00 PM = 22:30:00". | `birth.time`: 24-hour local clock time `HH:MM:SS` (e.g. `22:30:00`). **12 AM → `00:xx`, 12 PM → `12:xx`.** |
| **Time unknown** | A checkbox "I don't know my birth time". Explain that 12:00 noon is used, and that the Lagna, houses and divisional charts are then less reliable. | `birth.time: null` and `birth.time_accuracy: "unknown"`. |
| **How exact** (only when the time is known) | Exact / within 15 minutes / within 1 hour. | `birth.time_accuracy`: `exact`, `approx_15min`, `approx_1hr`. |
| **Where the time comes from** | Birth certificate / hospital record / family memory / estimate. | `birth_time_source`. |
| **Place** | Search box (English or Hindi) with a result list showing city, state and country. | `birth.place` exactly as returned by search: keep `geoname_id`, `latitude`, `longitude`, `timezone` and `region`. |
| **Coordinates / time zone** (advanced, rarely needed) | Hidden under "Advanced". Decimal degrees: north and east positive. Time zone from a list, never free text. | `birth.place.latitude/longitude/timezone`. |
| **Fixed UTC offset** (advanced) | Only when the record states a different clock, e.g. Bombay Time before 1955: sign + hours + minutes + seconds pickers. | `birth.utc_offset`: `+04:51`, `+05:53:20`. Omit it otherwise; historical time-zone rules are applied automatically. |
| **Confirm** | Before saving, one line: "Born 15/08/1990, 10:30:00 PM, Lucknow (Asia/Kolkata)". | — |

Labels in the user's language (all are in the en + hi packs: `console.*`
keys can be reused); digits stay Latin unless the user chooses native
numerals.

Family members: `POST /v1/profiles` with `relation` `spouse`, `child`,
`parent`, `sibling`, `friend` or `other` (max 20 profiles, one `self`).
Questions about a family member ("When will my son marry?") must be asked on
**that member's** profile.

---

## 4. Endpoints with examples

`$T` is an access token from `POST /v1/auth/login`; `$P` a profile id. Full request and response
examples (en + hi) for every operation are in the spec and in Bruno.

### Meta, notices, places (public except search)

```bash
curl https://$HOST/v1/health
curl https://$HOST/v1/version
curl -H 'Accept-Language: hi' https://$HOST/v1/notices
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/places/search?q=Lucknow&limit=5'
```

### Account

```bash
curl -H "Authorization: Bearer $T" https://$HOST/v1/me
curl -X PUT -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
     -d '{"privacy_notice_version":"2026-11-v1"}' https://$HOST/v1/me/privacy
curl -X PUT -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
     -d '{"training_consent":true,"consent_text_version":"2026-11-v1"}' https://$HOST/v1/me/consent
curl -H "Authorization: Bearer $T" https://$HOST/v1/me/consent      # 404 until decided
curl -H "Authorization: Bearer $T" https://$HOST/v1/me/export       # everything, as JSON
curl -X DELETE -H "Authorization: Bearer $T" https://$HOST/v1/me    # see §7
```

### Profiles

```bash
curl -X POST -H "Authorization: Bearer $T" -H 'Content-Type: application/json' https://$HOST/v1/profiles -d '{
  "name": "Asha Verma", "relation": "self", "gender": "female",
  "birth": {"date": "1990-05-15", "time": "10:30:00", "time_accuracy": "exact",
            "place": {"geoname_id": 1264733, "name": "Lucknow, Uttar Pradesh, India",
                      "latitude": 26.8467, "longitude": 80.9462,
                      "timezone": "Asia/Kolkata", "region": "IN.36"}},
  "birth_time_source": "birth_certificate"}'
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/profiles?limit=20'
curl -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P
curl -X PUT -H "Authorization: Bearer $T" -H 'Content-Type: application/json' -d @profile.json https://$HOST/v1/profiles/$P
curl -X DELETE -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P
```

Errors: `409 self_profile_exists`, `409 profile_limit`, `422 birth_outside_range`.

### Charts and dashas

```bash
curl -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P/kundali               # ?ayanamsa=raman&house_system=equal
curl -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P/charts/D9
curl -H "Authorization: Bearer $T" -H 'Accept-Language: hi' \
     'https://$HOST/v1/profiles/$P/charts/D1/image?style=north&theme=dark&format=svg' -o d1.svg
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/profiles/$P/charts/D9/image?format=png&scale=3' -o d9.png
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/profiles/$P/dasha?levels=2&limit=200'
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/profiles/$P/dasha?system=yogini&levels=2'
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/profiles/$P/dasha/current?date=2026-11-10T00:00:00Z'
```

Images: SVG (default) or PNG at 1x/2x/3x; labels in the request language;
versions in `X-Engine-Version` etc. headers.

### Interpretation and transits

```bash
curl -H "Authorization: Bearer $T" -H 'Accept-Language: hi' https://$HOST/v1/profiles/$P/findings
curl -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P/yogas
curl -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P/doshas
curl -H "Authorization: Bearer $T" -H 'Accept-Language: hi' https://$HOST/v1/profiles/$P/report
curl -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P/ashtakavarga
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/profiles/$P/transits?date=2026-11-10'
```

**Birth-chart report** (`/report`, ADR 0011): one call for a "Reports"
screen. `summary` (counts, Sade Sati sentence, next event), `doshas` (every
dosha with `status` present / mild / cancelled / absent, `status_text`,
`details`, `rules`, `note`, `remedies`), `yogas` (groups, strongest first,
`notable` flag), `sade_sati` (every cycle with phases, `current`, `past`),
`dhaiya`, and `key_events` (title, text, date, age, intensity, past). All
text is in the request language; show `disclaimer` and, with remedies,
`remedies_disclaimer`. Cache for an hour (ETag).

### Horoscopes

```bash
curl -H 'Accept-Language: hi' 'https://$HOST/v1/horoscope/leo?period=daily'               # public, CDN
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/profiles/$P/horoscope?period=weekly'
```

Periods: `daily`, `weekly`, `monthly`, `quarterly`, `yearly` (personal
yearly = Varshphal-lite). Each horoscope has `predictions[]` with
`prediction_id`s: these come back later as check-ins.

### Questions

```bash
curl -X POST -H "Authorization: Bearer $T" -H 'Accept-Language: hi' -H 'Content-Type: application/json' \
     -d '{"text":"मेरी शादी कब होगी?"}' https://$HOST/v1/profiles/$P/questions
curl -X POST -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
     -d '{"topic":"career_job","question_type":"when","range_months":36}' https://$HOST/v1/profiles/$P/questions
curl -H "Authorization: Bearer $T" 'https://$HOST/v1/profiles/$P/questions?limit=20'   # newest first
```

| Answer field | Use |
| --- | --- |
| `intake.needs_topic`, `topic_choices` | The text was unclear: show the topics and ask again with `topic`. |
| `refused`, `refusal` | Show `refusal` (polite, localised). Death, lifespan, specific illnesses/diagnosis/surgery, gambling, harming others, and another person on your own profile. |
| `about` | `self` or `family` (asked on a family profile). |
| `summary`, `likelihood` | Headline text; likelihood is strong / moderate / weak, **never a percentage**. |
| `windows[]` (≤ 3) | `period` (localised), `score` (50 = typical month), `confidence_label`, `reasons[].text`, `prediction_id`. |
| `delaying_factors[]`, `monthly_scores[]` | Explanations; draw `monthly_scores` as a timeline. |
| `disclaimer` | Always show. Health outlooks end with "see a doctor". |

Timings come only from engine calculations; no LLM ever produces dates.

### Life events, check-ins, reactions

```bash
curl -X POST -H "Authorization: Bearer $T" -H 'Content-Type: application/json' https://$HOST/v1/profiles/$P/events/batch -d '{
  "events": [{"type":"first_job","date":"2012-07-01","date_precision":"month"},
             {"type":"marriage","date":"2016-02-14"},
             {"type":"relocation","date":"2019-01-01","date_precision":"year"}]}'
curl -X POST -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
     -d '{"type":"promotion","date":"2025-04-01","date_precision":"month","note":"Team lead"}' https://$HOST/v1/profiles/$P/events
curl -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P/events
curl -X DELETE -H "Authorization: Bearer $T" https://$HOST/v1/profiles/$P/events/$EVENT
curl -H "Authorization: Bearer $T" -H 'Accept-Language: hi' https://$HOST/v1/feedback/pending
curl -X POST -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
     -d '{"outcome":"happened","comment":"Got the offer"}' https://$HOST/v1/predictions/$PRED/feedback
curl -X POST -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
     -d '{"scope":"sign","moon_sign":5,"period":"daily","start_date":"2026-11-10","reaction":"up"}' \
     https://$HOST/v1/horoscope/reactions
```

Event types: `marriage`, `engagement`, `divorce`, `childbirth`, `first_job`,
`job_change`, `promotion`, `job_loss`, `business_start`, `relocation`,
`foreign_travel`, `property_purchase`, `vehicle_purchase`,
`education_milestone`, `major_illness`, `surgery`, `accident`,
`death_of_parent`, `financial_gain`, `financial_loss`, `legal_case`,
`spiritual_initiation`, `other`.

Check-ins: a prediction appears in `GET /v1/feedback/pending` once its
window has ended. The pending item's `text` is the question to show
(localised). Outcomes: `happened`, `partly`, `did_not_happen`, `not_sure`.
Thumbs up/down (`reactions`) is engagement only.

### Panchang and matching

```bash
curl -H 'Accept-Language: hi' 'https://$HOST/v1/panchang?lat=26.8467&lng=80.9462&date=2026-11-10'   # public
curl 'https://$HOST/v1/panchang?place_id=1264733'                                               # GeoNames id
curl -X POST -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
     -d "{\"bride_profile_id\":\"$P1\",\"groom_profile_id\":\"$P2\"}" https://$HOST/v1/matching
```

### Devices

```bash
curl -X POST -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
     -d '{"token":"<FCM token>","platform":"android","language":"hi","daily_horoscope":true}' https://$HOST/v1/devices
curl -H "Authorization: Bearer $T" https://$HOST/v1/devices
curl -X DELETE -H "Authorization: Bearer $T" https://$HOST/v1/devices/$DEVICE    # on sign-out
```

Registering the same token again updates the device (also after another
account signs in on the same phone). Tokens are encrypted and never returned.

---

## 5. Error codes

| HTTP | `code` | Meaning | App action |
| --- | --- | --- | --- |
| 400 | `bad_request` | Body is not valid JSON | Bug: fix the request |
| 401 | `unauthorized` | No token | Sign in |
| 401 | `token_expired` | Access token ran out | `POST /v1/auth/refresh`, retry once |
| 401 | `invalid_token`, `token_revoked` | Token rejected, or signed out elsewhere | Show sign-in |
| 401 | `invalid_credentials` | Wrong email or password | Explain |
| 409 | `email_taken` | Email already has an account | Offer sign-in |
| 422 | `invalid_email`, `password_too_short`, `password_too_long` | Sign-up input | Explain |
| 403 | `forbidden` | Role missing (internal endpoints) | — |
| 404 | `not_found` | Unknown id, or not yours | Refresh the list |
| 409 | `self_profile_exists`, `profile_limit` | One `self` profile; max 20 | Explain |
| 409 | `duplicate_event`, `event_batch_size`, `feedback_not_due` | Event already recorded; 3-5 events; window not ended | Explain |
| 413 | `payload_too_large` | Body over 64 KB | Bug |
| 422 | `validation_error` | Invalid fields (`errors[]`) | Show field errors |
| 422 | `birth_outside_range`, `date_out_of_range` | Outside 1800-2399 | Explain |
| 422 | `event_in_future`, `event_before_birth` | Impossible event date | Explain |
| 422 | `unknown_consent_version`, `unknown_notice_version` | Stale notice | Reload `GET /v1/notices` |
| 422 | `invalid_cursor` | Bad page cursor | Restart the list |
| 422 | `unsupported_dasha_system`, `no_sunrise` | Not available | Explain |
| 429 | `rate_limited` | Too many requests | Wait `Retry-After` seconds |
| 500 | `internal_error` | Server bug (reported to us) | Retry later |
| 503 | `ephemeris_unavailable`, `place_index_unavailable`, `png_unavailable`, `auth_unavailable`, `database_unavailable` | Temporary | Retry with back-off; use SVG if PNG fails |

---

## 6. Caching

| Response | Server sends | What the app should do |
| --- | --- | --- |
| Kundali, vargas, chart images, dasha, findings, yogas, doshas, Ashtakavarga, transits | `ETag`, `Cache-Control: private, max-age=3600, must-revalidate` | Cache per profile; after an hour revalidate with `If-None-Match` (→ `304`, no body). Drop on profile edit. |
| Personal horoscope | `ETag`, `private, max-age=<until period end>` | Cache until the period ends (e.g. the daily one until midnight IST). |
| Generic horoscope, panchang, notices | `ETag`, `public, max-age=…` | CDN-cacheable; shared by all users. |
| Profile | `ETag`, `private, max-age=0` | Revalidate on open. |
| Everything else | `Cache-Control: no-store` | Do not cache. |

ETags are weak (`W/"…"`) and identical with or without compression. A
`304` also means `meta` is unchanged except `generated_at`.

Rate limits are generous (per user and per IP, per minute; tighter for
questions, matching and PNG). On `429` wait `Retry-After` seconds.

---

## 7. Privacy duties of the app

- Show the **privacy notice** before collecting birth details, and the
  **training-consent** notice as a separate, optional choice (both from
  `GET /v1/notices`, versioned, en + hi).
- Offer **Download my data** (`GET /v1/me/export`, JSON) and **Delete my
  account** (`DELETE /v1/me`). Deletion is immediate and includes the sign-in
  email and password; then clear the stored tokens.
  Encrypted backups expire by `backups_purged_by` (30 days).
- Never log birth details, names, notes or tokens in app analytics or crash
  reports.
- See `docs/PRIVACY.md` for the full checklist.

---

## 8. Mock server and changes

- `docker compose up -d mock` → `http://127.0.0.1:4010`. Every operation
  returns its documented example; Hindi with `Prefer: example=hi`. Any
  non-empty bearer token is accepted.
- The contract changes only with a version bump; propose changes before
  building against a new shape. Regenerate the SDK after every spec update.
- Internal endpoints for the Test Console are described in `docs/CONSOLE.md`.
