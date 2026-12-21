# FG-1 pre-registration: market-wide crypto order flow for BTC, regional gold premiums for gold, cross-venue funding

Written 21 Dec 2026 before any outcome (future return) was computed. Data downloaded so far was only checked for
coverage (first date, row counts). Thread: "Test crypto order flow and gold premiums" (AP request of 21 Dec 13:46 UTC,
which pasted ChatGPT's independent findings). Branch `claude/project-thread-wxv1nr`. Paper only, free data only,
holdout (>= 2025-07-01) never loaded: every loader stops at 2025-06-30 and asserts it.

## 0. Why these tests and not others (Phase A reconciliation, short)
| ChatGPT item | Closest MINT record | Decision |
|---|---|---|
| A. Expiry-calendar pressure | HYB-2 options 0/4; BRK-1 calendar 0/6 | Not repeated (no new variable) |
| B. Single-market taker flow, 4h | HYB-D H2 0/4 (4/8/12h/daily, Binance spot) | Not repeated; reproduced only as comparator M1 |
| C. Opportunity ceiling | DIR-1/LAT-1 (moves exist, sign does not) | Accepted; no test |
| 4. Multi-market / multi-currency order flow, breadth, dispersion, relative strength | Never tested (DIR-2 breadth was multi-market *trend* on other assets, not crypto flow) | **Tested: T1-T5** |
| 5. WGC China/India premiums | Never tested | **Tested: G1-G6** (needs AP's WGC file) |
| Cross-exchange funding | CARRY-2 single venue (Binance) | **Tested: X1** (Binance vs Deribit; Bybit/Kraken history not free/reachable) |
| Maker fills | CARRY-2 K4 passed (+1.4%/yr) | Not repeated |
| Options VRP, HFT | Deribit trades only from 2024-11; 40-min latency | Not tested (infrastructure cannot capture) |

Named reason the closest failure (H2) failed and what changes: H2 used one venue/pair and horizons <= 1 day, where
flow is mostly transitory (reversal; Makarov-Schoar 2020 find negative next-day BTC flow effect). FG-1 changes the
information set (all BTC fiat/stable pairs, the perp, and ~50 other coins' flow, breadth, dispersion, relative strength),
the horizon (7 days, where the paper reports the "permanent" component), and orthogonalises flow to past returns.

## 1. Paper being checked
Anastasopoulos, Gradojevic, Liu, Maynard, Tsiakas, "Order flow and cryptocurrency returns", J. Financial Markets 2026
(doi 10.1016/j.finmar.2026.101047; working paper EFMA 2025). Read in full (EFMA PDF). Facts that matter:
- 82 coins, 2018-01..2022-06, CryptoCompare signed volume in 11 currencies (G10 + KRW), CMC prices; balanced panel of
  coins with market cap > $1m **on the last day of the sample** and non-zero volume throughout (survivorship/look-ahead
  selection), stablecoins removed, weekends and US holidays dropped from the daily sample.
- Order flow OF = log(buy volume / sell volume), divided by its 30-day std; "world" OF aggregates the 11 currencies.
- Claims are **cross-sectional** (quintile sorts across coins). Weekly world-OF long-short 1.61%/wk, t = 2.13, Sharpe 1.68.
  Daily needs orthogonalising to lagged returns (reversal). ML (boosted trees) OOS R2 0.66%, Sharpe up to 3.6 (daily).
- No Bitcoin time-series result. The BTC-only study it cites finds next-day flow predicts reversal, next-week n.s.
Our data differ: Binance only (all BTC fiat/stable pairs + USD-M perp) plus Kraken Futures aggressor differential
(PF_XBTUSD, 2022-03 on). This is multi-currency, not global order flow; stated in every result.

## 2. Data (free, PIT)
- Binance Vision 1d klines (taker_buy_base/quote) for every USDT spot pair incl. delisted (545 non-empty), 26 BTC
  fiat/stable pairs (EUR GBP TRY BRL RUB AUD UAH ZAR NGN PLN JPY ARS MXN RON BIDR IDRT BKRW USDT BUSD USDC TUSD FDUSD DAI
  PAX USDP), USD-M perp BTCUSDT. Bar t closes 00:00 UTC of t+1; a feature for day t uses bars <= t only.
- Excluded from the alt universe: stablecoin and fiat bases, leveraged tokens (UP/DOWN/BULL/BEAR), BTCST, BTC itself.
- Universe (point in time): at each date, the 50 USDT pairs with the highest trailing 30-day quote volume among pairs
  with >= 60 days of history. No end-of-sample selection.
- Deribit BTC-PERPETUAL funding (hourly, www.deribit.com public API); Binance BTCUSDT funding (Binance Vision).
- Gold: WGC "gold premiums" file (China daily from 2003, India from 2012, 5-day rolling averages, USD/oz); GC=F (Yahoo,
  repo `y_gold_fut_lh` series) as the tradeable reference.

## 3. BTC track (family B, Holm over 5 primary tests)
Samples: fit/discovery 2020-01-01..2022-12-31; evaluation 2023-01-01..2025-06-30 (seen by the project for other ideas,
never for these features; it is after the paper's sample, so out-of-sample for the paper). All results labelled historical.

Features at day t (all standardised with trailing windows only):
- `of_btcusdt`: log(buy/sell) of BTCUSDT spot, 7-day sum of buy and sell, / trailing 90-day std of the daily series (M1 only).
- `of_world`: same, buys and sells (BTC units) summed over all BTC pairs alive at t plus the perp.
- `of_local`: same over fiat pairs only (no USDT/stable quote, no perp).
- `of_alt`: quote-volume-weighted log(buy/sell) of the 50-coin universe, 7 days.
- `breadth`: share of the universe above its own 20-day mean; `disp`: cross-sectional std of 7-day returns;
  `rs`: BTC 7-day return minus universe median 7-day return.
- Price-only base M0: BTC returns over 1, 7, 30 days, 30-day realised vol, TSMOM sign (30-day return > 0).
- Every flow feature is also orthogonalised to the same window's BTC return (OLS on the fit window), as the paper does.
Target: BTC log return close t -> close t+7 (BTCUSDT spot). Daily decisions, so targets overlap: all inference uses a
moving-block bootstrap (block 21 days, 5,000 draws, seed 7).

Models (ridge, alpha 1.0 on standardised inputs; refit at each quarter start using rows whose target ended before the
refit date; expanding window from 2020-01): M0 base; M1 = M0 + of_btcusdt (comparator, H2 replication);
M2 = M0 + of_world + of_local; M3 = M0 + of_alt + breadth + disp + rs; M4 = M0 + all of M2 and M3;
M4G = gradient boosting on the M4 inputs (sklearn GradientBoostingRegressor n_estimators 200, max_depth 2,
learning_rate 0.05, subsample 0.7, random_state 0). Nothing is tuned.

Primary tests (one-sided, H1: improvement), Holm over T1-T5:
- **T1 paper reproduction (cross-section)**: weekly (Sat 00:00 .. Fri 24:00 UTC), coins = PIT top-50 plus BTC; weekly
  OF_i standardised by its trailing 26-week std and orthogonalised cross-sectionally to the same week's return; statistic =
  mean Spearman IC with next week's return over the evaluation weeks, t-test (weeks independent). Report-only: quintile
  long-short and top-quintile long-only returns before/after 0.20% per side, and the same on 2020-2022.
- **T2-T5**: out-of-sample correlation of the 7-day forecast with the realised return, minus that of M0, for M2, M3, M4,
  M4G. Statistic: corr(Mk) - corr(M0) on the evaluation period, bootstrap p.
Pass (each Mk) = Holm p < 0.05 **and** the trading gate below. A model can only be nominated if it passes both.

Trading gate (same opportunity set, skipped trades counted): base = BTC 1-month TSMOM long-flat (MINT's surviving
direction component), daily rebalanced, 0.18% round-trip cost on turnover. Overlay_k exposure = 0.5 x TSMOM +
0.5 x 1[forecast_k > 0]. Gate: net return of Overlay_k minus Overlay_M0 > 0 with bootstrap p < 0.10 and max drawdown not
worse by more than 5 points. Also reported: Overlay_k vs TSMOM alone, hit rate on TSMOM-long days, losses avoided vs
gains missed, alpha regressed on TSMOM and BTC returns (Numerai-style "unique information"), 1-day execution delay
sensitivity, horizon 1 day (Makarov-Schoar check).

Power stated in advance: ~912 evaluation days with 7-day overlapping targets is ~130 independent observations; with
5 Holm tests the smallest correlation gain detectable at 80% power is about 0.25. A fail therefore means "no large
effect", not "no effect". Kraken Futures aggressor differential (2022-03 on) is report-only (too short for the fit window).

## 4. Gold track (family G, Holm over 6), pending AP's WGC file
Availability: a premium dated d is used only from the first GC=F close on or after d + 7 calendar days (weekly
publication plus slack); report-only sensitivity at d + 14. India: WGC revised the whole history with a new method in
Jan 2025, so India results are flagged "revised series, not as-published" and are secondary in interpretation.
Feature scaling: premium / gold price (bp); `lvl` = z-score vs trailing 52 weeks; `chg` = 4-week change in bp.
Weekly decisions (Friday GC=F close), target = GC=F log return over the next 4 weeks (and 1 week, report only).
Base: gold MA 50/200 regime + 1/3/12-month returns. Information statistic = partial correlation of the feature with the
target after regressing both on the base (Numerai-style unique information), bootstrap (block 8 weeks).
Signs are estimated on discovery and then fixed: China discovery 2003-07..2014-12, evaluation 2015-01..2025-06;
India discovery 2012-01..2018-12, evaluation 2019-01..2025-06.
- G1 China lvl -> 4w; G2 China chg -> 4w; G3 India lvl -> 4w; G4 India chg -> 4w.
- G5 risk: |China lvl| + |India lvl| (whichever exist) -> next-4-week realised vol, partial correlation after the
  trailing 20-day EWMA vol.
- G6 trading: base = MA 50/200 long-flat on GC=F, 0.05% round trip. Overlay exposure = base x (1 + 0.5 x s), s = sign of the
  discovery-fixed composite of G1-G4 forecasts available at t, capped to [0, 1.5]; vs base, net, bootstrap.
Pass = Holm p < 0.05; G6 additionally needs drawdown no worse by 5 points.

## 5. Cross-venue funding (family X, single test)
- X1: delta-neutral, long the perp on the venue with lower trailing 24h funding and short on the other (Binance USD-M
  BTCUSDT vs Deribit BTC-PERPETUAL), entered only when the trailing 7-day annualised spread exceeds 10%/yr, exit when below
  2%/yr; costs 0.10% per leg per entry and exit (taker 0.05% + slippage), collateral split 50/50, unencumbered cash earns 0.
  Evaluation 2023-01..2025-06 (2020-2022 reported). Pass = net annualised return on capital > T-bill (3-month, FRED/ALFRED
  DTB3) with bootstrap p < 0.05. Reported: worst 1-day spread move vs a 10x-leverage liquidation buffer, time in trade.

## 6. What happens after
Survivors (if any) go to Phase D: added to the frozen HYB-1 engine as a separate challenger on ll06yn with no change to
any live forward test, then forward paper only. No holdout use without AP's approval. Results file:
`research/flowgold/out/fg1_results.json`, report `REPORT_FG1.md`.
