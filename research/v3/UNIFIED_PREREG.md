# MINT R&D Phase 3: unified strategy and comparison-report pre-registration (V3-U), 21 Dec 2026

Written and pushed **before** any Phase 3 result from any thread, and before any unified-strategy simulation was run.
Disclosure of what was already known when writing: all results listed in research/v3/DO_NOT_REPEAT.md and the V2 Phase 2
numbers (research/v2/p2/out/phase2.json, re-run unchanged on 21 Dec to check the environment). Nothing below depends on
which Phase 3 components pass: the rules are mechanical. Research only, paper only, free data only.

## 1. Questions
- Q1. Do MINT's intelligence components (direction, magnitude, volatility, news) add net, risk-adjusted profit **beyond the
  conventional strategy they sit on**, per asset, after costs?
- Q2. Does learning (walk-forward refitting) beat the same model frozen at 2019-12-31, and both beat independent benchmarks?
- Q3. Where does the P&L come from and where is it lost (entries, timing, sizing, exits, missed moves, costs)?
- Q4. How does "Improved MINT" compare with "Current MINT" on the six report metrics, historical vs unseen?

## 2. Definitions fixed now
**Current MINT** has two forms, both reported, never mixed:
- *Live record* (Nov-Dec 2026, unseen by design work): the audited live forecasts (research/intel/AUDIT.md: 319 forecasts,
  54.6% vs always-down 54.3%) and live portfolios A-D (all negative). Only the metrics it supports are filled.
- *Historical proxy*: the Time Machine learning model (research/timemachine/engine.py, EWMA(20) volatility, unchanged) and
  its frozen twin. Its direction call = sign of its score when |score| ≥ engine.TH, else abstain. Its volatility forecast =
  EWMA(20). Its magnitude forecast = normal quantiles from EWMA(20) σ·√h (MINT's live "size = volatility" logic).

**Conventional base (C)**, per asset, the same as V2-P2 "Plain" (fixed before Phase 3): BTC 1-month TSMOM long-flat; gold
MA 50/200 long-flat; size clip(target/EWMA σ, 0, 1), target BTC 40%, gold 12%; no-trade band 0.10; sim.run costs.

**Improved MINT (U3)**, per asset, built mechanically from components that **passed their own pre-registered gates**
(research/v3/INTERFACE.md):
1. Direction overlay d_t ∈ {−1, 0, +1}: from the nominated direction model at its primary horizon h, d = +1 if
   p_up ≥ 0.5 + k, −1 if p_up ≤ 0.5 − k, else 0 (also 0 when abstaining). k is **not tuned**: it is the break-even edge
   k = c_rt / (2·E|r_h|), with c_rt = round-trip cost of sim (2·(fee+slip)) and E|r_h| = σ̂_h·√(2/π) from the sizing σ̂.
   Signal s_t = clip(base_t + d_t, smin, 1), smin = −1 only if the direction model's gate passed for down calls, else 0.
   If no direction model passed: s_t = base_t.
2. Sizing: if a magnitude model passed: size = clip(B_h / |q05_h|, 0, 1) for longs (|q95_h| for shorts),
   B_h = 1.645·target·√(h/ppy) (the 95% one-sided loss of a target-vol position). Else if a volatility model passed:
   size = clip(target / σ̂_vol, 0, 1) with the nominated forecast. Else EWMA as in C.
3. Exposure w_t = s_t · size_t; band 0.10; sim.run execution, costs and funding unchanged.
4. News reader: cannot enter the historical simulation (DO_NOT_REPEAT §F). Its effect is evaluated forward only (§7).
If no component passed for an asset, U3 = C for that asset and Q1 is answered "no MINT component qualified".

**U3-ML (meta-label variant), one per asset, specified fully now.** A different use of MINT intelligence: instead of
forecasting direction (which failed 0/40+ times), predict **whether the conventional base trade will pay**, and stand aside
when not (López de Prado, *Advances in Financial ML*, 2018, ch. 3). Never tested in MINT (closest: N5 news-filtered
momentum, not run; gates study used live forecast features, not this).
- Rows: panel decision days with base_t = 1. Label y = 1 if the executed 21-session return from that day, minus c_rt, > 0.
  A row enters training only once its label is fully known at the refit date (no overlap leakage).
- Features (all point-in-time, all available from the warm-up period so a frozen version exists):
  f1 log(range-HAR σ / EWMA σ) (research/v2/p1/vol.py); f2 scheduled CPI/NFP/FOMC release within the next 5 sessions
  (0/1); f3-f6 shock class of the latest event day in the last 5 sessions (hawkish / dovish / risk-off / growth one-hot,
  research/v2/p1/shock.py; all 0 if none); f7 1-month return / (EWMA σ·√(21/365)); f8 distance below the 52-week high;
  BTC f9 S&P 500 3-month return; gold f9 10y real-yield 3-month change, f10 dollar-index 3-month change.
- Model: logistic regression, L2, C = 1.0, standardised features (training-window means/sd), refit on the first panel
  day of each month, expanding window, minimum 400 labelled rows (before that: take every base trade).
- Rule: take the base trade if p ≥ 0.5, else flat (size as in C). Frozen twin: fit once on rows labelled by 2019-12-31.

## 3. Gates (decided now; Holm across all tests in the gate)
- **U1 (MINT intelligence beyond conventional):** for each of {U3, U3-ML} × {btc, gold} that differs from C: alpha of the
  daily difference (variant − C) regressed on buy-and-hold net returns, annualised; 90% block bootstrap CI (20-day blocks,
  2,000 reps, seed 20261223) lower bound > 0 **and** Holm-adjusted one-sided p < 0.05 across the (up to 4) tests.
- **U2 (risk-adjusted):** the variant's Sharpe > C's Sharpe **and** > exposure-matched hold's; max drawdown no deeper than C's.
- **U3g (learning):** variant learning − its frozen twin, alpha 90% CI > 0. A fail means the frozen version is the candidate.
- A variant is a **holdout candidate** only if U1 and U2 pass. At most one per asset: if both pass, the one with the higher
  U1 lower bound. Costs ×2 reported; a candidate whose U1 point estimate turns negative at ×2 is flagged, not dropped.
- Multiple-testing context: every report shows the deflated Sharpe ratio (Bailey & López de Prado 2014) with the project's
  cumulative configuration count N (≥ 600 from Stages 1-6, gold study, V2, causal pilot; exact count in the report).

## 4. Independent benchmarks (always shown, same simulator)
Buy-and-hold; vol-targeted hold; exposure-matched hold (yardstick, hindsight); MA 50/200; TSMOM 1/3/12m long-flat and
long-short, vol-targeted; TSMOM blend; BTC carry (study.carry_btc, basis version) where applicable; Current MINT TM learner
and frozen twin; C.

## 5. Trade-decision diagnostics (descriptive, no gates, for every strategy above)
Episodes = maximal runs of non-zero held exposure. Per strategy and asset:
- **Costs:** gross, cost, funding, net (%/yr); cost as % of gross; turnover.
- **Entry timing:** net P&L if every change of position is executed 1 and 2 decision days later (delay value).
- **Sizing:** same signs at constant size equal to the strategy's mean |exposure| vs actual sizing (sizing value).
- **Exits:** actual exits vs a fixed 21-session hold from each entry (exit value).
- **Missed opportunities:** days flat when the next 21-session executed move exceeded 1·σ̂√(21/ppy) in the direction the
  strategy is allowed to trade; share of the oracle's gross (same sizing, perfect sign, long-flat) captured.
- **Hit and payoff:** win rate per episode, average win / average loss, worst episode.

## 6. Comparison-report metrics (the table AP asked for), fixed now
Columns: Current MINT (historical proxy; live record where it exists) | Improved MINT | Improvement with 90% CI.
Rows are filled **per asset** and **per sample**: Historical (dev 2020-01..2025-06, labelled "seen") | Holdout (only after
AP's approval, once) | Forward (paper, after freeze).
| Metric | Definition | Improvement |
|---|---|---|
| Directional accuracy | Hit rate of non-abstained calls vs sign of the executed 5-session return (also 1 and 21); with coverage % and the always-up hit rate on the same days | Difference in pp; paired block bootstrap |
| Magnitude accuracy | Mean pinball loss over q05..q95 of the 5-session return; 90%-interval coverage (target 90%) | % reduction in pinball loss |
| Volatility accuracy | QLIKE of the 1-day variance forecast vs squared close-to-close return | QLIKE difference (and %); Diebold-Mariano HAC p |
| Net trading return | CAGR net of fees, slippage, funding | pp/yr; alpha CI of the difference |
| Risk-adjusted return | Sharpe (daily, annualised); also Sortino and deflated Sharpe | Difference |
| Maximum drawdown | Deepest peak-to-trough of net equity | pp |
"Improved MINT" for each forecasting row = the nominated component model if it passed, else the best baseline it was
compared against (stated). If a component did not pass, its row says so; no number is claimed as an improvement.

## 7. Unseen evidence
- **Holdout:** after all components and U3/U3-ML are frozen and pushed (hash recorded), ask AP once. If approved: one run
  of every strategy in §4 plus candidates, on 2025-07-01..latest, metrics as §6. No change after seeing it.
- **Forward:** candidates and the news reader are proposed as forward paper portfolios / shadow logs (each needs AP approval);
  reader forward test: decisions with vs without the reader's novelty/mechanism filter on live events after its freeze date,
  pre-registered separately before the first forward event is scored.

## 8. Failure modes guarded
Leakage: sim.Data clock; labels only after known; holdout raises. Selection: components chosen by their own gates, not by
P&L here; one U3 and one U3-ML per asset. Hindsight: no LLM features on pre-cut-off headlines. Exposure illusions: alpha vs
buy-and-hold, exposure-matched hold. Regime: results by year.
