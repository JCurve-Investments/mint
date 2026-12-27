# Plan: does the runaway-order cause pay in bigger venues? (committed before any outcome)
Two registered tests, one look each. Nothing after 30 June 2025. The file marked HOLDOUT is not opened.
**Pass, each test:** one-sided p < .025 (t of the daily sums; the worse of plain and 5-day-block error), above zero at double cost, above zero without the best 5 days. Otherwise fail. If it fails: root cause and at most one aimed remedy, called exploratory.

## A. Coin options, Deribit, BTC and ETH pooled
- Trades 21 Nov 2024 to 30 June 2025. Out: block trades, legs of combos. Prints of one order (same contract, same millisecond, same taker side) are joined.
- **Fair price a minute ago:** the exchange mark at the print gives a volatility (Black, index as forward); the option is repriced with that volatility at the index of 60 seconds before. The order is set from that, so a move of the coin in the last minute counts against us. Price rounded down to the tick for bids (.0001 up to .005, else .0005), up for offers.
- **Bid** at d = 20, 30, 50% under it. Filled if a taker SELLS strictly below our price. We get half of what traded beyond us, at most $2,500 of premium a fill. One position a contract at a time. We pay our price, not the better print.
- **Exit X5:** the first mark of the same contract seen in any trade 5 minutes or more later, less half the usual spread (median distance of ordinary prints from mark, by price class, design months, at least 1 tick); if none within 24 hours, or before expiry, held to expiry. **Exit XE:** held to expiry (last index before 08:00 UTC of that day). Both hedged once with the coin at the fill (delta), .05% a side.
- Fees .03% of the coin, at most 12.5% of the option price, each side; expiry half of that. Checked against the published schedule if reachable.
- Design to 28 Feb 2025: 3 discounts x 2 exits; take the largest day t at double cost. Look: March to June 2025, once. Selling (offers above mark) shown apart, never registered, unlimited loss.
- Controls: a planted runaway (sold 40% low, returning) must be found; the same contracts bought at mark at random trades must lose about the cost.

## B. Thin coin pairs, Binance spot USDT, outside market-wide falls
- Ranks 101 to 300 by the previous month's dollar volume, at least 20 days of trading, dead pairs kept. Design uses every third rank (101, 104, ...) in 2021 to 2023; the look uses all ranks, January 2024 to June 2025.
- Order in minute t: 3, 5, 8, 12% below the last close known at the end of minute t-2 (1-minute form) or the last clock 5-minute close known then (5-minute form). Live only if less than a quarter of the 100 leading pairs were down over 2% in 15 minutes at the end of t-2 (the forced2 gate turned round), the pair traded in the last 15 minutes and is not down over 40% in a day.
- Filled if the low is more than .1% below the order; price = the order, or the open if that is lower. Sold at the next traded open after a close at half the rebound, or after 60 minutes. No trade until the end of the month: the whole stake is lost. Orders stop 2 hours before the month ends.
- Costs: buy .1% (order that rests) or .1% + half spread (open below the order); sell .1% + half spread. Half spread = twice the Roll estimate of the pair in that month from 1-minute closes, at least .15%. Double cost: all of it twice.
- .1% of the account an order, at most 5% together, first come first served. Points = % of account a year.
- Design: 4 depths x 2 forms; take the largest day t at double cost. Controls: planted rebound; same pairs at random times.
- Also shown: without fills when the gate opened within 15 minutes after; with money traded beyond the order.

## Power
Written into FROZEN.md from the design error: smallest effect found 80% of the time = 2.8 errors of the look.
