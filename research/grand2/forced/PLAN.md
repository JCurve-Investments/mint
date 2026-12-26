# Forced selling: can MINT be paid for supplying cash? Plan, 24 December 2026
Written before any return was computed by this team. Known beforehand: the auditor's rough sample (8 months of 2021-22, 20 coins, orders 5% under the last 5-minute close: +.94% a fill day, error .33, single fills to -74%) and my own count of fills in 2020 to 2023 (no returns). 2024-01 to 2025-06 is not opened, not even counted, before the rule is frozen in FROZEN.md and committed; its raw files are downloaded without printing anything but bar counts.

**Data.** Binance USDT contracts, the 100 most traded in the previous month (dead ones stay until their last bar), 1-minute bars of contract and index price (index = basket of coin exchanges), from data.binance.vision. FTT in November 2022 fell outside the 100: added as a separate stress case. Open interest (5 minutes) for event days. Costs: `bookTicker` on crash days of 2023.

**Split.** Design 2020-02 to 2022-12, choice 2023, one look 2024-01 to 2025-06.

**Power.** An order 5% below fills on 108, 228, 161, 202 days in 2020 to 2023; auditor's spread of day results is 3.2%. Error of the mean day: about .14% in design, .23% in 2023, .20% in the final block. A true +.6% a fill day is found with 80% power there; the auditor's .24% of 2022 is not. At .5% of the account a coin and 3 fills a day, .6% is about 1.8 points a year.

## Orders (one position per coin; every condition uses finished minutes only)
- A. Last 5-minute close less 3, 5, 8, 12%. A2: less 10 or 20 times the coin's own 5-minute swing of the past day (between 2 and 25%).
- B. **Fair-value order:** index price of the previous minute, times the coin's normal premium (median of the past day), less 1, 2, 3, 5%. When news moves the coin itself, the order moves away; it fills only when the contract is thrown below its coin.
- C. Lower of A (5%) and B (2%), and similar combinations if A and B each look useful.
- Mirror of A and B: sells above (squeezes).
- Filled if the minute's low is .1% beyond the order. Filled at the order price; if a renewed order is already beyond the market when placed, at the minute's open as a taker.
Exits: after 15 min, 1 h, 4 h, 24 h; or half the fall regained (A) / premium gap closed (B), at most 4 h or 24 h. Exit at the next minute's open; a dead contract at its last price. Hedge from the open after the fill minute: none, Bitcoin contract, or own index (only possible for someone who already owns the coin; diagnosis and the pair version).
**Costs.** Entry .02%, exit .05% plus half spread in a crash (.15% until measured), Bitcoin .06% a side. Also doubled. Hedge 5 minutes late. Harsh fills: 30% of winning fills lost, all losers kept.

## Causes (design years only)
Features just before the fill: Bitcoin and median coin move over 15 and 60 min, share of coins falling, index move of the same coin, premium against normal, taker-sell share, volume burst, open-interest change over 1 h, past day and week return, month since listing. Hypotheses: H1 fills with contract far below index rebound, fills where the index fell as much do not; H2 market-wide cascades pay, lone falls do not; H3 worst losses are lone falls with bad news in the index, and B avoids them.
**Remedies for the large loss, in this order:** (1) order tied to the index; (2) leave at once if the index keeps falling, or own-index hedge; (3) caps and no orders in coins with deadly signs (fallen over 50% in a week, or new). At most three rounds.

## Pair version (gap 4)
Holder of coin + short contract: close both when the contract is far under its normal premium, reopen at normal; open new pairs when it is far above. Compare with acting at a fixed hour. Costs .10% coin, .05% contract a side plus spread. Marks from the past week. Points for a 40% reserve.

## Choice and test
Choose by t (event day) after costs in design; keep only what is also above zero in 2023 at double costs; write it to FROZEN.md. **One registered test:** mean daily account return of the frozen rule in the final block above zero, one-sided, errors by day and by month. Pass marks: p < .05; above zero at double costs; better than random-time fills and than Bitcoin bought at the same moments; above zero without the best 5 days; worst day above -1% of the account. Caps: .5% of the account a coin, 5 to 10% in total. About 60 to 100 variants in design, all counted.
**Controls.** Planted rebound found; random times give about minus costs; future scrambled leaves orders unchanged.
