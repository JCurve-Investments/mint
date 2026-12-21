# Intelligence V2, Phase 1 pre-registration (V2-P1), written 21 Dec 2026 before any outcome below was computed

Research only, paper only, free data only. Nothing here touches the live system, the original engine, the frozen trial,
any portfolio or the BTC forward rules. The holdout (2025-07-01 onward) stays locked: no row dated on or after it is
loaded or scored. Three tracks are tested **separately**, each with its own Holm family. Every configuration tried is
listed here; anything not listed is exploratory and cannot pass.

Before writing this I looked only at data availability (event counts per year in the Jarociński–Karadi FOMC file,
column names, store coverage). No returns, hit rates or losses were computed for anything below.

## 0. Inputs and clocks
- Prices: gold `y_gold_fut_lh` (GC=F, New York trading date, repaired store), dollar `y_dxy_lh`, real yield `f_dfii10_lh`,
  BTC `y_btc` (UTC day). To be added before the tests run (Phase 1 ingestion, each with an `available_at` rule and a
  leakage test): S&P 500 index daily from 2000 (Yahoo ^GSPC), 2-year Treasury yield (FRED DGS2), CPI and payrolls release
  dates 2000–2025 (ALFRED vintage dates of CPIAUCSL and PAYEMS: the first vintage date is the release date), Deribit DVOL,
  Binance funding and open interest (bulk files), GPR daily index.
- Events (E): scheduled FOMC decisions (Jarociński–Karadi file, the 3 Mar 2020 emergency cut excluded), CPI releases and
  employment-report releases, 2000-08-30 .. 2025-06-30. Expected about 190 FOMC + 300 CPI + 300 payroll days. When two
  events share a day, the day counts once and its class comes from the day's moves.
- Event day D. All event-day moves are close-to-close on D (gold, dollar: New York close; S&P: New York close; yields:
  FRED value for D). **Entry: the close of the first session after D** (never the close of D itself, so the class is
  known before the entry price). Exits 1 and 5 sessions after entry; **5 sessions is primary**.
- Costs: 0.18% per round trip (as in the pilot). BTC events: BTC close at 00:00 UTC D+2 entry (first full UTC day after D).

## 1. Shock classification (fixed now, no fitting)
Class from the signs of the event-day change in the 2-year yield (Δy2) and the S&P 500 return (r_spx):
| Class | Δy2 | r_spx | Economic reading |
|---|---|---|---|
| Hawkish / inflation | up | down | Higher rates hurting assets |
| Growth | up | up | Stronger economy |
| Dovish | down | up | Easier policy |
| Risk-off | down | down | Growth scare, flight to safety |
Days with |Δy2| < 1 bp or |r_spx| < 0.10% are "unclassified" and get no signal (abstain).

Mechanism priors (signs fixed now, from the literature on gold and Bitcoin drivers):
- **Gold** falls with real yields and the dollar, rises in flight to safety: Hawkish −, Growth −, Dovish +, Risk-off +.
- **BTC** follows liquidity and risk appetite: Hawkish −, Growth +, Dovish +, Risk-off −.

## 2. Track D (direction) — family D, Holm across all D tests
| # | Hypothesis | Rule | Assets |
|---|---|---|---|
| D1 | Shock class predicts the post-event drift with the prior signs | position = prior sign of the class; abstain if unclassified | gold, BTC |
| D2 | Asset-specific mechanism: the event-day move in the asset's own drivers predicts its drift | gold: sign = −sign(Δ real yield) if it agrees with −sign(Δ dollar), else abstain. BTC: sign = sign(r_spx) if it agrees with −sign(Δ dollar), else abstain | gold, BTC |
| D3 | Cross-market information adds to the asset's own reaction | logistic on [own event-day return/σ20, class dummies or D2 drivers], vs logistic on own return only; C = 0.1, scaled on training data; train 2000-08..2012-12, test 2013-01..2025-06 | gold, BTC (BTC train 2015..2019, test 2020..2025-06) |
| D4 | Event type matters: D1 separately for FOMC, CPI, payrolls | as D1, per event type | gold |
That is 2 + 2 + 2 + 3 = **9 tests**.

**Gate for D1, D2, D4** (rules have no fitted parameters, so they are scored on every event):
- Mean net return per trade > 0 with block-bootstrap (events in calendar order, block 10) one-sided p < 0.05 after Holm;
- AND positive mean net return in **both** halves (2000-08..2012-12 and 2013-01..2025-06; BTC 2015..2019 and 2020..2025-06);
- AND hit rate above the drift benchmark (share of 5-session gold/BTC moves that were up, over the same events).
**Gate for D3**: test-period Brier score of the cross-market model below the own-reaction model, paired bootstrap one-sided
p < 0.05 after Holm, and below the unconditional base rate.

**The pilot's gold 5-session lead** (FOMC policy/information split, 61.1%): already re-tested in
`research/causal_pilot` (branch claude/project-thread-kbd9og) — failed 2008–2014. It is archived as "not confirmed" and is
**not** re-tuned. It stays eligible only for a forward check on new FOMC events (from 2026-01) at fixed settings, reported
without a gate until 30 new events exist.

## 3. Track M (magnitude) — family M, Holm across all M tests
Target: |5-session return after entry| divided by the HAR volatility forecast at entry (Track V baseline), so it measures
size beyond what volatility already says.
| # | Hypothesis | Model | Assets |
|---|---|---|---|
| M1 | Shock class predicts post-event size | mean of the scaled target per class from prior events only (≥ 15), else the all-event mean | gold, BTC |
| M2 | Event-day surprise size predicts post-event size | expanding OLS of the scaled target on |own event-day return|/σ20 and |Δy2| | gold, BTC |
**4 tests.** Metric: mean absolute error of the predicted |move| vs the volatility-only forecast (scaled target = its
prior-event mean), on events from 2013-01 (BTC from 2020-01). Gate: lower error, paired bootstrap one-sided p < 0.05 after
Holm.

## 4. Track V (volatility) — family V, Holm across all V tests
Baseline: HAR on daily absolute returns, as in Stage 6 H5 (expanding OLS refit daily; QLIKE loss; first forecast after
250 days). Development data only, scored 2013-01..2025-06 for gold and 2020-01..2025-06 for BTC.
| # | Added term | Assets |
|---|---|---|
| V1 | Scheduled event day (FOMC, CPI, payrolls; known in advance) | gold, BTC |
| V2 | Range-based volatility (Parkinson high–low) in place of absolute returns | gold, BTC |
| V3 | Deribit DVOL (from 2021-03-24), previous day's close | BTC |
| V4 | Funding rate level and 7-day change (Binance, from 2020-01) | BTC |
| V5 | GPR daily index, abnormal level | gold |
| V6 | GDELT attention (Stage 6 H6; runs when GDELT data arrives) | gold, BTC |
**10 tests.** Gate: QLIKE lower than the baseline, Diebold–Mariano-type paired test (block bootstrap, block 20) one-sided
p < 0.05 after Holm. Calibration (slope of realised on forecast variance between 0.8 and 1.2) reported for every model.
Terms that pass are combined only in Phase 2, where the combination is tested again.

## 5. What a result means
- A pass is a lead for the Phase 2 Time Machine test, not a strategy.
- A fail is reported plainly; the track continues with the next pre-registered idea, it is not abandoned.
- No threshold, sign, horizon, class boundary or event list above may change after outcomes are seen. A change needs a new
  pre-registration with a new name, and the old result stays in the record.
