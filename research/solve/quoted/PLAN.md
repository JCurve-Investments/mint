# Plan: is a quoted income "learnt at once"? Barriers 13 (problem 2) and 14. 2 January 2027
Written before any price of the contracts below was looked at by me. Seen by me: file lists, dates, counts of days with trades; Bitcoin on Binance (seen years) to check the engine.

## Who read which dated futures before
| Contracts | Read by | For |
|---|---|---|
| CME Bitcoin month | grand G1, grand2/reserves, solve/funding, devil | this very rule |
| CME ether month | grand, grand2, solve/funding T4 | this very rule |
| Binance Bitcoin quarter | grand2/reserves aq.py | this very rule |
| Binance quarters of ETH ADA BCH BNB DOT LINK LTC SOL XRP (and EOS ETC FIL TRX) | resolve153 CARRY-K2 (premium at 90 days against funding, pooled: futures paid less), barrier/payers M2, M4, M5 (dated against perpetual) | other questions. Never the rule, never against T-bills, never against always holding |
| Kraken dated (ETH LTC XRP BCH), Deribit dated (ETH, BTC) | nobody | - |
| Gold December contracts | barrier/payers M3: +.47 (.40); closed | closed |
| Bybit, OKX | nobody; not on the list of hosts that open | not probed |
So the files of eight coins are new FOR THE RULE, Kraken's three coins are new altogether. **The years are not new:** these premiums move with Bitcoin's, whose history made the rule. "Promising" is the ceiling; even a pass is not proof on independent years.

## Sample (fixed)
Main pool: ADA, BNB, DOT, LINK, SOL (Binance), LTC, XRP, BCH (mean of Binance and Kraken). Quarter contracts only, from the first month in the archive (Kraken March 2020, Binance August 2020) to 30 June 2025. EOS, ETC, FIL, TRX: two to four months of trading, left out now. Ether (Binance, Kraken, Deribit since June 2019) is shown apart because its CME basis was seen with the rule. Bitcoin is not counted.
Price: 16:00 New York, weekdays. Binance: mark price (made from quotes) less the exchange's own index in the same minute; the contract must have traded in the last 24 hours, else no quote (dead contracts and rows after expiry drop out). Kraken and Deribit: last trade of the last 24 hours against the index of the same hour (Coinbase before October 2020). Quotes more than 30% from the index are thrown away.

## Rule (frozen, solve/funding/core.py)
Nearest contract; yearly basis = b x 365 / days left, not read in the last 5 days; median of 5 sessions; in above 10%, out below the 3-month bill; acts one session later. Only change: quarter instead of month, because only quarters exist for all coins. **Form:** the coin itself is the security of a coin-margined short of the same value: its dollars grow as S/F, no forced closing, all the money works. Out = T-bills. **Twin:** always in, same contracts, same start.
Costs: coin side .12%, future side .10% (Kraken .15%), each run-out contract .02% and the new one .10/.15%. Doubled as a check.

## Tests (Holm over 3)
1. **MAIN (problem 2): rule less always holding**, mean over the coins alive that day, points a year on the money of the position, net. Mark: above two errors (larger of 91- and 182-day calendar blocks; all coins in one block because they move together), above 0 at double cost, above 0 without its best year, and **better than 95% of 500 copies with all coins' in/out pattern shifted together by 60 days or more** (otherwise it is only "holding less").
2. **(Barrier 14): gain over T-bills on the account with 2% of the account at each of three exchanges** (Binance: its eight coins with ether; Kraken: its four; Deribit: ether), less expected failure of 1.9% a year of the money there while it is there. Mark .5. Arithmetic beforehand: 6% of the account needs 8.3 points above bills, so I expect that it cannot be met.
3. **Learner (only counts if 1 passes):** experts = entry levels 4, 6, 8, 10, 12, 15, 20%, "always" and "never"; out below bills. Start: half the weight on 10%, the rest equal. After every close the weight of a level grows by exp(30 x its net excess that day, mean over all coins). Each coin holds the weighted mean of the levels' wishes, one session later, changed when off by over .1. Twin: 10% frozen. Mark: two errors, and never under 90% of the twin's wealth.

## Is it learning? Fixed comparisons, shown
(a) "Plain arithmetic": in when the quoted pay over the rest of the contract exceeds bills by the cost of a round trip (.44%), out below bills: no number taken from the past. If the 10% rule is not better, nothing was learnt.
(b) Always holding with the same average share. (c) Split into days: what the twin lost while the rule was out = quoted in advance or surprise? Quoted loss = (yearly basis - bill) known at the prior close.
(d) Before/after 2022, each coin, Kraken alone, only contracts trading over $100,000 a day, two sessions late, last trade instead of mark.
Independent events: number of separate spells in which most coins are out, and flips of the pooled signal.

## Power
Bitcoin on Binance with this engine (seen): gain +.94 (.59) since August 2020, 8 switches; the .55 on the account quoted by the Devil's Advocate was for the two-fund form with its fees. If the other coins are alike, the chance of two errors is about one in three. Coins with lower premiums gain more from being out. Levels 4 to 20% differ little on Bitcoin (pre.py), so the learner has next to nothing to find: I expect under +.5.

## If the main test fails
Cause, deeper cause, and a second, materially different design with its own sealed test (PLAN2.md).
