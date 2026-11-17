# Kundali Engine: project overview

*Status on 13 November 2026 · Launch 10 December 2026 · Code freeze 7 December 2026*

The Kundali Engine is the backend of our Astro app (Android, iOS, web). It
calculates Vedic birth charts, interprets them with a rule library,
writes horoscopes for every period, answers timing questions such as "When
will I get married?", learns from real life events, and serves all of it to
the app through a private, secured API. This console is the internal tool
for checking that work.

---

## 1. What is built

### Stage 0 · Project foundation ✅
- Python 3.12 project with pinned dependencies, automatic code checks
  (formatting, linting, strict type checks) and a CI pipeline.
- Docker setup that starts everything locally with one command: database,
  cache, API, background worker, scheduler, ML tracking, mock server and
  this console.
- Data download script for the Swiss Ephemeris (1800–2399 CE) and the
  GeoNames place database (with Hindi place names).

### Stage 1 · Place, time and the birth chart (D1) 🟡
- Place search in English and Hindi, ranked by population; old names
  (Bombay) work.
- Correct historical time zones, including India before 1955 and war time
  in the 1940s; flags for ambiguous or impossible local times; manual
  UTC-offset override; birth-time accuracy (exact, ±15 min, ±1 hour,
  unknown).
- Sidereal planets (Lahiri by default; Raman, KP, True Chitra), Lagna,
  houses (Whole Sign, Equal, Sripati), nakshatra and pada, dignity,
  combustion, planetary war, aspects and conjunctions.

### Stage 2 · Divisional charts and dashas 🟡
- All 16 divisional charts (D1 to D60) by Parashari methods, Vargottama.
- Vimshottari dasha to 5 levels (Maha to Prana) with exact dates, Yogini
  dasha, "current period on any date".
- First API contract and a mock server so the app team could start early.

### Stage 3 · Panchang, transits, Ashtakavarga, matching 🟡
- Daily panchang: tithi, vara, nakshatra, yoga, karana with times,
  sunrise/sunset, moonrise/moonset, Rahu Kaal, Yamaganda, Gulika, Abhijit
  and Brahma muhurat, Amanta/Purnimanta months by region.
- Transits (gochar) from Lagna and Moon, Sade Sati and Dhaiya, ingress
  dates, retrogrades, eclipses.
- Bhinnashtakavarga and Sarvashtakavarga (always 337).
- Guna Milan (36 points, all 8 kootas, standard cancellations) and the
  Manglik check.

### Stage 3A · Test & Validation Console (part 1) ✅
- This console: birth details in, complete kundali out (charts, planets,
  houses, dasha tree, panchang, transits, Ashtakavarga, raw data), North
  and South Indian charts, English and Hindi.
- Births you compute are saved automatically to your own private list (no
  retyping, no duplicates); nine shared sample births; your last birth comes
  back at the next sign-in.
- Clean light and dark themes with selectable accent colours (or a brand
  colour); birth time in 12-hour (AM/PM) or 24-hour with seconds, dates as
  DD/MM/YYYY, and a summary line that confirms the birth before computing.
- Accuracy tools: compare with reference software, golden suite, reviewer
  verdicts (correct / incorrect / unsure) and an accuracy dashboard.

### Stage 4 · Rule engine and database 🟡
- A rule language in YAML and **321 launch rules**: Pancha Mahapurusha,
  Raja, Dhana, Viparita Raja, lunar and solar yogas, Neecha Bhanga, Gaja
  Kesari and more; doshas (Manglik, 12 Kaal Sarp types, Pitra, Grahan,
  Shrapit, Guru Chandal); all 144 "lord of house X in house Y" rules; all
  108 planet-in-house rules.
- Each rule has a strength, life areas, activation by dasha, cancellations
  and its classical source; each has a positive and a negative test.
- PostgreSQL database with encrypted personal data; admins can switch rules
  on/off and change weights (every change creates a new ruleset version).

### Stage 5 · Content and languages 🟡
- Interpretation templates in English and Hindi, 3+ variants each, picked
  deterministically per user and date.
- Language framework: new languages are added with translation files only;
  missing text falls back to English and is reported, never an error.
- Tools to find missing translations and to start a new language pack
  (all 22 scheduled Indian languages are prepared).
- A banned-phrase list (no "guaranteed", no death predictions, no alarming
  health wording) checked automatically.

### Stage 6 · Horoscopes and chart images 🟡
- Daily, weekly, monthly, quarterly and yearly horoscopes: generic by Moon
  sign (prepared every night) and personal (from dasha, transits,
  Ashtakavarga and active yogas; yearly uses a solar-return chart).
- Each horoscope has scores per life area, a summary, key dates, lucky
  colour/number/time, do's and don'ts, checkable predictions and a
  disclaimer.
- Optional AI rephrasing that can never add facts (checked; off by
  default).
- **Birth-chart report:** every dosha (Mangal, Kaal Sarp, Pitra, Angarak,
  Gandmool and more) as present, mild, cancelled or not present with the
  reasons; yogas grouped with the notable ones first; Sade Sati across the
  whole life; and a key-events timeline.
- North and South Indian chart images (SVG, optional PNG), light and dark,
  labels in English or Hindi.

### Stage 7 · Life events, feedback and learning (shadow mode) 🟡
- Users add past life events (3–5 at sign-up) and answer "did it happen?"
  check-ins after a prediction's window ends; thumbs up/down are kept
  separately.
- A separate, optional consent for using data to improve predictions;
  withdrawing it removes the user from all later training.
- A learning layer that tunes rule weights and predicts event timing, but
  only in **shadow mode**: it reports, and changes nothing live until an
  admin switches it on after it beats two baselines.

### Stage 7A · Questions and backtesting 🟡
- "When will I get married?" in English or Hindi across **12 topics**
  (marriage, career, business, finance, property, foreign travel,
  education, childbirth, relationship, legal matters, general outlook,
  health and wellbeing).
- Answers give the top 3 time windows with strong/moderate/weak indicators,
  reasons and delaying factors. **Timings come only from calculations,
  never from AI.** Never a percentage or a certainty.
- Sensitive questions are refused politely (death, lifespan, specific
  illnesses, gambling, harming others). Questions about a family member are
  answered on that member's saved profile.
- Backtesting against real past events, compared with random and age-based
  guessing.
- **Blind check of a past event**: enter what happened and when; the
  engine predicts as of 2 or 5 years earlier without seeing the date, then
  the real month is scored and saved (birth times from documents and from
  family memory are measured separately).
- **Data collection page**: progress against the 100-person target, quick
  entry by the team, sheet import, one-time invite links for people to enter
  their own details (English or Hindi, no predictions shown), and a review
  step before their entries count.

### Stage 8 · API v1, security and privacy 🟡
- **78 live API operations** for the app: profiles, charts, dashas,
  yogas/doshas, transits, horoscopes, questions, panchang, matching,
  events, check-ins, consent, data export, account deletion, push devices,
  and admin tools.
- Firebase sign-in (project `kundalipro`), tester/admin roles.
- Rate limits, encryption keys in AWS KMS, logs without personal data,
  immediate account deletion, full data download, privacy notice and
  consent in English and Hindi.
- A Dart (Flutter) SDK, a Bruno request collection, and an integration
  guide for the app team (`docs/API.md`).

✅ done · 🟡 built and tested, waiting for reviews or inputs

---

## 2. How quality is checked

| Check | Result |
| --- | --- |
| Automated tests | 1,412 on the Mac, all passing (Linux last run: 1,212 at Stage 8) |
| Browser tests of this console | passing (English and Hindi) |
| Contract test of the API (about 6,200 generated requests) | passing: no server errors |
| User A can never see user B's data | tested on every endpoint |
| Personal data in logs | none found |
| Dependency and container security scans | no known issues in the API's libraries; no critical or fixable high issues in the images |
| Languages | 1,645 of 1,645 texts in English and Hindi |

---

## 3. What is waiting on people (before launch)

| Item | Who | Why it matters |
| --- | --- | --- |
| **Independent golden charts** (50 charts from Jagannatha Hora / Drik Panchang / AstroSage) | Owner | Today only 5 self-generated charts check our code. Independent references prove the calculations. |
| **Astrologer review** of rules, horoscopes and question topics | Astrologer | Confirms interpretations and timing logic before users see them. |
| **Native Hindi review** of all texts | Hindi reviewer | Natural, respectful wording. |
| **Enable Firebase Authentication** and sign-in methods | Owner | Nobody can sign in until it is on. |
| **Firebase Web API key** and tester emails | Owner | Console sign-in on staging; tester roles. |
| **Grievance officer contact** and **lawyer review** of the privacy and consent notices | Owner + lawyer | DPDP Act obligations. |
| **Real life events** with documented birth times | Owner / beta users | Backtests and learning need real data. |
| **Swiss Ephemeris licence** (AGPL or commercial) | Owner | Legal use of the ephemeris. |

---

## 4. What is left to build

### Stage 9 (before launch): testing, deployment, handover
- Grow the golden set to 50 independent charts.
- Load test: 500 requests/second for 10 minutes; fast cached and uncached
  responses.
- AWS Mumbai deployment with Terraform: staging and production, database,
  cache, encryption keys, secrets, CDN.
- Monitoring and alerts, daily backups with a tested restore, one-command
  release and rollback.
- Final documentation and runbooks.

### After launch (months 2–6)
- Learned weights go live once enough data shows they beat the baselines.
- Shadbala and Bhava Bala, Chara dasha, full Varshphal (Tajika).
- PDF reports.
- 500+ rules and 1,000 golden charts.
- Rule discovery from data (always reviewed by an astrologer).
- More languages through translation packs.

---

## 5. Ideas for a better customer experience

Suggestions, not yet built. Each can use the engine as it is.

**First minutes in the app**
- **Guided onboarding**: place search with "did you mean…", a clear
  question about how sure the birth time is, and why it matters.
- **Birth-time helper**: when the time is unknown, offer rectification
  from 3–5 past life events (the events are already collected).
- **Instant first reading**: show today's horoscope and three key yogas
  right after sign-up.

**Every day**
- **Morning notification** with one personal line and the day's good time
  window (Abhijit / favourable hora) in the user's language.
- **Home-screen widget**: today's score, lucky colour and Rahu Kaal.
- **Festival and muhurat calendar** from the panchang for the user's city.
- **Check-in reminders** that feel like a diary ("Did the career change
  happen?") and show the user how their feedback improves accuracy.

**Understanding and trust**
- **"Why?" cards**: tap any prediction to see the dasha, transit or yoga
  behind it, in simple words (the reasons are already in every response).
- **Life timeline**: past and future dasha periods with the user's own
  events placed on them.
- **Accuracy so far**: a personal "your check-ins: 7 of 10 happened" badge,
  honest about uncertainty.
- **Plain-language glossary** for every Sanskrit term, in both languages.

**Family and sharing**
- **Family dashboard**: all saved profiles with today's highlights.
- **Compatibility reports** that can be shared as an image or PDF.
- **Gift a reading** to a family member.

**Access and comfort**
- **Hindi voice** read-out of horoscopes; voice questions.
- **More Indian languages** (Tamil, Telugu, Bengali, Marathi, Gujarati,
  Kannada…) as translation packs.
- **Offline mode**: cached charts and the current horoscope work without a
  connection.
- Large-text and dark modes; chart images already support dark themes.

**Later (out of scope for v1)**
- Ask an astrologer (live chat) using the same chart and reasons.
- PDF reports (yearly forecast, marriage, career), already on the
  post-launch list.

---

*Details: `docs/PROGRESS.md` (stage reports), `docs/API.md` (app
integration), `docs/PRIVACY.md`, `docs/SECURITY.md` and the ADRs in
`docs/adr/`.*
