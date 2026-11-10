# ADR 0005: Database, rule engine and launch rule set

- **Status:** Accepted. Owner decisions recorded 2026-11-10 (section 4); rule sources remain
  **unverified** until the astrologer confirms them.
- **Date:** 2026-11-10 (Stage 4)
- **Code:** `db/`, `rules/` (`dsl.py`, `context.py`, `findings.py`, `library/*.yaml`),
  `admin/rules_service.py`, `scripts/generate_rule_library.py`
- **Rule library version:** 1.1.0 (321 rules, 36 remedies) after the owner decisions

## 1. Database and privacy

- PostgreSQL 16 with SQLAlchemy 2.0 models (`db/models.py`) and Alembic
  migrations (`db/migrations`). The initial migration creates 14 tables.
  Upgrade and downgrade both run clean, and `alembic check` shows no drift.
- **Field-level encryption** (`db/crypto.py`): AES-256-GCM with a fresh
  96-bit nonce per value. The column name is bound as associated data, so a
  value moved to another column fails to decrypt. Values are prefixed with a
  key id, ready for rotation.
  - Encrypted: profile name, birth date, birth time, place name, life-event
    notes, feedback comments, device tokens.
  - Latitude, longitude and time zone stay plaintext for computation. The
    owner may choose to round them in exports (Stage 7).
- **Key:** `KUNDALI_FIELD_ENCRYPTION_KEY` (base64 32 bytes) now; AWS KMS in
  Stage 9. Outside dev/test a missing key is a startup error; dev/test use a
  fixed development key and log a warning.
- **Chart cache (Redis):** key `chart:v1:sha256(birth + settings +
  engine_version)`, which reveals nothing. The value contains birth details,
  so it is **encrypted** too. A durable copy lives in `computed_charts` (JSONB).
- **Repositories** (`db/repositories.py`) hold all SQL; routers and services
  never write SQL. The audit log never stores personal data.

## 2. Rule engine

- `rules/` reads **engine outputs only** (chart, vargas, Ashtakavarga, the
  Stage 3 Manglik logic, Vimshottari) and never calls the database. Admin
  weights and flags come in as an `overrides` argument.
- **DSL** (`rules/dsl.py`): YAML rules with `id`, `family`, `name_key`,
  `condition`, `strength_modifiers`, `life_areas`, `nature`, `activation`,
  `cancellations`, `remedies`, `source` (`text`, `chapter`, `verse`,
  `verified`), `base_weight` and `version`.
  - Predicates: `planet_in_house`, `planet_in_house_from`, `planet_in_sign`,
    `lord_of_house_in_house`, `lord_of_house_in_sign_type`, `conjunct`,
    `aspects`, `mutual_exchange`, `lords_related`, `dignity_is`, `not_combust`,
    `not_retrograde`, `house_occupied`, `house_empty`, `varga_sign`,
    `strength_above`, `neecha_bhanga`, `manglik`, `kaal_sarp` and
    `setting_enabled`, composable with `all`, `any` and `none`.
  - A planet argument may be `lord_of_<n>`.
  - Every predicate validates its arguments at load time. Errors name the
    file, rule id and field path, and `scripts/validate_rules.py` fails CI.
- **(decided, §4) Houses in rules** are **whole-sign** from the reference (Lagna,
  Moon or a planet), whatever house system the chart displays. That is the
  usual reading of the classical rules.
- **Benefic/malefic:** Jupiter, Venus and Mercury are natural benefics; the
  Moon is benefic when waxing. Sun, Mars, Saturn, Rahu and Ketu are natural
  malefics, as is the waning Moon. (decided, §4) Mercury is not
  re-classified by association.
- **Strength (0–1)** of a matched rule = mean planet strength of the involved
  planets, plus the rule's modifiers, clamped. Planet strength by dignity:
  exalted 1.0, moolatrikona 0.9, own 0.85, great friend 0.75, friend 0.65,
  neutral 0.55, enemy 0.4, great enemy 0.3, debilitated 0.15, nodes 0.5.
  Combust ×0.6; +0.1 when vargottama or own/exalted in D9. **Provisional**:
  the ML layer tunes this in Stage 7.
- **Life-area scores (0–100):** 50 + 50·tanh(Σ nature · weight · strength / 3),
  with benefic +1, malefic −1, mixed +0.25. Cancelled rules don't count.
  **Provisional.**
- **Activation windows:** the Vimshottari Mahadashas of the involved planets
  and, for yogas and doshas, their Antardashas (within 100 years of birth).
  Lordship and placement rules use Mahadashas only, which keeps payloads small.
- **Versions:** the library has a semantic version (`_ruleset.yaml`). Every
  admin change creates an immutable DB ruleset version `<library>+r<n>`
  (snapshot of flags and weights) plus an audit entry. Findings carry
  `ruleset_version`. The chart preview uses library weights; profile
  endpoints will use the current DB version (Stage 8).

## 3. Launch rule set (311 rules)

| Family | Count | Notes |
| --- | --- | --- |
| Pancha Mahapurusha | 5 | Mars/Mercury/Jupiter/Venus/Saturn in own or exaltation sign in a kendra **from the Lagna**. Setting `mahapurusha_from_moon` (default off) also counts kendras from the Moon. (decided, §4) |
| Raja yogas | 8 | Lords of a kendra (1, 4, 7, 10) and a trikona (5, 9) related by **conjunction, sign exchange or mutual aspect**. A single planet ruling both (yogakaraka) also counts. (decided, §4) One-way aspects are not counted. |
| Dhana yogas | 7 | Lord pairs 2–11, 2–5, 2–9, 5–11, 9–11, 1–2, 1–11 related as above. (decided, §4) pair list |
| Viparita Raja | 3 | Harsha / Sarala / Vimala: 6th / 8th / 12th lord in a dusthana (6, 8, 12). No extra conditions. (decided, §4) |
| Neecha Bhanga Raja | 7 | Debilitated planet whose debilitation is cancelled when the lord of its debilitation sign or of its exaltation sign is in a kendra from the Lagna or Moon, or it is exalted in D9. (decided, §4) Other cancellation conditions are not included. |
| Gaja Kesari | 1 | Jupiter in a kendra from the Moon. Strength −0.3 when debilitated, −0.2 when combust. |
| Budha-Aditya | 1 | Sun and Mercury in one sign. Combust Mercury lowers strength rather than voiding the yoga. (decided, §4) |
| Chandra-Mangal | 1 | Moon and Mars in one sign. |
| Adhi | 1 | **All three** natural benefics in the 6th/7th/8th from the Moon. (decided, §4) The alternative "a benefic in each of 6, 7 and 8" is not implemented. |
| Amala | 1 | Only benefics in the 10th from the Lagna or the Moon. |
| Saraswati | 1 | Jupiter, Venus and Mercury in houses 1, 2, 4, 5, 7, 9 or 10; Jupiter exalted, moolatrikona, own, or in a friend's sign (Phaladeepika). |
| Lakshmi | 1 | 9th lord in a kendra or trikona in own, moolatrikona or exaltation sign; Lagna lord neither debilitated nor combust (BPHS variant). (decided, §4) |
| Sunapha / Anapha / Durudhara | 3 | Planets in the 2nd / 12th / both from the Moon, ignoring the Sun, Rahu and Ketu. |
| Kemadruma | 1 | 2nd and 12th from the Moon empty (ignoring the Sun and nodes). Cancelled by: a planet in a kendra from the Moon; a planet, including the Moon, in a kendra from the Lagna; or Jupiter aspecting the Moon. (decided, §4) The Lagna-kendra condition cancels it often. |
| Shakata | 1 | Moon in the 6th/8th/12th from Jupiter; cancelled when the Moon is in a kendra from the Lagna. |
| Manglik | 1 | Reuses Stage 3 (`engine.matching.manglik`): severity and cancellations. |
| Kaal Sarp | 12 | All seven planets on one side of the Rahu–Ketu axis **by longitude**, in either direction, named by Rahu's house (Anant … Sheshnag). Setting `kaal_sarp_partial` (default off) allows one planet outside. (decided, §4) Some traditions count only Rahu→Ketu and call the reverse "Kaal Amrit". |
| Pitra | 1 | Sun with Rahu or Ketu, or Rahu in the 9th. (decided, §4) Definitions vary widely. |
| Grahan | 1 | Sun or Moon with Rahu or Ketu (same sign). |
| Shrapit | 1 | Saturn with Rahu (same sign). |
| Guru Chandal | 1 | Jupiter with Rahu; setting `guru_chandal_include_ketu` (default off) adds Ketu. |
| Lord of house X in house Y | 144 | Generated. Nature: a good-house lord in a dusthana is malefic; a dusthana lord in a dusthana is mixed; a non-dusthana lord in a kendra/trikona is benefic; otherwise mixed. (decided, §4) |
| Planet in house | 108 | Generated. Benefics are benefic in kendras, trikonas, the 2nd and 11th, otherwise mixed. Malefics are benefic in upachayas (3, 6, 10, 11), malefic in the 8th and 12th, otherwise mixed. (decided, §4) |

**House → life areas** (generated rules): 1 health; 2 wealth, family; 3
family, travel; 4 family, education; 5 education, love/marriage; 6 health,
career; 7 love/marriage; 8 health, spirituality; 9 spirituality, travel; 10
career; 11 wealth; 12 travel, spirituality. (decided, §4)

**Sources:** every rule cites a text and chapter (BPHS, Phaladeepika, or B. V.
Raman's *Three Hundred Important Combinations* for popular yogas). Chapters
are named by topic, not number, and `verified: false` everywhere: verse
references are for the astrologer to confirm. Kaal Sarp, Pitra, Grahan,
Shrapit and Guru Chandal are labelled **popular tradition** (not BPHS yogas).

**Remedies:** mantra, charity and fasting keys for each dosha, plus gemstones
for Manglik and for afflicted planets (debilitated without Neecha Bhanga, or
combust). Each comes with `requires_disclaimer: true`. The English texts are
traditional and calm, and every gemstone line says to consult a qualified
astrologer first.

## 4. Owner decisions (2026-11-10)

Library bumped to **1.1.0**; every changed rule is at `version: "2"`.

| # | Decision | Implemented |
| --- | --- | --- |
| 1 | Whole-sign houses from Lagna/Moon/planet regardless of display system | **Approved by owner**, unchanged |
| 2 | Pancha Mahapurusha from the Lagna = full strength; from the Moon also detected at 0.5 strength, labelled, default on | Base rules are Lagna-only. New `yoga.<name>_from_moon` rules (names "… (from Moon)") use `strength_factor: 0.5` and fire only when the yoga is not already present from the Lagna. Setting `mahapurusha_from_moon` now defaults to **on**. |
| 3 | 4th sambandha; Dhana pairs = all pairs of lords of 1, 2, 5, 9, 11 | `lords_related` gains `placement_aspect`: one lord sits in the other's sign and is aspected by that lord. Applies to all Raja and Dhana yogas. Dhana pairs are now 10 (added 1–5, 1–9, 5–9). |
| 4 | Viparita: basic trigger; reduce strength when the dusthana lord is conjunct or aspected by the Lagna lord or other non-dusthana lords | New predicate `associated_with_lords` (lords that own a dusthana are ignored, except the Lagna lord). Strength −0.25, written into the reasons ("strength reduced by 0.25: Mercury is with Mars"). |
| 5 | Neecha Bhanga: add (a) the planet exalted in the debilitation sign in a kendra from Lagna/Moon, (b) aspected by the dispositor, (c) exchange with the dispositor | Added to `neecha_bhanga` and cited to Phaladeepika/BPHS (Neecha Bhanga conditions). The reasons name the condition that applied. |
| 6 | Adhi full / partial | `yoga.adhi`: Mercury, Jupiter and Venus all in the 6th–8th from the Moon (any distribution) **and** no malefic (Sun, Mars, Saturn, Rahu, Ketu) there. `yoga.adhi_partial`: two of them there, or all three with a malefic, at `strength_factor: 0.6`. |
| 7 | Budha-Aditya as implemented | **Approved by owner** |
| 8 | Lakshmi, BPHS version | **Approved by owner** |
| 9 | Kemadruma present-but-cancelled with the factor | Findings always include it with `cancelled: true`, `cancellation_keys` and the new plain-English `cancellation_reasons` (e.g. "Jupiter aspects Moon (Aries)"). `ChartFindings.yogas()` now includes cancelled yogas by default, and the API's yoga list shows them too. |
| 10 | Kaal Sarp Rahu→Ketu, Kaal Amrit Ketu→Rahu (by longitude); partial stays a setting, off | `kaal_sarp` gains `direction`. The 12 Kaal Sarp types now need all seven planets in the 180° from Rahu forward (zodiacal order) to Ketu. New rule `dosha.kaal_amrit` (Ketu→Rahu): milder (`nature: mixed`, weight 0.25), with its own name. `kaal_sarp_partial` still defaults to off. |
| 11 | Pitra narrow by default, wider as a setting | Default unchanged (Sun with a node, or Rahu in the 9th). Setting `pitra_wide` (off) adds Sun with Saturn, Saturn in the 9th, and the 9th lord with Rahu or Ketu. |
| 12 | Mercury by association; Moon waxing by default, Ashtami option | `Context.is_benefic`: Mercury is malefic when any malefic shares its sign, otherwise benefic. Moon: setting `moon_benefic` = `waxing` (default, elongation < 180°) or `ashtami` (Shukla Ashtami to Krishna Ashtami, elongation 84°–276°). |
| 13 | House topics → life areas | Aligned; differences below. |
| 14 | Scoring formulas provisional until Stage 7 | **Approved by owner** |

### Life-area mapping: differences from Stage 4 and the result now

The eight life areas are fixed (career, wealth, love_marriage, health, family,
education, travel, spirituality). Topics without a dedicated area (speech,
courage, status, fortune) map to the nearest area or none.

| House | Owner's topics | Before | Now | Change |
| --- | --- | --- | --- | --- |
| 1 | self/health | health | health | none |
| 2 | wealth/family/speech | wealth, family | wealth, family | none |
| 3 | courage/siblings/short travel | family, travel | family, travel | none |
| 4 | home/mother/property/vehicles/education | family, education | family, education, **wealth** | + wealth (property, vehicles) |
| 5 | children/intelligence/education/romance | education, love_marriage | education, love_marriage, **family** | + family (children) |
| 6 | health issues/debts/service/competition | health, career | health, career, **wealth** | + wealth (debts) |
| 7 | marriage/partnership | love_marriage | love_marriage, **career** | + career (business partnership) |
| 8 | sudden events/inheritance/research | health, spirituality | **wealth, education** | − health, − spirituality; + wealth (inheritance), + education (research). The 8th never contributes health, so nothing reads as death or lifespan (tested). |
| 9 | fortune/father/higher studies/long travel/spirituality | spirituality, travel | spirituality, travel, **education, family** | + education (higher studies), + family (father) |
| 10 | career/status | career | career | none |
| 11 | gains/income | wealth | wealth | none |
| 12 | expenses/foreign settlement/spirituality | travel, spirituality | travel, spirituality, **wealth** | + wealth (expenses) |

### Sources

All rule sources stay `verified: false` (tested). `docs/review/findings_review.md`
has a **Source confirmed?** column for each yoga and dosha.
