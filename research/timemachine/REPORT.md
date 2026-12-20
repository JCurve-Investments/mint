# Time Machine T1 / T2 / T6: first genuine results (2026-12-20, dev period only)

All numbers below cover the **development period, Jan 2020 to Jun 2025**. The holdout (Jul 2025 onward) is locked in code (`sim.Data` raises if it is touched). It will be opened once, in T8.

## What was built
- **T1, point-in-time store** (`data/pit.py`, `data/COVERAGE.md`). It has 22 series: Yahoo daily prices from 2014, Kraken perp/index/OI (2022–23 onward) and funding (one year), FRED real yield (DFII10), DGS10 and T10YIE, and CFTC gold COT from 2006. Every row has `available_at`, and all reads go through `load(as_of)` or `panel()`. Seven leakage tests pass.
- **T2, simulator** (`sim.py`). It makes one decision a day at 00:00 UTC.
  - Bitcoin fills at the 00:00 price.
  - Gold decides only when a new close appears, fills at the next close, and earns the move to the close after that. No fill uses a price set before the decision.
  - Costs: Kraken fee, slippage, and an extra slippage that grows with volatility.
  - Funding: real Kraken hourly funding from Dec 2025; before that, an assumed 8%/yr (BTC) or 5%/yr (gold) paid by longs.
  - Tests check that changing future prices never changes a past position.
- **T6, learning engine** (`engine.py`).
  - **Factors.** It starts from a priori trend weights: 1, 3 and 12 months, plus the 50/200-day average. All other factors start at zero:
    - calm market, long-term drift, VIX;
    - Bitcoin only: stock-market trend;
    - gold only: dollar, real yield, COT crowding.
  - **Learning.** At each quarterly checkpoint it computes each factor's correlation with the following 20-day return. It shrinks those weights toward the prior.
  - **Adoption gate.** A new set of weights is adopted only if it earns at least 1% more after costs than the current rules on the previous 6 months, and its drawdown is not more than 2 points worse. Those 6 months are not used to fit the proposal.
  - **Frozen twin.** A copy that keeps the starting weights forever, as the comparison.
  - **Exporter.** Writes `out/replay_*.json` in SCHEMA.md format, with `meta.kind = "simulation"`.

## Results (after all costs and funding)
| | Total | Sharpe | Max drawdown | Trades | Checkpoints adopted |
|---|---|---|---|---|---|
| **BTC learning** | +264% | 0.89 | −32.8% | 27 | 2 of 21 |
| BTC frozen twin | +184% | 0.74 | −32.3% | | |
| BTC buy and hold | +871% | 0.98 | −78.5% | | |
| **Gold learning** | +28.7% | 0.49 | −23.4% | 24 | 2 of 21 |
| Gold frozen twin | +12.0% | 0.26 | −26.5% | | |
| Gold buy and hold | +64.9% | 0.62 | −29.6% | | |

**Learning minus frozen, %/yr, 90% block-bootstrap confidence interval:** BTC −8.4 to +16.4; gold −1.8 to +7.2.

Best fixed benchmarks over the same dev period (`benchmarks_dev.json`):
- **BTC:** TSMOM 1-month long-flat with volatility targeting: Sharpe 1.36, max drawdown −37.5%.
- **Gold:** 50/200-day average long-flat: Sharpe 0.74, max drawdown −20.1%.

## What this means (honest reading)
1. **The T6 gate is not passed.** Learning beat its frozen twin on both assets, but both confidence intervals include zero. By the pre-registered rule, we keep the frozen design until the evidence is stronger.
2. **Most of the learning gain is "long-term drift".** By 2020–21 the learner had worked out that both assets tended to rise, and it added a standing long tilt. This is learning, but it is not proof of skill: it is a bet that the past drift continues.
3. **Neither model beats simply holding on return.** The BTC model gives up return for much smaller drops (−33% versus −79%). The gold model underperforms holding on every measure.
4. **Simple fixed rules did better than the learner in this sample:** BTC 1-month trend long-flat, and the gold 50/200-day average. These are the bars to beat. They are also dev-period results: choosing them now and calling them proven would be selection bias.
5. **Costs are small** (0.7–1.4%/yr). **Assumed funding is not small** (2–4%/yr). Real funding history before Dec 2025 would sharpen these results.

## Next steps (in order)
- **T4 / T5 factor admission.** Pre-register the factors and test each one's added value over the trend core, on dev only, with multiple-testing control. Real-yield and dollar factors currently get near-zero weight.
- **Learner variants.** Test long-flat instead of long-short (the benchmarks favour long-flat on both assets), plus online learning (RLS) and a bandit over {trend, carry, cash}. Use paired bootstrap against the frozen twin, all on dev.
- **T3 carry sleeve** on the one year of funding history.
- **T8.** Freeze one design per asset, pre-register it, open the holdout once.

Reproduce:
```bash
python3 research/timemachine/data/pit.py fetch
```
```bash
python3 research/timemachine/sim.py
```
```bash
python3 research/timemachine/engine.py
```
```bash
python3 -m pytest research/timemachine -q
```

---

# Round 2 (2026-12-20): does self-learning add value beyond rising markets? (dev only, see STUDY.md)

**Method.** Every strategy is scored by **alpha**: the return per year that holding the same asset at the same market exposure (beta) cannot explain. 90% CI from a 20-day block bootstrap. Learner versus frozen is scored as the alpha of the daily difference, so market drift common to both cancels. Factor signs and all parameters were set before testing. Factor tests use Holm correction for testing several at once. BTC funding before Dec 2025 now uses Binance 8h history (third-party Hugging Face mirror, May 2021 onward, correlation 0.71 with Kraken over the overlap). **These are historical development results, not unseen performance.** The holdout is still locked.

**Answers.**
1. **Self-learning has not shown a genuine advantage.**
   - BTC: the learner's higher total return (+243% versus +159%) came with higher market exposure (beta 0.40 versus 0.25). Its alpha versus the frozen twin is **−4.7%/yr [−15.7, +7.5]**.
   - In the 2022 bear market the learned long tilt cost **−41 points** against the frozen twin.
   - Removing the drift factor makes learning **worse** than frozen (−5.5%/yr [−11.4, +1.1]).
   - Gold: learner minus frozen is **+0.6%/yr [−3.2, +4.3]**, effectively zero.
   - Online learning (RLS) and a bandit over fixed sleeves also show no significant edge over their no-learning counterparts.
2. **No new factor earns admission.** Tested over the frozen trend core with pre-registered signs:
   - BTC: calm, VIX, equities.
   - Gold: calm, VIX, dollar, real yield, COT.

   All Holm-adjusted p = 1.00. Most added nothing or slightly hurt.
3. **One fixed, untuned rule shows significant alpha on BTC:** 1-month time-series momentum.
   - Long-flat: alpha +20.5%/yr [+2.6, +37.9], Sharpe 1.33, max drawdown −37%.
   - Long-short: +39.9%/yr [+6.9, +74.2].
   - It is one of nine fixed benchmarks, so some of this may be luck from testing many rules. It needs forward confirmation.
   - Gold has **no** strategy with positive alpha. Best: 50/200-day average, +2.9%/yr [−1.7, +7.6].
4. **The funding (carry) sleeve on BTC is the most consistent source found.** It holds long spot and short perp when trailing funding exceeds 5%/yr.
   - With basis P&L (Kraken perp versus index, 2022-03 to 2025-06): CAGR +4.8%, Sharpe 4.2, max drawdown −1.2%, in trade 82% of days.
   - Without basis (2021-05 onward): CAGR +5.6%.
   - Caveats: Binance funding is a proxy for Kraken; exchange and counterparty risk is not modelled. There is no gold funding history before Dec 2025, so gold carry can only be tested forward.

**Implications.**
- The current learner should stay frozen.
- Profit candidates to confirm on genuinely unseen data: (a) BTC carry, (b) BTC 1-month momentum long-flat, (c) a combined "carry when not long" portfolio. Confirm through the locked holdout (once, at T8) and forward paper trading.
- The Time Machine replay was regenerated with Binance funding (out/replay_*.json). The live site still shows the previous run (flat 8% funding assumption) until a merge is approved.
