# Crash orders: why they pay, whether they fill, how to improve them. Plan, 25 December 2026
Written before any new number. Known: forced and forced2 (coin pairs 1 to 100: 1.57 points a year; contracts 101 to 250: .78; pooled 1.02, error .17). "Spent" data: contracts 1 to 250, coin pairs 1 to 100, 40 Coinbase days. All of that may be used here to measure and design, and can confirm nothing.

## Part 1. Fills (measurement on spent data, not a test)
Every order whose limit the minute low reached (also the bare touches that the old .1% rule ignored). For each, all public trades from 20 minutes before to the exit. Fill models, order sizes $100, $1,000 and $10,000:
- **E, price priority:** we get what traded strictly below our price, at most our size. This is a rule of the exchange, not an assumption, but it ignores that we ourselves change the path.
- **Q1, Q2, Q5:** we stand behind 1, 2 or 5 times all bids displayed at our price or better when the order was placed; sales since then must have used that up and the price must be at or below ours. Displayed size from Binance bookDepth (contracts, 2023 on; bands to 5% below, extended with the slope of the last band). For coin pairs no book was ever archived: the contract book of the same coin, times the ratio of dollar volumes, and unscaled as the harder case.
- **Delay** 1, 5, 60 seconds after each renewal; in between no order stands. Already below on arrival: bought at the price of the next trade, taker fee.
- **Refusal:** no new order and no cancel in the minutes with most fills on the whole market. **Missed winners:** 30, 50, 70%.
- **Exit** at real sale prices one second after the exit minute opens.
Adverse selection: profit an order by how deep the price went through; bare touches beside them.

## Part 2. Causes (sorting on what was known in time)
Rival explanations and what each predicts:
1. **Forced selling with recovery.** Profit grows with contract discount to the coin, taker-sale share, fall of open interest, real liquidations (coin-margined contracts, archive June 2023 to October 2024).
2. **Pay for liquidity while makers withdraw.** Profit grows with the share of the book lost and price move per dollar sold, not with the amount sold.
3. **Plain Bitcoin rebound.** Profit = beta times Bitcoin after the fill; nothing left after that.
4. **Survivorship.** Profit falls away for coins that later died; random times earn the same.
Judge: slope of profit per fill on each measure within and between days, errors by day; which one still counts when all are in together.

## Part 3. Danger
Named days and long declines; loss of a full book; fills together; minute path; exchange or dollar token failing while filled.

## Part 4. Remedies
At most three registered forms, written here as an amendment and committed before any fresh market is opened for returns. Fresh markets: Binance coin pairs ranked 101 to 250 (set c), Binance coin-margined contracts (set d), Coinbase days not among the 40 already used (set e). They share crash days with the old sets. Downloading c, d and e before the amendment is allowed; computing a fill or a return on them is not.

## Part 5. Use in MINT. ## Part 6. Live paper record
Nothing dated 1 July 2025 or later enters parts 1 to 5. The first reachability test of the venues on 25 December 2026 showed a few current prices; they are used nowhere.

# Amendment 1, 25 December 2026, 05:05 UTC: three registered forms. Set c, d and e were not opened for any fill or return
**What the spent data showed (sets b = pairs 1 to 100, o = contracts 1 to 100).** (1) The old book spreads the money over 100 orders although only 5 or so are near their price; under a strict rule (open positions plus resting orders never above 10%) it earns 1.41 a year on b, not 1.57. (2) The rebound continues for four hours; the exit at half the fall leaves part of it. (3) Deeper orders earn in proportion to their depth and hardly ever lose. (4) Predicting the profit of an order (walk-forward ridge and trees on 16 measures) adds nothing once the money sits at the orders nearest to their price. (5) Contract discount and real liquidations do not predict the profit; a large fall on little selling and a thin book do.
**Fault corrected before this text:** in the first ranking all orders were equally near in every fifth minute (price renewed) and ties were broken by rounding; that flattered the slots (3.46 instead of 2.5 to 2.9 at 1%). Nearness is now measured in units of the coin's own movement and ties count against us.

## Common to all forms
Reference, gate, screen, delay, fill rule, costs and four-hour limit exactly as in forced2/PLAN.md. **Slots:** each minute the live orders are ranked by nearness = (order price / price two minutes ago - 1) / (standard deviation of 1-minute returns of the last 60 minutes, also two minutes old); only the first N have an order, N = (10% less open positions) / order size; money of an exit is free one minute later. No hedge.
- **Base:** 8% deep, 10% / number of coins an order, out at half the fall regained, same strict rule.
- **A:** as base, but .5% an order (at most 20 orders).
- **B:** 12% deep, 1% an order (at most 10), out at half.
- **C:** half the money at 8% and half at 16%, .5% an order (10 and 10), out when the whole fall to the order is regained.

## Fresh sets
c: Binance coin pairs ranked 101 to 250 (gate of pairs 1 to 100; cost as set b), from August 2020. d: all Binance coin-margined perpetual contracts (gate of contracts 1 to 100; cost as contracts without hedge), from August 2020; gains measured in dollars on price, the coin collateral is left out. Equal money in each. e: Coinbase, 60 days ranked 41 to 100 by gate minutes on Binance (the first 40 are spent), same forms with Coinbase prices and ranks, gate from Binance; shown beside, not in Holm. All share crash days with the old sets: new markets, not new times.

## Tests (one-sided, daily, c and d pooled; p = worse of days and months; Holm over three)
Each form must (i) earn above zero and (ii) earn more than base; its p is the larger of both. **Pass:** Holm p < .05, above zero at double cost, better than base in c and in d each, worst day not under -1%. **Fail:** (ii) below zero, or not above zero at double cost. Otherwise **inconclusive**.
Secondary, one test, not in Holm: in set c the net profit per order at 8% rises with "price move per dollar traded" (15-minute fall over 15-minute dollar volume as a share of the day's), slope of ranks, errors by day.
**Power.** On spent data the gains over base are .92 (.19), 1.35 (.34), 2.08 (.35). With half of that and the same noise t is 2.4, 2.0, 3.0: power about 65, 50 and 85% after Holm.
Rehearsal of the frozen program on b and o is in out/confirm_bo.json.
