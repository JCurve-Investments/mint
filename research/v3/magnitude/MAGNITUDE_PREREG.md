# MINT Phase 3, Track M (magnitude): calibrated move ranges — pre-registration MAG-1

Written 21 Dec 2026 **before any outcome below was computed**. Research only, paper only, free data only. Nothing here
touches the live system, the original engine, the frozen trial, any portfolio or the BTC forward rules. The holdout
(2025-07-01 onward) stays locked: `sim.Data` is built with `end=2025-06-30` and raises on anything later.

Before writing this I looked only at: data availability and column names; the already-published results of V2-P1
(Track M 0/4, Track V V1 event dummy fails, V2 range HAR passes for BTC, V3 DVOL linear fails), the live-forecast audit
(research/intel/AUDIT.md §3.4: MINT's size = 1.0σ of its window by construction), research/v3/DO_NOT_REPEAT.md and
research/v3/INTERFACE.md (branch claude/project-thread-evowtm, bab22163a), and a literature review (§9).
No return, loss, coverage or test statistic was computed for anything below.

## 1. What is being predicted (the change from V2-P1 Track M)
V2-P1 Track M asked whether event features predict the **mean absolute** 5-session move better than volatility alone
(0/4). DO_NOT_REPEAT §D lists "calibrated interval coverage as the target" as untested. MAG-1 therefore predicts the
**whole distribution** of the move and is scored on interval coverage and quantile (pinball) loss:

For each asset and each decision day d on the Time Machine clock (`research/timemachine/sim.py`: 00:00 UTC, BTC fills
at that price, gold at the next close), the **signed h-session executed return**
R_h(d) = Π_{k=0..h-1} (1 + ret_exec over the next h decision days) − 1, for **h ∈ {1, 5, 21}** sessions,
as quantiles **q05, q25, q50, q75, q95**, plus quantiles of the **absolute** move |R_h|: **absq25, absq50, absq75, absq90**.
Together these give: how big (absq50 and the 50%/80% ranges), over what timeframe (h = 1, 5, 21) and, after an event,
how much is already done (§5, `done_frac`).

## 2. Data (all point-in-time through `pit.panel`, development period only)
- Prices and returns: `sim.Data(asset, end="2025-06-30")` (`ret_known`, `ret_exec`, `decide`, `close_date`).
  BTC `y_btc` (UTC days), gold `y_gold_fut` (GC=F, New York trading date, repaired store). Warm-up from 2014-09-18.
- Daily high/low of the same series via `pit.panel(..., field="high"/"low")`, used only on days whose stamp
  (`stamp=True`) equals the close stamp.
- Event calendar: `e_fomc_release`, `e_cpi_release`, `e_nfp_release` (scheduled, published in advance, so a future
  event's date is usable before it happens).
- BTC implied volatility: Deribit DVOL `d_btc_dvol_1d` (from 2021-03-24; available t+1d).
- Gold implied volatility: CBOE GVZ via Yahoo `^GVZ` → new store series `y_gvz_lh` (2008-06-03 .. 2025-06-30, fetched
  21 Dec 2026 with `pit.fetch_yahoo_lh`; New York date D available D+1 00:00 UTC). FRED GVZCLS returned "Access Denied".
- BTC trading volume: `y_btc` `volume` (Yahoo, UTC day).
- FOMC surprise (descriptive only): Jarociński–Karadi file (branch claude/project-thread-kbd9og), |TFUT02|.

## 3. Models (every configuration tried is listed; anything else is exploratory and cannot pass)
Rows: decision days (`decide`). x_t = daily volatility proxy known at d: **BTC** Parkinson range
√(ln(H/L)² / (4 ln 2)) of the latest known close (the passed V2 spec); **gold** |r| of the latest known close
(the gold Parkinson spec was not Holm-significant and is not re-tested).

- **B_ewma (baseline, the lead thread's comparator):** σ1 = EWMA of known daily returns, half-life 20 decision days
  (as `sim.ewvol`); R_h ~ Normal(0, σ1²·h). |R_h| quantiles from the half-normal.
- **B_mint (current MINT rule, reconstructed for daily data, magnitude only):** σ30 = sd of the last 30 known daily
  returns; window = 1 session; MINT's size range = [0.6·σ30, 1.4·σ30] with mid σ30 (`forecast.py` fallback and the
  audited behaviour, mid/σ = 0.999). Read as MINT's nominal 50% range of |R_1| (absq25, absq75), absq50 = σ30.
  Defined for h = 1 only (MINT forecasts a ~1-day window; median live window 25.9 h).
- **M1 (FHS-HAR, the candidate):**
  1. Direct log-HAR per horizon: regress log s_h(t) on [1, log x_t, log mean5 x, log mean22 x] by expanding OLS,
     where s_h(t) = √(Σ_{k<h} r²) over the h executed sessions of row t (floored at 1e-5). Only rows whose outcome is
     known at d are used (known = the decision day on which the last executed close is first known). Minimum 250 known
     rows, else no forecast. σ̂_h = exp(fitted log s).
  2. Standardised residual u = R_h / σ̂_h for each known row. Quantiles of R_h = σ̂_h × empirical quantiles of the
     known u (same levels; expanding window, minimum 250 known rows). |R_h| quantiles = σ̂_h × empirical quantiles of |u|.
  Refit every decision day (incremental).
- **M1_frozen:** the same, but HAR coefficients and the u quantiles are fitted once on rows whose outcome was known by
  2019-12-31 and never updated (σ̂ still moves with x). For the learning-vs-frozen comparison; not separately gated.
- **M1_aci (descriptive only):** M1 with adaptive conformal inference (Gibbs & Candès 2021) per quantile level,
  step γ = 0.005, updated when each row's outcome becomes known.
- **Add-ons**, each applied to M1 alone (never combined during testing):
  - **A_event (event-day multiplier, pre-event):** k² = mean u₁² on past known event rows / mean u₁² on past known
    non-event rows (h = 1 residuals; ≥ 30 past event rows, else k = 1). An *event row* (h = 1) is a decision whose first
    executed session contains a scheduled FOMC, CPI or payroll release: BTC: the UTC day d contains the release time;
    gold: the New York trading date of the first executed close is the release date. For horizon h the variance becomes
    σ̂_h² + n_ev·(k² − 1)·σ̂_1², n_ev = number of release days among the h executed sessions (known in advance).
  - **A_post (post-event distribution, "how much is left"):** rows whose latest known close is a release day
    (*post-event rows*). Quantiles use σ̂_h × empirical quantiles of u from past known post-event rows only
    (≥ 60, else M1), split by the event-day reaction size |r_E|/σ̂_1(E) ≥ 1.5 vs < 1.5 (each bucket ≥ 30, else pooled).
  - **A_iv (implied volatility, log scale):** add log(IV/100/√365) (BTC DVOL; gold GVZ) at d as a fifth HAR regressor.
    Baseline and augmented models both fitted and scored only on rows where IV exists (≥ 250 known such rows).
  - **A_liq (BTC liquidity):** add log(volume_t / mean of the previous 22 volumes) as a fifth HAR regressor.
  (DVOL linear-in-levels failed in V2-P1 V3; the named change is the log scale, which bounds crash-day forecasts.
  The event dummy failed in V1 on all-day QLIKE; the named change is scoring the whole distribution on the event rows,
  where the effect lives.)

## 4. Scoring
Development scoring window: decision days 2020-01-01 .. 2025-06-30 with a complete h-session outcome inside the
development period. Loss per row = **mean pinball loss over q05, q25, q50, q75, q95** of R_h (signed), divided by the
row's σ̂_ewma√h (so high-volatility days do not dominate; the same divisor for both models in a comparison). For the
B_mint comparison, loss = interval score of the 50% |R_1| range (Gneiting & Raftery 2007, α = 0.5) plus the pinball
loss of absq50, divided by σ̂_ewma.
Paired difference = loss(comparator) − loss(candidate) per row; moving-block bootstrap (rows in calendar order, block
20 for all-row tests, block 10 for event-row tests), 5,000 resamples, seed 20261221; one-sided p = share of resampled
mean differences ≤ 0.

## 5. Tests (family MAG-1, Holm across all 13)
| # | Candidate vs comparator | Rows | h | Asset |
|---|---|---|---|---|
| T1, T2 | M1 vs B_ewma | all | 1 | gold, BTC |
| T3, T4 | M1 vs B_ewma | all | 5 | gold, BTC |
| T5, T6 | M1 vs B_mint (|R| 50% range + median) | all | 1 | gold, BTC |
| T7, T8 | M1+A_event vs M1 | pre-event rows | 1 | gold, BTC |
| T9, T10 | M1+A_post vs M1 | post-event rows | 5 | gold, BTC |
| T11 | M1+A_iv (GVZ) vs M1 | rows with GVZ | 5 | gold |
| T12 | M1+A_iv (DVOL) vs M1 | rows with DVOL | 5 | BTC |
| T13 | M1+A_liq vs M1 | all | 1 | BTC |
**Pass:** Holm-adjusted p < 0.05 **and** the candidate's 90% interval (q05–q95) coverage on the same rows within
[87%, 93%] for h = 1 and [85%, 95%] for h = 5 (overlapping windows). T7–T10 additionally need a **placebo** check: the
same add-on built with placebo dates (each release date moved 10 decision days earlier, skipping dates that are real
release days) must **not** pass at raw p < 0.05.
h = 21 is reported for every model (coverage, pinball) but not gated: ~65 independent 21-session windows per asset.

Reported for every model and h: coverage of the 50% and 90% ranges, Kupiec (unconditional) and Christoffersen
(independence) tests for the h = 1 90% range, mean pinball loss, mean interval width.

## 6. Nominated model per asset (decided by this rule, not by profit)
- If T1 **and** T3 pass for the asset: nominated = M1 plus every add-on that passed for that asset, applied together.
  If the combination's dev pinball loss at h = 5 is higher than M1's, the nomination is M1 alone. (One check, stated now.)
- Otherwise the nominated model is B_ewma (MINT's magnitude layer adds nothing over a conventional baseline).

## 7. "How much has already happened" (done_frac), descriptive with 90% bootstrap ranges
- On post-event rows, regress the next-5-session executed return on the event-day return (both / σ̂_1): slope β.
  Share of the event's move done on the event day = 1 / (1 + β) when β > −1 (β ≈ 0 means it is all done).
- done_frac in the forecast file (post-event rows only) = |r_E| / (|r_E| + absq50 of the remaining h = 5 move).
- FOMC only: Spearman of |TFUT02| (JK surprise) with |u| on the event day and the post-event 5 sessions.
- Event-day size ratio per type: median |r_E| / σ̂_1 for FOMC, CPI, payrolls (how much bigger than a normal day).

## 8. Deliverables
`research/v3/magnitude/out/forecasts_<asset>.csv` (INTERFACE.md §2): rows for `B_ewma`, `M1`, `M1_frozen`,
`M1_aci` and the nominated model (`nominated_<id>`), columns `date, model, q05_h..q95_h, absq25_h..absq90_h` for
h ∈ {1, 5, 21}, `event_id`, `done_frac`. Warm-up rows (before 2020) included where a forecast exists, flagged by date.
Results in `out/results.json`, report `MAGNITUDE_REPORT.md`.
**News intelligence:** no historical test is possible (reader archive starts Nov 2026; older headlines are inside the
LLM training window, DO_NOT_REPEAT §F). Forward protocol, frozen now: once the reader V2-R2 is frozen, for each forward
reader event compute u = R_h/σ̂_h from the nominated model; test whether the reader's high-impact / novel flag predicts
|u| (Spearman > 0 and the 90% coverage of flagged events), after ≥ 100 forward events. Until then: "not yet testable".

## 9. Literature behind the choices
Filtered historical simulation (Barone-Adesi et al. 1999, 2002); quantile/HAR on realised measures (Žikeš & Baruník
2016); adaptive conformal inference (Gibbs & Candès 2021); interval score and pinball loss (Gneiting & Raftery 2007);
Kupiec 1995, Christoffersen 1998. Event effects: Andersen & Bollerslev 1998, Ederington & Lee 1996, Elder, Miao &
Ramchander 2012 (gold reacts within minutes, payrolls largest), Lyócsa et al. 2020 (most US releases do not move BTC
realised variance). Implied vol: Hoang & Baur 2020 (Deribit IV loses to HAR at 1 day, helps at 7–15 days; combination
best). Priors: A_iv likely helps BTC at h = 5; A_event likely helps gold more than BTC; A_post expected to fail
(reaction absorbed within minutes).

---
## Addendum MAG-1b (written 21 Dec 2026 after the MAG-1 results, before running anything below)
**Why.** A data-alignment defect found while reading the MAG-1 descriptive output: Yahoo's GC=F daily close is the
13:30 ET COMEX settlement, which comes **before** the 14:00 ET FOMC statement. Evidence (2014-09..2025-06): median
|GC=F return| on FOMC dates is 0.34% vs 1.06% on the next session, while GLD (16:00 ET close) moves 0.70% on the FOMC date
itself; the gold FOMC-date |u| ratio to non-event days is 0.69 at offset 0 and 2.17 at offset 1. CPI and payrolls
(08:30 ET) are unaffected. So in MAG-1 (and in any earlier study that dated gold FOMC reactions by the NY date with
GC=F closes) the gold FOMC reaction sits one session later. MAG-1 results stand as registered (T7 gold failed with the
misaligned calendar).
**What I have seen.** The offset-0/1 ratios above on 2014-09..2025-06, so that period is spent for this idea.
**Test T14 (only test of MAG-1b):** gold, M1 + A_event vs M1, h = 1, pre-event rows, with the **corrected** gold
calendar (FOMC mapped to the next New York trading session; CPI and payrolls unchanged). Scored on a **fresh sample**,
2003-07-01 .. 2013-12-31, on `y_gold_fut_lh` (GC=F from 2000-08, repaired store) with the same clock rule as sim.py
gold (decision the day after the close is known, fill at the next close), data loaded only up to 2014-01-31. Everything
else as in sections 3–5 (M1 spec, k² rule, block 10, 5,000 resamples, seed, coverage band 87–93%, placebo built from the
corrected calendar). Pass: p < 0.05 after Holm with T14 counted as a 14th member of family MAG-1 (i.e. Holm over the
13 MAG-1 p-values plus T14), coverage and placebo conditions met.
Descriptive with it: the corrected gold done_frac and event-day size ratios on the same fresh sample.
A pass does **not** change the MAG-1 nominations (section 6 is fixed); it is reported as a lead for a forward check.
