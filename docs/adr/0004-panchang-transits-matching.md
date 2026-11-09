# ADR 0004: Panchang, transits, Ashtakavarga and matching

- **Status:** Accepted. Owner decisions recorded 2026-11-10 (marked **Approved by owner** or
  **Owner decision**). Two small follow-ups are marked **[CONFIRM]**.
- **Date:** 2026-11-10 (Stage 3)
- **Code:** `engine/panchang.py`, `engine/transits.py`,
  `engine/strength/ashtakavarga.py`, `engine/matching.py`, data tables in `engine/tables/`
- **Engine version:** 0.3.0

## Guiding principle (owner decision)

**Match the software our users trust.** When methods differ, the reference is:

| Area | Reference software |
| --- | --- |
| Chart, dashas, Ashtakavarga | **Jagannatha Hora** |
| Panchang | **Drik Panchang** |
| Kundali matching | **AstroSage** |

Golden reference data is copied from these, and tables or methods are aligned
with them when the data shows a difference. Classical sources (BPHS etc.)
remain the cited origin of each rule.

All Swiss Ephemeris access goes through `engine.ephemeris.session()`. It
holds the lock and sets the ephemeris path once per thread (the Linux TLS fix
from Stage 2). The engine is pure: callers pass dates, instants and regions,
and the engine never reads a clock.

## 1. Panchang

| Topic | Decision |
| --- | --- |
| Hindu day | Sunrise to the next sunrise; for a civil date, the first sunrise after local midnight. |
| Elements | Tithi = (Moon − Sun) / 12°; karana = half-tithi; nakshatra = Moon / 13°20′; yoga = (Sun + Moon) / 13°20′ (sidereal, Lahiri by default). Every span overlapping the Hindu day is returned, the first being the one prevailing at sunrise, so kshaya and vriddhi tithis appear naturally. |
| Sunrise | **Approved by owner.** Upper limb with standard refraction (Drik). Options: `disc_center`, `hindu`. |
| Lunar month | **Owner decision.** `month_system="auto"` (default) chooses by region: **Purnimanta** for Uttar Pradesh, Bihar, Madhya Pradesh, Rajasthan, Delhi, Punjab, Haryana, Uttarakhand, Himachal Pradesh, Jammu & Kashmir, Jharkhand and Chhattisgarh; **Amanta** elsewhere and when the region is unknown. A user preference (`amanta`/`purnimanta`) overrides the region. **Both month names are always returned** (`month_amanta`, `month_purnimanta`, plus `month` and `month_system_reason`). The list lives in `engine/tables/month_system_regions.yaml` (GeoNames codes). The API takes the region from place search (`place.region`) or, failing that, the nearest indexed place. |
| Lunar month **[CONFIRM]** | Not on the list, so Amanta: **Chandigarh (IN.05)** and **Ladakh (IN.41**, part of J&K until 2019). Add them to the YAML file if they should be Purnimanta. |
| Adhika masa | No sankranti between the bounding new moons → adhika (tested: Adhika Shravana 2023, Adhika Jyeshtha 2026). |
| Rahu Kaal, Yamaganda, Gulika | Daytime in 8 parts; parts by weekday as in Drik. |
| Abhijit muhurat | **Owner decision.** 8th of 15 day muhurtas; **not auspicious on Wednesday** (`abhijit_auspicious=false`), as in Drik. The window is still returned. Setting `abhijit_wednesday_exception`, default on. |
| Brahma muhurat | **Approved by owner.** 14th of 15 night muhurtas, proportional to the actual night. |
| Polar latitudes | No sunrise → `PanchangError`; the preview returns `panchang_at_birth: null`. |

## 2. Transits

| Topic | Decision |
| --- | --- |
| Positions & houses | Sidereal, geocentric; whole-sign houses from the natal Lagna and Moon. |
| Ingresses, stations, eclipses | Scan + bisection (< 0.1 s). Eclipses are global maxima; local visibility is post-launch. |
| Sade Sati / Dhaiya | **Owner decision.** Saturn in the 12th/1st/2nd (Sade Sati phases 1/2/3), 4th (Kantaka) and 8th (Ashtama) from the natal Moon. Runs separated by retrograde gaps < 3 years are merged into one period (Sagittarius Moon: 2014-11-02 → 2023-01-17). Each merged period also returns its **sub-periods**: `segments` (every sign stay in order, with `inside=false` for a retrograde exit outside the period's signs and `entered_retrograde` for re-entries) and `retrograde_periods` (Saturn's retrograde spans within the period). |
| Daily tables | One year of positions in about 6 ms. |

## 3. Ashtakavarga

**Owner decision: BPHS is the source of truth.** The engine uses the eight
contributor lists per planet (`engine/strength/ashtakavarga.py`). Row totals
are Sun 48, Moon 49, Mars 39, Mercury 54, Jupiter 56, Venus 52 and Saturn 39;
SAV = 337. These are the standard tables found in BPHS translations and in
B. V. Raman's *Ashtakavarga System of Prediction*.

**BPHS vs Raman, stated honestly:** I could not do a line-by-line comparison
of the BPHS verses with Raman's book here (neither text is available in this
environment), so I cannot list differences with confidence. I know of no
specific difference I can cite; any I listed from memory would be guesswork.
The practical check is the one you asked for: Jagannatha Hora follows BPHS, so
5 JHora charts in `tests/golden/ashtakavarga_reference_template.csv` will
reveal any table difference cell by cell (`test_golden_ashtakavarga`). If one
appears, the table will be corrected to BPHS/JHora and the difference
recorded here.

## 4. Matching (Ashtakoota Guna Milan)

Roles are **bride** and **groom**; Varna, Vashya, Gana and Bhakoot are
direction-sensitive. Every koota returns `raw_score`,
`score_after_cancellation`, the displayed `points`, an `explanation_key` and
`params` (keys only).

### Data tables (owner decision: versioned files, not code)

Vashya, Yoni and Gana live in **`engine/tables/matching_v1.yaml`**
(`version: matching-tables-1`, reported as `tables_version` on every result).
To align with AstroSage once the matching reference CSV shows differences,
copy the file to `matching_v2.yaml`, edit it, and point `TABLES_FILE` at it.

| Table | Current source |
| --- | --- |
| Vashya | Commonly reproduced Guna Milan table: symmetric points, with Sagittarius and Capricorn split at 15°. **Not yet verified against AstroSage.** |
| Yoni | Standard 14-animal table widely reproduced in Guna Milan literature. Symmetric, with the classical seven sworn-enemy pairs (tested). **Not yet verified against AstroSage.** |
| Gana | Standard Deva/Manushya/Rakshasa nakshatra classification; bride–groom points as commonly published (DD 6, DM 5, DR 1, MD 6, MM 6, MR 0, RD 0, RM 0, RR 6). **Not yet verified against AstroSage.** |

Varna, Tara, Graha Maitri (BPHS natural friendship), Bhakoot and Nadi are
classical and stay in code (rules unchanged from the Stage 3 implementation).

### Dosha cancellations (owner decision)

- Nadi and Bhakoot cancellation rules are unchanged (configurable lists).
- Each koota returns **`raw_score`** (0 for any dosha) and
  **`score_after_cancellation`** (full points when a cancellation applies), plus
  `cancellation_keys` naming which rule applied.
- **Displayed score is raw by default** (`display_score="raw"`), until
  reference data shows otherwise. The result also carries `total_raw` and
  `total_after_cancellation`.

### Flags (owner decision)

An **uncancelled Nadi or Bhakoot dosha is always flagged**
(`flags: ["matching.flag.nadi_dosha", …]`), whatever the total. A cancelled
dosha is not flagged. The flag texts use calm wording (`content/i18n/*.yaml`).

### Manglik (owner decision)

- Mars in houses 1, 2, 4, 7, 8 or 12, counted from the Lagna, Moon and Venus
  (houses and references are configurable). Cancellations are unchanged and
  listed in `cancellation_keys`.
- **`severity`** (before cancellations): `none` (not present), `mild` (from
  one reference) or `strong` (from two or three). **[CONFIRM]** This counts
  references and doesn't weight the Lagna higher; say if the Lagna should
  count more.
- **`status_key`**, calm wording: `manglik.status.not_present`, `.mild`,
  `.strong`, `.balanced` (present but cancelled). English and Hindi texts
  avoid alarming language and never use the word "dosha".

### Verdict bands

**Approved by owner:** < 18 not recommended; 18–24 average; 25–32 good;
33+ excellent. These apply to the displayed total, and the dosha flags
above are shown regardless.
