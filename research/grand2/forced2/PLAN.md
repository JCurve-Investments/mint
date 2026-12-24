# Deep resting orders on markets not used before: plan, 24 December 2026
Written before any fill or return on these markets was computed. Known: forced/REPORT.md (the 8% form was picked after its last block was seen). Seen here so far: file lists, daily volumes, old code.

## Markets (all with dead ones, chosen by dollar volume of the previous month, at least 20 trading days in it)
- **a.** Binance USDT contracts ranked 101 to 250, January 2021 to June 2025 (fewer exist early on).
- **b.** Binance coin pairs in USDT ranked 1 to 100, January 2018 to June 2025. Leveraged tokens and dollar or currency tokens left out; UST stays in, because leaving it out would be hindsight. Few pairs exist in 2018.
Whole months of 1-minute bars are fetched for every member, so no selection by later price moves is needed.

**How new is it?** 2018-01 to 2020-01 in b is new time and a new market. Later parts are new coins (a) or a new market for mostly the same coins (b), but the same crash days as the old study. Those days cannot count as fresh proof of timing. The two parts are therefore also tested alone.

## The one frozen rule (from forced/code: `A0.08|br25live`, `half4h`, `rest`, `book2`)
1. Reference: last finished 5-minute close. Order at 8% below. Renewed every 5 minutes.
2. Order is live only while at least 25% of the market's top 100 are down over 2% in 15 minutes, and the coin is not down over 40% in 24 hours. For a the gate uses the old top 100 contracts, for b the coin pairs of b.
3. **Change required by the task:** the old code used the close that ended the same second the order became live. Here price, gate and screen must all be one full minute older. The old timing is shown beside it, not tested.
4. Filled if the minute's low is .1% beyond the order, at the order price; when the market is already below at placement, at that minute's open as a taker. Previous minute must have a bar and there must have been a trade in the last 15 minutes (halts).
5. Out at the first minute open after a close at or above half the fall regained, at the latest after 4 hours. A pair that stops trading leaves at its last price.
6. Size: 10% of the account divided by the larger of 100 and the number of coins (a: .067% with 150; b: .1%), never cancelled inside a minute, so all together are at most 10%.
7. a is hedged with the Bitcoin contract from the next open. b is **unhedged** (no contract account needed, and none existed in 2018); b hedged is shown from February 2020 on.
8. Costs. a: as before: entry .02% (taker .05 + .15%), exit .05 + .15%, Bitcoin .12%. b: entry .10% (taker .25%), exit .10 + .15%. Double beside it.

## Registered tests (one-sided, mean daily account return above zero; p = the worse of errors by day and by calendar month; Holm over three)
- **T1** a and b pooled, half the money in each, all days 2018-01 to 2025-06, each crash day one observation.
- **T2** a alone. **T3** b alone, January 2018 to January 2020.
**Pass:** T1 Holm p < .05, above zero at double cost, above zero in most years. "Confirmed" also needs T2 and T3 above zero at double cost; without that it stays a lead.
**Must also be shown:** unhedged b against Bitcoin bought at the same moments with the same money; random-time copies; without the best 5 days; worst day and minute-level fall; idle months; link with MINT.

**Power.** Old deep series: t 6.5 in 5.4 years. If the true effect is half as large and the noise the same: a, 4.5 years, t about 3, power about 90%. T3 has two years and 10 to 60 pairs: with half the effect t is about 1 to 1.5, power 25 to 45%. A miss there is not a refutation; a negative figure would be a warning.

## Checks
Bad ticks: price jumps over 5 times or below a fifth between bars, fills in minutes with under $1,000 traded, trades around a sample of fills (aggTrades). Coins renamed or re-denominated: found as gaps plus jumps. Planted rebound and no-signal control. Fills recomputed with the future scrambled.
**Attack on the old study:** own code, not importing theirs, on raw files of at least the 25 biggest event days: F in the final block and the deep orders; gate timing; share of missing minutes and trade counts on 19 May 2021, 5 August 2024, 3 February 2025.
**If it fails:** cause, and at most one aimed remedy, labelled as found late.

## Amendment 1, 18:47 UTC, after the three registered tests were seen (all passed) and before any Coinbase price was read
Task part (c), second exchange, not part of Holm because the first results are known. Coinbase USD pairs of coins that were in set b that month (Binance volume rank, so point-in-time). Days: the 40 days from 2018 to June 2025 with the most gate minutes on Binance spot, chosen by gate minutes and not by any return. Same frozen rule on Coinbase minutes; gate and 24-hour screen from Binance; fee .10% as before, and .40% entry and .60% exit beside it (small-account list price). Minutes without trades have no bar on Coinbase; then the last close is carried for the order price and exits, a fill needs a real bar. Expected if real: about the same gain a fill as on Binance on the same coins and days.
