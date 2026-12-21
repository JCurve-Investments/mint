# HYB-D results: quant, positioning and risk components (21 Dec 2026)

Pre-registration: `PREREG_HYB_D.md`, commit 9b9c9e5ed (pushed before any statistic). Code: `fetch_binance.py`,
`qcommon.py`, `daily.py` (H1, H3, H6), `intraday.py` (H2, H4), `summarise.py` (Holm). Numbers: `out/daily_results.json`,
`out/intraday_results.json`, `out/verdicts.json`.

**All results are historical** (2020-01 .. 2025-06, a period the project has already seen). Holdout not touched: every
loader stops at 2025-06-30. Paper only, free data only (Binance Vision, CFTC, Yahoo, store series). No LLM output.
Log-DVOL not repeated (V3-VOL).

## Verdicts (Holm within asset, learning model = primary; frozen twins reported alongside)
| Asset | Test | What | Raw p | Holm p | Secondary | Verdict |
|---|---|---|---|---|---|---|
| BTC | H1 | crowding (funding, OI, long/short ratio) -> crash prob 10d | 0.67 | 1.00 | Brier worse | FAIL |
| BTC | H2-4h | taker-flow imbalance, next 4 h | 0.10 | 0.84 | ok | FAIL |
| BTC | H2-8h | same, 8 h | 0.87 | 1.00 | ok | FAIL |
| BTC | H2-12h | same, 12 h | 0.95 | 1.00 | ok | FAIL |
| BTC | H2d | same, daily clock | 0.74 | 1.00 | ok | FAIL |
| BTC | H3 | announcement-day premium (2014-09 .. 2025-06) | 0.36 | 1.00 | dev diff > 0 | FAIL |
| BTC | H4 | release-hour variance, type multipliers (2020-2023) | 0.12 | 0.85 | placebo ok | FAIL |
| BTC | H6 | regime-conditioned sizing | 0.77 | 1.00 | Sharpe lower | FAIL |
| Gold | H1 | COT managed-money crowding -> crash prob 10d | 0.49 | 0.98 | Brier worse | FAIL |
| Gold | H3 | announcement-day premium (2000-08 .. 2025-06) | 0.21 | 0.63 | dev diff > 0 | FAIL |
| Gold | H6 | regime-conditioned sizing | 0.92 | 0.98 | Sharpe lower | FAIL |

**0 of 11 pre-registered tests pass.** Configurations: 11 primary tests, 11 frozen twins, plus report-only lines
(H4 PAXG, H1 sizing overlays, H3 by release type and pre-event placebo, H4 2024-25 seen sample, H4 descriptive). Nothing
was tuned after results.

## What each test found
**H1 crash probability.** Crash base rates (eval): BTC 13.2% (2021-08 .. 2025-06), gold 5.7%. Crowding adds nothing over
"volatility + 21-day return": log-loss gain BTC -0.0035 (90% CI -0.026, +0.012), gold +0.0001 (-0.003, +0.002); Brier
slightly worse both. Both models are also worse than in-sample climatology (Brier 0.120 vs 0.115 BTC), so even the vol
baseline is poorly calibrated for 10-day crashes. Report-only sizing overlay (`crash_mult`) on the quant-only base:
BTC Sharpe 1.28 -> 1.33, max drawdown -42.4% -> -37.9%, excess +0.9%/yr (CI -0.3, +2.2, p 0.11); gold no change.
That is a **lead for the drawdown track, not a pass**; the overlay is mostly the vol term, not crowding.

**H2 taker flow (BTC).** Flow imbalance does not improve the probability over the past-return baseline at any horizon
(best: 4 h, +0.0003 log-loss, p 0.10). Observation, **not pre-registered**: the past-return baseline itself hits 54.7% at
4 h on 12,006 calls (+4.8 pp over a same-mix caller); it shrinks to +2.6 pp at 8 h and +1.4 pp at 12 h and daily, and
nets only +7 bp per trade at 4 h after 0.18% costs. Likely short-horizon reversal/microstructure on Binance spot; Stage 1
(Kraken 2022-26, 6-24 h) found no such skill. Would need its own pre-registration and forward test before any use.

**H3 announcement-day premium.** BTC: event days +27 bp vs +20 bp other days (diff +7 bp, p 0.36); positive in 2020-25
(+52 bp, p 0.02) but negative before 2020 (-40 bp). Gold: +3.4 bp (p 0.21) over 25 years; CPI days alone +9.9 bp
(p 0.06, not corrected). Placebo (day before the event) negative for both. No reliable premium; the BTC 2020-25 number is
one sub-period.

**H4 release-hour variance.** Releases clearly raise variance: release-hour RV is 1.9x the seasonal baseline vs 0.65x on
placebo days (BTC, p < 0.001; PAXG 1.8x vs 0.7x). The pre-registered test was narrower: whether **type-specific**
multipliers beat a single release multiplier; they do not (QLIKE gain +0.17, p 0.12; 2024-25 seen sample -0.01).
Median ratio by type 2020-23: CPI 1.9x, NFP 1.2x, FOMC 3.6x (2024-25: 2.8x / 2.2x / 2.9x).
Decay profile (5-min bins, ratio to seasonal): BTC CPI 16x in the first 5 min, ~2x until +30 min, ~1x after +35 min;
NFP 3x, back to normal by +15 min; FOMC 33x at the statement, still 2-6x through the press conference and about 2x at +90 min (below 1.5x only after
about 3.5 h). PAXG similar but smaller (CPI 11x, FOMC 4x). **Use for the risk layer:** keep the existing "no new entries 30 min
before" rule and add an after-release wait of about 35 min (CPI), 15 min (NFP) and at least 90 min (FOMC), and `event_mult_1h` for any
intraday stop sizing. This is a description, not a passed test.

**H6 regime sizing.** Worse than the plain base on both assets: BTC -3.1%/yr (CI -10.0, +3.7), Sharpe 1.20 vs 1.28 (lower
drawdown -37% vs -42% but less return); gold -1.7%/yr, Sharpe 0.54 vs 0.72. Gold frozen twin = base exactly (the gold MA
strategy's pooled Sharpe before 2020 was <= 0, so the rule leaves size at 1). Note the regime cut-offs are expanding
terciles, so gold spent 53% of 2020-25 in "volatile" (calmer 2014-19 history).

## Learning vs frozen
Frozen twins are no better: H1 BTC frozen log-loss -0.001 (badly calibrated after the 2020-22 crash-heavy fit), H2 frozen
fails at all horizons, H4 frozen +0.14 (p 0.31), H6 frozen BTC -0.7%/yr.

## Files for the hybrid combiner (`out/`, INTERFACE.md clock, one row per decision day and model)
| File | Models | Columns |
|---|---|---|
| `h1_crash_{btc,gold}.csv` | H1_crowd, H1_base, + `_frozen`; H1_features | `p_crash_10d`; raw features; `y_realised_crash_10d_NOT_A_FEATURE` (outcome, for scoring only) |
| `h2_flow_btc.csv` | H2_flow, H2_base, + `_frozen`; H2_features | `p_up_1` (daily clock), `flow_imb_z_{4,8,12,24}h`, `flow_imb_24h` |
| `h2_flow_btc_intraday.csv.gz` | per decision time | `p_up_flow`, `p_up_base` (+ frozen) for 4/8/12 h grids |
| `h3_event_{btc,gold}.csv` | H3_premium, + `_frozen` | `event_day`, `event_premium`, `p_up_1` |
| `h4_eventvar_{btc,gold}.csv` | H4_eventvar, + `_frozen` | `event_mult_1h`, `event_mult` (gold from PAXG, 2020-09 on) |
| `h6_regime_{btc,gold}.csv` | H6_regime, H6_base, + `_frozen` | `regime`, `size_mult`, `exposure` |
Gold H1/H3 files use the long GC=F history (from 2000); dates match the `gold` panel on the overlap.
By HYB-1 rules every file is a candidate; the combiner should find near-zero weight for all of them.
