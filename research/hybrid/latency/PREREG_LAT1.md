# LAT-1 pre-registration: news-detection latency, primary sources, and the value of speed (WS-B, frozen 21 Dec 2026)

Written before any result of this workstream. Parent: research/hybrid/PREREG_HYB1.md. Paper only, free data only,
holdout (>= 2025-07-01) locked, no change to main, live settings or existing forward rules.

## Closest earlier work and what is new (DO_NOT_REPEAT rule G1)
- D7/D8/D9 (speed-first trading, reaction continuation, Kalshi surprise after minute 1-5) failed because the **sign** is
  priced within the first minute. LAT-1 does **not** test direction or continuation. It measures how much of an event's
  *variance* (risk) is still to come after a given detection delay, which is what a risk flag / "already priced"
  measure needs.
- Magnitude table "how much is left after detection" (median 13% done) used live news events and MINT's own delays.
  LAT-1 measures a full delay curve on scheduled releases with exact release times (2020-2025), per asset, with a
  non-release control, and adds gold intraday data (Binance PAXGUSDT 1-minute), which no earlier study used.
- RECONCILIATION.md section 2 found that the Google News `site:` search is the bottleneck. LAT-1 checks this against the
  code history and measures the alternative forward.

## Part 1. Diagnosis (descriptive; no p-values)
Data: `data/seen_events.json` on main at 0773063 (21 Dec 2026 11:07 UTC). Per source sighting: lag = found_at - published.
Pre-specified cuts: asset; source path (Google News site: search / official feed / social or exchange feed);
outlet; period before vs after the cloud change of 17 Nov 2026 11:50 UTC (`gold_news_every_hours` 24 -> 0, commit
9ac0ffaf3); hour of day. Pre-specified candidate causes, each reported as supported / not supported:
(a) once-a-day gold search before 17 Nov; (b) gold searches use `when:7d` (BTC `when:1d`), so fresh items compete with
a week of results in a 100-item feed; (c) Google indexing lag per outlet; (d) no fast gold feed (social/exchange/primary);
(e) event-level `earliest_report` vs `first_seen` definition (late merges).

## Part 2. Value of latency (historical, development period, labelled historical)
Events: CPI and NFP releases (08:30 ET) and FOMC statements (14:00 ET; 14:15 before 2013) from the point-in-time store
(`e_cpi_release`, `e_nfp_release`, `e_fomc_release`), 2020-01-01 .. 2025-06-30. Prices: Binance Vision 1-minute closes,
BTCUSDT (BTC) and PAXGUSDT (gold proxy, from 2020-09; thin early liquidity stated as a caveat).
For release time t0, delay d (minutes) and horizon H (primary 24 h; secondary 4 h):
- RV(a,b) = sum of squared 1-minute log returns from t0+a to t0+b.
- Control = median RV over the same clock window on the same weekday in each of the 4 previous weeks with no release.
- **ER(d) = sum_e [RV_e(d,H) - C_e(d,H)] / sum_e [RV_e(0,H) - C_e(0,H)]** = share of the event's excess variance still to
  come after delay d. 90% CI by bootstrap over events (2,000 draws, seed 7).
- Descriptive only: median |r(t0+d, t0+H)| / |r(t0-1, t0+H)|; also by release type.
Delay grid: 0, 1, 2, 5, 9, 10, 15, 30, 60, 137, 240 minutes. Current median delays fixed now from the lead's check:
BTC 9 min, gold 137 min. Primary-source target delay: 1 minute.

Tests (one-sided, Holm over the 4):
| id | asset | claim | pass |
|---|---|---|---|
| L1-btc | BTC | ER(1) - ER(9) > 0 (speed-up from 9 to 1 minute recovers event risk) | 90% CI lower bound > 0 and Holm p < 0.05 |
| L1-gold | gold | ER(1) - ER(137) > 0 | same |
| L2-btc | BTC | ER(9) > 0 (some event risk still to come at today's delay) | same |
| L2-gold | gold | ER(137) > 0 | same |
Placebo: the same statistics with t0 moved to the same clock time 7 days earlier (non-release); reported next to each.
Configurations: 4 tests + the descriptive grid; nothing else is tried. Changes = dated amendments before the result.

## Part 3. Walk-forward component (`research/hybrid/latency/out/`)
`forecasts_<asset>.csv` (INTERFACE.md clock, one row per panel day): `model`, `event_id` (release in the 24 h before the
00:00 UTC decision), `hours_since_release`, `done_frac` = 1 - ER(hours_since_release) fitted on events whose 24 h window
ended before the decision moment (expanding window, >= 12 events, else blank). Model ids `lat_er` and `lat_er_frozen`
(frozen: BTC fitted on 2017-08 .. 2019-12-31 events; gold on its first two years 2020-09 .. 2022-08-31, rows in that
window flagged `insample=1`). Also `curve_<asset>.csv`: remaining share by delay, walk-forward by year and frozen.
Gate L3 (per asset): mean absolute error of the walk-forward yearly ER(d) curve (d in the grid, fitted on years < y)
against year y's realised curve < 0.10 and below the error of the "nothing left" rule (ER = 0). Pass = usable input.

## Part 4. Forward latency log (FL-1, genuinely unseen)
Collector `collect.py` polls primary sources and outlet RSS feeds (Fed press releases, Treasury press releases, WGC,
Kitco, and any outlet feed reachable from the environment) and appends every new item with `first_seen` (UTC) and the
feed's `published`. Comparison path: the live bot's Google News sightings (`found_at`) in main's seen_events.json.
Matching: same outlet and title similarity >= 0.8 (token Jaccard), published within 30 min.
Metrics: delay = first_seen - published per path; recall = share of Google-path gold events the direct path also saw.
**Pass (FL-1):** on >= 30 matched gold stories, direct-path median delay <= 15 min and <= 50% of the Google-path median.
Verdict when 30 matched stories exist or on 31 Jan 2027, whichever is first. Feed cadence limits (polling interval) are
part of the measured delay, not excluded.

## What this cannot show
Lower latency improving **direction** or P&L: earlier studies (D7-D9) found the sign priced inside the first minute. LAT-1
only measures how much risk is still ahead and how fast MINT could know about an event.

## Amendment A1 (21 Dec 2026 11:40 UTC, before any Part 2 or Part 4 result; adopts the lead's request from the ChatGPT gap analysis)
1. **Event log.** Forward items are written append-only to `forward/items.jsonl` (raw) and summarised per event in
   `forward/event_log.csv` with columns: event_id, source, url, raw_hash, expected_value, actual_value, published,
   first_observable, received, parsed_at, forecast_frozen_at, sim_eligible_at, quote_time_btc, quote_time_gold.
   A field that is not available is left blank and listed in a `gaps` column; nothing is filled in later.
2. **No GitHub Actions clock.** GitHub's 5-minute schedule is never used as a sub-minute clock in this study. Scheduled
   release capture runs in a dedicated poll window (1-second polling from 60 s before to 120 s after the release time).
3. **Engineering target (FL-2), registered before measurement:** for supported scheduled releases (Fed statements and
   press releases, Treasury, BEA, BLS where reachable), >= 95% captured within 5 s of the release time
   (first_observable = scheduled time, verified against the source's own timestamp when it gives one). Reported:
   p50, p95, coverage (captured / scheduled), failures by cause. Engineering target only, not an edge claim.
4. **FL-3 forward shadow, asset-specific primary announcements** (Fed/Treasury/ECB/WGC releases for gold; SEC and
   exchange notices for BTC when reachable): absolute 1-minute-to-60-minute return after first_observable vs matched
   controls (same clock time on the 4 previous same weekdays, and a volatility-matched control: the 1-hour window with
   the closest trailing 24 h realised volatility in the previous 7 days). Metric: ratio of mean absolute move,
   event / control, with event-cluster bootstrap 90% CI. Descriptive until >= 30 events; no trading rule.
