# FWD-CRASH: paper record of crash orders. Design, 25 December 2026
Program: `live/record.py` (standard library only, public data, no login, places nothing). **Not frozen and not scheduled by me**; the coordinator freezes and starts it. Live lines never go into a research number.

## Venue
Tried once each from this machine, no login (`out/venues.json`):

| Venue | Minute bars back | Trades back | Order book now | Verdict |
|---|---|---|---|---|
| **Coinbase** | over 400 days | whole history by trade number | every level | **used** |
| Kraken | 721 minutes | over 400 days | 500 levels (17% deep in SOL) | possible second venue |
| Hyperliquid | 5,000 minutes (3.5 days) | last 10 only | 20 levels (.03% deep, coarser on request) | not enough |
| KuCoin, OKX, Bitstamp | refused by this machine's network rules (403) | | | not tried again |

## Rule (constants at the top of the program)
- **Coins:** 100 Coinbase dollar pairs with the largest 30-day volume, fixed at the first run of a month and logged; dollar, currency and wrapped tokens left out.
- **Gate:** at least 25% of them down over 2% in 15 minutes. Unlike the study, the gate comes from Coinbase itself. Coin not down over 40% in 24 hours (hourly closes); traded in the last 15 minutes.
- **Orders:** every price at least one full minute old, renewed every 5 minutes, given to the coins nearest to their order (distance / own movement of the last hour).
- **Four paper books side by side, each with 10% of a paper account and a strict limit:** base (8% deep, .1% an order), A (8%, .5%), B (12%, 1%), **C (half at 8%, half at 16%, .5% each, out when the whole fall is regained) = main form.** Others leave at half the fall; all after 4 hours at the latest.

## What each line holds
- `universe`: coins and volumes. `book`: bids in dollars within 1, 2, 5, 8, 12, 16% and spread, for 10 coins in turn each run and up to 30 coins with orders while the gate is open.
- `fill`: hypothetical order (limit, time placed, rank, breadth, minutes since the gate opened); share of $100, $1,000, $10,000 filled by price priority at 0, 1, 5, 60 seconds of delay; **queue** at 1, 2, 5 times the last displayed depth, with the age of that book; seconds at or below our price, dollars below it; **adverse selection:** how far the price went through and 1, 5, 15 minutes later.
- `exit`: reason, time held, lowest price, price of the first $1,000 really sold one second after the exit, net at research fees (.10 / .25%) and at small-account fees (.40 / .60%, to be checked against the current list).
- `run`: span covered, coins that failed, gate minutes, orders newly placed and **cancelled**, orders touched and filled (their difference = **missed**), calls, program hash.

Each line carries the SHA-256 of the line before. A second run adds nothing; a run that broke off is rebuilt without double lines; damaged lines are named and skipped; missed hours are caught up, 24 hours a run. Trades and bars reach back far enough for gaps of weeks. Books are only seen at run time: queue figures rest on a book up to an hour old, or are empty.

**Schedule:** hourly at a fixed minute. Quiet hour: 14 seconds, 112 requests. A crash hour with 120 fills: about 6 minutes, 2,400 requests, at 8 a second. **Log:** `live/crash_record.jsonl` (made by the first real run; my trial runs wrote elsewhere). Check: `record.py --verify`.

## Pass and stop (main form C, research fees, real sale prices, one observation per fill day)
- **Passes** after at least 20 fill days if the mean of the day means is above zero at one-sided 5%, at least 80% of the $1,000 orders fill by price priority five seconds late, and the result stays above zero at small-account fees.
- **Stops as failed** if after 12 fill days the mean is below zero, or under 50% of the orders fill, or the paper account has lost 2% in any month.
- **No verdict** before 20 fill days. After 24 months it is reported whatever it shows. A, B and base are shown beside it and never swapped in afterwards.
- A change of rule is a new record.

**Power.** Since 2023 form C had 17 fill days a year on Binance with a day mean of 3.9 to 4.5% and spread 5.5 to 6.7%. At full size of the effect 20 days give about 80 to 95% power, at half 35 to 55%. Coinbase had fill days on only 20 of 60 crash days studied, so 20 fill days may take one and a half to two and a half years. The share of orders that really fill is known much sooner.

## Limits
It cannot show whether a real order would have been refused or cancelled in time, nor our own effect on the price.
