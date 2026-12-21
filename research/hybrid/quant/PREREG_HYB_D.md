# HYB-D pre-registration: quant, positioning and risk components (frozen 21 Dec 2026, before any result)

Workstream D of HYB-1 (research/hybrid/PLAN_3DAY.md). Assembly and hybrid gates are fixed in research/hybrid/PREREG_HYB1.md;
this file fixes the five component tests and their deliverables. Pushed before any test statistic is computed. Any change
after this commit is a dated amendment, made before the affected result, and listed in the report.

Paper only. Free data only. No row dated 2025-07-01 or later is loaded (holdout locked; every loader cuts at 2025-06-30,
`sim.Data` raises). No LLM output. All results on 2020-01 .. 2025-06 are **historical** (the project has seen this period);
only the holdout (once, with AP's approval) and forward paper are unseen. Log-DVOL is **not** re-tested (V3-VOL, fail).

## 0. Common rules
- **Clock:** research/v3/INTERFACE.md (panel day at 00:00 UTC, `sim.Data`; BTC fills at the 00:00 price, gold at the
  next close). Intraday tests (H2, H4) use Binance Vision spot 1-minute klines (`fetch_binance.py`): BTCUSDT 2019-01 ..
  2025-06, PAXGUSDT 2020-08 .. 2025-06. A minute bar is known at its open time + 1 min.
- **Evaluation window:** 2020-01-01 .. 2025-06-30 unless a test says otherwise; earlier data is training only.
- **Walk-forward:** learning models refit at the first panel day of each month (H6: each quarter) on rows whose outcome
  is fully known at that moment. **Frozen twin** (`<model>_frozen`): fitted once on outcomes known by 2019-12-31; where a
  series starts later, on the first two years of that series, and the frozen twin is then scored only after that window.
- **Bootstrap:** moving-block bootstrap, block 21 decision days (H2 intraday: block = 1 day of decisions), 2000 draws,
  seed 20261221, one-sided p for "improvement <= 0" (`research/v2/p1/common.py: block_boot_p`).
- **Multiple testing:** Holm within each asset over that asset's primary tests (BTC 8, gold 3; listed in section 6).
  Pass = Holm p < 0.05 **and** the stated secondary condition. Every configuration tried is counted in the report.
- **Costs** for any P&L line: `sim.run` (fee 0.05% + slippage 0.03%/0.07% per side + volatility slippage + funding).
  Intraday H2 P&L: 0.18% round trip.
- **Logistic models:** L2-penalised logistic (`common.logistic_fit`, C = 1.0) on features standardised with the training
  window's mean and s.d. only. No tuning of C, lookbacks or thresholds beyond what is written here.

## 1. H1: crowding -> crash probability (both assets)
Closest failure: DIR-1 "funding + OI crowding" for daily **direction** (Holm 1.00). Named change: the target is the
**left tail** (probability of a crash within 10 sessions), a risk input for sizing, not a direction call. Crowding is
expected to matter for liquidation cascades even when it carries no average-direction information.
- **Outcome:** Y_t = 1 if the minimum cumulative executed return over the next 1..10 decision days is <= -10% (BTC) or
  <= -5% (gold).
- **Baseline B0:** logistic on [log vol forecast, trailing 21-session return]. Vol forecast = the nominated V3-VOL
  model (BTC V2 range-HAR, gold EWMA20).
- **Model H1c:** B0 + crowding features.
  - BTC (Binance Vision): funding 7-day mean (annualised), funding z-score vs trailing 90 days, open-interest 7-day log
    change, global long/short account ratio z-score vs trailing 90 days. Training from 2020-09 (OI start); first
    learning forecast after 250 labelled rows; BTC evaluation = first forecast .. 2025-06-30. Frozen twin fitted on
    outcomes known by 2022-08-31 (two years of OI) and scored from 2022-09-01.
  - Gold (CFTC disaggregated, from 2006-06; price y_gold_fut_lh): managed-money net / OI, its percentile within the
    trailing 156 weekly reports, and its 4-week change. Training 2006-06 .. ; evaluation 2020-01 .. 2025-06.
- **Primary metric:** mean daily log-loss difference (B0 minus H1c) over evaluation days; one-sided block-bootstrap p.
  **Secondary condition:** Brier score also lower for H1c.
- Report (not gated): reliability table; a sizing overlay `crash_mult = clip((1 - p) / (1 - p_bar_train), 0, 1)` on the
  quant-only base vs the plain base.

## 2. H2: taker-flow imbalance, 4-12 hours (BTC only)
Closest failure: Stage 1 market-state classifiers 6-24 h (no skill). Named change: Stage 1 candles were price-only;
taker aggressor flow (who crossed the spread) was never tested. Gold has no free taker-flow history on its main market
(COMEX); PAXGUSDT flow is too thin to stand for gold and is not tested for direction.
- **Imbalance:** imb_L = (2 x taker-buy volume - volume) / volume over the last L hours; z-scored against its trailing
  30-day distribution of the same L.
- **Configurations (4, all primary):** horizon H in {4, 8, 12} hours at non-overlapping decision times (UTC hours that
  are multiples of H), lookback L = H; plus **H2d**: the daily panel clock (00:00 UTC, next executed 1-day return) with
  L = 24.
- **Baseline:** logistic on the past-H return (sign and size, i.e. short-horizon momentum/reversal).
- **Model:** baseline + imb_L z-score + imb_L x |past return| interaction.
- Training 2019-01 .. ; evaluation 2020-01 .. 2025-06.
- **Primary metric:** mean log-loss difference (baseline minus model) on evaluation decisions, one-sided block bootstrap.
  **Secondary condition:** excess hit rate over a same-mix caller > 0.
- Report (not gated): net bp per trade when trading only if |p - 0.5| exceeds the cost hurdle.

## 3. H3: announcement-day premium (both assets)
Closest failures: V2-P1 shock classes and Stage 6 event drift (direction **conditional** on the surprise, fully priced
same day). Named change: H3 is the **unconditional** risk premium for holding through scheduled macro announcements
(Savor & Wilson 2013 for equities), known before the release; it needs no surprise and no news.
- **Event windows:** a decision day is an event day when its executed return window contains a scheduled CPI, NFP or
  FOMC release time (store series e_cpi_release, e_nfp_release, e_fomc_release; emergency/unscheduled meetings excluded).
  BTC window = the UTC day after the 00:00 fill; gold window = close(t+1) .. close(t+2), GC=F closes at 13:30 ET, so
  8:30 ET releases fall in the session ending that day and 14:00 ET FOMC in the session ending the next day.
- **Sample:** all pre-holdout history (BTC 2014-09-18 .. 2025-06-30; gold 2000-08-30 .. 2025-06-30, y_gold_fut_lh),
  because about 30 events a year give too little power in 5.5 years. The 2020-01 .. 2025-06 subset is reported separately.
- **Statistic:** mean executed return on event days minus mean on other decision days. One-sided p from 5000 label
  permutations (event labels reassigned at random among decision days, preserving the count). **Secondary condition:**
  the dev-period difference is also > 0.
- **Placebo:** the same statistic on the decision day **before** each event window (pre-event day); reported.
- **Component output:** walk-forward (expanding) premium estimate, shrunk by max(0, 1 - 1/t^2); `event_premium` column
  and `p_up_1` = Phi((mean + premium x event) / daily vol). Frozen twin: estimate to 2019-12-31.

## 4. H4: release-hour variance (BTC primary; gold via PAXG, secondary)
Closest failure: V2-P1 event-day dummy in the **daily** vol model (HAR absorbs it). Named change: intraday resolution;
the use is intraday risk and timing (event_mult for the release hour, how long variance stays high), not daily vol.
- **Windows:** the 60 minutes from each release time T (CPI and NFP 8:30 ET; FOMC statement time from the store).
  Realised variance RV = sum of squared 1-minute log returns.
- **Baseline model:** log RV_T = a + b log(seasonal RV: same clock window on the previous 20 non-release weekdays)
  + c log(RV of the 24 h before T - 30 min). **Model H4m:** baseline + one coefficient per release type.
- **Sample:** BTC 2019-01 .. 2023-12 primary (Kraken minutes 2024-2026 are spent; 2019 is training only, evaluation
  2020-01 .. 2023-12). 2024-01 .. 2025-06 reported separately as **seen** data. PAXG 2020-08 .. 2025-06, secondary,
  not in the Holm family (thin token market; GC=F is the price-discovery venue).
- **Primary metric:** mean QLIKE improvement (baseline minus H4m) on release windows, one-sided bootstrap over events
  (block 1 event). **Secondary condition (placebo):** the same model on random non-release weekdays at the same clock times
  shows no improvement (one-sided p > 0.10).
- Report: variance ratio by 5-minute bin from T - 60 to T + 240 minutes (decay profile), per release type; the minute
  after which the ratio first stays below 1.5 (proposed end of the "no new entries" window).
- **Output:** `event_mult_1h` (forecast ratio of release-hour variance to the seasonal baseline) and daily `event_mult`
  (forecast day variance / day variance without the event) for each panel day.

## 5. H6: regime-conditioned sizing (both assets)
Closest failures: V2 vol sizing vs EWMA (G1 fail), TM learner (learns a long tilt). Named change: the base position is
kept; only its **size** is conditioned on a point-in-time regime, with heavy shrinkage toward the pooled estimate.
- **Regime at t (known at t):** trailing 63-session return and realised vol, each placed in terciles of its own expanding
  history (min 252 sessions). volatile = top vol tercile; otherwise bull / sideways / bear = top / middle / bottom
  return tercile.
- **Base (quant-only):** BTC 1-month TSMOM long-flat, gold MA 50/200 long-flat, sized by target vol (BTC 40%, gold 12%)
  over the nominated vol forecast, capped at 1 (= `u3.base_signal`, `u3` sizing).
- **H6r:** size x m_r, m_r = clip(SR_r_shr / SR_pool, 0, 1.5), SR = annualised Sharpe of the base strategy's daily
  net returns while invested; SR_r_shr = (n_r SR_r + 252 SR_pool) / (n_r + 252); SR_pool <= 0 -> m_r = 1. Final
  exposure capped at 1. Refit quarterly on data known then; frozen twin on data to 2019-12-31 (BTC from 2014-09, gold
  from 2014-01 as in `u3`).
- **Primary metric:** annualised net excess return H6r minus base, 90% block-bootstrap CI; one-sided p. **Secondary
  condition:** Sharpe higher than base. Reported: max drawdown, by evaluation regime, x2 costs.

## 6. Families and outputs
- BTC family (8 tests): H1, H2-4h, H2-8h, H2-12h, H2d, H3, H4, H6.
- Gold family (3 tests): H1, H3, H6. H4-PAXG is secondary and outside the family. (Section 0 said 4; corrected to 3
  before any result.)
- Outputs in `research/hybrid/quant/out/` per research/v3/INTERFACE.md and ARCHITECTURE.md section 3:
  `h1_crash_<asset>.csv` (p_crash_10d), `h2_flow_btc.csv` (flow_imb_<h>, p_up_1), `h3_event_<asset>.csv`
  (event_premium, p_up_1), `h4_eventvar_<asset>.csv` (event_mult, event_mult_1h), `h6_regime_<asset>.csv` (regime,
  size_mult), each with the learning model, its `_frozen` twin and the baseline. `RESULTS.md` gives the verdicts.
- A component that fails is still delivered (scored honestly); by HYB-1 rules the combiner decides its weight from its
  out-of-sample value.
