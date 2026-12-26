# FROZEN RULE, 24 Dec 2026, before any return of 2024-01 or later was computed
**Choice.** Three correction rounds were used, all on 2020-03..2023-12. Round 1: resting orders in place of taking (all shortlisted taker rules A-H earned 0 to 9% in 2023). Round 2: weights learnt on the trailing 12 months instead of fixed. Round 3: diagnosis of the fade; no remedy adopted. About 260 variants looked at in all. An engine flaw (position kept at constant dollars for free between trades) was found by a second bookkeeping and fixed before this choice; the sizes hardly moved. The rule below had the best 2023 figure among resting-order variants (24% a year, Sharpe 3.6, t 3.0).
**Warning written now:** the second half of 2023 already earned -3%, and the return per bp of premium fell from 4 to 1.2 while premiums stayed as spread out as before. My expectation for the final block is weak or nil.

**Rule** (code/adapt.py `atgt(24,12,.3,None,'rank',0)`, executed by code/maker.py `mrun`, band 1/N):
1. Universe: PLAN.md. Every full hour, 32 ranked signals (code/feats.py FN).
2. Slopes: ridge (shrinkage .3 of the mean diagonal) of the next 24 h market- and beta-adjusted return over past volatility on the 32 ranks, fitted on the 12 calendar months before the month traded.
3. Score -> rank -> dollar and beta neutral, gross target 1 x capital.
4. Trade only when a contract is more than 1/N from target, back to the edge of the band.
5. Resting order one bar later at last close minus (plus) half the modelled spread, live from the next bar to the next decision; filled only when the price trades strictly through it; otherwise re-priced at the next hour. Fee 2 bp. Funding paid and received.

**Single look:** 2024-01..2025-06 with `final.py 2024-01 2025-06`. Pass marks as in PLAN.md (mean > 0 with corrected p < .05, Sharpe >= 1, 2024 and 2025H1 both positive, positive without best 5 days and without best 3 contracts).
**Shown beside it, not tested:** the variants printed by final.py; the map, order markouts, funding-stamp path and decay table for the same block; a pause rule (trade a month only if the always-on paper book earned money in the previous three months).
