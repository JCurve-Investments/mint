# Stage 6 amendment 1 results: H6 Gold and H7 Gold with the GPR daily index (22 Dec 2026)

Rules: AMENDMENT_1_GPR.md (committed 21635ca83 before this run). Code: stage6_gpr.py. Raw output: results_gpr.json.
Later half 2021-04-01 to 2025-06-30, development data only. Holm across all 18 Stage 6 primary tests.

| test | what | later-half result | raw p | Holm (18) | verdict |
|---|---|---|---|---|---|
| H6 Gold | abnormal GPR attention adds to HAR for next-day gold variance | QLIKE gain −0.003 [−0.009, +0.002], n 1,067 | 0.84 | 1.00 | **FAIL** |
| H7 Gold | abnormal GPR attention → higher gold 5-day return | MSE gain −0.06% vs price-only baseline; hit rate 52.1% vs 51.8%; latest coefficient slightly *negative* | 0.58 | 1.00 | **FAIL** |

**Stage 6 final tally: 0 of 18 primary tests pass** (all Holm p = 1.00).

Secondary (exploratory, none significant): the extra 1-day lag and the realistic 7-day publication lag also fail (raw p 0.58-0.99
for both tests, every horizon 1/3/5/10). H7 trading rule (|signal| ≥ 1, 5-day hold, 0.12% per side): 59 trades, +17 bp net
per trade, 95% CI [−35, +72], not distinguishable from zero.

**One lead, not evidence:** on the 17 later-half days with an attention spike (A ≥ 2), next-day gold variance was 1.73× the
HAR forecast vs 1.25× on other days. The sample is far too small to test, and adding A as a linear HAR term did not help.

**What this means.** Geopolitical news attention, measured by GPR, does not improve next-day gold volatility forecasts or
5-day gold direction beyond price-only models. This was a narrower measure than the pre-registered GDELT composite (no gold
price, central bank or inflation news), so it does not rule out those other GDELT channels. Those, and BTC keyword tone, stay
untested while GDELT is unreachable from this network.
