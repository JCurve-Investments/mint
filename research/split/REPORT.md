# Why the Unified Model lost money, and the Bitcoin and Gold split (20 Dec 2026)

## Live result of the combined model U (18 Dec 14:13 to 20 Dec 04:40 UTC)
- Ended at $9,814.08 (−1.86%) on 4 completed trades: 2 wins, 2 losses.
- Fees were $14.06 and slippage $9.22.
- Two Bitcoin shorts were each stopped out at about one full risk unit (−$102.74 and −$101.31).
- The other two trades made +$4.05 and +$14.08.
- Four trades are too few to say anything about skill. The question is whether the method had an edge to begin with.

## Diagnosis, from all 307 MINT forecasts (17 Nov to 19 Dec)
Every forecast was given the same standard paper trade, with 0.18% round-trip cost (gate journal). Results are mean net % per trade, with episode-bootstrap 95% ranges. The data is split at 3 Dec into an older and a newer half.

1. **No stable edge after costs.**
   - Bitcoin: following MINT returned +0.40% overall, but +1.01% in the older half and −0.27% in the newer half. The positive result came from the late-November crash, when 88% of forecasts said "down" and the price fell 27.5%.
   - Gold: the average gross move was +0.07%, below the 0.18% cost. Following MINT returned −0.11%.
2. **The weights learned the regime, not lasting skill.** Fitted on the older half and tested on the newer half, no model was profitable:
   - Bitcoin's own model returned −0.32% per trade.
   - Gold's own model returned −0.27%.
   - Taking every forecast returned −0.27% (Bitcoin) and −0.10% (Gold).
3. **The exit geometry demands a high hit rate.** The average stop (5.07%) was wider than the average target (2.98%), so break-even needs roughly a 57–63% hit rate. MINT's direction was right about 56–59% of the time.
4. **U's decision rule had a flaw.**
   - When the intercept was uncertain, it was set to 0. That assumes an average forecast earns back its costs.
   - So U traded "better-than-average" forecasts even when average meant a loss. Examples: an expected 0.002% on gold, and 0.065% on a 5-hour-old Bitcoin story.

## What the per-asset portfolios change (UB Bitcoin, UG Gold, $10,000 each)
- **Separate everything per asset:** account, risk limits, daily loss stop, model, learning (a proposal every 14 days), review and files.
- **Sharing is decided per fact, by evidence.**
  - The asset's own weight is used if the two assets differ significantly.
  - The weight from both assets together is used if there is no difference and it is significant.
  - Otherwise the weight is 0.
- **New stability rule.** A weight must keep its sign in both the older and the newer half of the data, or it is set to 0.
- **Cost-aware starting point.** With no stable evidence of an edge, an average forecast is assumed to lose the round-trip cost (−0.18%), not 0.
- **Initial models:**
  - Bitcoin: number of sources +0.074 (Bitcoin only); move already done −0.010 (shared); starting point −0.18%.
  - Gold: move already done −0.027 (shared); starting point −0.18%. Gold's number-of-sources weight flipped sign between the halves, so it is 0.
- **In-sample effect:** UB would have taken 7 of 132 Bitcoin forecasts and UG 1 of 175 Gold forecasts. Expect both to wait most of the time. That is the evidence-based answer while no edge after costs is shown.
- **U is archived.** It had no open positions. Its state, ledger, learning and page data are kept, and it no longer trades.

## Ideas for profitability, tested on unseen forecasts (frozen, never traded, adopted only with your approval)
| Rule | Older half | Newer half |
|---|---|---|
| R1 reversal calls (forecast against the 24 h trend), standard trade; analysed only together with hold-to-end, both assets | +1.05 | +0.21 |
| R2 hold to the window end (no target or stop) | BTC +3.22 | BTC +0.28 |
| R3 fresh news only (≤ 60 min) | BTC +0.84 | BTC +0.19 |
| R4 fresh reversal calls held to the end | Gold +0.97 | Gold +0.64 (range 0.11 to 1.16) |
| R0 every forecast (baseline) | BTC +1.01 · Gold −0.12 | BTC −0.27 · Gold −0.10 |

- These rules were chosen after seeing both halves, so they are hypotheses, not findings.
- Each one is scored per asset against the live model on the same new forecasts.
- One counts as "advantage shown" only after 60 forecasts from 30 news episodes, with a 95% range above the live model.
- R2 has no stop. Even if it shows an advantage, adopting it needs a separate risk review.
