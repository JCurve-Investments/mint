# Stage 1: market-state baseline (independent backtest)

Research only. Nothing here changes MINT's forecasting engine, the paper-trading engine or the frozen trial.
Run: `python research/stage1/fetch.py` then `python research/stage1/backtest.py` (about 25 s on 4 CPUs, 5 MB of data).
Needs `numpy`, `pandas`, `scikit-learn`. `gold_daily.py` also needs Yahoo Finance.

## Protocol (fixed in code before any result was seen)
- Question: can price, volatility and range at decision time (no news) predict the next move well enough to beat simple baselines after costs? This is the bar news must clear.
- Data: Kraken Futures hourly candles, Bitcoin 2022-03 to 2026-12 (41,540 bars), gold perpetual 2023-08 to 2026-12 (29,270 bars), no missing bars. Plus 10 years of daily gold futures (Yahoo GC=F).
- Trade: decide at a bar's close, enter at the next open, exit H hours later. Primary H = 24 h; 6 h and 48 h secondary.
- Costs: 0.18% per round trip (fee 0.05% + slippage 0.03% + half-spread 0.01%, each side) plus Kraken's real hourly funding where history exists (about the last year; earlier funding counted as zero).
- Periods: model settings chosen only on chronological validation folds up to 2026-03-31 (expanding training window, purge gap of H hours). Untouched test 2026-04-01 to 2026-12-18, refitted monthly on past data only. If no setting earned a positive validation net return, the frozen strategy is "do not trade".
- Models: always-down, always-up, coin flip, 24 h momentum, 24 h reversal, 7-day trend; then logistic regression (9 features); then one small gradient-boosted model.

## Evidence (untouched test, H = 24 h)
| | Bitcoin | Gold perp |
|---|---|---|
| Market up share in test | 50.3% | 46.8% |
| Break-even hit rate to cover costs | 56% | 60% |
| All simple baselines, hit rate | 48.7-50.3% | 46.8-53.2% |
| Logistic model: Brier skill vs climatology | -0.005 | +0.001 |
| Gradient boosting: Brier skill | -0.002 | -0.016 |
| Frozen logistic strategy | traded 7.6% of hours, hit 42%, net -1.47% per trade | no trade (validation net negative) |
| Shuffled-label control | hit 49.6%, skill -0.0002 | hit 46.9%, skill +0.003 |

- On pooled validation folds the models beat the base rate on probability accuracy in only 2 of 12 fits (2 models x 3 horizons x 2 assets), and by tiny margins.
- The only "significant" hit rates were always-down in gold at 6 h and 48 h, which just reflect gold falling in the test window.
- Daily gold, 10 years (997 test days): logistic hit 53.2% vs always-up 53.7%; Brier skill +0.009 at 1 day, -0.012 at 5 days; gross edge about 0.
- Regimes (bull/bear/sideways, high/normal volatility): no strategy was reliably positive across regimes. Always-down earned +0.65% per trade in Bitcoin's bearish stretch, which is one episode, not a rule.

## Limits
- Test is 0.71 years (about 260 independent daily decisions): it can rule out large edges, not edges of 1-3 points.
- Candles are price-only: no volume, order-book or options data. Funding history covers only about one year.
- Gold perpetual (PAXG) tracks gold with a small basis; daily GC=F is a different venue with different costs.
- Features and models are deliberately simple. A richer feature set might find something; this is a baseline, not a proof of impossibility.
- Costs assume taker execution and no market impact; real costs can be higher.
