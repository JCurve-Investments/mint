# MINT Stage 4: volatility-based risk management as a complementary overlay (backtest only, 2026-12-18, timeboxed)

**Question.** Does scaling exposure by forecast volatility (VT), or cutting it around scheduled events (EV), improve risk-adjusted results?
The overlay is tested on top of a passive position (buy-and-hold, BH) and on top of a directional position: 30-day time-series momentum (TSMOM),
a simple stand-in for "any directional strategy". The overlay never chooses direction.

**Fair benchmark.** Each overlay is compared with the **same position held at a constant exposure equal to the overlay's average exposure**.
This separates genuine risk timing from simply holding less.

**Protocol.**
- **Two independent datasets:**
  - (H) Kraken hourly, 2024-01 to 2026-12 (BTC perp, gold spot index). Train to 2025-06, validation to 2026-03, test 2026-04 onward.
  - (D) Yahoo daily, BTC 2014 onward and COMEX gold 2000 onward. Train to 2018, validation 2019-2021, test 2022 onward.
- **Volatility target:** w = min(1, target / forecast vol), so there is no leverage.
  - The forecast is EWMA vol. Its half-life is chosen on train.
  - The target is the median train vol.
  - Position size is adjusted only when the target changes by more than 0.10.
- **Gate:** an overlay must beat its exposure-matched benchmark on validation before its test result counts.
- **Costs:** 0.09% per unit of exposure traded. Perp funding is charged on H, using real hourly rates where known and 5.3% a year otherwise.
- **Market backdrop:** both tests contain falling markets.
  - BTC fell from 68k (April 2026) to 44k (now).
  - Gold fell from 4,683 to 3,643 in the H test.

## Results (test period; Sharpe / max drawdown, overlay vs exposure-matched benchmark)
| Dataset | Position | Validation gate | Test: overlay | Test: matched | Verdict |
|---|---|---|---|---|---|
| H BTC | BH + VT | fail (-1.39 vs -1.27) | -1.07 / 48% | -1.14 / 52% | not eligible |
| H Gold | BH + VT | pass (3.08 vs 1.59) | -2.52 / 26% | -1.77 / 23% | **worse** |
| H BTC | TSMOM + VT | fail | 3.46 / 14% | 3.16 / 18% | not eligible |
| H Gold | TSMOM + VT | pass (0.97 vs 0.49) | 0.54 / 12% | 0.29 / 13% | better |
| D BTC | BH + VT | tie (1.51 vs 1.51) | 0.24 / 67% | 0.24 / 67% | no effect |
| D Gold | BH + VT | pass (0.84 vs 0.80) | 0.97 / 23% | 0.82 / 28% | better |
| D BTC | TSMOM + VT | pass (1.52 vs 1.30) | 0.69 / 58% | 0.66 / 59% | marginally better |
| D Gold | TSMOM + VT | pass (-0.48 vs -0.74) | 0.19 / 29% | 0.21 / 26% | marginally worse |
| H (all) | any + EV | fail everywhere | | | **rejected: costs 24-45% a year** |

## Findings
1. **Volatility targeting: modest and inconsistent.**
   - Of the 5 cases that passed validation, 3 improved on test, but only 2 by a meaningful margin (D Gold BH: Sharpe +0.15 and drawdown 5 points lower; H Gold TSMOM: Sharpe +0.25). One was clearly worse (H Gold BH).
   - Sharpe differences of 0.1-0.3 over 1-5 years are **not statistically significant**.
   - It is cheap at a daily rebalance (0.15% a year on gold) and tends to trim drawdowns. **It is a sensible standard risk module, not a source of profit.**
2. **Event de-risking by trading is not viable.** Cutting and restoring exposure around 08:30 every weekday costs about 24% a year at 0.18% round trip.
   The cost-free version is a **rule**: do not open new positions in the 30 minutes before a scheduled release or FOMC decision. This costs nothing and avoids the largest, most random moves (Stage 3: 1.5-2.2 times normal size).
3. **The directional example (TSMOM) has no reliable edge.**
   - Hourly BTC TSMOM made a Sharpe of 3.2 in the 2026 test (short in a falling market), but -0.29 on validation.
   - Daily gold TSMOM was -0.74 on validation.
   - This matches Stage 1: trend signals are regime-dependent.

## Limits
- **Short history and correlated results.** Only one validation and one test period per dataset. Overlapping parameters make the results correlated.
- **Funding before December 2025 is assumed**, not measured.
- **Yahoo data:** daily, spot and futures-like, so there is no funding and no perp microstructure.
- **No leverage**, so volatility targeting can only reduce exposure, never raise it. Results with leverage would differ.

## Sources of genuine consensus forecasts (desk research, not yet tested)
Vendor sites are blocked from this session, so prices and coverage come from search snippets and are **unverified**.

| Source | Consensus? | History | Cost | Note |
|---|---|---|---|---|
| Financial Modeling Prep economic calendar | `estimate` field described as consensus | requests from 2020 work; fill rate unverified | $29-69 / month | **best affordable first test** (one month) |
| EODHD economic events | `estimate` field "if available" | from 2019 | ~$100 / month | runner-up |
| Trading Economics | `Forecast` = consensus (`TEForecast` = their model) | unverified | ~$150-200+ / month | too expensive for a first test |
| Econoday | economist-panel median | from 2001 | sales quote | gold standard, likely unaffordable |
| Kalshi / Polymarket | **market-implied** expectations (CPI, payrolls, Fed) | roughly 2021/22 onward (unverified) | free public API | **best free option**; hosts must be added to the allowlist |
| Fed funds futures | market-implied FOMC surprise | long | free | daily data only on Yahoo |
| Atlanta Fed GDPNow | model nowcast vintages | from 2011 | free | GDP only |

**Before any backtest:** check the vendor's historical `estimate` field against a handful of known consensus values, and measure how often it is filled in.

## Recommended next direction (evidence-based)
1. **A cheap, timeboxed genuine-surprise test.** This is the only untested hypothesis with a plausible mechanism.
   - **Free first:** Kalshi/Polymarket expectations for CPI, payrolls and FOMC. One month of FMP data only if the free test shows promise.
   - **Pre-registered question:** does the sign of the surprise predict the 15-minute to 24-hour move **after the first 5 minutes**, net of costs, on held-out years?
   - **Expectations are low.** In Stage 3 the market's own first-minutes reaction (which already contains the surprise) did not predict later moves. A 5-minute GitHub Actions cadence cannot trade the first seconds, where most of the surprise is priced.
2. **Adopt a standard risk module for any future directional strategy:**
   - daily volatility targeting
   - a zero-cost rule: no new positions in the 30 minutes before scheduled releases or FOMC decisions

   Small, cheap benefit; a candidate for a later read-only challenger, not a change to the frozen trial.
3. **Stop developing short-horizon direction from MINT's text pipeline.**
   - Stages 1-3 found no directional skill in MINT's forecasts at any horizon or latency.
   - MINT's demonstrated value is **event-risk awareness**: magnitude is predictable, direction is not.
