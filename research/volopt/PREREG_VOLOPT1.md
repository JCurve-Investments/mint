# VOLOPT-1: can MINT's volatility forecasts be monetised with options? Pre-registration

Written 22 Dec 2026, **before any option P&L, settlement price or implied-vs-realised comparison was computed**. Only trade
counts, column names and strike/side coverage were looked at. Paper only, development data only (< 2025-07-01).
The archive of trades from 2025-07-01 is in the locked holdout and stays unopened. No existing experiment is changed.

## 0. Why this is not a repeat
HYB-2 options (x4xtlq) used the same trades to infer *dealer hedging* and predict spot. This study never predicts spot and
uses no dealer proxy: it buys/sells the options themselves and asks whether the premium was cheaper than the move.
DIR-1 used DVOL to predict direction; V3-VOL scored forecasts by QLIKE, never against an option price.

## 1. Mechanism (prior: against us)
A long straddle pays |S_T-K| and costs the market's expected |S_T-K| plus a risk premium. Knowing that a move will be large
is worthless unless it is larger than *priced*. Literature: ATM straddles lose on average (Coval-Shumway 2001); the
Bitcoin variance premium is positive for sellers (Alexander-Imeraj; Almeida et al. 2024); forecast-minus-implied gaps do sort
option returns across stocks (Goyal-Saretto 2009). So the only plausible edge is **selection**: trade when MINT's forecast
disagrees with the price. Payers would be hedgers/speculators overpaying (we sell limited-risk) or sellers underpricing (we buy).

## 2. Data
- Deribit BTC option trades 2024-11-21..2025-06-30 (project files). Outright, non-block, non-combo, non-liquidation prints only.
  Taker-buy prints are executed offers; taker-sell prints are executed bids. **We buy only at taker-buy prints and sell
  only at taker-sell prints**, so the spread is in the prices, not assumed. No quotes exist, so depth is unknown.
- Official Deribit delivery prices (30-min TWAP to 08:00 UTC). Expiries after 2025-06-30 are excluded.
- MINT forecasts, frozen on 21 Dec before this study (oy4oqu `research/v3/vol/out/forecasts_*.csv`), row dated D known at
  D 00:00 UTC, 8.5 h before entry. **MINT = B2_range_har** (BTC nominated). Standard models: B0_ewma20, B3_garch.
  **MINT news/intelligence model = C7+N** (volatility + DVOL, funding, events, GDELT news).
- Gold: **no free historical gold option prices were found**. Gold is tested only at index level (Cboe GVZ, used one day
  late, vs GC=F). BTC DVOL 2021-03..2025-06 gives the same index-level test on a longer sample. Index-level results are
  not tradeable P&L and are labelled so. No option price is modelled or invented.

## 3. Trade construction (fixed)
- **1-day**: each day D, window 08:30-11:30 UTC, options expiring D+1 08:00. **7-day**: same window, the expiry with
  days-to-expiry in [5,9] closest to 7 (daily entries, overlapping).
- **Straddle:** first moment in the window when a call and a put taker-buy at the same strike K, |K/index-1| <= 1%, have printed
  within 15 min of each other (smallest |K/index-1| on ties). Both legs at their printed prices.
- **Iron fly (covered, limited risk):** same rule with taker-sell prints for the ATM legs, plus bought wings: the
  taker-buy call and put printed within 30 min of the later ATM leg, strikes nearest K +/- 2 x straddle price (USD) and
  at least 1 x away. Max loss = widest wing - net credit. No uncovered leg.
- **Costs:** 0.03% of index per leg, capped at 12.5% of the leg's price; delivery 0.015% capped 12.5% for non-daily
  expiries; plus one tick slippage per leg (0.0001 BTC below 0.005, else 0.0005). Stress = two further ticks per leg.
- **Forecast in option units:** E|move| = k_m x vol_m x sqrt(T/365) x S. k_m = mean(|r|/daily forecast) for model m over
  2020-01-01..2024-11-20 (before the option sample), so fat tails and bias are corrected equally for every model.
  7-day uses vol_5d and its own k. T is entry to expiry.
- **Gate:** buy when E|move| > total cost of the straddle including fees and slippage; sell the fly when E|move| < net credit of
  the ATM legs after costs. Zero margin; no threshold is tuned.
- **Delta-hedged version:** the same straddle, delta (Black-76 at the entry implied vol) re-hedged hourly at the index
  price from the trade tape, 0.05% taker fee on every hedge trade. Funding ignored (<= 1 day).
- **Unit:** return on premium (straddle) or on max loss (fly). Portfolio: 2% of equity per trade, $10,000 start.

## 4. Primary tests (one family, Holm, one-sided, block bootstrap: block 5 for 1-day, 10 for 7-day, 3 for monthly)
| # | Question | Statistic |
|---|---|---|
| P1 | Does the MINT-gated 1-day straddle make money? | mean net return on premium > 0 |
| P2 | Is MINT better than a standard model? | daily P&L, MINT-gated minus EWMA-gated > 0 |
| P3 | Does news/intelligence add? | daily P&L, C7+N-gated minus MINT-gated > 0 (common days) |
| P4 | Two-sided limited risk: buy cheap, sell flies when dear | mean net daily P&L (2% risk units) > 0 |
| P5 | Delta-hedged MINT-gated straddle | mean net P&L / premium > 0 |
| P6 | MINT-gated 7-day straddle | mean net return on premium > 0 |
| P7 | Forecast vs price, **move at expiry** | coefficient on log(MINT E|move|/price) in |move|/price, > 0 |
| P8 | Forecast vs price, **path volatility** | realised hourly vol / implied on log(MINT vol/implied), > 0 |
| P9 | BTC index level 2021-25 | gated long variance (RV30^2-DVOL^2)/(2 DVOL), vol points, non-overlapping 30-day windows > 0 |
| P10 | Gold index level 2019-25 | same, 21 sessions, GVZ lagged one day, gold nominated model (EWMA20) > 0 |

**Pass** = Holm p < 0.05, still positive under stress costs, and still positive without the three best trades.
A P7/P8 pass without a P1/P4/P5/P6 pass means "informative, not monetisable". P7 and P8 are kept apart because a
range forecast can be right while the price at expiry goes nowhere.

## 5. Always reported, not gates
Unconditional straddle and fly; EWMA, GARCH, C7+N gates; Sharpe, max drawdown, trades/yr, share of straddles losing
> 50% and > 90% of premium; intraday range vs expiry move; 1-day fair-value table by month.

## 6. Power (before results)
Unhedged 1-day straddle return on premium has sd about 0.75-0.9 (normal theory 0.76). With ~220 days and ~half traded,
SE ~ 8% and the minimum detectable edge (80% power) is ~20% of premium per trade. A realistic edge (0-10%) **cannot** be
confirmed here; P5, P7 and P8 are the more powerful tests. A fail means "not shown", and the route is forward-only collection.
**Stop rule:** no re-specification on these data. Holdout not used.
