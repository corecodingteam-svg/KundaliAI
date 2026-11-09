# ADR 0003: Divisional charts and dashas

- **Status:** Accepted. All open method choices were approved by the owner on 2026-11-10 (marked below).
- **Date:** 2026-11-10 (Stage 2)
- **Code:** `engine/vargas.py`, `engine/dasha/` (`base.py`, `vimshottari.py`, `yogini.py`, `chara.py`)
- **Source:** *Brihat Parashara Hora Shastra* (BPHS), R. Santhanam translation:
  ch. 6 (shodasha vargas), ch. 7 (vimshopaka), ch. 46 (dashas). Verse numbers
  to be confirmed by the astrologer.

## 1. Divisional charts

All vargas divide each 30° sign into N parts. The part index is computed as
`floor(degree_in_sign × N / 30)` (multiply first, so exact boundaries such as
3°20′ fall into the next part, matching Stage 1's nakshatra fix). Houses in a
varga are whole-sign houses counted from the **varga Lagna** (the Lagna
longitude put through the same formula).

"Odd" = Aries, Gemini, Leo …; movable = Aries, Cancer, Libra, Capricorn;
fixed = Taurus, Leo, Scorpio, Aquarius; dual = the rest.

| D | Name | Parashari rule implemented |
| --- | --- | --- |
| 1 | Rashi | the sign itself |
| 2 | Hora | odd sign: 0–15° Sun (Leo), 15–30° Moon (Cancer); even sign: reversed. **Only Leo/Cancer occur.** |
| 3 | Drekkana | 0–10° same sign, 10–20° 5th, 20–30° 9th |
| 4 | Chaturthamsa | 7°30′ parts → 1st, 4th, 7th, 10th from the sign |
| 7 | Saptamsa | odd: count from the sign; even: from the 7th |
| 9 | Navamsa | movable: from the sign; fixed: from the 9th; dual: from the 5th (= continuous 108-part count from Aries) |
| 10 | Dasamsa | odd: from the sign; even: from the 9th |
| 12 | Dwadasamsa | from the sign |
| 16 | Shodasamsa | movable: Aries; fixed: Leo; dual: Sagittarius |
| 20 | Vimsamsa | movable: Aries; fixed: Sagittarius; dual: Leo |
| 24 | Chaturvimsamsa | odd: Leo; even: Cancer |
| 27 | Bhamsa | fiery: Aries; earthy: Cancer; airy: Libra; watery: Capricorn |
| 30 | Trimsamsa | odd: 0–5 Mars (Aries), 5–10 Saturn (Aquarius), 10–18 Jupiter (Sagittarius), 18–25 Mercury (Gemini), 25–30 Venus (Libra); even: 0–5 Venus (Taurus), 5–12 Mercury (Virgo), 12–20 Jupiter (Pisces), 20–25 Saturn (Capricorn), 25–30 Mars (Scorpio) |
| 40 | Khavedamsa | odd: Aries; even: Libra |
| 45 | Akshavedamsa | movable: Aries; fixed: Leo; dual: Sagittarius |
| 60 | Shashtiamsa | 30′ parts counted from the sign itself |

### Configurable methods (`VargaMethods`)

| Varga | Default | Alternative implemented | Not implemented (cheap to add) |
| --- | --- | --- | --- |
| D2 | `parashari` | `parivritti` (24 horas cyclic from Aries) | Kashinatha hora |
| D3 | `parashari` | `parivritti` (36 drekkanas cyclic) | Jagannatha, Somanatha drekkana |
| D30 | `parashari` | `parivritti` (360 one-degree parts cyclic) | — |

**Approved by owner (2026-11-10).** **D2, D3, D30:** Parashari stays the
default and parivritti stays a configurable option. JHora and many apps also
default to Parashari; some KP and Tajika users expect parivritti.

**Approved by owner (2026-11-10).** **D60:** count from the sign itself, as
BPHS says. Some software counts from Aries ("parivritti D60"); that is not
offered.

### Vargottama

A body is vargottama when its D1 sign equals its D9 sign. This is reported
for the Lagna and every planet (`vargottama` field on the D9 chart, plus
`vargottama_bodies()`).

### Vimshopaka bala (post-launch)

Interface only: `vimshopaka_bala(chart, scheme)` raises `NotImplementedError`.
The BPHS weights for shadvarga, saptavarga, dashavarga and shodashavarga are
already tabulated in `VIMSHOPAKA_WEIGHTS`, and a test confirms each scheme
totals 20.

## 2. Dashas

### Shared rules

- Every boundary is computed in **integer microseconds**. Sub-periods divide
  the parent using exact integer arithmetic on cumulative years, so the
  children tile the parent with no gaps or overlaps, and the last child ends
  exactly at the parent's end. Results are byte-identical across runs.
- Datetimes are UTC, anchored to the birth **UTC instant**, not to the
  Julian Day, so UT1/UTC differences never leak into dates.
- Year length: `DashaSettings.year_days`, **default 365.25**.
- Sub-periods start with the parent's own lord, and each lasts
  `parent × lord_years / cycle_years`.
- Coverage: from the start of the Mahadasha running at birth (which began
  before birth) until at least 120 years after birth.
- `dasha_timeline()` returns periods depth-first (each parent before its
  children), overlapping a window, which suits cursor pagination.

### Vimshottari (BPHS ch. 46)

- Order and years: Ketu 7, Venus 20, Sun 6, Moon 10, Mars 7, Rahu 18,
  Jupiter 16, Saturn 19, Mercury 17 (= 120).
- The first Mahadasha belongs to the lord of the Moon's nakshatra. The
  balance at birth = (1 − fraction of the nakshatra already traversed) ×
  that lord's years.
- The Moon's longitude is sidereal in the chart's ayanamsa, so changing the
  ayanamsa changes the dasha dates, as in all software.
- 5 levels: Maha, Antar, Pratyantar, Sookshma, Prana.

**Approved by owner (2026-11-10).** **Year length:** the default is 365.25
days, the most common choice (AstroSage, Drik Panchang). JHora offers others,
including a 360-day savana year and the 365.2422-day tropical year. Every
golden reference records the `dasha_year_days` its software used, and the
golden dasha test compares using that year length.

### Yogini (BPHS ch. 46)

- Yoginis and years: Mangala (Moon) 1, Pingala (Sun) 2, Dhanya (Jupiter) 3,
  Bhramari (Mars) 4, Bhadrika (Mercury) 5, Ulka (Saturn) 6, Siddha (Venus) 7,
  Sankata (Rahu) 8 (= 36).
- The first yogini is (birth nakshatra number + 3) mod 8, where remainder 1 =
  Mangala … 7 = Siddha and 0 = Sankata. For example, Ardra → Mangala and
  Revati → Ulka.
- The balance uses the same nakshatra-fraction rule as Vimshottari.
- 2 levels (Maha + Antar). Antars start with the Maha's yogini and are
  proportional (`maha × years / 36`).

**Approved by owner (2026-11-10).** **Yogini antar order:** antars start
from the Mahadasha's own yogini. Some texts start from Mangala instead; that is
not offered.

### Chara (post-launch)

Interface only: `engine/dasha/chara.py::chara()` raises `NotImplementedError`.
Chara dasha lords are signs, not planets, so `DashaPeriod.lord` will need a
sign variant when it is implemented.

## 3. Platform and threading notes (engine-wide)

- **Thread-local Swiss Ephemeris state.** The Linux build of pyswisseph
  keeps its settings (ephemeris path, sidereal mode) per thread.
  `engine/ephemeris.py` therefore sets the path once per thread and the
  sidereal mode on every call, under a lock. Covered by
  `test_thread_safety_each_thread_gets_ephemeris`.
- **Determinism across platforms.** Output is byte-identical for the same
  input and versions **on the same platform build**. macOS and Linux builds of
  Swiss Ephemeris differ by up to ~1e-8 (relative) in some floats (mostly
  speeds, which are differentiated numerically), far below any astrological
  significance. The reference platform is the
  Linux Docker image used in production. Stored predictions record versions,
  not platform; we will add an `engine_platform` field only if a mismatch ever
  matters.
