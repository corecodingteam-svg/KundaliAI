# ADR 0005: Database, rule engine and launch rule set

- **Status:** Accepted for development. Items marked **[CONFIRM]** await the owner/astrologer.
- **Date:** 2026-11-10 (Stage 4)
- **Code:** `db/`, `rules/` (`dsl.py`, `context.py`, `findings.py`, `library/*.yaml`),
  `admin/rules_service.py`, `scripts/generate_rule_library.py`
- **Rule library version:** 1.0.0 (311 rules, 36 remedies)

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
- **[CONFIRM] Houses in rules** are **whole-sign** from the reference (Lagna,
  Moon or a planet), whatever house system the chart displays. That is the
  usual reading of the classical rules.
- **Benefic/malefic:** Jupiter, Venus and Mercury are natural benefics; the
  Moon is benefic when waxing. Sun, Mars, Saturn, Rahu and Ketu are natural
  malefics, as is the waning Moon. **[CONFIRM]** Mercury is not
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
| Pancha Mahapurusha | 5 | Mars/Mercury/Jupiter/Venus/Saturn in own or exaltation sign in a kendra **from the Lagna**. Setting `mahapurusha_from_moon` (default off) also counts kendras from the Moon. **[CONFIRM]** |
| Raja yogas | 8 | Lords of a kendra (1, 4, 7, 10) and a trikona (5, 9) related by **conjunction, sign exchange or mutual aspect**. A single planet ruling both (yogakaraka) also counts. **[CONFIRM]** One-way aspects are not counted. |
| Dhana yogas | 7 | Lord pairs 2–11, 2–5, 2–9, 5–11, 9–11, 1–2, 1–11 related as above. **[CONFIRM]** pair list |
| Viparita Raja | 3 | Harsha / Sarala / Vimala: 6th / 8th / 12th lord in a dusthana (6, 8, 12). No extra conditions. **[CONFIRM]** |
| Neecha Bhanga Raja | 7 | Debilitated planet whose debilitation is cancelled when the lord of its debilitation sign or of its exaltation sign is in a kendra from the Lagna or Moon, or it is exalted in D9. **[CONFIRM]** Other cancellation conditions are not included. |
| Gaja Kesari | 1 | Jupiter in a kendra from the Moon. Strength −0.3 when debilitated, −0.2 when combust. |
| Budha-Aditya | 1 | Sun and Mercury in one sign. Combust Mercury lowers strength rather than voiding the yoga. **[CONFIRM]** |
| Chandra-Mangal | 1 | Moon and Mars in one sign. |
| Adhi | 1 | **All three** natural benefics in the 6th/7th/8th from the Moon. **[CONFIRM]** The alternative "a benefic in each of 6, 7 and 8" is not implemented. |
| Amala | 1 | Only benefics in the 10th from the Lagna or the Moon. |
| Saraswati | 1 | Jupiter, Venus and Mercury in houses 1, 2, 4, 5, 7, 9 or 10; Jupiter exalted, moolatrikona, own, or in a friend's sign (Phaladeepika). |
| Lakshmi | 1 | 9th lord in a kendra or trikona in own, moolatrikona or exaltation sign; Lagna lord neither debilitated nor combust (BPHS variant). **[CONFIRM]** |
| Sunapha / Anapha / Durudhara | 3 | Planets in the 2nd / 12th / both from the Moon, ignoring the Sun, Rahu and Ketu. |
| Kemadruma | 1 | 2nd and 12th from the Moon empty (ignoring the Sun and nodes). Cancelled by: a planet in a kendra from the Moon; a planet, including the Moon, in a kendra from the Lagna; or Jupiter aspecting the Moon. **[CONFIRM]** The Lagna-kendra condition cancels it often. |
| Shakata | 1 | Moon in the 6th/8th/12th from Jupiter; cancelled when the Moon is in a kendra from the Lagna. |
| Manglik | 1 | Reuses Stage 3 (`engine.matching.manglik`): severity and cancellations. |
| Kaal Sarp | 12 | All seven planets on one side of the Rahu–Ketu axis **by longitude**, in either direction, named by Rahu's house (Anant … Sheshnag). Setting `kaal_sarp_partial` (default off) allows one planet outside. **[CONFIRM]** Some traditions count only Rahu→Ketu and call the reverse "Kaal Amrit". |
| Pitra | 1 | Sun with Rahu or Ketu, or Rahu in the 9th. **[CONFIRM]** Definitions vary widely. |
| Grahan | 1 | Sun or Moon with Rahu or Ketu (same sign). |
| Shrapit | 1 | Saturn with Rahu (same sign). |
| Guru Chandal | 1 | Jupiter with Rahu; setting `guru_chandal_include_ketu` (default off) adds Ketu. |
| Lord of house X in house Y | 144 | Generated. Nature: a good-house lord in a dusthana is malefic; a dusthana lord in a dusthana is mixed; a non-dusthana lord in a kendra/trikona is benefic; otherwise mixed. **[CONFIRM]** |
| Planet in house | 108 | Generated. Benefics are benefic in kendras, trikonas, the 2nd and 11th, otherwise mixed. Malefics are benefic in upachayas (3, 6, 10, 11), malefic in the 8th and 12th, otherwise mixed. **[CONFIRM]** |

**House → life areas** (generated rules): 1 health; 2 wealth, family; 3
family, travel; 4 family, education; 5 education, love/marriage; 6 health,
career; 7 love/marriage; 8 health, spirituality; 9 spirituality, travel; 10
career; 11 wealth; 12 travel, spirituality. **[CONFIRM]**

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
