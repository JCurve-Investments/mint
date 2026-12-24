# Paid for patience: catching runaway orders (Kalshi, to June 2025)
**Answer.** One rule passed on 12 weeks nobody had used for it: a bid for NO, 40 cents below its last fair price, moved once an hour. It earned **+16.3 cents a contract (error 2.4)**; by size +7.8 (3.1). It is many separate small bets with a loss limited to the stake. It holds little money: about **$9,000 a year** on those weeks, working figure half, **$5,000**, whatever the account size. Making a market close to the price loses. No real order has tested the fills.

**Rule N (FROZEN.md).** Contracts with a day in their name, outside Financials and coins. The bid stands for an hour, the last until 18:00 UTC on that day. Filled only if someone buys YES through our price; we get half of what trades beyond us, at most 100 contracts; held to settlement.

| Fills / events (seen rows include 22 coin fills) | By count (error) | By size | By size, 1 cent worse and full fee |
|---|---|---|---|
| Seen, to June 2024: 1,163 / 916 | +17.3 (1.5) | +8.5 (2.4) | +7.1 |
| Seen, July to Dec 2024: 713 / 461 | +30.5 (1.9) | +27.9 (2.8) | +26.5 |
| Seen, Jan to June 2025: 655 / 430 | +22.9 (1.9) | +14.3 (2.6) | +13.1 |
| **Single look, 12 weeks: 608 / 379** | **+16.3 (2.4), p < .0001** | **+7.8 (3.1)** | **+6.6 (3.1): pass** |

The look made $2,102, or $860 without its best five days. Prints over 50 cents from the last price void: +13.1 (2.6), by size +5.8 (3.1). Leaving at the fair price instead: +17.2 (1.8). YES side +2.3 (2.5), by size -5.2: no. Contracts without a day in the name: by size -4.9 (7.6): cannot tell.

## Runaways
- **How often:** one order moves the price 10 cents or more in 10 to 25 of 1,000 orders to June 2024 and 21 to 50 since. Jumps of 30 or more: about 200 a month in early 2024, 1,000 to 2,100 since November 2024. Typical size 20 to 50 contracts. Often in weather (41 per 1,000), Mentions and coins; rare in sports and elections (6 to 10).
- **Back by half or more** (jumps of 30+, 2025): 23% within 1 minute, 36% in 5, 40% in 60. **News:** outcomes support 50 to 64% of the jump, so it is part news, part mistake. The seller at the end of it earns 17 to 21 cents.
- **What tells them apart:** sibling contracts of the event standing still before the fill (seen: +24, +36, +32 cents; if one had moved 10 cents: +7, +24, +15; in the look +25.7 against +8.9); a fresh jump rather than a slow approach; YES buying; small size. Orders just before the 12:30 UTC releases are weakest.

## Why nothing closer works
Bids on both sides 1 to 6 cents from the price lose 1.3 to 5.9 cents in all three periods, with updates each minute or ten, and still .3 to 4.9 if we were first in the queue: whoever trades through a nearby bid knows more. Fills pay only from about 30 cents away. The lead "takers lose 4 cents" is real, but a third of that gain comes from trades 10 cents or more off the price; the rest goes to those first at the best price, which this record cannot show. I tried no fair price built from siblings, only their movement.

## Money (rule N; 12 new weeks as a yearly rate / all of July 2024 to June 2025, mostly seen)
| Account (cap a fill) | $ a year | Worst fall | Half edge, new weeks | Prints over 50 void, new weeks | Cash waiting, mean / most |
|---|---|---|---|---|---|
| $10,000 (100) | 9,800 / 11,600 | -1.7% / -1.5% | 5,500 | 4,100 | 5,500 / 10,300 |
| $50,000 (200) | 6,700 / 13,600 | -1.1% / -1.0% | 300 | 2,600 | 11,100 / 20,700 |
| $250,000 (300) | 4,500 / 13,900 | -.3% / -.3% | -3,200 | 1,100 | 16,700 / 31,000 |

Stake at most 1% of the account per event. Worst event -$124 in the new weeks, -$193 over the year (cap 100). All 12 months of that year were up at $10,000; to June 2024 it made only $800 a year, with 16 of 37 months down. **Larger orders add nothing:** in the look, fills with over 100 contracts for us earned +1.5 cents (3.6), over 1,000 -15 (9). Big runaways are informed; that is the ceiling. Beside it, contracts without a day add nothing in the new weeks; R3 competes for the same cash and events (daily correlation .34 in seen weeks). So the book is rule N alone; at $50,000 or more add the sibling guard, which kept $7,700 there.

## Checks and faults
Fair random outcomes give -.3 (1.1); a planted 5 cents is found every time, 2 cents only half the time. NO bought at random hours: +2.5 (.8), -.8 (2.1), -.1 (1.9). A second count by plain loops: 321 against 322 fills, 203 against 202. **Fault found and fixed: the recorded closing time leaks.** Contracts close early once decided, so "more than 12 hours before close" is unknowable; I use the date in the name. The earlier team's M and R2 use hours to close and should be rechecked. About 280 settings were compared on seen data; the look earned less than those did. The R3 reviewer used the same weeks for R3; I read none of it.

## Not settled
Whether our bid would be in the book and keep half the flow; Rule 5.11 cancellations (about 40% of the profit survives the 50 cent version); competition; use of the venue from outside the US.

## Other venues (not run; from general knowledge, not checked)
**Coin pairs and options.** Binance publishes every spot trade with the taker side (data.binance.vision, spot aggTrades), so the same test can be run on the thinnest pairs: bids 3, 5 and 10% under the last minute's price, strict fills. I expect less: arbitrage programs reprice within a second, a coin has no fixed end value, and the fall may be a hack or delisting, so the loss is the whole coin. Deribit's public history lists option trades with side, mark price and index, which gives a fair price at each trade. Buying options far below mark limits the loss to the premium and is the closest relative of rule N; prints are few, so events must be counted first.

**Funds at the open.** The cause exists there (market orders in thin funds), but free data do not show it: Yahoo gives daily bars for the years before July 2025, not trades. Exchanges may also cancel clearly wrong trades, and price bands stop most large jumps. I would not spend on it. Polymarket's trades are public on its chain and would be a truer second venue, if a reachable host serves them.
