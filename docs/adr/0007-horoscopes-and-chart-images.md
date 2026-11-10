# ADR 0007: Horoscopes, lucky factors and production chart images

Status: accepted (Stage 6, 2026-11-11). Owner decisions taken during the
stage are marked **(owner)**. Astrologer review pending
(`docs/review/horoscopes_review.md`).

## 1. Periods

| Period | Generic (by Moon sign) | Personal |
| --- | --- | --- |
| daily | the date | the date |
| weekly | **Sunday to Saturday (owner)** | same |
| monthly | calendar month | same |
| quarterly | Jan-Mar, Apr-Jun, Jul-Sep, Oct-Dec | same |
| yearly | calendar year | **Varsha**: solar return to the next solar return |

Dates are Asia/Kolkata. Daily positions are taken at 00:30 UTC (06:00 IST,
around sunrise in India) for every day of the period.

## 2. Period scoring (`horoscope/scoring.py`)

Each life area gets `50 + 50·tanh(Σ contributions / scale)`. Every
contribution is kept with a factor id so predictions can cite it. All
weights are data in `horoscope/config/scoring_v1.yaml` (`scoring_version:
scoring-1`), so the ML layer (Stage 7) can propose tuned files.

| Factor | Applies to | How |
| --- | --- | --- |
| `gochar.<planet>` | both | Transit house from the natal Moon, favourable or not by the classical gochar table (Phaladeepika ch. 26): Sun 3/6/10/11, Moon 1/3/6/7/10/11, Mars 3/6/11, Mercury 2/4/6/8/10/11, Jupiter 2/5/7/9/11, Venus 1/2/3/4/5/8/9/11/12, Saturn and the nodes 3/6/11. **Centred** so that a random sky scores 0 (the table has more unfavourable houses than favourable). Averaged over the days; weighted per planet and period (the Moon dominates daily, Jupiter/Saturn/nodes yearly). Routed to areas by house relevance plus planet karakatva. |
| `gochar_lagna.<planet>` | personal | The same, counted from the natal Lagna. |
| `bindus.<planet>` | personal | Bhinnashtakavarga bindus of the transited sign, (b − 4)/4, routed by house from the Lagna. |
| `dasha.<level>.<lord>` | personal | Maha, Antar and Pratyantar lords running in the period (sampled up to 12 times, time-weighted; shares 0.5 / 0.3 / 0.2). Lord quality from the Stage 4 planet strength (dignity, combustion, Navamsa), −0.3 if it rules only dusthanas, +0.3 if a yogakaraka; routed by the houses it rules and occupies. |
| `rule.<id>` | personal | Yogas and doshas (not the 252 routine lordship/placement rules, which act through the dasha factor) whose Vimshottari activation windows overlap the period: nature × weight × strength. |
| `event.*` | both | Sade Sati phase (1/2/3) and Dhaiya (Kantaka/Ashtama) at mid-period; retrograde share of Mercury, Venus, Mars, Jupiter, Saturn; eclipses (×2 in the Moon or Lagna sign); Chandrashtama days (Moon in the 8th from the natal Moon). |
| `varshphal.*` | personal yearly | Muntha house in the annual chart (good 1/9/10/11, bad 6/8/12) and gochar from the annual Lagna. |

Generic horoscopes: Moon sign as Lagna (Chandra Lagna), transits and events
only, no dasha (CLAUDE.md Step 10). Overall score: weighted mean of areas.

**Not modelled (post-launch candidates):** Vedha (gochar obstruction),
Kakshya, Tajika aspects, Varshesha, Mudda dasha, Sahams.

## 3. Key dates

Weekly and longer: for every day, a per-area score from the Moon's house
from the natal Moon (Chandrashtama strongly negative), the tithi at 06:00 IST
(Rikta tithis 4/9/14 and Amavasya avoided; 2/3/5/7/10/11/13/15 favoured) and,
for personal horoscopes, the tara from the birth nakshatra (3, 5, 7
avoided). The best and the most challenging day per area are listed with
their reasons, plus sign ingresses (period-dependent planets), stations and
eclipses as events.

## 4. Lucky colour, number and time window (`horoscope/lucky.py`)

1. Date: the day (daily) or the period's best overall day.
2. Candidates in order: the day lord (vara lord); the reference sign lord
   (Moon sign for generic, Lagna lord for personal); for personal, the
   running Mahadasha lord.
3. Score: +1 if the candidate's transit that day is favourable from the
   natal Moon (gochar table), +0.5 if it is the reference sign lord or its
   natural friend. Highest wins; ties go to the earlier candidate.
4. Colour (Navagraha): Sun red, Moon white, Mars coral red, Mercury green,
   Jupiter yellow, Venus pink, Saturn dark blue, Rahu grey, Ketu brown.
5. Number (Vedic numerology): Sun 1, Moon 2, Jupiter 3, Rahu 4, Mercury 5,
   Venus 6, Ketu 7, Saturn 8, Mars 9.
6. Time window: the first daytime hora (sunrise to sunset in 12 equal
   parts, Chaldean order from the day lord) of the winning planet that does
   not overlap Rahu Kaal; else the day lord's; else none (nodes have no
   hora). Place: **New Delhi for generic (owner)**, the birth place for
   personal (the app may later pass the current place).

## 5. Text

All sentences are templates (`content/templates/<lang>/horoscope.yaml`,
`periods.yaml`; template set 1.1.0), chosen deterministically from
(subject, period start, key): repeat reads are identical, days differ.
Do's and don'ts come from the two strongest and the weakest areas plus
events (Saturn, Mercury retrograde, eclipse, Chandrashtama). Remedies: one
for the weakest area's planet (and Saturn during Sade Sati/Dhaiya), always
with the remedies disclaimer. Health text never diagnoses.

**Checkable predictions:** areas scoring ≥ 65 (positive) or ≤ 38 (caution);
window = the period; `rule_ids` = the strongest factor ids in that
direction; `prediction_id = uuid5(subject | period | start | area | kind |
all versions)`, so regeneration is idempotent and language does not change
the id. Personal predictions are stored in `predictions`
(`PredictionRepo.save_from_horoscope`, insert-or-ignore).

## 6. Optional LLM rephrasing (`horoscope/llm.py`)

Off by default (`KUNDALI_LLM_REPHRASE`). Only the summary paragraph is sent,
with an instruction to keep every fact. The reply is rejected (template text
kept) if it adds a number, month, planet, sign or life-area term
(`llm_terms.area.*` per language), is in the wrong script, contains a
banned phrase, is empty or > 1.6× longer, or the call fails/is refused.
Counts and the rejection rate are logged. Model `claude-opus-5-5` at low
effort (configurable `KUNDALI_LLM_MODEL`); `anthropic` is the optional
extra `llm`.

## 7. Scheduling and caching (`workers/`)

Celery Beat in Asia/Kolkata: daily 21:00 (tomorrow), Saturday 21:00 (next
week), 25th 21:00 (next month), 25 Mar / 24 Jun / 24 Sep / 25 Dec 21:00
(next quarter, 7 days ahead), 15 Dec 21:00 (next year), watchdog 23:00. Each
job builds 12 signs × launched languages; skips entries already cached with
the same versions; stores the public JSON in Redis until the period ends
(+6 h) and a row in `horoscopes` (unique on subject, period, language and
versions). Retries: 5, exponential back-off. The watchdog logs an error and
increments `metrics:horoscope_generation_incomplete_total` in Redis if any
job due today is incomplete (Prometheus export arrives with Stage 9
monitoring). Personal horoscopes are computed on first request and cached
(encrypted) until the period ends, keyed by profile + period + language +
all versions.

## 8. Chart images (`render/`)

* North Indian (houses fixed, anticlockwise from the top diamond) and South
  Indian (signs fixed, Pisces top-left, Lagna marked by a corner diagonal),
  any varga, light/dark themes, optional degrees.
* Markers: retrograde (R / व), combust (c / अ), exalted (+), debilitated (−).
  Noto Sans has no ↑/↓ arrows, so + and − are used. Varga dignity is
  exaltation/debilitation by varga sign; retrograde/combust are D1 states.
* Fonts **(owner)**: WOFF subsets of Noto Sans and Noto Sans Devanagari
  (SIL OFL) committed in `render/fonts`, built by
  `scripts/build_font_subsets.py` (fontTools, dev only) from the chart labels
  of every language pack. Layout closure is computed per label word so only
  conjuncts that can occur are kept (Devanagari subset ~16 KB). The font is
  chosen from `languages.yaml`; a new script needs its Noto URL in the build
  script. English charts ~9 KB, Hindi ~27 KB (limit 30 KB).
* PNG (1×, 2×, 3×) via CairoSVG **(owner: Docker images only)**. Cairo
  cannot shape Devanagari, so for PNG the labels are shaped with HarfBuzz
  (`uharfbuzz`, extra `render`) **(owner)** using committed TTF subsets and
  drawn as outlines; no system fonts are needed. The API and console images
  install `libcairo2`; on a Mac without Cairo, PNG returns 503
  `png_unavailable` and the console offers SVG only.
