# BOTTLENECK-1: is there information MINT gets early enough to use? (23 Dec 2026)
AP's request of 23 Dec 2026, 10:11 UTC. Paper only, free data, Bitcoin and gold only. AP chose "No income tests for now" at 10:12 UTC, so strong against weak coins, gold dips, gold against silver and funding on more coins are NOT tested. FWD-V1 is untouched. Files are cut to before 2025-07-01 when downloaded or while being read. Written after step 1 (`step1.py` (first called diagnose.py), descriptive) and before any test below was run.
## Step 1 found
- 22 clues, Bitcoin and gold: average rank correlation with the price 0.20 / 0.12 on the same day, 0.03 / 0.02 the next day, 0.02 / 0.01 over the next 5 days. None beats luck at 5 days.
- Filters must be right about 70% of the time (Bitcoin; gold 80%) to break even, because five trades make more than all the profit.
- In a made-up market fitted to Bitcoin, the best possible price-only rule has Sharpe 1.12, a 30-day rule 0.88, perfect knowledge 2.46. For gold no separate trend state can be found in prices.
- Ten coins do not follow Bitcoin's hour late (next-hour correlation -0.05).
Already seen there: one-day versions of N1 (+0.043 at 5 days) and N2 (-0.006), so N1 is not fully blind.
## Tests (10 p-values, one Holm family, one-sided)
Each has a reason why someone must trade later or reacts slowly, and none is in DO_NOT_REPEAT or the project's records.
- **N1 Gold miners know first.** Specialists trade miners. Mean over 5 days of GDX's daily return not explained by gold (slope from the previous 250 days, own volatility units). Outcome: GLD, next open to the open 5 sessions later. Rank correlation > 0.
- **N2 Bitcoin stocks know first.** Same with MARA, RIOT, MSTR (from Sep 2020), COIN against Bitcoin in the same New York hours. Outcome: Bitcoin from one hour after the New York close, 5 days.
- **N3, N4 Trend funds must trade (gold, Bitcoin).** `trend_book`: what a mix of 1, 3, 6 and 12-month trend signals over volatility will hold in 5 days if the price stands still, minus what it holds now. Outcome: next 5 days (GLD open to open; Bitcoin from 00 UTC). > 0.
- **N5 Funding deadlines.** At 00, 08 and 16 UTC those who bet on a rise pay the others when funding is positive. They should close just before and return just after. Rank correlation of the last known funding rate with (return in the hour after minus return in the hour before) > 0, Binance futures, 2020 on.
- **N6 Double-size funds must trade at the close.** 2x Bitcoin and Strategy funds (first one 27 Jun 2023) must buy after up days and sell after down days near 16:00 New York. Bitcoin's return from the previous 16:00 to 15:00 against its return 15:00 to 16:00, weekdays from 1 Jul 2023. > 0. Reported: weekends and July 2019 to June 2023, where the effect should be missing.
- **N7, N8 Early-warning system (gold, Bitcoin).** While the trend is on: chance that the next 10 days lose more than one normal 10-day move. Baseline: logistic on volatility, 5-day move and distance from the 60-day high. New: plus 5-day changes of all step-1 clues (z against the previous 250 days, missing = 0). Ridge C = 0.05, refitted yearly on the past only, 20-day gap; gold from 2010, Bitcoin from 2021-07. Log-loss gain > 0.
- **N9 US institutions pay up first.** CME Bitcoin future over spot at 16:00 New York: 5-day mean minus the 20 days before. Outcome: Bitcoin, next 5 days from 17:00 New York. > 0.
- **N10 The best price-only rule, for real.** Two-state trend model fitted on past data only, refitted each January from 2018; in the market while the chance of the rising state is above the cut-off that was best in a market made up from that same fit. Replaces version 1's Bitcoin signal at all four hours. Equal-risk gain > 0.
Rank correlations: whole 60-day blocks resampled 5,000 times. N5, N6: whole weeks.
## Verdicts
PASS: Holm p < 0.05, right sign in both halves. LEAD: raw p < 0.10 and right sign in both halves. A clue with raw p < 0.10 then gets a money test: half size when the clue is negative, on version 1, after costs; this is reported and can only lower a verdict. Everything else FAILS; the smallest effect the test could see is reported. An independent reviewer then tries to break the results.
## Amendment 1 (23 Dec 2026, after N1-N10, before anything below was run)
N1 (p 0.013) and N4 (p 0.014) are leads and fail Holm (0.13). N5 (p 0.024) changes sign between halves. N10 broke: the model locked on to single jump days (rising state 1.4 days long) instead of trends, so it was not a test of trends. Four more p-values, all in one Holm family of 14:
- **N1r** Same rule on markets never used for it: silver miners (SIL) for silver (SLV), oil producers (XOP) for oil (USO), copper miners (COPX) for copper (CPER), and gold before the first sample (HUI index for gold futures, Sep 2000 to 2006, close to close with one day skipped because futures opens are unreliable). Pooled, outcome in volatility units, whole months resampled.
- **N4c** Same trend-fund rule on the 30 most traded coins each day except Bitcoin (dead coins included), 2018 on, next 5 days. Pooled, whole months resampled. A forecasting check only, not an income test.
- **N4e** The same on the 22 funds of BREADTH-1, next 5 sessions after a one-day delay. Pooled, whole months.
- **N10b** N10 with days limited to 2.5 normal moves and each state lasting at least 20 days on average.
A lead is CONFIRMED only if its replication has p < 0.05 and the right sign in both halves. Money tests for N1 and N4 as registered (half size while the clue is negative).
