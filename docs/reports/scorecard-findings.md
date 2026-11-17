# Scorecard: first public results (2026-11-17)

Accuracy plan, days 3-4 (programme Step 3). Full tables: `scorecard.md`
(regenerate with `uv run python scripts/scorecard.py --wikidata --synthetic`).
Method: ADR 0009, addendum 2026-11-18.

## Data

- **Wikidata (CC0)**: 50,802 events of 46,041 public figures from 46
  countries: 13,423 first marriages and 37,379 first children, each dated
  to the month or day, with an exact date of birth and a birthplace.
- **No birth times.** Charts are cast for 12:00 local time ("not measured"
  group). The Moon moves about 6.5° in 12 hours, so the dasha (the engine's
  main factor) is often wrong by months to years. These results therefore
  measure the engine **without its most important input**.
- **Synthetic sanity checks**: a planted signal the engine should find, and
  pure noise where nothing should beat chance.
- Split: 70% dev, 30% frozen test (opened once for timing-2; logged in
  `scorecard-test-runs.log`). Dev and test agree.

## Results

Hit = the real month falls inside one of the engine's top 3 windows.

| Protocol | Events (dev) | Engine | A random | B age | C classical |
| --- | --- | --- | --- | --- | --- |
| **From the start of plausible ages** (fair; 15 years searched) | 26,858 | **8%** | 7% | **10%** | 7% |
| 2 years before (event mid-range) | 35,457 | 21% | 22% | 6%† | 21% |
| 5 years before (event mid-range) | 35,457 | 10% | 10% | 7%† | 10% |

† The age baseline is handicapped when the event is always mid-range (see
ADR); use the first row to compare with B.

- **Sanity checks pass**: the planted signal is found (34% vs 8% random),
  pure noise gives no gain (8% vs 8%). The method can detect a real effect
  and does not invent one.
- **Public data, no birth times**: the engine is at chance level
  (+0.3 to +0.6 points over random), level with the classical rules of
  thumb, and **below a simple age-based guess** (−1 to −2.4 points). The
  test split confirms the dev split.

## What this means

1. With date-only charts the engine shows no timing skill. This is expected
   to some degree (dasha needs the birth time) but it is the honest first
   number, and the engine must not be described as "accurate" on the basis
   of these tests.
2. The real question, accuracy **with documented birth times**, still needs
   the people we collect (Step 2) or Astro-Databank (with permission). The
   scorecard is ready: `--db` scores them by birth-time group with the same
   baselines.
3. Age alone predicts these events better than the engine. Giving the age
   prior more weight would raise hit rates but make answers more like an age
   guess. That is a product decision, **not made here**; any tuning must use
   the dev split and be confirmed once on test.
4. Nothing was tuned on these results.
