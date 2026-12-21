# Direction research pre-registration DIR-1 (frozen before any result, 21 Dec 2026)

Written after `DIAGNOSIS.md` and before any code touched returns. Any change after the first result is an
amendment, dated, with its reason, and cannot rescue a failed test. Holdout (on or after 2025-07-01) is never
read: the loader drops those rows and a test checks it.

## 1. Question
Can slow, non-obvious state variables (positioning, risk premia, attention, cross-asset risk appetite) predict
the next-day direction of Bitcoin and of gold, with abstention, better than a caller with the same up/down mix?
Separate designs per asset. Daily decisions, so realistic edges are detectable (DIAGNOSIS §2.4).

## 2. Clock, data, target
- Same clock as `research/timemachine/sim.py` (and `research/v3/INTERFACE.md`): one decision at 00:00 UTC on each
  panel day on which a new close of the asset became known; information = rows with `available_at` ≤ that moment
  (`pit.panel`).
- Target: the **executed** next-session return, as `sim.Data.ret_exec`: BTC (lag 0) close(d−1) → close(d);
  gold (lag 1) from the next close to the one after. "Up" means executed return > 0. Gold uses `y_gold_fut_lh`
  for the long history (identical closes to `y_gold_fut` where both exist).
- Series (store, development rows only): BTC `y_btc`; gold `y_gold_fut_lh`; `y_spx_lh`, `y_vix_lh`, `y_gld`,
  `b_btc_funding_8h_v`, `b_btc_oi_1d`, `d_btc_dvol_1d`, `g_gpr_1d`.
- Evaluation windows: BTC 2016-01-01 .. 2025-06-30; gold 2004-01-01 .. 2025-06-30. A test starts on the first
  decision date where its score exists.
- Data status (research/v3/DO_NOT_REPEAT.md §A): 2020-01 .. 2025-06 is **seen** (historical). Before 2020 is
  **fresher** for these variables (none of H2–H10 was tested on it). Results are reported per segment.

### 2b. Closest earlier failure and what is different (DO_NOT_REPEAT rule G1)
| Test | Closest failure | Why that failed | Change here |
|---|---|---|---|
| H1 | D5 Stage 1 market state; D13 gold trend | 6–24 h horizon, fitted many-feature models; gold has no trend | BTC only, documented premium, no fitting, daily decisions, abstention, judged on EH not hit rate |
| H2, H9 | D10 attention (GDELT) | event-conditioned, 1–10 day drift after news | unconditional daily state variable (trading-volume attention), thousands of decisions |
| H3 | none on direction (funding failed only as a volatility term) | — | positioning as a contrarian direction state |
| H4 | none on direction (DVOL failed as a vol term) | — | VRP as a risk-premium direction state |
| H5, H8 | D11 cross-market logistic on event days | event-day mechanism priced the same day | lagged cross-asset state every day, not event-conditioned |
| H7 | GPR failed as a volatility term only | — | GPR shock as a direction state for gold |
| H6, H10 | D4 thresholds, D14 learner, U ridge | fitted weights / tuned thresholds on noise | fixed signs, equal weights, abstention rule fixed here and never tuned (D15 respected) |

## 3. Scores (fixed signs; no fitted weights)
Standardisation: z(x) = (x − mean) / sd of the same raw feature over decisions in the previous 730 calendar days
(at least 250 values, otherwise missing), clipped to ±3. σ60 = sd of the asset's last 60 daily log returns.

| Test | Asset | Score s (larger = more bullish) | Literature basis |
|---|---|---|---|
| H1 Trend | BTC | mean over k ∈ {28, 91, 182} days of clip(log(C/C₋ₖ) / (σ60·√k), ±3) | Moskowitz, Ooi & Pedersen 2012; Liu & Tsyvinski 2021 |
| H2 Attention | BTC | + z(log(mean volume 7 d / mean volume 182 d)) | Liu & Tsyvinski 2021 (attention forecasts returns); Gervais et al. 2001 |
| H3 Crowding | BTC | − mean of available { z(mean 8h funding over last 7 d), z(log(OI_usd / OI_usd 28 d earlier)) } | Schmeling, Schrimpf & Todorov (BIS WP 1087) |
| H4 Variance risk premium | BTC | + z((DVOL/100)² − RV30²), RV30² = 365·mean(r²) over last 30 d | Bollerslev, Tauchen & Zhou 2009; Almeida et al. 2024 |
| H5 Risk appetite | BTC | mean of { + z(S&P 5-session log return), − z(VIX 5-session log change) } | cross-asset spillover (risk-on) |
| H6 Combined | BTC | mean of the available H1–H5 scores (each first divided by its own trailing 730-day sd, clip ±3); needs ≥ 2 | Campbell & Thompson 2008 (sign-restricted simple combination) |
| H7 Geopolitical risk | gold | + z(log(mean GPRD 7 d / mean GPRD 182 d)) | Baur & Smales 2020 |
| H8 Flight to safety | gold | mean of { − z(S&P 5-session log return), + z(VIX 5-session log change) } | Baur & Lucey 2010 (safe haven) |
| H9 Attention | gold | + z(log(mean GLD volume 5 sessions / mean 126 sessions)) | Gervais et al. 2001 high-volume premium |
| H10 Combined | gold | mean of available H7–H9 scores (as H6); needs ≥ 2 | as H6 |

Not tested (already failed, DIAGNOSIS §3): gold momentum, MA, 91-day real-yield/dollar changes, COT contrarian,
calm-vol; shock classes; news direction.

## 4. Abstention (fixed)
Call on D only if |s_D| ≥ the median of |s| over that test's decisions in the previous 365 calendar days (at least
120 values); call = sign(s_D). Otherwise abstain. Coverage is therefore about 50% by design.

## 5. Statistics and gate
- **Excess hit rate (primary)** on called days: EH = hit − [q·u + (1 − q)(1 − u)], q = share of up calls,
  u = share of up days among called days. It is the accuracy above a random caller with the same up/down mix on
  the same days, so abstention cannot win by skipping difficult periods or by leaning with the base rate.
- **p-value:** circular-shift test. Shift the call series (abstentions included) against the return series by
  every offset from 30 to n − 30 days; p = share of shifts with EH ≥ observed. Preserves autocorrelation.
- **Holm** over the 10 tests (H1–H10), one family.
- **Pass** requires all of: Holm p < 0.05; EH > 0 in both segments (before 2020 / 2020-01..2025-06; where a
  segment has < 100 calls, the two halves of the called days split at the median date); coverage ≥ 25%; ≥ 250 calls.
- **Baselines (reported):** always-up and trailing up-share on the same days; for BTC also EH of the 1-month
  momentum sign (sign of the 28-day return, the surviving BM rule) on the same called days, and the difference.
- **Nominated model per asset (fixed rule, not by P&L):** the combined test (H6 / H10) if it passes; otherwise the
  passing single test with the lowest Holm p; if none passes, none (the unified strategy keeps its baseline).
- **Forecast file for the unified thread:** `out/forecasts_<asset>.csv` per research/v3/INTERFACE.md, every test as a
  `model` (`dir1_H1` …): p_up_h = walk-forward logistic σ(a + b·s) on executed h-session returns (h = 1, 5, 21),
  refit at each month start on all past decisions whose outcome is known (≥ 500, else trailing up-share);
  abstain_h = the §4 rule. Frozen variants (`_frozen`) fit once on decisions up to 2019-12-31 (only where ≥ 500
  exist then). Scores before the evaluation window are exported for warm-up only.
- **Reported, not gating:** raw hit rate and always-up hit rate on the same days; Brier skill of a walk-forward
  logistic p(up) = σ(a + b·s) refit monthly on all past decisions (≥ 500) vs trailing 730-day climatology;
  long-short and long-flat returns of the calls with 0.18% round-trip cost per change of position; Sharpe; max
  drawdown; no-abstention versions. None of these can rescue a failed test.
- Prior expectation: most fail (DIAGNOSIS §2.4 power table).

## 6. AI news reader (V2-R2): forward-only protocol
No historical test: LLM back-tests inside the model's training window are barred (rule 5), the reader cannot run in
this container, and MINT's only post-cutoff headline archive lies in the locked holdout.
Forward test, started only when the reader runs live and the user approves:
- Per asset per day, reader feature = net signed count of reader-classified "asset-relevant, new, directional
  mechanism" items published in the previous 24 h (sign from the reader's mechanism field), standardised as §3.
- Compare H6 (BTC) / H10 (gold) with and without the reader feature added as an equal-weight component; same §4
  abstention and §5 EH statistic, one-sided paired circular-shift test on the EH difference.
- First look after 250 called days per asset; verdict at 600 called days (about 2–3 years). Earlier looks are
  descriptive only. Until then the reader's direction value is unproven, and no reply may claim otherwise.

## 7. Outputs
`research/direction/dir1.py` (code), `test_dir1.py` (holdout and clock tests), `out/dir1.json`, `RESULTS.md`.
