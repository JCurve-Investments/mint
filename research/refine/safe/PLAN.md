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

## Amendments
1. **After round 0 (32 designs, `out/designs_round0.csv`).** (i) My code for event (b) also let an exchange fail on a day of +50%, for every design. The plan names only the fall. Corrected to the plan; the rise is kept only for contracts held long, whose winnings stand there (this can only hurt P-n). It changes X-1 from 67.5 to about 48. (ii) Seen in round 0: every daily-checked cash margin below .67 was forced closed at least once in history, so the fixed rule throws out nearly all O and F designs and X-3 wins. The attack on X-3 (two exchanges failing together; 40% of the account an unsecured claim; 3% chance) is round 1.
2. **Repair idea of round 1, found after looking:** cash cannot follow a rising price, coins can. Design **H-n**: coins worth k of the account stay on the n exchanges as margin (they are part of the pair, so nothing idles), the other coins lie with keepers; dollars won or lost by the short are swept or refilled at the daily check. Collateral counted at 95%, minus balances cost T-bills + 5%. k = .06, .09, .125, .16, .19 (all reported); n = 2, 3; keepers: two own wallets, or two US funds, or one of each, or three (two wallets and a fund).
3. **After round 1.** H-2 (.16, two US funds) wins under the rule. Round 2 attacks it (`code/c3_attack.py`: slow dollars, lower collateral value, higher margin demands, fewer moves) and tests a pair held only while the trend is in, or only when funding pays. The first run of that showed 167 forced closings a year set: a fault of mine (new coins were not left at the exchange when bought); corrected, and rerun.
4. **Before round 3.** From round 2: at 80% collateral value and 5% margin demand together, .16 was closed .8 times on average and .19 never. So k becomes half of the pair's coins (.1875) and the money trigger 3 points. Round 3 (`code/c4_round3.py`), fixed before it is run: both exchanges fail together; short closed by the exchanges with nobody awake for 1, 4, 24 hours, with and without the coins at the exchange sold at once; winnings swept daily or hourly; higher highs (largest of three venues); transfer fees at $10,000, 50,000, 250,000; the rule repeated over every price, chance and cell; GROWTH and CORE places for crash dollars, including dollars that also back the short.
5. **After round 3.** Rule: H-2 half (two US funds) is .045 behind the best score and needs 4.0 instead of 6.1 actions a week, so it is chosen. The attack that broke it: 44 moves of money a year cost .9 to 2.2 points at $10,000 ($2 to $5 a move). Root: dollars won were sent out and the coins sold off by the same fall were bought back elsewhere, so one correction was paid as two moves. **Round 4 repair:** the pair's own coin corrections are made at the exchange with the dollars standing there ("settle inside"). Compared on moves, income, L; triggers 2, 3, 5 points shown; same rule.
6. **Guard, after its first simulation** (kept in LEDGER.csv): one-source faults passed the mark; two sources wrong by the same amount outvoted the third (stopped in 1% of cases, damage as without guard). Root: a vote cannot see a shared fault, but a split vote together with a jump can. Repair: when the sources are split and the middle has moved over 5% since the last good price, stop. Rerun on the same dates.
7. **That repair broke something** (seen on the rerun): in November 2018 one token source stood 2 to 9% away for days, so every real fall counted as "split and jump" and the guard stood still for 51 marks; the one-source faults became worse too. Root: a lasting offset is not a fault, and the comparison with a frozen last price never ends. Second repair: compare each source with ITS OWN price at the last good slot; stop only when the majority moved over 5% and the odd source moved less than half as much; after 4 slots accept the middle, with an alarm for a person. Same dates again; no further change afterwards whatever the result.
