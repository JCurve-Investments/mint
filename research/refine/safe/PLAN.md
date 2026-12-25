# SAFE: which building form removes MINT's largest single losses most cheaply (plan, 25 December 2026)
Written before any income, exposure or loss of my own was computed. I have read the reports of cost, falls, alloc, intel and grand3/portfolio and know their figures (for example: own custody gives up about .25 to .39 points against coins as collateral; funding averaged 11% with the trend in and 4.4% out since 2022). Paper only, data to 30 June 2025.

**Bets.** MINT's holdings (wb, wg of bench/dd.py) are never changed, except that forms which trade only in market hours fill later. Everything is a paired difference against MINT as recorded (costlib "recorded"). Gold is always: two funds, .10% a year, .05% a side, 2% zone. The reset zone is 2% everywhere.
**Kinds.** Incomes are arithmetic or paired choice (error: 91-day blocks). Losses are arithmetic at assumed events. Failure chances are assumptions, never estimates.

## Designs (Bitcoin half)
| Code | Coins | Short leg / trend | Cash |
|---|---|---|---|
| X-n | at n exchanges, as collateral | perpetual, same exchanges | 2.5 points there |
| O-n | own custody, two wallets with separate keys | perpetual on n = 1, 2, 3 exchanges | margin rule |
| F-n | two US coin funds (.25% a year, .05% a side) | as O-n | margin rule |
| M | two US coin funds | CME future, T-bills as margin at a broker, weekend orders wait for Monday 00:00 UTC | none at an exchange |
| B-own | only the trend, own custody, two wallets; no pair | bought at an exchange (.10%, and .40%) | T-bills |
| B-fund | only the trend, in two US coin funds, trades at the 18:00 UTC mark on New York sessions | | T-bills |
| P-n | none | trend in perpetuals on n exchanges | margin rule, rest T-bills |
Pair size .75 of the half; .50 and .25 for O-2. **Margin rule:** cash = mu x contracts held, mu in .20, .33, .50, .67; checked every 1, 24 or 168 hours; refilled or swept when off by more than 30% of target. Reserve cash is in T-bills outside; the reserve for an emergency is coins from the own wallet (O) or cash that needs 72 hours (F).

## Yardsticks
- **Income I:** mean of four cells (3% and real funding; since 2020 and since 2022; to 26 June 2025), points a year against the record; the worst cell is shown beside it. Forced closings that hourly highs and lows would have caused are booked inside it, averaged over check hours.
- **Failure cost:** chance x loss with 0 (and 50%) back. Exchanges .5, 1, 3% a year. Assumed for keepers: own wallets .5% (loss, theft, own error), US funds and brokers .1%. The leg left bare is charged with 10% against us.
- **Largest single loss L** beyond what the trend itself loses in the same move; the largest of: (a) one exchange fails and the bare leg moves 25% against us before it is hedged again (FTX week); (b) one exchange fails on the day of a 50% fall, with the winnings of the short still there; (c) the exchanges close the short at -25% on the way to -50%; (d) +50% in a day: closed, then 25% back while bare; (e) one keeper of coins lost. Each at the largest exposure met since 2015 or allowed by the rule, whichever is larger, trend in or out.
- Also shown: total loss including the trend's own (at most 21.3 in a 50% fall), bare-leg tail over 1, 4, 24 and 72 hours, actions a week.

## Selection rule (fixed now)
**Score = I - failure cost (1%, nothing back) - .01 x L.** The last term is a price for size: one point of largest loss may cost at most .01 a year. Highest score wins; within .05 of the best, the design with fewer actions a week wins. Out: more than one planned check a day, or a forced closing in history at a daily check at any of the 24 check hours. Neighbours reported, not used to choose: price 0, .005, .02, .05; chances .5 and 3%; 50% back; own wallet 0.1 and 2%; coin fee .40%; each single cell.
Frontier: designs for which none has both more income and a smaller L.
**Attack after each choice (at least three rounds):** failure on a crash day; two exchanges failing together; same dollar token everywhere; reserve money stuck over a weekend; short closed by the exchange with nobody awake; small account minimums and transfer fees; check hour moved; prices of other venue. A break is traced to its cause; repairs are new rows marked "repair" and judged by the same rule. Repairs are found after looking, and said so.

## GROWTH and CORE
Same yardsticks. Places for the 10% crash dollars: one exchange; split over two or three; the same dollars also serving as short margin (exchange holds the larger, not the sum); none. Income of the orders at the reviewers' cautious level. Splitting is assumed to earn the same per dollar; I state what would undo it.

## Data guard
Stand-alone, standard library only. Median of three sources; alarm above 2%; unchanged for 6 hours = stale; two left: act if within 2%, else hold; one left: hold; every decision recomputed from repaired history. Gold: daily moves of three sources, because units differ. Tests: planted single, double and total faults. **Pass:** any fault in one source changes nothing beyond the normal gap between sources; faults in two sources are caught or stop trading; on clean history no more than one false hold a year and a result within one error of the unguarded one. Damage measured as in intel part d (90 days later), 400 random dates, with and without guard.

## Prototype
Written from the rules alone, without costlib or dd.py; must reproduce the chosen design's yearly return within .1 point and its fall within .2.

## Paired test length
Refined version against version 1 of FWD-V1, both in paper: weeks until the difference exceeds twice its error, and until it does so in 80% of cases, from 7-, 28- and 91-day blocks. FWD-V1's log is not read.

## Checks
Ledger against costlib on shared cells (within .03 points); conservation of money; changed future prices leave earlier states alone; made-up path with a known forced closing. **Power:** incomes are near-certain sums; their errors come from funding, .1 to .3 points. Differences below .1 count as equal.
