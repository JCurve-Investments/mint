# Exact rules, written so that a stranger can rebuild every result without MINT's code
All days are UTC calendar days unless stated. Nothing dated 1 July 2025 or later may be used. Returns are simulated, never traded.

## A. Best MINT
Half the account is the Bitcoin half, half the gold half, put back to 50/50 every day.

**Volatility used everywhere.** On a series of prices p(0), p(1)...: r = p(i)/p(i-1)-1. v = r^2 at the first return, then v = L*v + (1-L)*r^2 with L = 0.5^(1/20). One-day volatility = square root of v, the newest return included.

**Bitcoin half: four equal books**, deciding once a day at 00, 06, 12 and 18 UTC. Each uses only its own series of prices, one a day at its own hour (price = last hourly close at that moment).
1. Signal = 1 if the price is above its price 30 days earlier, else 0.
2. Wished size = signal x min(0.40 / (volatility x sqrt(365)), 1).
3. Brake: the book keeps an index, 1 at the start, index = index x (1 + size held x price change since the last decision). No costs, funding or interest in it. If index < 0.85 x its highest value so far, wished size is multiplied by 0.5.
4. Then cap the wished size at 0.85.
5. Trade to the wished size only if it differs from the size held by more than 0.20, or if the wished size is 0 and something is held. Otherwise keep the old size.
6. The trade is filled at the decision price. Cost as a share of the traded size: 0.0005 + 0.0003 + 0.02 x volatility.

**Hedged funding pair.** Inside the Bitcoin half, coins worth 0.75 of that half are held and the same amount of perpetual contract is sold, always. The Bitcoin half therefore earns, a day: -(w - 0.75) x F/365 - 0.01/365, w = average size of the four books, F = yearly funding rate paid by buyers (fixed 0.03 in the main version; the second version uses the exchange's real funding).

**Gold half.** Price: COMEX gold future, daily close (Yahoo GC=F), dated on the session's own date.
1. Fill the closes forward to every calendar day. Signal = 1 if the average of the last 50 calendar days is above the average of the last 200 calendar days, else 0. Decide only on sessions.
2. Wished size = signal x min(0.12 / (volatility x sqrt(252)), 1), volatility on sessions. Same brake, then cap 0.85, then band 0.20.
3. The decision of session j is filled at the close of session j+1. Cost: 0.0025 + 0.0007 + 0.02 x volatility.
4. The part of the gold half not in gold earns 3-month T-bills less 0.25% a year.

**Two costs left out of the first published figure:** gold fund fee 0.4% a year on gold held; the trades needed each day to reset sizes and the 50/50 split, at the same cost rates.

**Window.** Books start 21 July 2015 (needs earlier prices to warm up). Results are read from 1 January 2020 to 26 June 2025 and from 1 October 2015 to 30 June 2025.

## B. The 200-day rule (LONGSTATE)
Best MINT, but each Bitcoin book's wished size is multiplied by 0.5 while its price is below the average of its own last 200 daily prices, that day included. This happens before the 0.85 cap, like the brake; both can apply together. A change of this state while the signal is 1 trades at once, whatever the band.

## C. Crypto funding reserve
Bitcoin and Ethereum, half the reserve each, Binance prices and funding, decided at 00:00 UTC on complete days.
1. Rate = sum of the funding of the last 7 days x 365/7. Open when it is above 10% a year and above 3-month T-bills. Close when it is below T-bills.
2. Open: 75% of the pair's money in the coin, the same amount sold as perpetual contract, 25% margin. Money outside a pair earns T-bills.
3. Restore the 75/25 split only after a drift of more than a quarter. Cost 0.15% of the amount traded, both legs together.

## D. Regulated futures reserve
Bitcoin (dollar price at 16:00 New York) held outside exchanges, CME monthly future sold (Yahoo BTC=F, nearest contract).
1. Yearly gap = (future/coin - 1) x 365 / days to the last Friday of the contract's month. Signal = middle value of the last 5 sessions, acted on one session later. Open above 10% a year and above T-bills, close below T-bills.
2. 50% in the coin, the same number of coins sold as futures, 50% in T-bills as margin. The number of coins stays fixed until the contract changes or the margin falls below half the value sold.
3. Costs 0.15% to open, close or resize; 0.05% at each contract change; 0.25% a year on the coins. Idle money earns T-bills.

## E. Candidates compared
60% B + 40% C ("crypto reserve candidate"), 60% B + 40% D ("regulated reserve candidate"), 60% A + 40% T-bills, all reset daily.

## Statistics
Compound yearly growth = (end/start)^(365/days)-1. Worst fall on daily closes. Sharpe = mean/sd x sqrt(365) of daily returns, once plain and once above T-bills. Errors from 91-day blocks.

## Where these rules left room, and what the reference program does (added after two blind rebuilds)
| Point | Reference reading | Effect of the other reading, points a year |
|---|---|---|
| Which hourly candle gives the 06:00 price | the one that closes at 06:00 | .1 to .5 for MINT, up to 1.1 for the 200-day rule |
| How four books make one day | four 6-hour steps, multiplied | .1 |
| Trades counted in the daily resets | net Bitcoin size and gold | also resetting both legs of the hedged pair costs about 1 point more |
| Warm-up | no signal in the first 30 days, no halving in the first 200 | small after 2016 |
| Gold brake | uses the size really held; decision of session j is held from j+1 | small |
| Regulated reserve on expiry | no profit or loss is booked over the expiry weekend | next contract from expiry 1.69 instead of 1.41; leaving the coin unhedged 5.22 with an 8.5% fall |
| Crypto reserve: cost per leg, how drift is measured, interest on margin | .15% for both legs together; margin earns nothing | 8.5 to 9.6 since 2020 |
