# Test & Validation Console

An internal Streamlit tool for testers and astrologers. Use it to check charts,
compare them with reference software, mark verdicts and track accuracy.

> **Internal only.** It runs locally and on staging (behind VPN / IP allowlist),
> **never in production and never on a public URL**. It refuses to start unless
> `KUNDALI_ENV` is `dev` or `staging`. The API also blocks its preview endpoints
> everywhere else.

## How it works

```text
browser ──► console (Streamlit, :8501) ──► API (:8000)  POST /v1/charts/preview
                    │                                    POST /v1/matching/preview
                    │                                    GET  /v1/places/search
                    └──► PostgreSQL: test_profiles, review_notes, golden_runs
```

- The console **never imports engine code**. Every chart, panchang, dasha,
  finding and match comes from the API, so each check also tests the API path.
- **Staging and production:** testers sign in with their **account** (email +
  password, `POST /v1/auth/login`). The console sends the access token to the
  API, which requires the `tester` or `admin` role (`scripts/set_role.py`).
  Tokens are refreshed 2 minutes before they expire. In production the API
  serves the console's endpoints only with `KUNDALI_INTERNAL_ENDPOINTS_IN_PROD=true`.
- **Local development:** username/password logins from `KUNDALI_CONSOLE_USERS`
  and the shared secret `X-Console-Token` (`KUNDALI_CONSOLE_API_TOKEN`). The
  API accepts the token **only with `KUNDALI_ENV=dev`**.
- Saved profiles, verdict chart inputs and comments are stored encrypted
  (AES-256-GCM, same field encryption as the rest of the database).

## Start it

```bash
docker compose up -d --build console     # also starts postgres, redis, migrate, api
open http://127.0.0.1:8501
```

Without Docker (API already running on :8000):

```bash
export KUNDALI_CONSOLE_API_TOKEN=dev-console-token     # same value the API has
export KUNDALI_CONSOLE_USERS="$(uv run python scripts/console_user.py tester --generate)"
export KUNDALI_DATABASE_URL=postgresql+psycopg://kundali:kundali@127.0.0.1:15432/kundali
uv run streamlit run tools/console/app.py
```

| Variable | Meaning |
| --- | --- |
| `KUNDALI_API_URL` | API base URL (compose: `http://api:8000`) |
| `KUNDALI_CONSOLE_AUTH` | `account` or `env` (default: `env` in dev, `account` elsewhere; `env` is refused outside dev) |
| `KUNDALI_CONSOLE_API_TOKEN` | env mode: shared secret; must match the API's value |
| `KUNDALI_CONSOLE_USERS` | env mode: `name:hash;name2:hash` (PBKDF2-SHA256) |
| `KUNDALI_ENV` | `dev` or `staging`; `prod` with account sign-in only |
| `KUNDALI_DATABASE_URL` | For test profiles, verdicts, golden runs |
| `KUNDALI_GOLDEN_DIR` | Golden folder ("Add to golden set" writes here) |

## Log in

**Staging and production: accounts.** Sign in with your email and password.
An account needs the tester (or admin) role, granted once by the owner:

```bash
uv run python scripts/set_role.py tester@example.com tester            # or admin / none
uv run python scripts/set_role.py owner@example.com admin --create     # new account (password asked)
```

The role applies at the next sign-in (or token refresh). Without it the console shows "This
account does not have the tester or admin role".

**Local development login** (docker-compose default, dev only):

| Username | Password |
| --- | --- |
| `tester` | `kundali-tester-dev` |

To create your own local logins:

```bash
uv run python scripts/console_user.py alice              # prompts for a password (10+ chars)
uv run python scripts/console_user.py bob --generate     # prints a random password once
```

Each command prints `name:<hash>`. Join entries with `;` and put them in
`CONSOLE_USERS` in `.env` (write every `$` as `$$` there). Passwords are
never stored, only salted hashes. After 5 failed attempts (either mode), a
browser session is locked until it is reloaded.

## Enter a chart (sidebar)

1. **Language**: every served language, shown by its native name (English,
   हिन्दी). Every label, table header, name, finding, interpretation, reason,
   remedy and matching explanation switches; findings text comes from the API
   in that language. Your sidebar choices are kept when you switch. Golden-diff
   item ids (e.g. `rahu kaal start`) stay in English because they match the
   reference CSV columns.
2. **Load test profile** (optional): pick a saved profile.
3. **Name** (optional).
4. **Date of birth**: use the picker (1800–2100), or type `DD-MM-YYYY` in the
   box below it. A typed date wins over the picker.
5. **Time of birth**: `HH:MM` or `HH:MM:SS`, plus **accuracy** (exact, ±15 min,
   ±1 hr, unknown). With no time, noon is used and accuracy is `unknown`.
6. **Place**: type in English or Hindi (e.g. `Lucknow` or `लखनऊ`), press
   **Search place**, then choose a match. The caption shows the name, lat/lng and
   time zone. Under **Manual override** you can change lat, lng, the IANA zone,
   or force a UTC offset such as `+05:21:10`.
7. **Settings**: ayanamsa, house system, node (mean/true), chart style
   (North/South), month system (by region / amanta / purnimanta), transit date
   (default today).
8. Press **Compute chart**. Below the button, the console shows the **UTC
   offset actually used** (e.g. `+06:30` for 1942 war time) and any time flags.
9. **Save test profile** stores the inputs for reuse.

## Tabs

| Tab | What to check |
| --- | --- |
| Summary | Lagna, Moon and Sun sign, nakshatra/pada, current dasha, Sade Sati, ayanamsa, UTC used, time flags, versions |
| Charts | Production renderer (via `POST /v1/charts/preview/image`): D1 and D9 side by side plus any varga D1–D60; light/dark theme, degrees; download SVG or PNG (1x/2x/3x; PNG needs Cairo, present in the Docker image) |
| Planets | Sign, degree, nakshatra, pada, nakshatra lord, house, dignity, retrograde, combust, speed |
| Houses | Sign, lord, where the lord sits, occupants, aspects received |
| Dasha | Vimshottari Maha › Antar › Pratyantar; the current period is opened and highlighted; Yogini below |
| Panchang at birth | Tithi, nakshatra, yoga, karana with end times; month in **both** amanta and purnimanta; Rahu Kaal, Abhijit |
| Transits | Positions on the transit date; Sade Sati / Dhaiya with the sign-by-sign sub-periods |
| Ashtakavarga | BAV grid for 7 planets plus the SAV row, with the **337 check** |
| Yogas & Doshas | Life-area bar chart, dosha summary (Manglik severity), every yoga/dosha with strength, reason, "present but cancelled", activation windows, source with ⚠️ **unverified** flag, remedies with disclaimer |
| Matching | Enter the second person, choose bride/groom: total, raw and after-cancellation scores, Nadi/Bhakoot flags, Manglik comparison, verdict band |
| Raw JSON | The full API response; **Download JSON** |
| Compare with reference | See below |
| Horoscope | Pick a period and date, press **Generate horoscopes**: generic (Moon sign) and personal side by side: overall score, life-area chart and texts, key dates, lucky factors, do's and don'ts, remedies, predictions (each with a verdict box), versions and raw JSON; a verdict box for each horoscope |
| Ask a Question | See below (Stage 7A) |

## Reports tab (birth-chart report, ADR 0011)

On the Kundali page, after computing a birth. The top row counts doshas
present, notable yogas, the Sade Sati status and the key events, with the
next event below. Sub-tabs:

- **Doshas:** each present, mild or cancelled dosha as a card: a status
  badge, the facts (for Mangal Dosha, Mars's house from the Lagna, Moon and
  Venus), the reasons and cancellations, when it is most likely to show
  (dasha), the source, a note, and optional remedies with the disclaimer.
  Doshas not present are listed in one line.
- **Yogas:** notable yogas first, then all yogas by type in collapsed
  groups, strongest first; Moon-based Mahapurusha yogas are marked
  secondary.
- **Sade Sati & Dhaiya:** a lifetime timeline (birth to 100) with each
  cycle's three phases and the Dhaiya periods, a dashed line for today, and
  tables with dates and ages.
- **Key events:** grouped by year, filterable by type; past events grey.

## Ask a Question tab (Stage 7A)

1. Compute a chart (or load a saved profile), open **Ask a Question**.
2. Type the question in English or Hindi ("When will I get married?",
   "मेरी शादी कब होगी?"). Optionally:
   - pick the **Topic** and **Question type** (they override what the text
     says)
   - set the **Range** (1-15 years, default 5) and the **As of** date
     (pretend "today" is that date)
   - set the **Karakas**: gender-neutral (default) or traditional by gender
   - say **whose chart** it is: the user's own, or a saved family profile.
     A question about another person ("When will my son get married?") is
     answered only for a family profile; on the user's own chart it is
     refused.
3. **Ask** shows:
   - the detected topic, type, range and confidence (`keywords` / `llm` /
     `user`)
   - refused questions show the polite refusal; unclear ones ask you to pick
     a topic
   - health questions get only a general wellbeing outlook ending with the
     doctor note; specific illnesses, surgery and the like are refused
   - the summary and likelihood
   - the **top windows as cards** (period, relative score, strong /
     moderate / weak indicators, reasons)
   - the **timeline** of monthly scores, coloured by window
   - **delaying factors**, versions, raw JSON and the disclaimer
4. **Show working** adds:
   - the significators table (score, strength, roles)
   - afflicting planets
   - the Maha–Antar periods in the range
   - double-transit months
   - each factor's contribution to each window (dasha, double transit,
     bindus, yogas/doshas, age prior)
5. **Save as a prediction for this console subject** (when the loaded
   profile has events enabled on the Events & feedback page) stores the
   answer and one prediction per window. Check-ins appear on that page once
   a window has passed.
6. **Verdict**: Agree / Disagree / Unsure + comment, saved to
   `review_notes` (tab `question`, finding `question.<topic>`). Agree counts
   as correct on the accuracy dashboard.

### Check a past event (blind)

Step 1 of the accuracy programme. Switch the Ask tab to **Check a past
event (blind)**:

1. The birth must be a saved profile. Computed births are saved
   automatically, so compute or load one first.
2. Choose **what happened** (marriage, engagement, first job, job change,
   promotion, childbirth, relocation, foreign travel, property or vehicle
   purchase, business start, education milestone, financial gain, legal
   case) and **when**. The date can be exact or month only; a year-only
   date cannot be scored month by month.
3. Choose **Predict as of** 2 or 5 years before the event, and where the
   **birth time** comes from. That decides the group:
   - birth certificate / hospital record: **documented**, counts for
     accuracy and training
   - family memory: accuracy reported **separately**, not used for training
   - estimate or not known: stored, **not measured**
4. **Predict blind, then score**. The engine answers "when?" from the birth
   chart only, as of that earlier date; the real date is not an input. Then:
   - **Hit** (inside window #n) or **Miss** (months from the nearest of the
     top 3 windows)
   - the rank of the real month, the chance that random windows of the same
     length would hit, and whether an age-based guess would have hit
   - the blind answer (windows, reasons, timeline) with the **real month
     marked in red**
5. The event is saved on this person as a life event (unverified, not
   duplicated if it is already there), and the check is stored as a
   validation result. **Past checks for this person** lists every check
   and the top-3 hit count.

Validation results are kept out of the batch backtest list, and the
training export uses them only for people with documented birth times and
training consent. If the question text is about the past ("When did I get
married?"), the normal Ask mode suggests this check instead.

## Data collection page (accuracy programme, Step 2)

Collects people and their past life events for measuring accuracy. Owner
decisions (2026-11-15): people enter their own details through a one-time
link served by our API (no outside service), or the team enters them;
team entries count at once, participant entries wait for review.

- **Progress**: people with past events against the 100-person target,
  with training consent, waiting for review; by source (friends and family,
  astrologer case, beta user), by birth-time group (documented / family
  memory / not measured) and by topic (★ = the first topics: marriage, job,
  childbirth, relocation, property); invite-link counts. Team-wide counts
  only, no personal data.
- **Quick entry**: compute or load the person's birth on the Kundali page
  first. Add the private id or name, source, where the birth time comes
  from, gender, consent, and up to five past events. **Save and check
  blind** saves to your own list (one entry per birth), marks the events as
  counting, and checks each timeable one blind (2 or 5 years before). Events
  the engine cannot time, too close to birth, or with a year-only date are
  saved and listed as not checked.
- **Import a sheet**: download the template (one row per past event), fill
  it in Excel or Google Sheets, upload the CSV, **Check the sheet** (every
  problem as row, column and message, in the console language), then
  **Import**. A row with a problem blocks the import unless you tick
  "import the people whose rows are all valid". Rows with consent `no` are
  not imported. Imported events count at once; run the Backtest page for
  the accuracy over everyone.
- **Invite links**: one link per person: who it is for (only you see it),
  source, page language (English / हिन्दी), days open (default 14). The
  link is shown **once**: copy it and send it. The person enters their
  birth date and time, where the time comes from, place (then picks the
  right one from a list), gender (optional) and up to five past events,
  reads the privacy and training-consent notices and ticks both. They see
  no predictions. Open links can be withdrawn. Until the staging server is
  deployed (Stage 9) links work only on this computer or network.
- **Review** (count shown on the tab): each participant entry with its
  birth details, birth-time source and group, and events. **Approve**: the
  events count from now on and are checked blind. **Reject and delete**
  (confirm first): everything the person sent is deleted. Entries appear
  only for the tester who created the link.

## Backtest page (Stage 7A)

Measures timing accuracy on **verified past events of consented people**
(console subjects and imported people):

1. Choose **years before the event** (5 or 2), a topic (or all), and
   whether to include birth times that are not documented. The default is
   training-eligible times only: Rodden AA/A, birth certificate or hospital
   record.
2. **Run backtest**. For each event the engine runs as of that many years
   before it, and records:
   - the rank of the real month
   - whether it fell in the top-1 / top-3 windows
   - the distance to the nearest window
3. **Accuracy dashboard** for the chosen run:
   - top-3 hit rate with its 95% interval and top-1 hit rate
   - median distance in months
   - the same for **random windows** of the same length and for
     **age-based windows**
   - the improvement over each, with intervals
   - by topic (with a chart) and by engine/timing/topics/model version
   - skipped events and per-event rows
4. **Reading it.**
   - Fewer than **30** events shows **"not yet reliable"**.
   - "Better than both baselines" needs both improvement intervals above
     zero.

Same run from the command line (HTML report, also stored as a run):

```bash
uv run python scripts/run_backtest.py --years-before 5
uv run python scripts/run_backtest.py --topic marriage --years-before 2 --out data/reports/marriage.html
uv run python scripts/run_backtest.py --synthetic planted   # self-check, nothing stored
```

## Events & feedback page (Stage 7)

1. **Pick a saved test profile.** Save one on the Kundali page first. The
   first time, choose the birth-time source and Rodden rating, then press
   **Enable events and check-ins**. The page then shows whether the birth
   time is good enough for training.
2. **Training consent.** Shows the consent text (version `2026-11-v1`).
   **Record consent** / **Withdraw consent** are timestamped and audited. A
   withdrawal excludes the profile from the next export.
3. **Life events.**
   - Add one at a time (type, date, day/month/year precision, source,
     encrypted note), or 3-5 at once in **Onboarding batch** (all or
     nothing).
   - **Toggle verified** marks a reviewed event.
   - Future dates, dates before birth and duplicates are refused.
4. **Stored predictions.**
   - **Generate and store horoscope** for a past period stores its
     predictions with the live score and the shadow model's score.
   - Thumbs up/down are recorded for engagement only.
5. **Check-ins due.** Predictions whose window has ended. Answer happened /
   partly / did_not_happen / not_sure; answers can be changed.

Bulk data: `scripts/import_training_data.py` creates the same test profiles
and events from the owner's spreadsheet (`docs/LEARNING.md`).

## Learning page (Stage 7)

Read-only:
- whether `learning.live` is on
- the model in force (`none` = classical)
- the newest shadow model
- the model registry
- recent export/retraining runs
- data volume
- thumbs counts

Promotion is an admin action (`docs/LEARNING.md`).

## Look and birth-details fields

- **Light and dark mode:** menu ⋮ (top right) → Settings → Theme (Light,
  Dark or System; the browser remembers it). Both modes are designed
  (`.streamlit/config.toml`).
- **Accent colour:** sidebar → Appearance → Saffron (default), Indigo,
  Teal, Maroon, or **Brand colour** (any hex from the colour picker).
- **Date of birth:** DD/MM/YYYY (type day, month, year, or use the
  calendar); 1800-2399. All other dates in the console use DD/MM/YYYY too.
- **Time of birth:** 12-hour with AM/PM, or 24-hour; hour, minute and
  second pickers; the result is shown both ways ("10:30:00 PM · 22:30:00").
  "Birth time unknown" uses 12:00 noon and sets the accuracy to unknown.
- **Manual override:** coordinates with N/E-positive hints, the time zone
  from a list, and a fixed UTC offset as sign + hours + minutes + seconds.
- A summary line confirms the full birth before computing; loading a saved
  profile fills every field.

## Saved births (no retyping)

- **Auto-save:** every birth you compute (**Compute chart**, or the partner in
  **Matching**) is saved to *your* list automatically. Computing the same
  birth again does not add a copy; giving it a name renames it.
- **Private per tester:** each login sees only its own saved births. Give
  every tester their own login (`scripts/console_user.py` locally; an account
  + `scripts/set_role.py` on staging and production).
- **Samples:** nine shared sample births (`tools/console/samples.yaml`,
  marked "(sample)") are added automatically for everyone: the golden-test
  births A-E, Bombay Time with a fixed offset, a birth with unknown time and a
  matching pair. They cannot be renamed or deleted; add more in the YAML file.
- **Load test profile:** your pinned births, then the most recently used, then
  the samples; type to search. Picking one fills every field. The Matching
  tab has the same list for the partner.
- **Next sign-in** restores the last birth you used.
- **Manage saved profiles:** rename, pin/unpin or delete the selected birth;
  "Clear unpinned" removes all of yours that are not pinned (after a tick).

## Project info page

**Project info** (last item in the navigation) explains the whole project in
English or Hindi: what each stage built, how quality is checked, what is
waiting on people, what is left (Stage 9 and post-launch) and ideas for a
better customer experience. Edit `tools/console/info/en.md` and `hi.md`
(same sections in both; other languages show English with a note).

## Mark verdicts

Each tab ends with a **Your verdict** box, and every yoga/dosha has its own box:
**Correct / Incorrect / Unsure**, an optional comment, then **Save verdict**.
Each verdict saves to `review_notes` with:

- your tester name
- the tab
- the finding id (rule id) for yogas and doshas
- the exact chart inputs (encrypted)
- the engine, ruleset, template and model versions

Please always add a comment to **Incorrect** verdicts saying what the right
answer is and where it comes from (software, book, chapter).

## Compare with reference software

**Compare with reference** tab:

1. Choose **chart** or **panchang**.
2. Upload or paste CSV in the template formats from `tests/golden/`:
   - `reference_template.csv` (positions, signs, nakshatra/pada, varga signs)
   - `dasha_reference_template.csv` (optional Maha/Antar start dates)
   - `panchang_reference_template.csv`
   See `docs/GOLDEN_CHARTS.md` for how to read values from Jagannatha Hora,
   Drik Panchang or AstroSage.
3. Press **Compare**. The console recomputes each case through the API using the
   reference's own inputs. It shows a diff table (green = within tolerance,
   red = outside):

| Item | Tolerance |
| --- | --- |
| Planet longitude | 1 arc-second (widened to the reference's own precision, e.g. 60″ if it gives whole minutes) |
| Lagna | 1 arc-minute |
| Dasha start | 1 minute |
| Panchang times | 2 minutes |
| Signs, nakshatra, pada, varga signs, element names | exact |

4. When a case fully matches, **Add … to golden set** writes it to
   `tests/golden/charts_d1.json` (or `panchang.json`). It then runs in `pytest`
   and in the golden page. Commit the file afterwards. Only add cases copied from
   **independent** software, and fill in `source` honestly.

## Golden suite page

**Golden suite** (left navigation) → **Run golden suite**. Every case in
`tests/golden` (charts with vargas and dashas, panchang, matching) runs
**through the API**, using the same tolerances as `pytest tests/golden`. You get:

- passed / failed counts
- independent vs self-generated counts
- the worst difference per case
- a drill-down of every failing item

**Self-generated** cases are labelled `SELF-GENERATED (not independent)`. They
come from Swiss Ephemeris itself and only check our wrapper code. Each run is
saved in `golden_runs` with the engine and ruleset versions.

## Accuracy dashboard

**Accuracy dashboard** (left navigation):

- golden-suite pass rate per engine version (latest run each)
- count of independent vs self-generated golden cases
- verdicts by tab and by rule, with % correct
- the list of **rules marked incorrect**
- **Export all notes (CSV)**: one row per verdict with tester, tab, finding
  id, verdict, comment, versions and chart input. The export holds birth
  details, so keep it private and delete it when done.

## Tests

| Test | Command |
| --- | --- |
| Unit + API auth + views | `uv run pytest tests/console/test_console_unit.py` |
| Golden runner equals pytest golden | `uv run pytest tests/console/test_console_golden.py` |
| Full app (AppTest + live API thread + throwaway DB; includes Ask a Question and Backtest, en + hi) | `uv run pytest tests/console/test_console_app.py` |
| Browser smoke (login, Lucknow 15-08-1990 10:30, en + hi; Ask a Question for a saved profile, en + hi) | `docker compose up -d console && uv run playwright install chromium && uv run pytest -m console` |

The browser smoke test skips itself when nothing listens on
`KUNDALI_CONSOLE_URL` (default `http://127.0.0.1:8501`). Set
`KUNDALI_CONSOLE_TEST_USER` / `KUNDALI_CONSOLE_TEST_PASSWORD` for non-default
logins, and `KUNDALI_CONSOLE_SHOTS=<dir>` to keep a screenshot on failure.

## Deploying

- Staging (AWS design): run the console as its own service in the staging VPC
  only, with no public load balancer (VPN or an IP allowlist).
- Self-hosted (kundlipro.advaitamaa.com VPS): the console runs next to the
  production API behind a web-server password (Caddy basic auth) **and** the
  account sign-in with the tester/admin role; the API has
  `KUNDALI_INTERNAL_ENDPOINTS_IN_PROD=true`.
- `KUNDALI_CONSOLE_AUTH=account` (the default outside dev). No console token
  and no env logins outside dev.
- Without `KUNDALI_INTERNAL_ENDPOINTS_IN_PROD`, internal endpoints
  (`/v1/*/preview`, `/v1/console/*`) do not exist on the production API (404).
