# Gold strategy study on 2003–2025 history (GOLD-PREREG-1)

**Historical simulation, paper research only.** Sample A (Jul 2003 – Dec 2019) was never used before in MINT. Sample B (Jan 2020 – Jun 2025) is the development period, which earlier rounds already looked at, so it is not clean out-of-sample. The holdout (Jul 2025 onward) stayed locked. Rules, signs, costs and the pass rule were fixed in `GOLD_PREREG.md` (committed before any test). Nothing here is proof of future performance.

## Plain-English summary

**No pre-registered gold strategy passed.** None of the 13 tests has significant alpha in either sample after Holm correction. The Holm-adjusted p₁ is 1.00 for every test in both samples; the smallest raw p₁ is 0.22 (G7 in sample A). None beats vol-targeted hold on Sharpe in both samples.

1. **Trend following does not add alpha on gold.**
   - Long-horizon trend (12-month momentum, MA 50/200, 10-month SMA) has small positive alpha in sample A (+0.8 to +1.1%/yr). All the intervals are wide and include zero.
   - MA 50/200 long-flat is the only test with a positive alpha point estimate in both samples: A +1.0%/yr [−2.3, +4.6], B +2.9%/yr [−1.8, +7.5]. It fails the Sharpe condition in A (0.31 vs 0.34 for vol-targeted hold).
   - What MA 50/200 did in both samples was **cut drawdowns**. In A it fell −44% against −56% for buy-and-hold. In B it fell −20% against −30%. That is risk reduction, not added return.
   - The 10-month SMA did not cut drawdowns in B: −42% against −30%.
2. **Short-horizon momentum on gold lost money in both samples.**
   - 1-month long-short alpha: A −6.2%/yr [−11.1, −1.1]; B −11.8%/yr [−20.9, −4.0].
   - 1-month long-flat: A −2.7 [−5.4, −0.1]; B −6.0 [−10.9, −1.9].
   - This is a robust *negative* result: do not trade gold on 1-month trend. (Testing the reverse, short-term mean reversion, would be a new hypothesis. It cannot be confirmed on these same samples.)
3. **The macro signals do not time gold.**
   - Real yields (G3): A −0.6, B −3.5.
   - Dollar (G4): A −0.2, B −4.8 [−9.2, −0.4].
   - COT crowding (G5): A +0.1, B −0.6.
   - Calm-volatility filter (G6): A −0.5, B −1.8.

   The well-known link between gold and real yields or the dollar holds *at the same time*, not as a 3-month-lagged signal that can be traded.
4. **The equal-weight combination (G7)** had the best Sharpe in A: 0.36 against 0.34 for vol-targeted hold, and 0.31 for buy-and-hold, with max drawdown −35% against −56%. Its alpha was +0.7 [−0.8, +2.2] in A but −2.1 [−4.2, −0.5] in B.
5. **Self-learning still adds nothing on gold with 22 years of data.** The T6 engine, run from 2003, adopted 13 of 87 quarterly proposals.
   - Learner minus frozen twin (long-short): A −1.37%/yr [−4.65, +1.45]; B +0.97 [−3.28, +5.43]; A+B −0.82 [−3.49, +1.58].
   - Long-flat: A+B −0.94 [−2.52, +0.55].
   - It again learned mainly a standing long tilt (`long_bias` 0.49 in the final weights).
6. **Robustness.**
   - Doubling costs makes every alpha worse.
   - Replacing the flat 5%/yr funding with the T-bill rate + 0.5% raises all Sharpe ratios (buy-and-hold in A rises from 0.31 to 0.49) but leaves the alphas almost unchanged. The flat 5% funding assumption is a large drag on any long gold position in 2003–2019, a low-rate era.
   - Sample B reproduces the round-2 numbers exactly (MA 50/200 alpha +2.85 versus +2.9; buy-and-hold +65%), which checks the new long-history data against the existing pipeline.

**Bottom line:** in 22 years of point-in-time history, timing gold with trend, macro, positioning or volatility signals did not beat simply holding it at the same exposure. Gold's best use in MINT is as a **risk-controlled holding**: vol-targeted, optionally with a slow trend filter to cap drawdowns. It is not an alpha source, unless the forward-only carry test shows otherwise.

## Method (short)
- **Costs.** The gold cost model from `sim.py`:
  - fee 0.05% + slippage 0.07% + 0.02 × daily volatility per unit traded;
  - funding 5%/yr paid by longs and received by shorts;
  - fills at the close after the decision.
- **Alpha** = the annualised intercept of daily net returns regressed on buy-and-hold net returns: what holding gold at the same beta cannot explain.
- **90% CI.** 20-day block bootstrap, 2000 reps.
- **p₁** = one-sided bootstrap p for alpha > 0. Holm is applied across the 13 tests, within each sample.
- **Pass rule.** Holm p₁ < 0.05 in one sample and alpha > 0 in the other, **and** Sharpe above vol-targeted hold in both samples.

## Sample A (2003-07 – 2019-12)

| Strategy | Total | CAGR | Sharpe | Max DD | Expo | Beta | Alpha %/yr [90% CI] | p₁ Holm | 2× cost alpha | 2× cost Sharpe | T-bill funding alpha |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Buy and hold | +90% | +4.0% | 0.31 | -56% | 1.00 | 1.00 | +0.0 [+0.0, +0.0] | – | +0.0 | 0.31 | +0.0 |
| Vol-targeted hold | +71% | +3.3% | 0.34 | -49% | 0.74 | 0.62 | +0.5 [-1.0, +2.0] | – | +0.4 | 0.33 | +0.9 |
| G1a TSMOM 1m long-short | -66% | -6.3% | -0.48 | -72% | 0.75 | 0.07 | -6.2 [-11.1, -1.1] | 1.000 | -11.4 | -0.91 | -6.2 |
| G1b TSMOM 3m long-short | -21% | -1.4% | -0.06 | -48% | 0.75 | 0.12 | -1.4 [-6.0, +3.6] | 1.000 | -4.4 | -0.31 | -1.4 |
| G1c TSMOM 12m long-short | +35% | +1.8% | 0.21 | -41% | 0.74 | 0.26 | +1.1 [-3.6, +5.5] | 1.000 | -0.1 | 0.11 | +0.9 |
| G1d TSMOM 1m long-flat | -18% | -1.2% | -0.09 | -54% | 0.42 | 0.35 | -2.7 [-5.4, -0.1] | 1.000 | -5.4 | -0.38 | -2.6 |
| G1e TSMOM 3m long-flat | +22% | +1.2% | 0.17 | -40% | 0.46 | 0.37 | -0.4 [-2.9, +2.2] | 1.000 | -1.9 | 0.01 | -0.2 |
| G1f TSMOM 12m long-flat | +58% | +2.8% | 0.33 | -41% | 0.51 | 0.44 | +0.8 [-1.6, +3.1] | 1.000 | +0.2 | 0.27 | +0.9 |
| G2a MA 50/200 long-flat | +75% | +3.5% | 0.31 | -44% | 0.67 | 0.61 | +1.0 [-2.3, +4.6] | 1.000 | +0.7 | 0.29 | +1.1 |
| G2b 10-month SMA long-flat | +72% | +3.4% | 0.30 | -48% | 0.69 | 0.64 | +0.8 [-2.4, +4.2] | 1.000 | +0.6 | 0.29 | +0.8 |
| G3 Real yields (-) | +17% | +1.0% | 0.15 | -43% | 0.41 | 0.36 | -0.6 [-3.3, +2.2] | 1.000 | -2.3 | -0.04 | -0.4 |
| G4 Dollar 3m (-) | +20% | +1.1% | 0.17 | -32% | 0.38 | 0.30 | -0.2 [-2.5, +2.3] | 1.000 | -1.7 | -0.01 | -0.0 |
| G5 COT crowding (contrarian) | +32% | +1.7% | 0.27 | -28% | 0.37 | 0.33 | +0.1 [-1.7, +1.9] | 1.000 | -0.4 | 0.20 | +0.2 |
| G6 Calm-vol filter (+) | +14% | +0.8% | 0.13 | -52% | 0.47 | 0.31 | -0.5 [-3.5, +2.4] | 1.000 | -1.4 | 0.03 | +0.1 |
| G7 Equal-weight G1-G6 signs | +48% | +2.4% | 0.36 | -35% | 0.44 | 0.35 | +0.7 [-0.8, +2.2] | 1.000 | +0.1 | 0.28 | +0.9 |

## Sample B (2020-01 – 2025-06)

| Strategy | Total | CAGR | Sharpe | Max DD | Expo | Beta | Alpha %/yr [90% CI] | p₁ Holm | 2× cost alpha | 2× cost Sharpe | T-bill funding alpha |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Buy and hold | +65% | +9.5% | 0.62 | -30% | 1.00 | 1.00 | +0.0 [+0.0, +0.0] | – | +0.0 | 0.62 | +0.0 |
| Vol-targeted hold | +41% | +6.4% | 0.57 | -23% | 0.76 | 0.71 | -0.5 [-2.4, +1.0] | – | -0.6 | 0.55 | -0.5 |
| G1a TSMOM 1m long-short | -43% | -9.7% | -0.75 | -53% | 0.76 | 0.23 | -11.8 [-20.9, -4.0] | 1.000 | -17.6 | -1.20 | -12.1 |
| G1b TSMOM 3m long-short | -11% | -2.1% | -0.11 | -38% | 0.76 | 0.35 | -5.1 [-12.9, +2.4] | 1.000 | -7.3 | -0.29 | -5.6 |
| G1c TSMOM 12m long-short | +10% | +1.7% | 0.20 | -38% | 0.76 | 0.44 | -2.2 [-8.4, +4.0] | 1.000 | -3.8 | 0.07 | -2.8 |
| G1d TSMOM 1m long-flat | -8% | -1.5% | -0.10 | -33% | 0.46 | 0.47 | -6.0 [-10.9, -1.9] | 1.000 | -8.9 | -0.39 | -6.1 |
| G1e TSMOM 3m long-flat | +14% | +2.4% | 0.28 | -27% | 0.51 | 0.53 | -2.6 [-6.7, +1.1] | 1.000 | -3.8 | 0.17 | -2.9 |
| G1f TSMOM 12m long-flat | +26% | +4.3% | 0.44 | -29% | 0.58 | 0.58 | -1.2 [-4.6, +2.0] | 1.000 | -2.1 | 0.36 | -1.5 |
| G2a MA 50/200 long-flat | +74% | +10.6% | 0.74 | -20% | 0.74 | 0.79 | +2.9 [-1.8, +7.5] | 1.000 | +2.6 | 0.73 | +2.5 |
| G2b 10-month SMA long-flat | +21% | +3.5% | 0.30 | -42% | 0.76 | 0.83 | -4.1 [-8.6, +0.4] | 1.000 | -4.5 | 0.27 | -4.5 |
| G3 Real yields (-) | -2% | -0.3% | 0.01 | -28% | 0.33 | 0.34 | -3.5 [-8.1, +0.7] | 1.000 | -5.2 | -0.20 | -3.4 |
| G4 Dollar 3m (-) | -8% | -1.6% | -0.15 | -28% | 0.34 | 0.34 | -4.8 [-9.2, -0.4] | 1.000 | -6.4 | -0.34 | -4.9 |
| G5 COT crowding (contrarian) | +14% | +2.5% | 0.39 | -16% | 0.37 | 0.31 | -0.6 [-3.6, +2.3] | 1.000 | -0.9 | 0.35 | -0.6 |
| G6 Calm-vol filter (+) | +6% | +1.1% | 0.17 | -22% | 0.42 | 0.32 | -1.8 [-7.1, +2.6] | 1.000 | -3.0 | 0.04 | -1.6 |
| G7 Equal-weight G1-G6 signs | +11% | +1.9% | 0.29 | -21% | 0.43 | 0.40 | -2.1 [-4.2, -0.5] | 1.000 | -2.8 | 0.19 | -2.1 |

## Verdict per hypothesis (pre-registered pass rule)

| Test | Alpha A [90% CI] | p₁ Holm A | Alpha B [90% CI] | p₁ Holm B | Sharpe A vs VT hold | Sharpe B vs VT hold | Result |
|---|---|---|---|---|---|---|---|
| G1a TSMOM 1m long-short | -6.2 [-11.1, -1.1] | 1.000 | -11.8 [-20.9, -4.0] | 1.000 | -0.48 vs 0.34 | -0.75 vs 0.57 | fail |
| G1b TSMOM 3m long-short | -1.4 [-6.0, +3.6] | 1.000 | -5.1 [-12.9, +2.4] | 1.000 | -0.06 vs 0.34 | -0.11 vs 0.57 | fail |
| G1c TSMOM 12m long-short | +1.1 [-3.6, +5.5] | 1.000 | -2.2 [-8.4, +4.0] | 1.000 | 0.21 vs 0.34 | 0.20 vs 0.57 | fail |
| G1d TSMOM 1m long-flat | -2.7 [-5.4, -0.1] | 1.000 | -6.0 [-10.9, -1.9] | 1.000 | -0.09 vs 0.34 | -0.10 vs 0.57 | fail |
| G1e TSMOM 3m long-flat | -0.4 [-2.9, +2.2] | 1.000 | -2.6 [-6.7, +1.1] | 1.000 | 0.17 vs 0.34 | 0.28 vs 0.57 | fail |
| G1f TSMOM 12m long-flat | +0.8 [-1.6, +3.1] | 1.000 | -1.2 [-4.6, +2.0] | 1.000 | 0.33 vs 0.34 | 0.44 vs 0.57 | fail |
| G2a MA 50/200 long-flat | +1.0 [-2.3, +4.6] | 1.000 | +2.9 [-1.8, +7.5] | 1.000 | 0.31 vs 0.34 | 0.74 vs 0.57 | fail |
| G2b 10-month SMA long-flat | +0.8 [-2.4, +4.2] | 1.000 | -4.1 [-8.6, +0.4] | 1.000 | 0.30 vs 0.34 | 0.30 vs 0.57 | fail |
| G3 Real yields (-) | -0.6 [-3.3, +2.2] | 1.000 | -3.5 [-8.1, +0.7] | 1.000 | 0.15 vs 0.34 | 0.01 vs 0.57 | fail |
| G4 Dollar 3m (-) | -0.2 [-2.5, +2.3] | 1.000 | -4.8 [-9.2, -0.4] | 1.000 | 0.17 vs 0.34 | -0.15 vs 0.57 | fail |
| G5 COT crowding (contrarian) | +0.1 [-1.7, +1.9] | 1.000 | -0.6 [-3.6, +2.3] | 1.000 | 0.27 vs 0.34 | 0.39 vs 0.57 | fail |
| G6 Calm-vol filter (+) | -0.5 [-3.5, +2.4] | 1.000 | -1.8 [-7.1, +2.6] | 1.000 | 0.13 vs 0.34 | 0.17 vs 0.57 | fail |
| G7 Equal-weight G1-G6 signs | +0.7 [-0.8, +2.2] | 1.000 | -2.1 [-4.2, -0.5] | 1.000 | 0.36 vs 0.34 | 0.29 vs 0.57 | fail |

## By regime, sample A (annualised mean net return, strategy / buy-and-hold, %/yr)

| Strategy | Bull | Bear | Sideways | High-vol |
|---|---|---|---|---|
| Buy and hold | +4 / +4 | -28 / -28 | +7 / +7 | +10 / +10 |
| Vol-targeted hold | +4 / +4 | -18 / -28 | +5 / +7 | +6 / +10 |
| G1a TSMOM 1m long-short | -7 / +4 | +10 / -28 | -7 / +7 | -6 / +10 |
| G1b TSMOM 3m long-short | -2 / +4 | +8 / -28 | -1 / +7 | -0 / +10 |
| G1c TSMOM 12m long-short | +2 / +4 | +17 / -28 | +2 / +7 | +2 / +10 |
| G1d TSMOM 1m long-flat | -2 / +4 | -4 / -28 | -1 / +7 | +0 / +10 |
| G1e TSMOM 3m long-flat | +1 / +4 | -5 / -28 | +2 / +7 | +3 / +10 |
| G1f TSMOM 12m long-flat | +3 / +4 | -0 / -28 | +4 / +7 | +4 / +10 |
| G2a MA 50/200 long-flat | +4 / +4 | +0 / -28 | +5 / +7 | +4 / +10 |
| G2b 10-month SMA long-flat | +4 / +4 | -1 / -28 | +5 / +7 | +5 / +10 |
| G3 Real yields (-) | +2 / +4 | -22 / -28 | +3 / +7 | +3 / +10 |
| G4 Dollar 3m (-) | +2 / +4 | -12 / -28 | +4 / +7 | -2 / +10 |
| G5 COT crowding (contrarian) | +2 / +4 | -17 / -28 | +3 / +7 | +3 / +10 |
| G6 Calm-vol filter (+) | +5 / +4 | -17 / -28 | +2 / +7 | -0 / +10 |
| G7 Equal-weight G1-G6 signs | +3 / +4 | -10 / -28 | +4 / +7 | +3 / +10 |
Share of days: Bull 21%, Bear 5%, Sideways 53%, High-vol 22%

## By regime, sample B

| Strategy | Bull | Bear | Sideways | High-vol |
|---|---|---|---|---|
| Buy and hold | +24 / +24 | -10 / -10 | +5 / +5 | +13 / +13 |
| Vol-targeted hold | +17 / +24 | -10 / -10 | +4 / +5 | +6 / +13 |
| G1a TSMOM 1m long-short | +12 / +24 | -23 / -10 | -15 / +5 | -16 / +13 |
| G1b TSMOM 3m long-short | +15 / +24 | +8 / -10 | -11 / +5 | -2 / +13 |
| G1c TSMOM 12m long-short | +16 / +24 | +10 / -10 | -4 / +5 | -0 / +13 |
| G1d TSMOM 1m long-flat | +14 / +24 | -16 / -10 | -5 / +5 | -5 / +13 |
| G1e TSMOM 3m long-flat | +17 / +24 | +0 / -10 | -3 / +5 | +2 / +13 |
| G1f TSMOM 12m long-flat | +16 / +24 | +1 / -10 | +0 / +5 | +3 / +13 |
| G2a MA 50/200 long-flat | +24 / +24 | +0 / -10 | +6 / +5 | +10 / +13 |
| G2b 10-month SMA long-flat | +24 / +24 | +0 / -10 | -7 / +5 | +8 / +13 |
| G3 Real yields (-) | +9 / +24 | +0 / -10 | -6 / +5 | +3 / +13 |
| G4 Dollar 3m (-) | +3 / +24 | -5 / -10 | -6 / +5 | +4 / +13 |
| G5 COT crowding (contrarian) | +5 / +24 | -10 / -10 | +3 / +5 | +2 / +13 |
| G6 Calm-vol filter (+) | +4 / +24 | +1 / -10 | +1 / +5 | +0 / +13 |
| G7 Equal-weight G1-G6 signs | +9 / +24 | -3 / -10 | -1 / +5 | +2 / +13 |
Share of days: Bull 24%, Bear 5%, Sideways 47%, High-vol 24%

## By calendar year (net total %)

| Strategy | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Buy and hold | +18 | -4 | +18 | +12 | +30 | -2 | +21 | +21 | +8 | -0 | -31 | -8 | -14 | +3 | +8 | -7 | +13 | +21 | -12 | -2 | +4 | +24 | +21 |
| Vol-targeted hold | +12 | -2 | +16 | +8 | +21 | -0 | +15 | +18 | +13 | -2 | -24 | -9 | -12 | +2 | +6 | -7 | +12 | +11 | -10 | -2 | +4 | +20 | +15 |
| G1a TSMOM 1m long-short | +0 | -13 | -12 | -0 | +7 | -4 | -10 | -5 | +12 | +2 | -2 | -18 | -24 | -18 | -15 | -9 | +13 | -15 | -23 | -7 | -9 | -6 | +10 |
| G1b TSMOM 3m long-short | +8 | -4 | -10 | -2 | +10 | -6 | +4 | -1 | +14 | -2 | +18 | -14 | -22 | +7 | -15 | +0 | +1 | +9 | -24 | -0 | -11 | +12 | +6 |
| G1c TSMOM 12m long-short | +12 | -2 | +12 | +8 | +15 | -8 | +0 | +18 | +13 | -22 | +24 | +3 | +6 | -19 | -5 | -13 | +4 | +11 | -10 | -18 | -3 | +20 | +15 |
| G1d TSMOM 1m long-flat | +7 | -8 | +1 | +5 | +14 | -2 | +3 | +6 | +13 | +1 | -13 | -14 | -18 | -9 | -4 | -8 | +13 | -2 | -16 | -4 | -3 | +7 | +12 |
| G1e TSMOM 3m long-flat | +10 | -3 | +2 | +3 | +16 | -3 | +9 | +8 | +13 | -1 | -5 | -11 | -16 | +4 | -4 | -4 | +7 | +10 | -17 | -0 | -4 | +16 | +11 |
| G1f TSMOM 12m long-flat | +12 | -2 | +14 | +8 | +18 | -5 | +8 | +18 | +13 | -13 | -2 | -2 | -2 | -9 | +1 | -10 | +8 | +11 | -9 | -9 | +0 | +20 | +15 |
| G2a MA 50/200 long-flat | +18 | -12 | +20 | +3 | +27 | -16 | +25 | +21 | +8 | -9 | -1 | -11 | -7 | +1 | -8 | -2 | +13 | +15 | -7 | +5 | +3 | +24 | +21 |
| G2b 10-month SMA long-flat | +18 | -6 | +17 | +0 | +30 | -10 | +21 | +21 | +8 | -9 | -2 | -15 | -5 | -9 | -0 | -4 | +13 | +14 | -17 | -12 | -3 | +24 | +21 |
| G3 Real yields (-) | +8 | -0 | +1 | -5 | +19 | +2 | +8 | +8 | +16 | -3 | -19 | -7 | -7 | +3 | -9 | -1 | +11 | +6 | -16 | -2 | -6 | +16 | +4 |
| G4 Dollar 3m (-) | +5 | -5 | -3 | +3 | +25 | -7 | +13 | +14 | +10 | -2 | -15 | -0 | -10 | +0 | +0 | -2 | -0 | +0 | -14 | +1 | -7 | +7 | +5 |
| G5 COT crowding (contrarian) | +1 | +0 | +6 | +6 | +9 | +2 | +2 | +9 | +4 | +3 | -25 | +2 | -2 | +5 | +8 | -5 | +7 | +2 | -2 | -2 | +8 | +6 | +3 |
| G6 Calm-vol filter (+) | +8 | +1 | +2 | +0 | +19 | +0 | +15 | +15 | +16 | -3 | -24 | -12 | -11 | -12 | +6 | -5 | +7 | +11 | -10 | -4 | -1 | +11 | +2 |
| G7 Equal-weight G1-G6 signs | +7 | -1 | +6 | +4 | +19 | -1 | +10 | +13 | +12 | -2 | -13 | -6 | -8 | -1 | -0 | -3 | +9 | +6 | -11 | -2 | -2 | +13 | +7 |

## Secondary (descriptive): price-only rules on 2001-09 – 2019-12

| Strategy | Sharpe | Max DD | Alpha [90% CI] |
|---|---|---|---|
| Buy and hold | 0.34 | -56% | +0.0 [+0.0, +0.0] |
| Vol-targeted hold | 0.39 | -49% | +0.9 [-0.7, +2.2] |
| G1a TSMOM 1m long-short | -0.33 | -72% | -4.5 [-9.5, -0.2] |
| G1b TSMOM 3m long-short | -0.17 | -48% | -2.9 [-7.2, +2.2] |
| G1c TSMOM 12m long-short | 0.23 | -41% | +1.0 [-3.1, +5.5] |
| G1d TSMOM 1m long-flat | 0.05 | -54% | -1.8 [-4.6, +0.6] |
| G1e TSMOM 3m long-flat | 0.13 | -40% | -1.1 [-3.4, +1.6] |
| G1f TSMOM 12m long-flat | 0.37 | -41% | +1.0 [-1.2, +3.2] |
| G2a MA 50/200 long-flat | 0.30 | -44% | +0.4 [-3.0, +3.6] |
| G2b 10-month SMA long-flat | 0.34 | -48% | +0.9 [-2.3, +4.1] |
| G6 Calm-vol filter (+) | 0.28 | -52% | +0.7 [-2.6, +3.4] |

## Self-learning engine on the long history

The T6 engine (`engine.simulate`) ran with quarterly checkpoints from Jul 2003. It used the same factors, prior, adoption gate and costs as T6. COT uses the legacy non-commercial net position.

| Variant | Window | Learner Sharpe | Frozen Sharpe | Learner alpha | Frozen alpha | Learner − frozen alpha %/yr [90% CI] | p₁ |
|---|---|---|---|---|---|---|---|
| long_short | A | 0.14 | 0.12 | -1.3 | +0.1 | -1.4 [-4.7, +1.4] | 0.777 |
| long_short | B | 0.56 | 0.26 | -0.4 | -1.3 | +1.0 [-3.3, +5.4] | 0.356 |
| long_short | A+B | 0.26 | 0.16 | -0.9 | -0.1 | -0.8 [-3.5, +1.6] | 0.708 |
| long_short | checkpoints | 13 of 87 adopted (2004-07-01, 2005-10-03, 2006-04-01, 2006-10-02, 2008-07-01, 2008-10-01, 2013-01-01, 2014-01-01, 2015-01-01, 2015-04-01, 2015-10-01, 2016-01-01…) | | | | | |
| long_flat | A | 0.14 | 0.24 | -1.3 | +0.2 | -1.4 [-3.4, +0.3] | 0.915 |
| long_flat | B | 0.56 | 0.41 | -0.4 | -0.8 | +0.5 [-2.3, +3.4] | 0.386 |
| long_flat | A+B | 0.26 | 0.29 | -0.9 | +0.1 | -0.9 [-2.5, +0.6] | 0.854 |
| long_flat | checkpoints | 13 of 87 adopted (2005-04-01, 2006-01-04, 2006-04-01, 2006-10-02, 2008-07-01, 2008-10-01, 2013-01-01, 2014-01-01, 2015-01-01, 2015-04-01, 2015-10-01, 2016-01-01…) | | | | | |

## Most promising next directions (none of these is a result yet)
1. **PAXG carry, forward only.**
   - Why: it is the one gold return source that history cannot test (Kraken funding exists only inside the holdout).
   - How: a pre-registered forward paper test, like BTC carry.
2. **Fix the gold financing assumption before any forward gold portfolio.**
   - Why: the flat 5%/yr funding dominates long-run gold results, and a T-bill-based cost changes Sharpe a lot.
   - How: use real PAXG perp funding going forward. For history, use a T-bill-linked rate.
3. **Use gold as a diversifier, not an alpha sleeve.**
   - Why: MA 50/200 cut gold drawdowns by 10–12 points in both samples, at a similar (A) or better (B) Sharpe. The 10-month SMA did not do this in B.
   - How: a pre-registered *portfolio* test (gold vol-targeted or MA-filtered next to the BTC sleeves), scored on drawdown and correlation, not alpha.
4. **Short-term reversal on gold (exploratory idea, not tested).**
   - Why: 1-month momentum was significantly negative in both samples.
   - How: this needs a genuinely new sample to test honestly, for example silver or platinum futures from 2000 as a cross-check, or forward data. It must not be confirmed on the samples that suggested it.
5. **Do not spend more effort on a learning layer for gold.** With 87 checkpoints and 22 years it still found nothing beyond the long drift.

## Data and gaps

- **Gold:** Yahoo GC=F, continuous front month (unadjusted), from 2000-08-29.
  - The return series includes roll jumps.
  - Funding is modelled as a flat 5%/yr, like the perp assumption. The T-bill sensitivity replaces it with the 13-week bill + 0.5%.
- **Real yield** (FRED DFII10) from 2003-01-02. No earlier free daily series.
- **COT:** CFTC legacy non-commercial positions, since disaggregated managed money only starts in 2006.
  - Before 2001, availability is assumed to be 14 days after the report date (conservative).
- **No free daily gold futures before 2000-08.** The FRED LBMA series was withdrawn.
- **PAXG carry:** Kraken PAXG funding exists only from Dec 2025 (inside the holdout). Untestable historically; forward paper test only.
- **Not modelled:** exchange or counterparty risk, and the PAXG-versus-COMEX basis.
- All `_lh` series stop at 2025-06-30. Leakage tests: `python3 -m pytest research/gold research/timemachine -q`.

Reproduce: `python3 research/gold/data_gold.py && python3 research/gold/study_gold.py`
