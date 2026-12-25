# Crash orders on Kraken: plan, 25 December 2026
Written before any Kraken price on the chosen days was read. **What this can show:** whether the income exists on another venue. It cannot show anything new about timing: the crash days are the ones of the old studies.
Seen before this text: Binance's gate minutes; one test page of Bitcoin trades of 2 August 2020; the first two trades after 19 May 2021 00:00 for LUNA, OMG, NANO, GNO (to see which pairs still answer); dollars traded in 15-day bars.

## Fees
Kraken's own pages (kraken.com, support.kraken.com) are refused here, so I could not read the list. A search summary of [Cross-platform fee tier changes, July 2026](https://support.kraken.com/articles/cross-platform-fee-tier-changes) and [Kraken Pro fees](https://www.kraken.com/pro/fees) gives .40% maker and .80% taker at the lowest tier, .30 / .60 from $2,500 in 30 days. Round trip at the lowest tier: **1.20**, equal to the harder fixed test cost; .90 one tier up. **Test costs: .85% and 1.20% a round trip.** Shown beside, not tested: the actual list with .80 for orders that are taker at entry.

## Sample
- **Days:** the 60 days with most gate minutes on Binance (coin pairs 1 to 100), August 2020 to June 2025, in `out/days.json`. They hold 37% of all gate minutes. Gate minutes on other days count as closed.
- **Pairs:** the 30 USD pairs with most dollars traded in the last two finished 15-day bars before the month (Kraken gives history that far back only in such bars; the newest may end up to 15 days before the month). Left out: currencies, dollar tokens, gold, wrapped Bitcoin and Ether. **Known hole:** pairs that Kraken took down (EOS, MATIC, WAVES, REP, ANT, MKR, FTM, UST and others) no longer answer. Its size will be measured on Binance.
- **Trades:** all public trades from 75 minutes before each gate minute to 5 after. After that, up to four hours after the close, only for pairs that came 7.5% or more under a price of the last 15 minutes: without a fill nothing else is needed for the result. **Order of days is random; if the clock stops the download, the finished days are used and this is said.** Download: one request at a time, one a second.

## Forms (money limit 10%, open positions plus resting orders, strict)
| Form | Depth | Size an order | Slots | Out |
|---|---|---|---|---|
| base | 8% | .1% | 100 | half the fall regained |
| **C (main)** | half 8%, half 16% | .5% | 10 + 10 | whole fall regained |
| **R1 (rival)** | 8% | 1% | 10 | half regained |
| beside, unregistered: R1f | 8% | 1% | 10 | whole fall regained |

All out after 4 hours at the latest. One position a coin and leg; a held coin takes no slot.

## Rules at minute t (whole UTC minutes)
1. Reference: last Kraken trade before the end of the last 5-minute block that ended at least one minute before t; at most 15 minutes old. Order at reference times (1 - depth). A coin needs a trade in the 15 minutes before t-1.
2. Live if Binance's breadth of minute t-2 is at least 25%, and the coin is not down over 40% in 24 hours on Binance (left out where Binance does not have the coin).
3. Nearness = (order / last price before t-1, minus 1) / (standard deviation of 1-minute returns over the 60 minutes before t-1). Nearest first; ties count against us.
4. A new or changed order works from 2 seconds after the minute opens. **Fill only when a trade prints strictly below our price**, at our price. If the last trade is already below on arrival and the next is too: bought at that next trade (taker).
5. **Dead venue:** orders can be placed, changed or cancelled at t only if Bitcoin (XBT/USD) printed in the 60 seconds before t. Otherwise everything stays as it stands, also after the gate has closed.
6. Exit signal: last trade of a finished minute after the fill minute at or above the target, or 4 hours. Sale: the first trade hitting a bid (seller is taker) from 1 second after the next minute opens; if none in 10 minutes, the first trade of any kind after. Money is free the minute after.
7. Main size: $100 an order. An order counts with the share of its size that traded strictly below our price before it would be renewed.

## Test
Income = sum of size x (sale / entry - 1 - cost) over the days. Error from **crash episodes** (chosen days under 3 days apart are one; episodes without a fill count as zero). p one-sided, the worse of t (n - 1) and sign flips (100,000).
**Pass:** C above zero with p < .025 at both .85 and 1.20. **Fail:** C at or below zero at 1.20. Otherwise **inconclusive**. R1 and base are shown with the same errors, and C minus R1.
**Power:** on Coinbase's 60 days C had t about 3 at .35 to .50 cost with 6.8% a fill. About 25 to 35 episodes and 30 instead of 50 coins: power at 1.20 about 65 to 75%.
**Points a year:** (a) floor: income of these days / 4.91 years; (b) scaled by Binance: the same forms on the same monthly Kraken lists with Binance's minute bars, income of all gate days / income of the 60 days.

## Comparison and measurements
- Same engine on Binance minute bars (pairs 1 to 250 held here), same coins, days and minutes; fee .10 / .25 there. For each Kraken fill: Binance's low and Kraken's low against each venue's own reference; price 5, 15, 60, 240 minutes later against the order's level on each venue. For each Binance fill: was there one on Kraken.
- Share of $100, $1,000 and $10,000 orders filled, at 100% and at 10% of what traded below our price; dollars sold in the minute after the exit.
- Gate minutes without any XBT/USD trade, by day; longest run; income with rule 5 against without.
## Controls
Positive: random-sign tapes with a planted rebound of 3% after each fill must pass. Negative: the same tapes without it must earn minus the cost.
## Not registered (exploration, marked so)
(a) Income after fees for $10,000 and $100,000 on Binance, Kraken, Coinbase. (b) C against R1 at equal worst fall, Binance and Kraken together.

# Amendment 1, 25 December 2026, 12:57 UTC: less download, same rules. No Kraken price of the chosen days has been read
**Why.** Kraken's guidance is one public call a second. The full plan needs about 15,000 calls (one crash day alone 950), over four hours. The first download was stopped after four minutes with nothing saved. For 80 seconds a second small program of mine (it counted trades by their numbers) ran beside it: two callers at once, against the brief; not repeated.
**Change.** Gate minutes with gaps up to 20 minutes form a block. For each block and pair Kraken's trades are fetched only if (i) **Binance's low in the block came 4% or more under Binance's own reference**, or (ii) Binance minutes of the coin are not held here. That is 1,930 of 21,480 pair-blocks. Bitcoin is fetched for every block (dead minutes). From 23 minutes before the block to 6 after; to 260 minutes after a touch of 8% below any price of the last 22 minutes.
- Pairs not fetched still take their place in the ranking, with nearness from Binance prices; they cannot fill. So a fall of 8% that happened on Kraken alone while Binance fell under 4% is missed. **Check:** a random sample of the pairs left out, as many as the clock allows after the main list; the number of missed fills is reported and scaled.
- Nearness uses the 60-minute movement of the same coin on Binance (median of the others if not held). Prices and references of orders stay Kraken's own.
- Days still come in the random order; Bitcoin and the pairs of a day are finished together.
- **Controls** are run on tapes with 20 steps a minute, because whole-minute steps jump past our price by 2.6% on average, which hides both the zero and the planted 3%.

# Note, 25 December 2026, 13:19 UTC, before any Kraken result was read
The programs were run once on the first five finished days only to see that they do not break; their printed results went to a file that was not opened. **Controls:** without a planted gain C earned +.4% a fill before costs (zero expected) and does not pass (p .61). With 3% planted the engine returns 3.4%, but the test does **not** pass (p .10 to .13), against my text above: on 28 episodes with random tapes the noise is that large. With 6% planted: C p .023 and .026, R1 .006 and .007. **Power by Binance's own bars on the same coins and 60 days:** C 8.0% a fill before costs, t 4.4 at 1.20 cost. If Kraken pays the same the test is nearly sure to pass, at half of it about even.

# Amendment 2, 25 December 2026, 13:54 UTC, no Kraken result read; 13 days downloaded
Download only, results unchanged: (i) after the last touch of a pair the trades are read page by page and stop 15 minutes after a minute closed at or above the highest price an order could refer to (every exit is then reached); so prices 60 and 240 minutes later are missing for quick recoveries and are not compared; (ii) Bitcoin alone, in blocks where no pair is needed, is left for the end. Dead minutes are counted over the minutes for which Bitcoin was asked.
