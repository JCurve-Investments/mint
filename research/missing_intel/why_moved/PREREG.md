# MI-1 Track C pre-registration: does the cause of a large move predict what happens next?
Written 23 Dec 2026, before any post-move return was computed. Labels, counts and power were computed first (`out/feasibility.json`,
`out/news_feasibility.txt`, `out/forced_validation.json`). The outcome code was tested on random noise only (`run.py fake`).

**Closest past failures and what changes.** D10 (day-0 continuation), D11 (shock class on event days), D8 (reaction continuation), HYB-D H2
(taker flow): all took an EVENT or a flow number and asked for direction. Here the unit is a large MOVE, whatever caused it. The outcome is the
later return *signed by the move*, and the test is the difference between causes at equal size and volatility.

## Theory
Information moves are permanent, liquidity moves are temporary. Campbell-Grossman-Wang 1993: high-volume moves reverse. Llorente et al. 2002:
risk-sharing volume reverses, informed volume continues. Chan 2003: drift after news, reversal after no-news moves (monthly).
Tetlock 2010: ten-day reversals 38% smaller on news days (working paper). Savor 2012: drift with information, reversal without.
Prediction: INFO continues more (+); forced, thin and high-volume-without-information moves reverse (-).
All of this is evidence on single stocks or stock indexes at days to months. I found no peer-reviewed estimate for Bitcoin or gold.

## Moves (one fixed threshold per asset, non-overlapping)
- **Bitcoin:** Binance BTCUSDT perpetual, clock-hour log return, |z| >= 3 (sigma = root mean square of the previous 720 hours).
  A move is skipped if its window starts under 25 h after the last selected window ended. 950 raw moves -> 470. Outcome: 24 h.
- **Gold:** GLD close-to-close, |z| >= 1.5 (sigma from the previous 60 sessions), no overlap, 2005-12 to 2025-06: 369 moves. Outcome:
  open of D+1 to close of D+5. GLD closes at 16:00 New York, so the FOMC statement falls inside day D (the GC=F 13:30 trap is avoided).

## Labels, known at the decision moment
| Label | Rule | n (first / second half) |
|---|---|---|
| BTC INFO | CPI, payrolls or FOMC released inside the hour (20), or EUR/USD (Binance EURUSDT) moved >= 2 sigma in the matching direction in the same hour (74) | 78 (44 / 34) |
| BTC FORCED | open interest change in the lowest 5% of the last 30 days and abnormal taker flow in the move's direction | 160 (71 / 89) |
| BTC THIN | hour volume below 2.7x its same-hour 30-day median (log < 1). Low for a 3-sigma move, not low in absolute terms | 75 (35 / 40) |
| BTC no identified cause | none of these | 208 |
| Gold INFO | CPI, payrolls or FOMC on day D (71), or >= 50% of the move explained by S&P, 10y yield and dollar with betas from the previous 250 days (83) | 127 (48 / 79) |
| Gold FLOW | not INFO, GLD volume >= 1.65x its 60-day median (log >= 0.5) | 123 (62 / 61) |
| Gold no identified cause | the rest | 119 |
BTC flags can overlap and enter one regression together. The 48 BTC moves without open-interest history (before Sep 2020, March 2020 included) are left out of B1-B3.

**Check of FORCED:** against Binance COIN-M liquidation snapshots (2023-06 to 2024-10, 109 moves) the median liquidated amount is $560k for FORCED
and $403k for the rest; rank correlation with the open-interest change -0.20. The label points the right way but is weak.

## Causes left untested, and why
- **Regulatory** and **repeated / priced-in news.** A timestamped multi-outlet archive (CoinDesk Data on Hugging Face, 2019-10 to 2025-01)
  was read for 263 of the 433 moves inside its dates. A fixed text rule (same story in >= 2 outlets, price reports removed) finds a story for only
  24, and by eye most did not cause the move. 10 regulatory, 14 repeated, 10 fresh. Archive density also grows about tenfold from
  2020 to 2024, so a "news present" flag mostly measures the year. Not honest to test. No LLM was used.
- **Forced moves in gold:** no free daily open interest or liquidation data. **Gold news:** no archive.
- **Equity and yield co-movement for Bitcoin inside the hour:** no free intraday history back to 2020; EUR/USD is the only macro proxy.

## Tests (7)
y = sign(move) x forward log return / (sigma x sqrt(horizon)). Bitcoin entry: open of the minute 5 minutes after the window ends.
Regression of y on the cause flags plus controls: log|z|, log sigma, 30-day trend (gold 200-day average) aligned with the move, prior 24 h (5 sessions) aligned,
funding aligned (BTC), move direction, 6-hour block of day (BTC), sample half.
| Test | Coefficient | Predicted sign |
|---|---|---|
| B1 | BTC INFO | + |
| B2 | BTC FORCED | - |
| B3 | BTC THIN | - |
| B4 | BTC rule, mean net return: follow INFO; otherwise fade FORCED or THIN; otherwise nothing | + |
| G1 | Gold INFO | + |
| G2 | Gold FLOW | - |
| G3 | Gold rule, mean net return: follow INFO, fade FLOW | + |

**p-values:** one-sided block bootstrap (blocks of 5 moves, 5,000 draws). **Split:** nothing is fitted and signs come from theory, so the registered p uses the full
sample; halves (BTC 2020-22 / 2023-25H1, gold 2005-14 / 2015-25H1) must both have the predicted sign.
**Placebo:** labels shuffled within half x volatility tercile (5,000; rules 2,000).
**Matching check:** 3 nearest moves without the label, same direction, nearest in log|z| and log sigma.
**Costs:** sim.py (BTC 0.05% fee + 0.03% slippage + 2% of daily vol per side, plus actual funding; gold 0.05% + 0.07% + 2% of daily vol per side plus 5%/yr), x1 and x2.

**Pass:** campaign Holm p < 0.05, placebo p < 0.05, both halves with the predicted sign, and the asset's rule positive after costs.

## Power, computed before outcomes (80% power, one-sided; in forward-SD units, assuming SD 1)
| Test | Smallest effect at p < 0.05 | At campaign level (about 0.05/22) |
|---|---|---|
| B1 / B2 / B3 | 0.34 / 0.27 / 0.35 | 0.50 / 0.39 / 0.52 (about 1.5% / 1.1% / 1.5%) |
| G1 / G2 | 0.33 / 0.36 | 0.49 / 0.52 (about 1.1% / 1.2%) |
The average move is 2.5% (BTC) and 2.1% (gold), so only class differences of roughly half the original move could pass. **A null here rules out large
effects, not modest ones.**

## Secondary (reported, never a pass)
Delay 1, 5, 15, 60 minutes; horizons BTC 1/4/24/72 h, gold 1/3/5/10 sessions; gold entry at the next close; class averages; years; volatility, trend and direction
regimes; winsorised y; thresholds z 2.5, 3.5, 4 for FORCED and THIN (gold 1, 2); value added to the plain base rule at half size.
Data: 2020-01 to 2025-06 is already seen by the project, so everything is HISTORICAL. Nothing after 2025-06-30 is requested or loaded.
