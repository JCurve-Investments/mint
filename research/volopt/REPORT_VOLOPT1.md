# VOLOPT-1: can MINT's volatility forecasts make money through options? (22 Dec 2026)

Pre-registration `PREREG_VOLOPT1.md` (commit 6cda0e180, before any P&L). Code `study.py`, `diagnostics.py`. Development data
only; the 2025-07+ option trades were not opened. Paper only. Nothing existing was changed.

## Verdict
**0 of 10 tests pass (Holm 1.00 each). Buying straddles on MINT's forecast loses money, before and after costs.** MINT does forecast
how much Bitcoin moves, but the option price already forecasts it better, so MINT's disagreements with the price are mostly MINT's errors.

## Bitcoin, real option trades, 21 Nov 2024 - 30 Jun 2025
Buys at prices buyers actually paid, sells at prices sellers actually got; Deribit fees, one tick slippage per leg, official settlement.
2% of a $10,000 paper account per trade. Return = on premium (straddles) or on maximum loss (flies).

| 1-day strategy | Trades | Mean return | Won | Account | Sharpe | Max DD |
|---|---|---|---|---|---|---|
| Straddle every day | 188 | -12.3% | 31% | -38.7% | -2.7 | -38.8% |
| MINT-gated (P1) | 66 | -23.0% | 24% | -26.9% | -2.9 | -26.9% |
| EWMA-gated | 58 | -23.2% | 22% | -24.2% | -2.8 | -24.9% |
| GARCH-gated | 70 | -25.0% | 23% | -30.2% | -3.3 | -33.4% |
| MINT + news model gated | 46 | -18.3% | 26% | -16.1% | -1.8 | -16.1% |
| MINT-gated, delta-hedged hourly (P5) | 66 | -26.3% | 14% | -29.5% | -6.8 | -29.5% |
| MINT buy cheap / sell covered fly dear (P4) | 66 + 42 | -12.1% per day | | -37.2% | -4.0 | -37.2% |
| Covered iron fly every day | 163 | -10.7% | 47% | -29.9% | -3.9 | -31.5% |

7-day straddle, MINT-gated (P6): 85 overlapping entries, -34.3%, won 22%; as one trade per week, account -13.7%, Sharpe -1.9.
33 of 221 days (1-day) and 47 of 154 (7-day) had no matching call/put prints and were not traded.
MINT-gated 1-day trades run at about 109 a year; 53% lost more than half the premium, 3% lost more than 90%.
P2 (MINT minus EWMA): p 0.62. P3 (news model minus MINT): p 0.11, and it only loses less by trading less.

## Why
- **The market knows more.** Same-time comparison at 00:00 UTC (diagnostic, n 218): rank correlation with the next 24 h realised
  volatility is 0.75 for the option price, 0.42 MINT, 0.50 news model, 0.31 GARCH, 0.22 EWMA. In a joint regression the option price has
  weight 1.06 [0.94, 1.17], MINT 0.10 [-0.17, 0.36].
- **MINT ignores the weekend.** It called options cheap on 58% of Fri-Sun entries against 21% on Mon-Thu. Weekend options are cheaper
  because weekends are quieter; MINT's forecast barely changes.
- **Range is not expiry.** Price passed the straddle's break-even at some point on 68% of days but finished beyond it on 31%.
  MINT's rank correlation is 0.37 with path volatility, 0.28 with the range, 0.14 with the move at expiry. Hourly delta-hedging,
  which harvests the path instead, also loses.

## Longer history, index level only (not tradeable P&L)
- **BTC DVOL, 51 months 2021-25:** implied 67.8 vs realised 55.5. Long volatility loses 9.3 points a month (CI 6.3-12.6); the gap shrank from
  19 (2021) to about 6 (2023-25). MINT-gated: 10 windows, -0.7 points, p 0.53 (P9).
- **Gold GVZ, 61 windows 2019-25:** implied 17.0 vs realised 15.7; gated +0.1 points, 14 windows, p 0.45, negative without the best 3 (P10).
  **No free historical gold option prices were found, so no gold option trade was simulated.**

## Leads (unregistered, not evidence of profit)
1. **Use the option price as an input to MINT's volatility forecast.** Strongest result here. Daily DVOL (30-day) failed this in V3-VOL;
   the change is the *1-day at-the-money* implied volatility, matched to the horizon. It improves risk sizing, not returns by itself.
2. **Selling limited-risk volatility, with MINT as a stop sign.** At 30 days MINT's gap to DVOL sorts outcomes (slope 0.59, CI 0.18-1.01, p 0.008
   uncorrected; EWMA and GARCH do not). Sellers averaged +11.4 points when MINT was below implied (41 windows), +0.7 when above (10).
   Real-price evidence is weak: weekly covered flies +3.0% of risk per week over 29 weeks, p 0.38; 1-day flies lose.
   This is the known variance premium, with crash risk; wings, spreads and the shrinking premium may consume it.

## Limits
Seven months, one market regime. Prints show executed prices, not depth. Power: only a ~20%-per-trade edge was detectable for P1, but the
point estimate is -23%, and the more powerful tests (P5, P7, P8) are all negative. Delta-hedge uses the index as the perpetual price.
P8 and P5 use hourly steps. MINT's forecast is 8.5 h older than the option entry in P1-P8; the 00:00 comparison above removes that
handicap and the conclusion holds.

## Fit with the hybrid
Adding the MINT-gated straddle to the frozen hybrid over the same period: -7.2% becomes -32.1%, drawdown -21% to -35% (correlation about 0).
Uncorrelated but losing: **do not add.**

## Forward proposal (not started): FWD-VOL
- **BTC:** the 00:07 and 12:07 UTC collectors already save bid, ask and size-free mark for every option; no new collector needed.
  Freeze rules first, then log (a) 1-day implied vol as an input vs range-HAR, QLIKE, verdict after ~120 days; (b) a 30-day covered iron
  fly at real bid/ask, sold only when MINT < implied, against selling always. (b) gives ~12 independent trades a year: several years for a verdict.
- **Gold:** save a daily GLD option chain with bid/ask (free Yahoo endpoint; needs fc.yahoo.com allowed). Collection first, tests later.
