# Stage 6 pre-registration: does event information predict BTC and gold over 1-10 days, beyond price-only models?

Written 2026-12-21 **before any outcome was computed**. Before writing this I looked only at data availability: the number and
dates of Kalshi event days (86 development event days, 2022-02-10 to 2025-06-18: 41 inflation days, 27 payroll days, 18 FOMC days;
median date 2024-03-08), column names in the point-in-time store, and whether GDELT DOC queries return daily data. No returns
were computed. Paper research only, free data only.

## Data and clocks
- **Development data only**: nothing dated 2025-07-01 or later is used (holdout locked).
- **Prices**: BTC = Yahoo `y_btc` close (UTC day, 24/7). Gold = Yahoo GC=F `y_gold_fut_lh` close (trading days). Daily log returns.
- **Events**: Kalshi consensus vs settled actual (research/stage5/kalshi.json, Stage-5 parsing). Surprise sign: positive = hawkish
  (hotter CPI/core, stronger payrolls, bigger hike or smaller cut). Standardised point-in-time: z = s / sd_t, where sd_t is a
  shrinkage estimate from **prior** surprises of the same type only (ex-ante prior sd: CPI/core 0.1pp, NFP 75k, FOMC 10bp,
  weight 5 obs). CPI and core CPI share a release: the event-day z is their mean. Categories: INFL, NFP, FOMC (`events.py`).
- **Decision clock**: 00:00 UTC after the release day D. Post-event window starts at the close of D (BTC: exactly 00:00 UTC D+1;
  gold: GC=F settlement on D, after the 08:30/14:00 ET release, so the surprise is known before the entry price). For H4, whose
  signal *is* the day-D close, the gold window starts at the close of D+1 (conservative); BTC still at close of D (= decision time).
- **Horizons**: h = 1, 3, 5, 10 days after the window start (BTC calendar days, gold trading days). **Primary horizon h = 5.**
- **GDELT** (`gdelt_fetch.py`): daily volume intensity (% of monitored English articles) and average tone, 2017-01-01 to 2025-06-30,
  for 8 fixed queries: `btc` bitcoin; `btc_reg` (bitcoin OR cryptocurrency) (regulation OR SEC OR ban); `btc_etf` "bitcoin etf";
  `btc_hack` (bitcoin OR cryptocurrency) (hack OR hacked OR exploit); `gold` ("gold price" OR "gold prices"); `geo`
  theme:ARMEDCONFLICT; `cb` theme:ECON_CENTRALBANK; `infl` theme:ECON_INFLATION. If a theme query returns no data, its fixed
  keyword fallback is used (geo: war OR invasion OR airstrike OR missile; cb: "central bank"; infl: inflation).
  - Abnormal attention A(q, D) = [log v_D − median(log v at D−7, D−14, D−21, D−28)] / sd of that same-weekday deviation over the
    prior 90 days (needs ≥ 60 valid prior values). Abnormal tone T(q, D) = (tone_D − mean tone over D−28..D−1) / sd over the same.
  - Asset composites: A_btc = mean A over the four BTC queries; A_gold = mean A over gold, geo, cb, infl.
  - Day D is used only at 00:00 UTC D+1 (complete day). BTC entry = close of D (= 00:00 D+1). Gold entry = close of the first
    trading day **after** D (conservative; never a price earlier than the decision). Robustness: an extra 1-day lag.
  - Caveat accepted in advance: GDELT timelines retrieved today may include late-indexed articles; they are not a true vintage.
- **Positioning context** (as of the decision): BTC = mean Binance 8h funding over the prior 7 days (`b_btc_funding_8h`, from
  2021-05), z-scored vs the prior 365 days. Gold = managed-money net long / open interest (`c_gold_cot`, release-timed), as a
  percentile of the prior 156 weekly reports, centred (pct − 0.5).

## Price-only baseline (all return hypotheses)
Expanding-window OLS, refit at each decision on all **past** days whose h-day outcome had fully closed by the decision:
R(t, h) = a + b1·trend20 + b2·σ20, with trend20 = 20-day log return / (σ20·√20), σ20 = std of the last 20 daily returns.
Training from 2015-01 (BTC) / 2001-01 (gold). Drift benchmark μ_h = expanding mean of all past R(t, h).
Magnitude baselines: HAR on absolute returns (see H5).

## Hypotheses (signs stated; all tests one-sided for improvement; each primary test listed once)
| # | Hypothesis | Model added to the baseline (coefficients from PAST data only) | Primary metric (later half) | Primary tests |
|---|---|---|---|---|
| H1 | Slow drift after genuine macro surprises: hawkish z predicts lower BTC and gold returns over days 1-10 after the release day | residual = β·z, β by OLS through the origin on prior event days (pooled across INFL/NFP/FOMC) | MSE of R(·,5) vs baseline, event days | BTC, gold |
| H2 | State dependence: the surprise response depends on positioning known beforehand (crowded longs amplify hawkish damage) | residual = β·z + γ·z·C, C = positioning context | MSE vs **H1 model**, event days | BTC, gold |
| H3 | Priced-in: the 5-day pre-event move (close D−6 → D−1, / σ20√5) predicts the post-event move beyond generic short-term reversal | residual = δ_ev·M on event days | MSE vs baseline **plus generic δ_all·M estimated on all days** | BTC, gold |
| H4 | Day-0 reaction continuation: the release-day return (/σ20) predicts the post-event move beyond generic day-to-day continuation | residual = κ_ev·R0 on event days | MSE vs baseline plus generic κ_all·r_t/σ20 on all days | BTC, gold |
| H5 | Scheduled event risk: release days have higher variance than a HAR model predicts | HAR + c·1[day is a release day] (schedule known in advance) | QLIKE of day-ahead variance, all days | BTC, gold |
| H6 | GDELT attention spikes predict next-day variance | HAR + c·A_asset(D) for day D+1 | QLIKE, all days | BTC, gold |
| H7 | GDELT direction: BTC abnormal `btc` tone → same-sign BTC return; gold abnormal `geo` attention → higher gold return | baseline + θ·signal, θ by expanding OLS on all past days | MSE of R(·,5), all days | BTC, gold |
| H8 | Context matching beats headline matching | k-NN (k=10) on a context vector vs category average, prior events only | MSE of R(·,5) and of the vol-scaled \|R(·,5)\|: k-NN vs headline | BTC×{dir, mag}, gold×{dir, mag} |

**18 primary tests**; Holm correction across all 18.

### Details
- **HAR (H5, H6)**: |r_{t+1}| = a + b_d|r_t| + b_w·mean5|r| + b_m·mean22|r| (+ added term), expanding OLS refit daily, variance
  forecast h = max(fitted, 1e-4)²·π/2. QLIKE loss L = log h + r²/h (Patton 2011, robust to the noisy r² proxy). H5 sample:
  the Kalshi calendar exists only from 2022-02-10, so base and augmented HAR are both fitted only on days from 2022-02-10
  (no release dummy is imputed before that); first forecast after 250 training days. H6 sample: from the first day A exists (2017-04), both models.
  Secondary: 5-day variance (direct regression of √Σr² over t+1..t+5).
- **H8 events**: macro event days plus GDELT spike days (A_asset ≥ 2.0, at least 5 days after the previous spike); spike category
  = query with the largest A that day. Context vector: z, |z|, A_asset, σ20/σ250, trend20, pre-move M, day-0 move R0/σ20,
  novelty log(1 + days since the previous event of the same category), positioning C (0 where unavailable). Features standardised
  by prior events' mean and sd. Only prior events whose 5-day outcome closed before the decision are used. Outcomes scaled:
  direction target R(·,5) − μ_5; magnitude target |R(·,5)|/(σ20·√5), forecasts re-multiplied by current σ20·√5. Headline =
  mean of prior same-category outcomes (≥ 3, else the all-event mean). Both also compared with drift / price-only magnitude
  baseline (mean scaled |R| over all past days × current σ20√5).
- **Minimum training**: event models need ≥ 15 prior events (H8: ≥ 20) with closed outcomes; before that the forecast = baseline.

## Samples and split (pass rule)
- Macro-event hypotheses (H1-H5, macro part of H8): earlier half = events before **2024-03-08**, later half = 2024-03-08 to
  2025-06-30 (~43 event days per asset). GDELT hypotheses (H6, H7, H8): earlier half 2017-04-01 to 2021-03-31, later half
  2021-04-01 to 2025-06-30. All choices above are fixed now; the earlier half only trains coefficients (walk-forward continues to
  expand through the later half).
- **PASS** = Holm-adjusted one-sided p < 0.05 on the later half for that primary test. Earlier-half walk-forward results are
  reported as diagnostics only. Anything else, including in-sample fits, is not evidence.

## Statistics
- Primary p-value: circular block bootstrap of the mean loss difference (baseline − model), 20-calendar-day blocks, 5000
  draws, centred (p = share of draws with mean − observed ≥ observed). Event samples: blocks formed from event dates.
- Secondary (reported, Holm within the secondary family, exploratory): other horizons; directional hit rate of sign(forecast −
  μ_h) vs sign(R − μ_h), with binomial test vs 50% and McNemar-style comparison with the baseline; Brier skill for
  P(R > 0) = Φ(forecast / s), s = expanding residual sd, vs climatology and vs baseline; 5-day variance; matched placebo (H1: each
  event's z re-assigned to a random non-event day within ±30 days, 500 draws); 1-day-extra-lag GDELT; per-category results.
- **Tradable rules** (later half, net of costs: BTC 0.10% per side, gold 0.12% per side): H1 trade sign(β̂z) if |z| ≥ 0.25;
  H3 sign(δ̂·M); H4 sign(κ̂·R0); H7 sign(θ̂·signal) if |signal| ≥ 1; H8 sign of k-NN direction forecast; hold 5 days. Mean net
  per trade with block-bootstrap 95% CI. Profitability is reported separately from forecasting skill and is not part of the pass rule.
- **Vol-sizing value (H5, H6)**: std of r/√h (ideal 1) and of the returns of a 1-unit-risk position, base vs augmented.

## What would change my mind
A pass in H1-H4 or H7 would mean slow-horizon event direction is predictable enough to build on. A pass in H5/H6 only would mean
events are a risk-sizing input, not a direction signal (the Stage 2/5 pattern). A pass in H8 would justify replacing MINT's
headline library with a context library. With ~43 later-half macro event days, only large effects (correlation ≳ 0.35) can pass;
a fail is therefore "no large effect", not "no effect".
