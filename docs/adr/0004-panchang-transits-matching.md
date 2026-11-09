# ADR 0004: Panchang, transits, Ashtakavarga and matching

- **Status:** Accepted for development. Items marked **[CONFIRM]** await the owner/astrologer.
- **Date:** 2026-11-10 (Stage 3)
- **Code:** `engine/panchang.py`, `engine/transits.py`,
  `engine/strength/ashtakavarga.py`, `engine/matching.py`
- **Engine version:** 0.3.0

All Swiss Ephemeris access goes through `engine.ephemeris.session()`. It
holds the lock and sets the ephemeris path once per thread (the Linux TLS fix
from Stage 2). Everything is pure: callers pass the date or instant, and the
engine never reads a clock.

## 1. Panchang

| Topic | Decision |
| --- | --- |
| Hindu day | Sunrise to the next sunrise. For a civil date we use the first sunrise after local midnight. |
| Elements | Tithi = (Moon − Sun) / 12°; karana = half-tithi (6°); nakshatra = Moon / 13°20′; yoga = (Sun + Moon) / 13°20′. Sidereal longitudes in the chosen ayanamsa (Lahiri by default; only the yoga depends on it, by 2× ayanamsa). |
| Spans | Each element is listed for every span overlapping the Hindu day, the first being the one **prevailing at sunrise**, so kshaya (skipped) and vriddhi (repeated) tithis appear naturally. Boundaries use Newton iteration to < 0.1 ms. |
| Karana names | Kimstughna (1), then Bava … Vishti cycling (2–57), then Shakuni, Chatushpada, Naga (58–60). |
| Sunrise / sunset **[CONFIRM]** | Default `upper_limb`: upper edge of the disc on the horizon, with standard refraction (1013.25 hPa, 15 °C) at sea level. This matches almanac/Drik-style civil sunrise. Options: `disc_center` (centre + refraction, about 1.3 min later) and `hindu` (centre, no refraction, about 4 min later; the classical Surya Siddhanta-style rising). |
| Moonrise / moonset | Same definition as sunrise; `null` when the Moon does not rise or set on that civil date. |
| Vara | Weekday of the civil date (1 = Sunday); lords Sun … Saturn. |
| Lunar month **[CONFIRM default]** | Default **amanta** (new moon to new moon). The month is named by the Sun's sidereal sign at the new moon that starts it (Sun in Pisces → Chaitra). It is **adhika** (leap) when no sankranti falls between the bounding new moons; tested on Adhika Shravana 2023 and Adhika Jyeshtha 2026. **Purnimanta** (North India) is a setting: during Krishna paksha its month is the next amanta month. Rare kshaya masas are not specially handled. |
| Rahu Kaal, Yamaganda, Gulika | Daytime (sunrise → sunset) in 8 equal parts. Part by weekday (Sun..Sat): Rahu 8, 2, 7, 5, 6, 4, 3; Yamaganda 5, 4, 3, 2, 1, 7, 6; Gulika 7, 6, 5, 4, 3, 2, 1. |
| Abhijit muhurat **[CONFIRM]** | The 8th of 15 daytime muhurtas (centred on local apparent noon). The traditional "avoid on Wednesday" exception is not applied; the app can show it. |
| Brahma muhurat **[CONFIRM]** | The 14th of 15 night muhurtas, proportional to the actual previous night (sunset → sunrise). Some almanacs use a fixed 96–48 minutes before sunrise instead. |
| Polar latitudes | No sunrise or sunset → `PanchangError`. The preview returns `panchang_at_birth: null`. |
| Panchang at birth (preview) | The Hindu day containing the birth instant: births before sunrise use the previous civil date's panchang. |

## 2. Transits

| Topic | Decision |
| --- | --- |
| Positions | Sidereal, geocentric, in the chart's ayanamsa and node type. Houses are whole-sign, counted from the natal Lagna sign and the natal Moon sign. |
| Ingresses | 1-day scan (6 h for the Moon), then bisection to < 0.1 s. Retrograde re-entries are included and flagged. |
| Stations | Speed sign change, 1-day scan + bisection. Not computed for the Sun, Moon or nodes. |
| Eclipses | Swiss Ephemeris global search: time of global maximum, type (solar total/annular/hybrid/partial; lunar total/partial/penumbral), and the Moon's nakshatra. Local visibility is post-launch. |
| Sade Sati **[CONFIRM]** | Saturn in the 12th (phase 1), 1st (phase 2) and 2nd (phase 3) from the natal Moon sign. A period runs from Saturn's **first entry into the 12th to its final exit from the 2nd**. Runs separated by retrograde gaps of < 3 years are merged into one period, which matches the published dates (e.g. Sagittarius Moon: 2014-11-02 → 2023-01-17). Phase spans run from first entry to last exit of that sign, so they can overlap around stations. The current phase is taken from Saturn's actual sign; during a retrograde gap the period is active but has no phase. |
| Dhaiya | Saturn in the 4th (**Kantaka**, also called Ardhashtama) or 8th (**Ashtama**) from the Moon, merged the same way. |
| Daily tables | `daily_positions()` for horoscope scoring, at 00:30 UTC (06:00 IST); one year takes about 6 ms. |

## 3. Ashtakavarga

- Bindu tables for the seven planets with eight contributors (Sun … Saturn,
  Lagna), as tabulated in B. V. Raman, *Ashtakavarga System of Prediction*.
  Row totals are Sun 48, Moon 49, Mars 39, Mercury 54, Jupiter 56, Venus 52
  and Saturn 39, so **SAV = 337** for every chart. A property test covers this.
- `transit_bindus(chart, planet, sign)` returns the planet's BAV bindus for
  the transited sign. Rahu and Ketu have none.
- Not implemented: trikona/ekadhipatya reductions, kakshya and prastara
  tables (post-launch, with Shadbala).

**[CONFIRM]** The astrologer should spot-check the tables against their own
reference. Some modern texts give slightly different Lagna rows.

## 4. Matching (Ashtakoota Guna Milan)

Inputs are the **bride's** and **groom's** D1 charts. Varna, Vashya, Gana and
Bhakoot are direction-sensitive in the classical tables, so the roles matter;
the app decides which person takes which role. Every koota returns points, an
`explanation_key` (`matching.<koota>.<case>`) and `params` (keys only). Texts
come from i18n packs in Stage 5.

| Koota (max) | Rule implemented |
| --- | --- |
| Varna (1) | Moon-sign varna: Brahmin (Cancer, Scorpio, Pisces) > Kshatriya (Aries, Leo, Sagittarius) > Vaishya (Taurus, Virgo, Capricorn) > Shudra (Gemini, Libra, Aquarius). 1 if the groom's varna ≥ the bride's. |
| Vashya (2) **[CONFIRM]** | Groups: Chatushpada (Aries, Taurus, Sagittarius 15–30°, Capricorn 0–15°), Manava (Gemini, Virgo, Libra, Sagittarius 0–15°, Aquarius), Jalachara (Cancer, Capricorn 15–30°, Pisces), Vanachara (Leo), Keeta (Scorpio). Symmetric points: same 2; Chatushpada–Manava/Jalachara/Keeta 1; Chatushpada–Vanachara 0.5; Manava–Jalachara 0.5; Manava–Vanachara 0; Manava–Keeta 1; Jalachara–Vanachara/Keeta 1; Vanachara–Keeta 0. Published tables vary here more than for any other koota. |
| Tara (3) | Count inclusively in both directions, mod 9; taras 3, 5 and 7 (Vipat, Pratyak, Naidhana) are inauspicious. 1.5 per auspicious direction. |
| Yoni (4) **[CONFIRM]** | Nakshatra animals (14) and the standard symmetric 14×14 matrix: same animal 4, friendly 3, neutral 2, enemy 1, sworn enemy 0. A test confirms the sworn-enemy pairs are exactly the classical seven: horse–buffalo, elephant–lion, sheep–monkey, serpent–mongoose, dog–deer, cat–rat, cow–tiger. |
| Graha Maitri (5) | Natural friendship of the Moon-sign lords (BPHS table from ADR 0002). Mutual friends or same lord 5; friend + neutral 4; both neutral 3; friend + enemy 1; neutral + enemy 0.5; mutual enemies 0. |
| Gana (6) **[CONFIRM]** | Deva / Manushya / Rakshasa by nakshatra. Points by (bride, groom): DD 6, DM 5, DR 1, MD 6, MM 6, MR 0, RD 0, RM 0, RR 6. |
| Bhakoot (7) | 0 when the Moon signs are 2/12, 5/9 or 6/8 apart; otherwise 7. |
| Nadi (8) | Adi / Madhya / Antya by nakshatra (zig-zag). Same nadi → 0 (Nadi dosha); different → 8. |

**Dosha cancellations** (configurable lists in `MatchingSettings`):

- **Bhakoot:** `same_sign_lord` (e.g. Aries–Scorpio, both ruled by Mars) and
  `friendly_sign_lords` (lords are mutual natural friends).
- **Nadi:** `same_nakshatra_different_sign`, `same_sign_different_nakshatra`
  and `different_pada`.

**[CONFIRM]** By default a cancelled dosha is **reported as cancelled, but the
koota still scores 0**. Setting `restore_points_on_cancellation=true` awards
full points instead. Software differs on this, which changes totals by 7 or 8
points.

**Manglik** (Kuja dosha): Mars in houses **1, 2, 4, 7, 8, 12**, counted
whole-sign from the **Lagna, Moon and Venus**. Both the house set (e.g.
without the 2nd) and the references are configurable. **[CONFIRM]**
Cancellations enabled by default:

- Mars in its own or exaltation sign (Aries, Scorpio, Capricorn).
- Mars in Leo or Aquarius.
- House-specific signs (counted from the Lagna): 2nd in Gemini/Virgo, 4th in
  Aries/Scorpio, 7th in Cancer/Capricorn, 8th in Sagittarius/Pisces, 12th in
  Taurus/Libra.
- Jupiter conjunct Mars, or aspecting Mars's sign.
- At match level, both partners Manglik (`cancel_manglik_if_both`).

**Verdict bands [CONFIRM]:** < 18 not recommended; 18–24 average; 25–32 good;
33+ excellent.
