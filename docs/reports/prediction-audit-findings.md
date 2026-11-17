# Prediction audit: findings and changes (2026-11-17)

Accuracy plan, days 1-2: checks that need no real life events, run on
10,000 random births (1,000 with the deep checks). Full numbers:
`prediction-audit.md` (timing-2, current) and `prediction-audit-timing-1.md`
(before the changes). Re-run with `uv run python scripts/prediction_audit.py`.

These checks do **not** measure accuracy (that needs real events). They show
whether the engine behaves sensibly, which answers are fragile, and where
the labels claimed more than the engine can support.

## What is sound

- **Not just an age guess.** An engine using the age prior alone shares only
  10% of the full engine's top-3 window months; the prior makes up about 30%
  of the best window's score.
- **Dasha drives the answers**, then the Jupiter–Saturn double transit:
  switching dasha off moves the best window by a median of 12 months;
  rules (yogas/doshas) change the best window in only 18% of answers.
- **Calculations are even-handed:** every planet lands in each house in
  8–9% of charts; no rule is dead (all 321 fired at least once).
- **Daily horoscopes vary** from day to day (median spread 8.9 points) and
  from person to person (11.5), differ from the generic Moon-sign reading
  (7.4 points on average), and are identical on repeated runs.
- **Luck baseline:** the top 3 windows cover 10–12% of the 10 searched
  years, so a random event lands in them by chance about 1 time in 9. Real
  accuracy has to beat that (and the age-based guess).

## What was wrong, and what changed (timing-2)

| Finding | Evidence | Change |
| --- | --- | --- |
| **Labels were inflated** | 33% of windows "strong", 3% "weak"; answers "strong" for 28–65% of people | Cut-offs recalibrated on 3,000 separate births to 20% strong / 50% moderate / 30% weak windows. Answers are now "strong" for 14–46% and "weak" for 10–30% |
| **Birth time matters a lot** | A ±15 min shift moves the best window by over a year in 25–29% of answers and changes the Lagna sign in 13%; ±60 min: 50% | Labels capped by birth-time accuracy: within 15 min → at most "moderate"; within 1 hour or unknown → "weak". The answer says why |
| **The order of the top windows is often a coin toss** | In 52% of answers windows #1 and #2 differ by less than 2 points (of 100). When they do, a 5-minute shift moves the best window by over a year in 20% of cases (9% otherwise) | Windows within 2 points of #1 are marked `close_to_best`; the answer says they are about equally supported |
| **The Navamsa needs an exact time** | When 5 minutes changes the D9 Lagna, the marriage window moves over a year in 22% of cases | Covered by the birth-time cap; documented |

Same weights as timing-1; only labels and their explanations changed.
Stored answers keep `timing_version`, so timing-1 results stay reproducible
(`horoscope/questions/config/timing_v1.yaml`).

## For the astrologer's review (no change made)

Classical definitions disagree, so these are reported, not changed:

| Family | Charts with at least one | Note |
| --- | --- | --- |
| Dhana yoga | 98% | Almost everyone "has" a wealth yoga |
| Raja yoga | 87% | Kendra–trikona lord links are common by construction |
| Lunar yogas (Sunapha, Anapha, Durudhara…) | 86% | |
| Dosha (any) | 68% | Manglik alone up to 33% |
| Viparita Raja yoga | 56% | |
| Pancha Mahapurusha | 52% | Each is about 7–10%; counting from the Moon as well as the Lagna roughly doubles the total. Classically described as rare |
| Budha-Aditya | 51% | Expected: Mercury is never far from the Sun |

Questions: should Mahapurusha and other yogas count from the Lagna only?
Should the app mention only the strongest yogas (by strength), so a "Raja
yoga" is not reported for nearly everyone?

## Next (days 3-4)

Public data (Wikidata, CC0) for a first real backtest, the classical
rule-of-thumb baseline, the scorecard, and a frozen held-out test set.
