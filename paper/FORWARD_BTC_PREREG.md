# Bitcoin forward paper test — pre-registration (frozen)

Rules version **BTC-FWD-1**. Written 20 Dec 2026, before launch. The code that runs these rules
(`paper/btc_forward.py`) stores a hash of its `RULES` at launch. If the rules are edited afterwards, every
portfolio stops and the page says why. A change of rules means a new version with a new launch, not an edit.

**Paper only.** No exchange account, no keys, no order is ever sent. Public Kraken Futures data only.

## Why these two

Both came out of the development-period study (2020–mid 2025, `research/timemachine/REPORT.md`). Neither is
proven: the historical test is in-sample for the choice of strategy, so this forward test is the real check.

* BTC 1-month momentum, long or flat, volatility-targeted: alpha +20.5%/yr versus buy-and-hold, 90% interval
  [+2.6, +37.9], Sharpe 1.33, worst drawdown −37%. It was 1 of 9 benchmarks tried, so some of that is luck.
* BTC funding carry: +4.8%/yr with Sharpe 4.2 and −1.2% worst drawdown (2022-03 to 2025-06, basis included).
  The history used a Binance funding proxy and a cheaper spot fee than a small account pays.

## Portfolios (each starts with $10,000)

| | What it holds | Purpose |
|---|---|---|
| **BC** carry | BTC spot long + PF_XBTUSD perpetual short of the same quantity | strategy |
| **BM** momentum | PF_XBTUSD perpetual long or flat | strategy |
| **BV** benchmark | same size as BM, always long (no momentum filter), same costs | benchmark |
| Buy and hold | $10,000 of BTC bought at launch at the index price, spot fee paid | benchmark |

## Rules

**Decision clock.** Once a day, at the first engine run after 00:00 UTC (runs are every 5 minutes). Only days
and funding periods completed before 00:00 are used. No decision on the launch day.

**BC carry**
* Signal: mean of Kraken's published PF_XBTUSD relative funding rate over the last 7 days of completed periods,
  annualised (× 8,760 for hourly periods). At least 80% of the periods must be present, otherwise no change.
* Enter when the signal is above 5%/yr. Stay in while it is above 0. Exit when it is 0 or below (funding reversal).
* Capital: the whole $10,000 is committed. 75% buys spot BTC; 25% stays as collateral for the perpetual short.
  Returns are always measured on the whole $10,000, in or out of the trade.
* Collateral: margin ratio = collateral ÷ perpetual notional (starts near 33%). Checked every run. Below 20% or
  above 50% it is brought back to about 33% by trading both legs (spot and perpetual), paying both legs' costs.
* Liquidation: if the highest hourly price since the last check would have pushed collateral to the 1%
  maintenance margin, the short is closed at that price with a 0.5% penalty and the spot is sold. This is a margin
  breach and stops BC (kill criterion).
* Funding: accrued continuously from Kraken's published hourly rates. The short receives positive funding and pays
  negative funding.
* Costs: spot leg 0.40% taker fee (Kraken Pro published tier for under $10k monthly volume) plus 0.05% slippage on
  the spot index price. Perpetual leg: walk of the live order book after a 2-second delay, plus 3 bp extra
  slippage and 0.05% taker fee (paper/config.json). A full round trip costs about 1% of the 75% notional.

**BM momentum**
* Price: Kraken PF_XBTUSD spot-index daily closes (today's still-forming candle is never used).
* Momentum = last close ÷ close 30 days earlier − 1. Volatility = EWMA of daily returns, half-life 20 days,
  annualised with 365 days.
* Target weight = min(1, 40% ÷ volatility) if momentum > 0, else 0. Trade only when the target differs from the
  current weight by more than 0.10, or when it goes to 0.
* Execution on the PF_XBTUSD perpetual: same book walk, delay, slippage and taker fee as above. Funding paid.
* BV is identical except that it ignores the momentum sign.

## Evaluation (frozen)

Interim numbers on the page are descriptive only. Statistics appear after 30 daily observations. No verdict before
the minimum period. "Inconclusive" means keep running, not adopt. Computed by `evaluate()` in
`paper/btc_forward.py` from the daily 00:00 UTC equity values.

| | Minimum | Pass | Kill (stop at once) |
|---|---|---|---|
| **BC** | 26 weeks | annualised return on the whole $10,000 > mean 3-month US T-bill yield (FRED DTB3) over the same window, **and** Sharpe > 1, **and** worst drawdown better than −5%, **and** no margin breach | drawdown worse than −5% or any margin breach |
| **BM** | 52 weeks | alpha versus buy-and-hold (daily OLS, annualised) with 90% block-bootstrap interval (20-day blocks, 2,000 resamples) entirely above 0, **and** Sharpe above BV's | drawdown worse than −45% |

Also reported, never used to pass: beta to BTC, cost and funding totals, time in trade, number of trades.

## Known limits

* Spot is not executed on a real spot order book: `api.kraken.com` is not reachable from the research environment,
  so the spot leg is priced on Kraken's spot index plus a fixed 0.05% slippage.
* Funding for a period is valued at the mark price of the run that settles it (runs are 5 minutes apart).
* Exchange and counterparty risk, withdrawal limits and the transfer delay between spot and futures wallets are not
  modelled.
* One year of BTC is one market regime. A pass is evidence, not proof.
