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
