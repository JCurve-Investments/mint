# BRK-1 results and first-principles verdict (21 Dec 2026)

Pre-registration: `PREREG_BRK1.md` (commit 7488a7997, pushed before any data). Code: `fetch.py`, `study_brk1.py`,
`power_brk1.py`. Outputs: `out/brk1_results.json`, `out/brk1_power.json`. Holdout (>= 2025-07-01) not loaded
(hard cut in fetch.py and an assert in study_brk1.py). All results are **historical**.

## Track S: forced-flow / calendar structure: 0/6 pass (all Holm 1.00)
| id | test | result | p (raw) | note |
|---|---|---|---|---|
| S1 | BTC best session (discovery picked Late 21-24 UTC) beats all-hours mean in 2022-25 | +0.64 bp/hr | 0.21 | placebo: 23 % of random relabellings do as well |
| S2 | Gold (PAXG) Asia session beats US session | +0.03 bp/hr | 0.45 | sign flips between halves |
| S3b | BTC turn of month | +19 bp/day | 0.17 | +57 bp in 2017-21, **-28 bp in 2022-25**: gone |
| S3g | Gold turn of month, GC=F 2000-2019 | +2.4 bp/day | 0.28 | -3.0 (2000-09) / +7.5 (2010-19) |
| S4 | BTC weekend vs weekday | -3.7 bp/day | 0.77 | none |
| S5 | BTC 1m TSMOM rebalanced at 17:00 UTC instead of 00:00 | +4.8 %/yr | 0.23 | **lead only**: discovery hours 13-19 UTC all best, zero extra cost |

Verdict: predictable calendar/session flows are not a usable edge in BTC or gold at our costs. Route closed
(add to DO_NOT_REPEAT). The S5 execution-hour lead costs nothing to adopt but is not proven; it may only be
adopted as a new forward shadow variant with AP's approval, never by editing a live shadow.

## Track P: power and learnability (the most important finding of this thread)
Years of forward data needed for 80 % power (one-sided 5 %) if the true effect equals its historical estimate,
and if it is half of it:

| comparison | forward test | historical effect %/yr | years (full) | years (half) | smallest effect detectable in 1 yr |
|---|---|---|---|---|---|
| HYBF vs quant-only, BTC | FWD-HYB | -0.9 | never | never | 25 %/yr |
| REGIME vs quant-only, gold | FWD-HYB | +0.4 | 49 | 195 | 2.9 %/yr |
| U3-ML vs base, BTC | SH-2 | +2.7 | 90 | 361 | 26 %/yr |
| Carry K1 cost-aware switching | FWD-CARRY | +1.6 | 2.5 | 10 | 2.6 %/yr |
| One-book vs hybrid, BTC | FWD-CARRY | +9.0 | **1.2** | 4.6 | 9.7 %/yr |
| BTC 1m TSMOM alpha | BM | +19.8 | 10 | 40 | 63 %/yr |

Learnability (P3): next-day volatility can be pinned to +-10 % from about 117 days of data (gold) to 513 days
(BTC, fat tails). A 5 %/yr timing alpha at a typical overlay tracking error needs about 15 years (gold) to 310
years (BTC) to be learned with 80 % power.

Consequences:
1. The 1-year verdicts of FWD-HYB and SH-2 cannot be informative about intelligence: anything under about
   25 %/yr is invisible in one year of BTC P&L. Only the one-book and carry shadows are decidable in 1-3 years.
2. A self-learning loop that updates **alpha weights** from P&L is learning noise; that is why every learner in
   the record learned beta instead of timing (D14). Learning must be restricted to **risk, cost and calibration
   parameters**, which are learnable in months.
3. To accelerate validation without breaking statistics, judge components on **forecast scores** (daily QLIKE,
   CRPS, log score of distributions) rather than P&L: each day is one observation with far less noise than a
   P&L difference, and an anytime-valid confidence sequence allows an early stop when an effect is large.

## Proposals that follow (none changes a live test; each needs AP's approval)
- P-A Forecast-score monitor + anytime-valid early-verdict monitor for every forward shadow, as a separate file
  that reads their journals (no rules hash touched).
- P-B "Learn risk, freeze alpha" learner: a twin that updates only vol/cost/calibration parameters, scored by
  QLIKE and interval coverage over 6 months forward vs a frozen twin.
- P-C Slow demand-flow information (stablecoin supply growth, Coinbase-vs-offshore premium, on-chain supply
  metrics): the only untested information class whose digestion speed could be slower than the market's. Needs
  three free hosts (stablecoins.llama.fi, api.exchange.coinbase.com, community-api.coinmetrics.io).
- P-D Execution-hour forward variant (S5 lead): zero cost, new shadow only.

## BRK-2: slow demand-flow information for BTC (PREREG_BRK2.md, 6ae27b311): 0/3 pass
| id | signal | trend-adjusted IC (signed) | p | Holm | halves | overlay vs TSMOM (19-21 / 22-25H1) |
|---|---|---|---|---|---|---|
| F1 | 28-day stablecoin supply growth -> 14d | +0.037 | 0.30 | 0.59 | +0.011 / -0.052 | -36 / -0.6 %/yr |
| F2 | 7-day Coinbase premium -> 7d | -0.039 | 0.80 | 0.80 | -0.054 / -0.036 | -57 / +0.5 %/yr |
| F3 | 7-day net exchange inflow (sign -) -> 7d | +0.072 | 0.040 | 0.12 | +0.080 / +0.059 | -38 / -2.5 %/yr |
Reported only: F2 with the USDT peg removed (2021+) +0.075, p 0.08.

Verdict: no pass. **Lead:** exchange net flow (F3) has the predicted sign in both halves and survives the trend
adjustment, but the pre-registered way to use it (halve exposure when unfavourable) costs more beta than it saves.
Any retest needs a forward-only design (e.g. a crash-risk/magnitude use rather than exposure cuts), never a re-fit
on this sample. Stablecoin growth and the Coinbase premium add nothing to trend.

## Dashboard
"MINT gap to desired" https://claude.ai/artifact/EgTbVcz72kcLfduMMxVBAU (data files and page copied in dashboard/).
Added after BRK-2: proposal FWD-RANGE (forward range calibration): MAG-1's coverage gap vs current MINT (~17pp)
needs only about 80-120 days of forward data per asset for a verdict, the fastest decidable improvement on record.
