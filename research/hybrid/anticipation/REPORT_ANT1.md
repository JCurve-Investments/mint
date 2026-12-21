# ANT-1 anticipation engine: results (WS-C, 21 Dec 2026). Historical development data only.

Pre-registration: PREREG_ANT1.md (commit 2dc3fc4, wording fix 9bd4c5f, Amendment 1 2e99a52, all pushed before any
statistic). Code: ant1.py, fetch.py, collect/collect.py. Results: out/results_ant1.json, out/reaction_maps_dev.json.
Events: dev only, released 2022-02-10 .. 2025-06-11 (Kalshi era). Holdout not touched. All results are **historical**.

## Verdict: 0 of the gated tests pass. The market's expectation already contains the independent nowcasts.

### Family P (primary, Amendment 1): does an independent nowcast improve the market's distribution? (T-24h, log score on Kalshi bins)
| Release | n | Kalshi | Nowcast alone | Pool (M) | M - K [90% CI] | Holm p | Verdict |
|---|---|---|---|---|---|---|---|
| CPI headline (Cleveland nowcast) | 39 | -1.438 | -1.834 | -1.438 | 0.000 [-0.000, 0.000] | 1.00 | FAIL: pool weight stayed 0; the nowcast alone is much worse than Kalshi |
| Core CPI (Cleveland = 12-month average) | 34 | -1.433 | -1.664 | -1.426 | +0.007 [-0.014, +0.033] | 0.68 | FAIL |
| Payrolls (MINT ADP + claims model), exploratory | 27 | -1.708 | -1.764 | -1.665 | +0.043 [-0.039, +0.128] | (0.21 raw) | not shown |
T-30min (secondary): CPI +0.011 [0.000, 0.031], core +0.030, payrolls +0.056, none gated. Ranked probability scores agree.

Point forecasts (original A1, now secondary): Kalshi median MAE 0.107 pp vs Cleveland 0.131 vs MINT gas model 0.167 for
headline CPI. Over 2014-2025 (137 releases, no Kalshi) Cleveland beats a naive trailing core average (0.105 vs 0.202),
so the nowcast is good; the market simply already uses it. Gap-predicts-surprise correlations: CPI -0.05 (p 0.63), core
+0.31 (p 0.03, Holm 0.09), payrolls +0.35 (p 0.04, Holm 0.09). Core and payrolls are **leads only** (25-35 events).

### Stage 2 (A2, Amendment 1): scenario-integrated trade on the anticipated surprise
0 trades in 25 eligible CPI events for both assets: the pool never gave the nowcast weight, so the engine abstained every
time (as designed: "abstain when the nowcast is indistinguishable from the market"). FAIL / no evidence.
(The superseded section-4 version, correlation of -gap with the release-day return: BTC +0.12 p 0.19, gold +0.19 p 0.09,
Holm 0.17; reported for completeness, not a pass.)

### A3: is market uncertainty (Kalshi distribution width) an event-move forecast?
BTC slope +1.25 (t 1.35, Holm 0.18), gold -0.88 (t -0.59). Out-of-sample QLIKE is no better than a constant event
multiplier (DM p 0.65 / 0.55). FAIL. Release days do carry about 1.35x normal variance (both assets), which the constant
`event_mult` already captures.

### A4: does a larger realised surprise predict higher volatility over the next 5 sessions?
BTC slope -0.08 (t -4.7), gold -0.00; placebo p 0.92 / 0.55. FAIL. The negative BTC sign is mechanical: the baseline
EWMA variance includes the release-day move, which is larger after big surprises (spec fixed in the prereg; disclosed).

### Scenario reaction maps (descriptive, release-day return per 1 s.d. of surprise, dev 2022-2025)
| | CPI | Core CPI | Payrolls | FOMC |
|---|---|---|---|---|
| BTC | -130 bp (r -0.36) | +80 bp (r +0.22) | +47 bp (r +0.16) | -6 bp |
| Gold | -55 bp (r -0.49) | -94 bp (r -0.63) | -14 bp | -2 bp |
Hot inflation hurts gold reliably on the day; BTC's response is noisy. These are same-day reactions, already priced
within a minute (Stage 5), so they inform risk scenarios and `ant_implied_move`, not direction.

## What this means for the hybrid
- Anticipation does **not** give a pre-release direction edge on this sample: Kalshi already prices the Cleveland Fed
  nowcast. Economic intelligence should enter the unified models as **risk/timing** information (event calendar,
  event_mult, implied move, abstain-before-release), not as a direction vote.
- Leads worth forward testing (not adopted): core CPI and payroll nowcast gaps (r about 0.3, Holm 0.09), and the
  payroll pool gain at T-30min. Forward collectors now record Kalshi ladders and Cleveland nowcasts twice daily, so
  these get unseen data from 22 Dec.

## Features delivered: out/features_btc.csv, out/features_gold.csv
Daily decision clock (research/v3/INTERFACE.md), 2014-09-19 .. 2025-06-30 (gold 06-26), `model` = `ant1` (walk-forward)
and `ant1_frozen` (Kalshi-era parameters fixed on events to 2023-06-30, or the first 6 events of a release if fewer;
calendar event multipliers fixed on data to 2019-12-31). No realised-outcome columns; every value known at the row's
00:00 UTC. Columns:
- Calendar (all years): `ant_cpi_days_to`, `ant_nfp_days_to`, `ant_fomc_days_to`, `ant_event_in_window` (this row's
  executed return covers a CPI/payroll/FOMC session; gold FOMC lagged one session), `event_mult` (walk-forward mean
  release-day variance ratio, min 12 events).
- Kalshi era (2022+), on event rows only: `ant_<cpi|core|nfp>_gap_z`, `_kalshi_sd_ratio`, `_p_hot`, `_p_cool`,
  `ant_<cpi|nfp>_react_beta`, `ant_implied_move`, `ant_cpi_logpool_w`, `ant_cpi_M_mean`, `ant_cpi_M_sd`,
  `ant_cpi_exp_ret_gap` (always 0 on this sample, since w = 0).
- After releases: `surprise_cpi|core|nfp|fomc` (z, first row after the release only), `surprise_absz_decay`.
- Known gap: `ant_nfp_gap_z` is empty in `ant1_frozen` (only 3 payroll events before the freeze date).
Recommendation to the decision layer (by rule, from these results): give anticipation features no direction weight;
use `event_mult`, `ant_event_in_window` and `ant_implied_move` for sizing/timing only, and let the HYB-1 ablation decide.

## Data notes
- Cleveland Fed archive (clevelandfed.org nowcast_month.json, fetched 21 Dec) treated as real-time; its user guide
  describes it as the daily sequence of nowcasts. The forward collector now checks this going forward.
- ALFRED first prints via alfredgraph.csv in batches of 10 vintages; GASREGW and ICSA latest vintage (disclosed).
- Kalshi: hourly candles, last 4 days before close, for 122 dev events (CPI 41, core 36, payrolls 27, Fed 18).
- FRED fredgraph.csv returns 403 from this container; ALFRED works for the same series.

## Forward collectors (unseen data from now on)
Scheduled task "MINT anticipation forward collectors" at 00:07 and 12:07 UTC commits to
research/hybrid/anticipation/forward/: Deribit BTC option surface (all strikes, mark IV, OI), Kalshi ladders (CPI, core,
payrolls, Fed, CPI y/y, unemployment, GDP), Cleveland nowcasts.
