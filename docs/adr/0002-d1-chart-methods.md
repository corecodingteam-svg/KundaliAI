# ADR 0002: Place/time resolution and D1 chart methods

- **Status:** Accepted. All open method choices were approved by the owner on 2026-11-10 (marked below).
- **Date:** 2026-11-10 (Stage 1)
- **Code:** `engine/geo.py`, `engine/ephemeris.py`, `engine/chart.py`, `engine/constants.py`

Classical references use the R. Santhanam translation of *Brihat Parashara
Hora Shastra* (BPHS) for chapter numbers; the astrologer should confirm
verse numbers during the Stage 4 rule review.

## 1. Time

| Topic | Decision |
| --- | --- |
| Time zones | IANA tzdata via `zoneinfo` + the pinned `tzdata` package (2025.2), not the OS database, so results are reproducible. |
| Julian Day | `swe.utc_to_jd` → JD in UT1 (applies the leap-second table; UT1−UTC < 0.9 s). Reference tools that pass UTC straight to `swe_julday` differ by ≤ 0.9 s, i.e. ≤ 0.5″ for the Moon, inside tolerance. |
| Ambiguous local time (clocks set back) | Use the **first** occurrence (PEP 495 `fold=0`); flag `dst_ambiguous`; give the second reading in `alternate_utc_datetime`. |
| Non-existent local time (clocks set forward) | Use the offset in force **before** the transition (`fold=0`); flag `dst_nonexistent`; give the other reading in `alternate_utc_datetime`. Never silently "fixed". |
| `historical_offset_used` | True when tzdata's offset differs from both of the zone's offsets on 2000-01-15 and 2000-07-15 (its modern standard/DST offsets), e.g. India +06:30 in 1942–45 and Nepal +05:30 before 1986. |
| India before 1955 | tzdata maps all of India to IST (+05:30), with war time +06:30 from 1941-10-01 to 1942-05-15 and from 1942-09-01 to 1945-10-15. It does **not** model **Bombay Time** (+04:51, used locally until 1955) or **Calcutta Time** (+05:53:20, until 1948). Every `Asia/Kolkata` birth before 1955-01-01 is flagged `india_local_time_warning`; the user or astrologer can supply `manual_utc_offset`. |
| Manual offset | Overrides tzdata completely (local = UTC + offset); flags `manual_offset_used`. |

## 2. Places

- Source: GeoNames `cities500` (236,971 places), alternate names in `en`, `hi`
  and untagged (Latin transliterations), and admin1/country names localised.
  `scripts/build_place_index.py --langs en,hi,...` adds languages with no code change.
- Search ranking: exact name/alias → name prefix → exact word → word prefix; then
  population (desc), name, GeoNames id. `"Lucknow, Uttar"` filters by region/country prefix.
- Historic names (Bombay, Calcutta, Banaras) are **searchable but never displayed**.
- Display name per language: GeoNames "preferred" → "short" → most recently added
  (GeoNames rarely flags outdated names, e.g. Hindi बम्बई vs मुंबई); manual fixes go in
  `content/places/display_overrides.tsv`. Missing language → English.
- Time zone from **timezonefinder** (polygon lookup on lat/lng), falling back to
  the GeoNames zone at sea/borders.
- Normalisation: NFKC + casefold; accents stripped from Latin letters only
  (Devanagari vowel signs are combining marks and are kept).

## 3. Ephemeris

| Topic | Decision |
| --- | --- |
| Positions | Geocentric, apparent (light-time + aberration), sidereal, from Swiss Ephemeris `.se1` files (1800–2399 CE). If the files are missing or the date is out of range, pyswisseph silently falls back to the less precise Moshier model; we detect this from the return flags and **raise** instead. |
| Thread safety | pyswisseph's sidereal mode is global; all calls hold one lock. |
| Ayanamsa: `lahiri` (default) | `SE_SIDM_LAHIRI` (1): the Indian Astronomical Ephemeris / Calendar Reform Committee value, Chitrapaksha. |
| `raman` | `SE_SIDM_RAMAN` (3), B. V. Raman. |
| `kp` | `SE_SIDM_KRISHNAMURTI` (5): the original KP ayanamsa. **Approved by owner (2026-11-10).** Some KP software uses "KP new" (`SE_SIDM_KRISHNAMURTI_VP291`). |
| `true_chitra` | `SE_SIDM_TRUE_CITRA` (27): Spica fixed at 180° sidereal on each date. |
| Reported ayanamsa | Mean value (no nutation). Sidereal longitudes are unaffected because nutation cancels. |
| Nodes | Mean Rahu by default, true node optional; Ketu = Rahu + 180° exactly, latitude mirrored, same speed. |
| Retrograde | Longitude speed < 0. The mean node is always retrograde; the true node is occasionally direct. |
| Outer planets | Uranus, Neptune, Pluto on request; they get no dignity, aspects, combustion or friendship. |

## 4. Houses

The Lagna is always the sidereal ascendant (Swiss Ephemeris `houses_ex`).

| System | House frame | Planet's house |
| --- | --- | --- |
| `whole_sign` (default) | House n = n-th sign from the Lagna sign; start = 0° of that sign, madhya = 15° | By sign |
| `equal` | Lagna degree is the **madhya (middle) of house 1** (Parashari bhava). Madhya n = Asc + 30°(n−1); sandhis ±15° | By sandhi boundaries |
| `sripati` | Porphyry trisection of each quadrant gives the **madhyas** (Asc, IC, Desc, MC are the madhyas of 1, 4, 7, 10); sandhis are midpoints of consecutive madhyas. Identical to Swiss Ephemeris `'S'` (tested) | By sandhi boundaries |

**Approved by owner (2026-11-10).** **Equal houses.** We treat the Lagna as the *middle* of house 1
(Parashari bhava). Western "Equal" software puts the Lagna at the *start* of
house 1, which shifts planets near cusps by one house. Adding that as a second
option is cheap if wanted.

## 5. Nakshatra and pada

- 27 nakshatras of 13°20′, 4 padas of 3°20′, Ashwini starting at 0° Aries.
- Computed as `floor(longitude × 108 / 360)`, which is exact at representable
  boundaries. The naive `longitude / 13.333…` misplaced 0° Leo into Ashlesha;
  a test now covers this.
- Lords in Vimshottari order: Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury (BPHS ch. 46).

## 6. Dignity (BPHS ch. 3)

Precedence: **exalted → debilitated → moolatrikona → own sign → compound
relationship with the sign lord**.

| Planet | Exaltation (deep°) | Debilitation | Moolatrikona | Own |
| --- | --- | --- | --- | --- |
| Sun | Aries (10) | Libra | Leo 0–20° | Leo |
| Moon | **Taurus 0–3°** (3) | Scorpio | **Taurus 3–30°** | Cancer |
| Mars | Capricorn (28) | Cancer | Aries 0–12° | Aries, Scorpio |
| Mercury | **Virgo 0–15°** (15) | Pisces | **Virgo 15–20°** | Gemini, Virgo 20–30° |
| Jupiter | Cancer (5) | Capricorn | Sagittarius 0–10° | Sagittarius, Pisces |
| Venus | Pisces (27) | Virgo | Libra 0–15° | Taurus, Libra |
| Saturn | Libra (20) | Aries | Aquarius 0–20° | Capricorn, Aquarius |

**Approved by owner (2026-11-10).** **Moon and Mercury.** BPHS splits Taurus (Moon) and Virgo (Mercury)
by degree, as above. Many apps simply call the Moon "exalted" anywhere in
Taurus. Ours follows BPHS.

**Approved by owner (2026-11-10).** **Rahu/Ketu.** The texts disagree. Default `node_exaltation="taurus"`:
Rahu exalted in Taurus and debilitated in Scorpio, Ketu the reverse. Options:
`"gemini"` (Rahu Gemini, Ketu Sagittarius) or `"none"`. Nodes get no
moolatrikona, own-sign or friendship dignity.

## 7. Relationships (BPHS ch. 3)

- **Natural:** BPHS table in `engine/constants.py`. Relationships are not
  symmetric; for example, the Moon regards Mars as neutral while Mars regards
  the Moon as a friend.
- **Temporal:** the other planet sits 2, 3, 4, 10, 11 or 12 signs from this one
  → friend; otherwise → enemy.
- **Compound (five-fold):**

  | | Temporal friend | Temporal enemy |
  | --- | --- | --- |
  | Natural friend | great friend | neutral |
  | Natural neutral | friend | enemy |
  | Natural enemy | neutral | great enemy |

  Seven planets only; computed for all 42 ordered pairs.

## 8. Combustion (Surya Siddhanta ch. 9; B. V. Raman's table)

Longitude distance from the Sun, inclusive (≤). Orbs: Moon 12°, Mars 17°,
Mercury 14° (12° when retrograde), Jupiter 11°, Venus 10° (8° when retrograde),
Saturn 15°. Nodes and outer planets are never combust.

**Approved by owner (2026-11-10).** **Moon combustion.** Some astrologers do not treat the Moon as combust (they
handle it under amavasya/paksha bala instead). We include it with a 12° orb.

## 9. Planetary war (graha yuddha; Surya Siddhanta ch. 7)

- Between any two of **Mars, Mercury, Jupiter, Venus, Saturn**, when within
  1° of longitude. We read the brief's "Mars-Saturn" as "the five planets
  Mars to Saturn", which is the classical rule.
- Winner: the planet with the **greater (more northern) ecliptic latitude**.

**Approved by owner (2026-11-10).** **Winner rule.** Alternatives: Venus usually wins (also Surya
Siddhanta), the brighter planet wins, or the lower longitude wins (some modern
texts).

## 10. Aspects and conjunctions (BPHS ch. 26)

- Graha drishti from sign to sign, counted inclusively from the planet's sign
  (7 = the opposite sign). Every graha aspects the 7th; Mars also the 4th and
  8th; Jupiter the 5th and 9th; Saturn the 3rd and 10th.
- Rahu/Ketu: `node_aspects` setting, default **5/7/9**.
- Only full aspects are computed. Partial aspects (¼, ½, ¾) are deferred
  to the post-launch Shadbala work.
- Output per planet: aspected signs and the grahas in them.
- Conjunction = two or more of the nine grahas in the same sign. The degree gap
  is available from the longitudes.

## Consequences

- Each owner-approved choice is a configuration or table change, not a redesign, if it
  ever needs revisiting.
- Golden references must record the ayanamsa and node type they used, because
  these change every longitude.
