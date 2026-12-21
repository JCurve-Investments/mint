# Gold strategy study: pre-registration (GOLD-PREREG-1)

Written and committed on 2026-12-21, **before any strategy was tested**. Paper research only: no orders, no credentials, no paid data.

Before this file was written I fetched the long-history data (`research/gold/data_gold.py`). I checked only first and last dates, row counts, that the new gold series matches the existing `y_gold_fut` exactly where they overlap, and that there are no gaps longer than 5 days. I computed no signals and no strategy returns. Nothing below may be changed after results are seen. Any extra analysis is labelled **exploratory** in the report.

## 1. Samples
| Sample | Nominal | Evaluation window (all hypotheses) | Status |
|---|---|---|---|
| A (new pre-sample) | 2000-01-01 .. 2019-12-31 | **2003-07-01 .. 2019-12-31** | never used before in MINT |
| B (development) | 2020-01-01 .. 2025-06-30 | 2020-01-01 .. 2025-06-30 | **already seen**: round 2 tested trend and factor ideas here |
| Holdout | 2025-07-01 onward | not used | locked in code; the new `_lh` series physically stop at 2025-06-30 |

Why sample A starts in July 2003:
- Yahoo GC=F starts on 2000-08-29.
- The 12-month signals need a year of history.
- FRED DFII10 (real yield) starts on 2003-01-02, so its 3-month change exists from about April 2003.

A common window keeps every hypothesis comparable. 2000-08 to 2003-06 is warm-up only.

Secondary, descriptive only (not part of the pass rule): the price-only hypotheses G1, G2 and G6 on 2001-09-01 .. 2019-12-31.

Sample A is the genuinely new evidence. Sample B is not clean out-of-sample: several of these rules were already looked at there.

## 2. Data (point-in-time store, every row has `available_at`)
| Series | Source | First | Rule |
|---|---|---|---|
| `y_gold_fut_lh` | Yahoo GC=F (continuous front month, unadjusted) | 2000-08-29 | bar for D available D+1 00:00 UTC |
| `y_dxy_lh` | Yahoo DX-Y.NYB | 2000-01-03 | same |
| `y_vix_lh` | Yahoo ^VIX | 2000-01-03 | same (used by the learning engine only) |
| `y_irx_lh` | Yahoo ^IRX | 2000-01-03 | same (funding sensitivity only) |
| `f_dfii10_lh` | FRED DFII10 | 2003-01-02 | value for D available next business day 22:00 UTC |
| `c_gold_cot_legacy_lh` | CFTC legacy futures-only, gold 088691 | 1986-01-15 | Tuesday D available D+4 00:00 UTC; holiday weeks D+7; report dates before 2001: D+14 |

All `_lh` files drop every row dated 2025-07-01 or later before they are saved.

Gaps, stated honestly:
- No free daily gold futures before 2000-08 (the FRED LBMA fix series was withdrawn).
- No real-yield series before 2003.
- CFTC "managed money" positions only start in 2006, so COT uses the **legacy non-commercial** net position over open interest for the whole study.
- **Gold carry (Kraken PAXG perp funding) has no usable history:** the funding API covers only about the last year, which is in the holdout. Carry is left to forward paper testing only.

## 3. Execution and costs (identical to `sim.ASSETS["gold"]`)
- **Decisions.** One decision per new close, on the 00:00 UTC clock. Gold fills at the **next** close (lag 1) and earns from that close to the following one.
- **Costs per unit of exposure traded:**
  - fee 0.05%;
  - slippage 0.07%;
  - extra slippage of 0.02 × daily volatility (EWMA, 20-day half-life).
- **Funding.** Longs pay 5%/yr and shorts receive 5%/yr, charged every calendar day the position is held.
- **2× cost stress.** Fee, slippage and volatility slippage are all doubled.
- **Funding sensitivity (secondary).** Funding = 13-week T-bill yield (^IRX, point-in-time) + 0.5%/yr, in place of the flat 5%.
- **Not modelled:** exchange or counterparty risk; PAXG token basis versus COMEX; futures roll mechanics beyond what the continuous GC=F series contains.

## 4. Hypotheses (13 tests in one family; signs fixed in advance)
Common definitions:
- `vs` = `sim.vol_scale(D, 0.12)`: a 12%/yr vol target, EWMA 20-day half-life, exposure capped at 1.
- No-trade band of 0.1 unless stated otherwise.
- All lookbacks are calendar days on the daily panel, as in `sim.py`.
- Every input is known at the decision.
- Long-flat overlays use exposure `vs × (1 + c) / 2`, where c ∈ {−1, 0, +1} is the signal's sign.

| ID | Hypothesis | Exact rule |
|---|---|---|
| G1a / G1b / G1c | Time-series momentum, **long-short** | `sign(px/px[-k] − 1) × vs`, k = 30, 91, 365 |
| G1d / G1e / G1f | Time-series momentum, **long-flat** | `max(sign, 0) × vs`, k = 30, 91, 365 |
| G2a | Trend filter, MA 50/200 long-flat | exposure 1 if SMA50 > SMA200, else 0 (no vol target, band 0; as `sim.benchmarks`) |
| G2b | Trend filter, 10-month SMA long-flat | On the first decision day of each month: exposure 1 if the last month-end close > the mean of the last 10 month-end closes, else 0 (no vol target, band 0) |
| G3 | Real yields, sign **negative** | Δ = DFII10 − DFII10 91 days earlier; c = −sign(Δ); `vs × (1+c)/2` |
| G4 | US dollar, sign **negative** | Δ = DXY/DXY[−91] − 1; c = −sign(Δ); `vs × (1+c)/2` |
| G5 | Speculator crowding, **contrarian** | x = (non-commercial long − short) / open interest; z = (x − mean) / sd over the trailing 1095 days (more than 500 values needed); c = −1 if z > 1, +1 if z < −1, else 0; `vs × (1+c)/2` |
| G6 | Calm-volatility filter, sign **positive** | vol = EWMA 20-day half-life; med = median of vol over the previous 365 days (more than 100 values needed); c = +1 if vol < med, else −1; `vs × (1+c)/2` |
| G7 | Equal-weight combination of G1–G6 signs | g1 = mean of the 30/91/365-day momentum signs; g2 = mean(sign(SMA50 − SMA200), 10-month signal as ±1); g3..g6 = c above; G = mean(g1..g6), a missing input counts as 0; `vs × (1+G)/2` |

Benchmarks (not tested):
- buy-and-hold: exposure 1;
- vol-targeted hold: `vs`, band 0.1.

## 5. Metrics (same method as `research/timemachine/study.py`)
- **Net daily returns** after fees, slippage, volatility slippage and funding.
- **Alpha.** The intercept of an OLS of the strategy's daily net returns on buy-and-hold daily net returns over the same window, × 365.
- **90% CI.** Block bootstrap: 20-day blocks, 2000 reps, fixed seed 20261221.
- **p-values:**
  - one-sided p₁ = share of bootstrap alphas ≤ 0;
  - the two-sided p is also reported.
- **Holm correction.** Applied to p₁ across the 13 tests, separately in each sample, at a one-sided family level of 0.05. "Holm-adjusted p₁ < 0.05" is the same as "Holm-adjusted 90% CI lower bound > 0".
- **Also reported:**
  - Sharpe (daily mean / sd × √365), compared with vol-targeted hold;
  - max drawdown, total and CAGR;
  - exposure, cost and funding per year;
  - by calendar year;
  - by regime;
  - 2× cost stress (alpha, CI, Sharpe);
  - funding sensitivity.
- **Regimes** (defined in advance, as `engine.regime_codes`, using only data known at the decision):
  - **High-vol:** vol above the 80th percentile of the previous 365 days.
  - Otherwise, by the 182-day price change: **Bull** above +10%, **Bear** below −10%, **Sideways** in between.
  - Reported as the annualised mean net return of the strategy and of buy-and-hold in each regime.

## 6. Pass rule (fixed)
A hypothesis **passes** only if both conditions hold:
1. **Alpha.** Either:
   - Holm-adjusted p₁ < 0.05 in sample A **and** alpha point estimate > 0 in sample B; **or**
   - Holm-adjusted p₁ < 0.05 in sample B **and** alpha > 0 in sample A.
2. **Sharpe.** Sharpe is above vol-targeted hold's Sharpe in **both** A and B.

The 2× cost stress and the funding sensitivity are reported as robustness flags. They do not rescue a failure.

Even a pass is evidence for a **forward paper test**, not proof. Sample B has been seen before, and the holdout stays locked until the project's single T8 opening.

## 7. Self-learning engine on the longer history
- **Run.** `engine.simulate("gold")` on the long-history data:
  - quarterly checkpoints from 2003-07-01;
  - the same factors, prior, adoption gate and costs as T6;
  - the `cot_crowding` factor uses the legacy non-commercial net position.
- **Primary comparison.** Default engine (long-short): learner minus frozen twin. This is the alpha of the daily difference regressed on buy-and-hold, with a 90% block-bootstrap CI, on windows A, B and A+B.
- **Secondary.** The long-flat variant.
- **"Learning adds alpha"** only if the CI lower bound is > 0.

## 8. Commitments
- No parameter, sign, window or threshold above is changed after results are seen.
- Every result is reported, including failures.
- Nothing dated 2025-07-01 or later is read or reported.
