# ADR 0011: Birth-chart reports (doshas, yogas, Sade Sati, key events)

- Status: accepted (2026-11-18, owner request: "reports under birth chart")
- Context: Stage 7B part 1 of the owner's stage prompts, implemented in the
  current system (FastAPI + Streamlit console). The Next.js redesign, PDF
  reports and Stage 7C (multi-tenancy) are deferred until after launch.

## What the report contains

`GET /v1/profiles/{id}/report` (app) and `POST /v1/charts/preview/report`
(tester), `content/reports/birth.py`, layout in
`content/reports/report_v1.yaml`:

- **Doshas:** every section always listed as present, mild, cancelled or not
  present, with the specific facts, the matched rules (reasons,
  cancellations, interpretation, next activating dasha, source), a note,
  and optional traditional remedies with the disclaimer.
- **Yogas:** grouped by type (Raja, Pancha Mahapurusha, Dhana, Viparita
  Raja, Neecha Bhanga, Parivartana, Moon-based, other), strongest first,
  with "notable" ones (strength ≥ 0.66, not cancelled, not secondary) first.
- **Sade Sati:** every cycle from birth to 100 years with phases 1-3, plus
  Dhaiya (Kantaka and Ashtama Shani) (`engine/lifetime.py`).
- **Key events:** Maha dasha changes, Sade Sati starts, Saturn and Rahu-Ketu
  returns over the whole life; Antar dasha changes, Jupiter returns,
  Jupiter over the Moon or Lagna sign, Saturn over the Lagna sign and
  eclipses within 3° of the natal Sun, Moon or Lagna within 10 years of
  today. A return or entry is a direct entry into the sign; retrograde
  re-entries continue the earlier stay (Rahu's entries count).

## Standards chosen (owner confirmed "implement", 2026-11-18)

No scientific evidence favours one definition over another; the standard is
the strongest classical-text basis and widest current use. Each is data or
a setting, so an astrologer can change it without code.

| Item | Choice | Basis |
| --- | --- | --- |
| Mangal Dosha houses | Classical 1, 4, 7, 8, 12; when only the 2nd house makes it Manglik, the report shows it as **mild** with a "South Indian practice" note | The commonly quoted Kuja dosha verse lists five houses; the 2nd is a regional addition. Detection (and Guna Milan matching) is unchanged: it still checks 1, 2, 4, 7, 8, 12 |
| Mangal references | Lagna, Moon and Venus, each shown with Mars's house | Common practice |
| Kaal Sarp | Strict: all seven planets between Rahu and Ketu; no "partial" (setting `kaal_sarp_partial` stays off). Labelled a popular modern tradition | Not described in BPHS, Phaladeepika or Saravali |
| Pancha Mahapurusha | From the Lagna is standard; the Moon-based ones are shown as **secondary** and never notable | BPHS defines them from the Lagna |
| Angarak | Mars with Rahu (same sign) | Popular tradition |
| Vish | Saturn with the Moon (same sign) | Popular tradition |
| Gandmool | Moon in Ashwini, Ashlesha, Magha, Jyeshtha, Mula, Revati; the junction padas (Ashwini 1, Ashlesha 4, Magha 1, Jyeshtha 4, Mula 1, Revati 4) shown as present, other padas as mild | Muhurta tradition (gandanta) |
| Paap Kartari | Natural malefics (Sun, Mars, Saturn, Rahu, Ketu) in both the 12th and 2nd from the Lagna, or from the Moon | Phaladeepika (Kartari yogas). The general "malefic" test (which also counts a waning Moon) was not used: too common |
| Parivartana | Sign exchange of two of the seven planets: Dainya if a 6th/8th/12th lord is involved, else Khala if a 3rd lord, else Maha | Phaladeepika ch. 6 |
| Dharma-Karmadhipati | The existing 9th-10th lords Raja yoga, shown under its own name | BPHS |

Ruleset 1.2.0 (329 rules). Prevalence on 2,000 random charts: Angarak 9%,
Vish 8%, Gandmool 24%, Paap Kartari 9-10%, Maha Parivartana 17%, Khala 5%,
Dainya 15%.

## For the astrologer's review

All new rules and the "notable" threshold; whether Angarak should include
Ketu; whether Vish should include Saturn's aspect on the Moon; the event
wording (calm, non-alarming by design).
