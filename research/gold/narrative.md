<!-- SUMMARY -->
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
<!-- NEXT -->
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
