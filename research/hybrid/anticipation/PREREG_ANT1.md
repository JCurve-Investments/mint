# ANT-1: Anticipation engine pre-registration (WS-C, frozen 21 Dec 2026, before any anticipation result)

Workstream C of HYB-1 (research/hybrid/PREREG_HYB1.md, ARCHITECTURE.md). Paper research only. Free data only.
Holdout (>= 2025-07-01) locked: every test below uses events released on or before 2025-06-30. Events after that date
are not loaded for any statistic. Amendments after this commit are dated, made before the affected result, and listed
in the report.

## 0. What is already known and not repeated (research/v3/DO_NOT_REPEAT.md)
- D8/D9 (Stage 5): the Kalshi consensus surprise is priced within the first minute after release. Trading the surprise
  after publication (prediction type 2) is **not re-tested**. It enters only as `surprise_*` state features.
- D10 (Stage 6): no post-event drift at 1-10 days. "Remaining move after the initial reaction" (prediction type 3) is
  **not re-tested for direction**. The one untested post-release question, whether surprise size predicts later
  volatility (DO_NOT_REPEAT section D "untested"), is test A4.
- D11 (V2-P1): shock classes use event-day realised signs; they say nothing about anticipation. A2 is different: it
  uses only information known before the release.
- New here (prediction type 1, before the announcement): can an independent nowcast beat the market's own expectation
  (Kalshi), and does that, or the market's uncertainty, tell us anything about the asset move?

## 1. Data (all point-in-time, every value stamped with when it was public)
| Input | Source | Point-in-time rule |
|---|---|---|
| Release calendar | `e_cpi_release`, `e_nfp_release`, `e_fomc_release` (ALFRED vintages / JK file, already in the PIT store) | schedule known in advance |
| Kalshi expectations | Kalshi public API hourly candles for every strike of KXCPI, KXCPICORE, KXPAYROLLS, KXFEDDECISION | price at the last hourly candle ending <= tau (mid of yes bid/ask if spread <= 0.20, else last trade) |
| Actual values | Kalshi settlement value (= first BLS print, as in Stage 5) | known at release time |
| Cleveland Fed nowcast | clevelandfed.org `nowcast_month.json` (daily nowcasts per target month since 2013-07) | the value dated D is used from 00:00 UTC on D+1 (published during D) |
| MINT CPI nowcast | ALFRED: CPIAUCSL, CPILFESL first prints; GASREGW weekly retail gasoline | each input used only after its ALFRED first-vintage date |
| MINT payroll nowcast | ALFRED: PAYEMS first prints, ADPMNUSNERSA (from 2022-08), ICSA | same |
| Prices | `sim.Data` (BTC 00:00 UTC fill; gold next close, lag 1) | as in the Time Machine |

Caveat fixed now: the Cleveland file is the archive as of 18 Dec 2026. The Cleveland Fed describes these as the
nowcasts produced each day; if the archive was ever back-filled with a revised model, A1 overstates real-time skill.
This is reported with every result.

## 2. Decision times
- tau_pre = 00:00 UTC on the calendar day **before** the release day (works for both assets: a gold position decided then
  is filled at the close before the release and earns the release-day close-to-close move; for BTC the information
  known at tau_pre is used for the position held over the release day, see r_rel in section 4).
- A1 and A3 use tau_pre for both assets. Kalshi at tau_pre is about 32.5 hours before the 08:30 ET release.

## 3. Independent nowcasts (fixed specifications)
- **CF**: Cleveland Fed daily nowcast of headline CPI m/m and core CPI m/m for the reference month, latest value known at tau.
- **MC** (MINT CPI): headline CPI m/m = a + b * (trailing 12-month mean of core CPI m/m, first prints known at tau)
  + c * (log change of mean weekly gasoline price in the reference month, weeks known at tau, vs the previous month's
  mean) x 100. OLS walk-forward on all releases since 2001 known before tau (at least 36).
- **MP** (MINT payrolls): payroll change (thousands) = a + b * ADP change (if the ADP print for the reference month is
  known at tau, else ADP previous month) + c * (4-week mean initial claims at tau minus the same 4 weeks before)
  + d * trailing 3-month mean payroll change (first prints). OLS walk-forward on releases since 2022-09 known before
  tau; before 12 training events the forecast is the trailing 3-month mean only.
- Nominated nowcast per release (fixed now): CPI -> CF; core CPI -> CF; payrolls -> MP. MC is secondary.

## 4. Tests (dev events released <= 2025-06-30 only)
K = Kalshi implied median at tau (Stage 5 interpolation on the "greater than" ladder). A = actual. s = A - K.
g = N - K (nowcast gap). sigma_K = standard deviation of the Kalshi implied distribution at tau.

| Test | Question | Statistic | Gate |
|---|---|---|---|
| A1-CPI, A1-CORE, A1-NFP | Does the independent nowcast predict the market's surprise? | Pearson corr(g, s), one-sided permutation p (10,000 shuffles) | Holm over the 3 at 0.05, **and** walk-forward combined forecast K + beta*g (beta from earlier events only, 0 until 12 events) has lower MAE than K |
| A2-BTC, A2-GOLD | Does the anticipated surprise predict the asset move over the release? | corr(-g_z, r_rel), one-sided permutation p; g_z = g / trailing sd of s; CPI (headline gap) and payroll events pooled, one row per event | Holm over the 2 at 0.05, **and** excess hit rate over a same-mix caller > 0 |
| A3-BTC, A3-GOLD | Is market uncertainty an event-move forecast? | OLS of log(r_rel^2 / v_ewma) on log(sigma_K / sd_hist) across CPI and payroll events (pooled), slope one-sided t (HC1) | Holm over the 2 at 0.05, **and** walk-forward QLIKE on event days lower than a constant event multiplier (DM one-sided p < 0.10) |
| A4-BTC, A4-GOLD | Does a larger realised surprise predict higher volatility afterwards? | OLS of log(RV_5 / v_ewma) on abs(z) across CPI, payroll and FOMC events, slope one-sided t (HC1) | Holm over the 2 at 0.05, **and** placebo (500 shuffled event dates) p < 0.05 |

Definitions:
- r_rel: BTC = log return from 00:00 UTC on the release day to 00:00 UTC the next day (the decision at 00:00 UTC on the
  release day, using Kalshi/nowcast at tau_pre, earns exactly this; using tau_pre information at a later time is
  allowed). Gold = sim.Data executed return of the decision at tau_pre (close before release -> release-day close).
- v_ewma: sim.ewvol (half-life 20) known at the decision, converted to a one-session variance.
- RV_5: sum of squared executed daily returns over the 5 sessions after the release session.
- z (A4) = s / sd of s over earlier events of the same release (min 6 events, else the event is skipped); Kalshi K for
  A4 is the last pre-release price (the market's final expectation), FOMC s in basis points of the target rate.
- sd_hist (A3) = sd of s over earlier events of the same release (min 6).
Configurations: 9 gated statistics, plus 2 secondary (MC vs Kalshi, MC vs CF) reported without a gate. No other
specification will be tried for HYB-1; any variant is a new, separately pre-registered test.

Power (stated before results): with about 45 CPI, 35 core and 25 payroll dev events, a true correlation needs to be
about 0.35 (CPI) to 0.45 (payrolls) to pass at one-sided 5% with 80% power. A fail is "not shown", not "no effect".

## 5. Scenario reaction maps (descriptive, not gated)
For each asset and release: walk-forward OLS of r_rel on z (Kalshi era, earlier events only). Scenario table at tau:
P(hot) = P(A > K + 0.05) for CPI (P(A > K + 50k) payrolls) from the Kalshi ladder, P(cool), P(in line), and the
expected move in each scenario = beta * scenario-mean z. Reported with the realised outcome, never used to pick tests.

## 6. Features delivered to the hybrid (research/hybrid/anticipation/out/features_<asset>.csv)
One row per panel day (research/v3/INTERFACE.md clock), `model` in {`ant1`, `ant1_frozen`}:
- `ant_<rel>_days_to` (rel in cpi, nfp, fomc), `ant_event_in_window` (1 if the asset's executed return of this decision
  covers a top-tier release).
- On rows whose window covers a release: `ant_cpi_gap_z`, `ant_core_gap_z`, `ant_nfp_gap_z`, `ant_<rel>_kalshi_sd_ratio`,
  `ant_<rel>_p_hot`, `ant_<rel>_p_cool`, `ant_implied_move` (expected abs move from the reaction map x Kalshi
  uncertainty), `event_mult` (A3 model; constant event multiplier if A3 fails).
- Rows after a release: `surprise_cpi`, `surprise_core`, `surprise_nfp`, `surprise_fomc` (z, on the first panel day
  after the release only) and `surprise_absz_decay` (sum of abs(z) x 0.5^(days since / 2)).
- `ant1` refits every quantity walk-forward with information known at each row; `ant1_frozen` fixes every fitted
  parameter on events up to 2023-06-30 (first two Kalshi years; Kalshi CPI starts 2021-07) and never updates.
Features are delivered whether or not tests pass; the hybrid's decision layer weights them by out-of-sample value.
Rows on or after 2025-07-01 are not produced.

## 7. Forward collectors (from 22 Dec 2026, no history claimed)
- Deribit BTC option surface (public `get_book_summary_by_currency`): mark IV, bid/ask IV, OI, underlying for every live
  option; daily snapshot at 00:05 UTC, plus T-1d and T-1h around top-tier releases when run then.
- Kalshi snapshot of the next CPI, core CPI, payroll and Fed markets: full ladder, bid/ask, volume, OI.
- Cleveland Fed nowcast snapshot (proves real-time values going forward and checks the archive caveat above).
Forward results are reported separately and labelled unseen.
