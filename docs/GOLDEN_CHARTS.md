# Golden reference data (charts, dashas, panchang, matching): how to add it

The golden set checks the engine against **independent** software: Jagannatha
Hora (JHora), Drik Panchang or AstroSage. Acceptance for Steps 2–3 is 50
charts: planets within 1″ and Lagna within 1′, with nakshatra and pada exact.

The 5 `self-*` cases already in `tests/golden/charts_d1.json` are
**self-generated** from Swiss Ephemeris. They check our code, not astronomical
truth, and the test summary always labels them as such.

## Privacy

Use **public figures or made-up birth data only**. Never use app users' or
private individuals' birth details: this file is committed to git.

## 1. Pick reference software and settings

Use the same settings for every chart you copy, and record them in the CSV:

| CSV column | JHora | Drik Panchang / AstroSage |
| --- | --- | --- |
| `ayanamsa` | Lahiri (Chitrapaksha) → `lahiri` | Lahiri is the default → `lahiri` |
| `node_type` | Mean or True node → `mean` / `true` | Usually mean → `mean` (check the settings) |
| `source` | e.g. `JHora 8.0` | e.g. `Drik Panchang web, 2026-11` |

JHora shows seconds, which is best for the 1″ check. If a site shows only
degrees and minutes, enter `15°23'` and the test widens the tolerance to 60″
for that value automatically.

## 2. Fill the CSV

1. Copy `tests/golden/reference_template.csv` to e.g.
   `tests/golden/reference_charts.csv`. Keep the header and the `#example` row
   (rows whose id starts with `#` are ignored).
2. One row per chart:
   - `id`: unique and stable, e.g. `jh-001`.
   - `date` as `YYYY-MM-DD`; `time` as 24-hour local `HH:MM` or `HH:MM:SS`.
   - `lat` / `lng`: **exactly the coordinates the software used**, from its
     place screen, as decimals (`26.8467`) or `26°51'N` / `80°57'E`.
   - `tz`: IANA name, e.g. `Asia/Kolkata`, `America/New_York`.
   - `utc_offset`: leave blank, **unless** the software used a different offset
     from tzdata (for example JHora's war-time or Bombay-Time handling). Then
     enter the offset it shows, e.g. `+06:30` or `+04:51`.
   - For `lagna`, `sun` … `rahu` (and optionally `ketu`):
     - `*_sign`: name (`Taurus` or `Vrishabha`) or number 1–12.
     - `*_dms`: degrees **within the sign**, e.g. `15°23'45"`, `15:23:45`
       or `15 23 45`. A trailing `R` is ignored.
     - `*_nakshatra`: name (common spellings accepted) or number 1–27.
     - `*_pada`: 1–4.
     - `*_d9_sign`, `*_d10_sign` (optional): the body's sign in the
       Navamsa (D9) and Dasamsa (D10) charts, as a name or number. Use the
       reference's default Parashari method.
   - `dasha_year_days` (optional): the year length the software used for
     dashas (default `365.25`; JHora lets you choose).
   - Leave all cells of a body blank to skip it.

## 2b. Dasha start dates (second CSV)

1. Copy `tests/golden/dasha_reference_template.csv` to e.g.
   `tests/golden/reference_dashas.csv`. One row per period:

   | column | example | notes |
   | --- | --- | --- |
   | `chart_id` | `jh-001` | the `id` from the chart CSV |
   | `level` | `maha` / `antar` | |
   | `maha` | `Jupiter`, `Guru`, `Ju` | Mahadasha lord |
   | `antar` | `Saturn` | only for antar rows |
   | `start` | `2029-12-09 23:29` | `YYYY-MM-DD`, `YYYY-MM-DD HH:MM` or `…:SS` |
   | `start_tz` | `local` (default) / `utc` | local = the chart's time zone or `utc_offset` |

2. Copy at least the 9 Maha start dates, plus the Antar start dates of one
   or two Mahas. A date without a time is checked to ±1 day; with a time, to
   ±1 minute (the acceptance tolerance).

## 2c. Ashtakavarga (optional columns in the chart CSV)

`sav` and `bav_sun` … `bav_saturn`: 12 bindu counts each, **Aries first**,
separated by spaces, e.g. `28 30 25 31 27 29 26 32 24 30 28 27`. JHora and
AstroSage both show these tables. Copy the values **before** any reductions
(shodhana).

### Ashtakavarga-only charts (5 from Jagannatha Hora)

To check the BPHS tables against JHora without filling a whole chart row,
use `tests/golden/ashtakavarga_reference_template.csv`: birth details plus
`sav` and `bav_sun` … `bav_saturn`. In JHora, open the Ashtakavarga tables
(BAV before reduction) and copy each planet's 12 values, Aries first. Import
with `--ashtakavarga`. A row whose `id` matches an existing chart only adds
the Ashtakavarga to it.

## 2d. Panchang (third CSV)

Copy `tests/golden/panchang_reference_template.csv`. One row per date and
city; Drik Panchang is the easiest source.

- `date`, `city`, `lat`, `lng`, `tz`: use the coordinates the site uses for
  that city (Drik shows them on its city page).
- `sunrise_definition`: `upper_limb` for Drik/AstroSage (the default).
- Times are local: `06:22`, `06:22:15`, `03:10 +1` (next day), or
  `2026-11-11 03:10`.
- `tithi`: `Shukla Pratipada`, `Krishna Panchami`, `Krishna 5`, `Purnima`,
  `Amavasya` or 1–30. `nakshatra`, `yoga` and `karana`: names as shown.
- Each `*_end` is when the element **prevailing at sunrise** ends (Drik's
  "upto" time).
- Times are checked to ±2 minutes; names must match exactly.

## 2e. Kundali matching (fourth CSV)

Copy `tests/golden/matching_reference_template.csv`. One row per pair, from
AstroSage or Drik Kundli Milan, with the **same roles** (bride/groom) the
site used:

- `bride_*` and `groom_*` birth details (as in the chart CSV).
- `total` and the eight koota scores (`varna` … `nadi`).
- `bride_manglik` / `groom_manglik`: `yes`, `no` or blank.

Totals differ between sites when a Nadi or Bhakoot dosha is cancelled: some
award full points. We return both `raw_score` and `score_after_cancellation`
and display the raw score by default (ADR 0004). Put such pairs in `notes`;
they decide which score to display.

## 3. Import and test

```bash
uv run python scripts/import_reference_csv.py tests/golden/reference_charts.csv \
    --dashas tests/golden/reference_dashas.csv --dry-run
uv run python scripts/import_reference_csv.py tests/golden/reference_charts.csv \
    --dashas tests/golden/reference_dashas.csv
uv run python scripts/import_reference_csv.py --panchang tests/golden/reference_panchang.csv \
    --matching tests/golden/reference_matching.csv \
    --ashtakavarga tests/golden/reference_ashtakavarga.csv
uv run pytest tests/golden -v
```

The importer reports every bad cell with its line number. Re-importing replaces
cases with the same `id`, so you can fix and re-run freely.

## 4. Reading failures

| Symptom | Usual cause |
| --- | --- |
| Every planet off by the same few arc-minutes | Different ayanamsa variant (e.g. KP old vs new) |
| Only Rahu/Ketu off (≈ 0.5–1.5°) | Mean vs true node mismatch |
| Moon off by a lot, others slightly, Lagna by degrees | Wrong time zone, offset or birth time (check `utc_offset`) |
| Lagna off by minutes, planets fine | Coordinates differ from the ones the software used |
| Sign/nakshatra mismatch with a tiny longitude difference | Value sits on a boundary; check the source's rounding |
| D9/D10 sign differs while D1 matches | Reference uses a non-Parashari method, or the planet sits on a part boundary |
| All dasha dates shifted by the same days per year | Different `dasha_year_days` |
| Dasha dates shifted by a constant few days | Different Moon longitude (ayanamsa or node settings) or birth time |
| Panchang sunrise off by ~1.3 or ~4 minutes | The reference uses disc-centre or Hindu rising; set `sunrise_definition` |
| Tithi/nakshatra end off by minutes everywhere | Different coordinates or ayanamsa |
| Matching total differs by 7 or 8 points | The reference restores points for a cancelled Bhakoot/Nadi dosha |
| Vashya, Yoni or Gana differ | Table variant: align `engine/tables/matching_v1.yaml` with AstroSage (new version file) |
