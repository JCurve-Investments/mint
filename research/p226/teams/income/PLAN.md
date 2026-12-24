# Income team: plan, committed before any outcome of these tests was computed (24 Dec 2026)
Seen before writing: the old reports, the assignment rows, and how much data exists. Blocked by the network rules here: Ken French library (industry portfolios with dead shares), BitMEX (funding from 2016). Data end 30 June 2025.
**Common.** Stream = daily return above T-bills after bench costs; money = `add_stream` (20% of MINT's risk) unless stated; full record from `evaluate`, with doubled costs and one day late. Futures returns are already above T-bills. Also shown for every stream: its own Sharpe with error, since 2018, daily and monthly link with MINT, MINT's worst fifth of months. "Carry swap" = MINT with its own carry part (half the account x [75% x funding x .354 - 1% a year]) exchanged for the entry's version, both on the same funding; primary on funding x .354 (MINT's assumption), also shown on funding paid in full.
Dip rule (frozen, THREE-1) = close above its 200-day average and a 5-day fall beyond one normal 5-day move; buy next open, hold 5 sessions, extended if the sign repeats.
| Code | Primary test (one) | Lab |
|---|---|---|
| NEWS-FADE71 | Bitcoin headlines Nov 2019 to June 2025, direction from MINT's own keyword rules (stand-in: in production an AI set the last word), seen 1 hour late. If price moved over .25 daily sigma in that hour and the forecast points against it, follow the forecast 24 h. Accuracy by separate episodes (6 h apart) and stream | lab_clue direction, h 1, active 20% |
| S3-SHOCK | Bitcoin minutes Nov 2019 to June 2025 (2019-23 never used by that study): 15-minute move beyond 4 sigma (past 24 h), reversal, in 1 minute later, 4 h, .10% a side. Neighbours 5 and 60 minutes, 3 and 6 sigma, 1 and 24 h. Secondary: resting orders | lab_clue direction, h 1, active 20% |
| GOLD-REV | Opposite of the 30-day move on silver, platinum, copper futures from 2000 (never used for this), equal risk, daily. Neighbours 21 and 42 days, palladium; gold itself shown | lab_price gold, added |
| TM-CARRY | Carry swap with the original rule (in above 5% a year, out below 0, taker costs, basis included). Shown: stream alone above T-bills; Deribit funding from 2019 as a second venue | lab_clue stream |
| CARRY-K1K4 | Carry swap with cost-aware switching, T-bills on idle cash and resting orders (C1+C3+C4) | shares TM-CARRY |
| CARRY-K2 | MINT plus half the difference (C1+C2) minus C1 at .354; paid funding shown | shares TM-CARRY |
| CARRY-K5 | Carry swap with the full bundle C1 to C4 | shares TM-CARRY |
| CARRY-K8 | Already inside MINT. Test of what is still open: in one book the trend part must pay the same changing funding the carry part receives, instead of a flat 3% a year. MINT with that correction. Shown: what the book adds against T-bills | shares TM-CARRY |
| REV1-FEAT | Net large-trader position against its past 156 weeks, sign plus as registered, on 30-day trend trades of 22 futures; money: `apply_clue` gold, size | lab_clue size gold |
| REV1-SIZE | Ridge forecast of the net result from price clues, learned each January on closed trades of other markets, size .5 to 1.5 by rank, on MINT's Bitcoin and gold holdings (`multiply`) | lab_clue size |
| REV2-FEAT | log(10-day / 60-day volatility), sign plus as registered, on trend trades of the 98 markets and 189 shares REV-2 never saw; money: `multiply` on Bitcoin and gold, size | lab_clue size |
| FG-XFUND | Binance against Deribit Bitcoin funding, original rule (in at 10%, out at 2% a year, .20% a round leg), T-bills charged, error added | lab_clue stream |
| MI1-CAUSE-FORCED | Fresh coins (ranks 41 to 100 by trading, never used): hourly move beyond 3 sigma net of Bitcoin with open interest in its lowest 5% and takers on the same side; fade 24 h, hedged, coin .15% and Bitcoin .10% a side | lab_clue stream, 12 markets |
| MI1-LEAD-FALLS | Same coins, forced falls only, buy, one leg, 4 h. Neighbours 1, 8, 24 h; resting orders shown | same |
| MI1-LEAD-5SIGMA | Same coins, 5 sigma on volume below usual, fade 24 h, hedged. Neighbours 4 and 6 sigma | same |
| MI1-CAUSE-GOLDVOL | Share, bond and metal funds (not gold): day beyond 1.5 sigma, volume 1.65 times usual, no CPI, jobs or Fed day; fade 5 sessions. Gold alone shown | lab_clue stream |
| LIQUIDATION | Binance coin-margined liquidations WITH sides, 20 coins, June 2023 to Oct 2024: hour whose forced selling (buying) is in the top 1% of 30 days; trade against it 24 h. Neighbours 4 h, 72 h, top 0.5% and 2% | lab_clue stream |
| BIGWIN-HOME | THREE-1's learned chance of a top-tenth result, trained on other markets, sizes .75 / 1 / 1.5 on MINT's own holdings (`multiply`) | lab_clue size |
| GOLD-DIPS | Dip rule on five metals (gold, silver, platinum, palladium, copper futures) from 2001. Gold alone shown | lab_price gold, added |
| BTC-DIPS | Dip rule on Bitcoin at .10%. Years 2012 to 2015, never used, judged separately; against random holds in up-trends | lab_price Bitcoin, added |
| INDEX-DIPS | Dip rule on all 24 share indexes, from 1987 (13 of them and the years before 2001 were not in the old test) | shares GOLD-DIPS |
| FUND-DIPS | Dip rule on every share fund we have (about 65). Shown: size by depth of the fall; worst losses replayed | shares GOLD-DIPS |
| COIN-DIPS | Dip rule on 40 most traded coins with Bitcoin's move taken out by a short in Bitcoin (60-day beta), 2018 on, .15% and .10% a side | shares BTC-DIPS |
| GOLD-SILVER | The same ratio rule (250 days) on 16 linked pairs, listed in pairs.py, equal risk. Gold and silver alone shown | lab_clue stream |
| FUNDING-PARK | Carry swap: Bitcoin funding only while its 7-day rate beats T-bills, else T-bills. As registered, T-bills are paid on parked cash | shares TM-CARRY |
| COIN-MOMENTUM | Registered 28-day rule, weekly, 50 coins, dead ones included, each coin sized by inverse volatility, spot 2018 to Aug 2020 then perpetuals with funding | lab_clue stream |
| FUND-MOMENTUM | Registered 12-1 month rule on all country and sector funds (about 65 instead of 22). Shares since 1986 shown (survivors) | lab_clue stream |
| COIN-LOSERS | Registered one-day rule on the same joined coin panel from 2018 | shares COIN-MOMENTUM |
| MATCHED-YEARTREND | 5-day falls beyond 1.5 normal moves in the 98 markets not used for it: rank link of the past year's trend with the next 10 days; stream: buy falls of past winners, sell falls of past losers | lab_clue stream |
| BIGWIN-COINS | Coins against each other on the same day: low market value to realised value plus growing addresses (signs as registered), long best third, short worst third, weekly | lab_clue stream |
| BIGWIN-BTC | Frozen sizes of the coin model on MINT's Bitcoin holding from 2019 (`multiply`, cap kept); against its same-exposure twin | lab_clue size |
| Q3-VALUE | Registered value and momentum stream on all markets of both halves (about 150), as far back as they go | lab_clue stream |
| Q8-CARRY | Registered carry rule on Fed exchange rates and OECD short rates from 1990, without the Turkish lira | lab_clue stream |
**Methods.** Poker: `expected_value` of all trade lists. Pokemon: fixed weights, equal risk between my mechanism groups (dips, relative, carry, reversal, calendar-free big-winner streams), no choosing; by market state from `evaluate`. Byakugan: forced flow, liquidations, large-trader positions. Return by Death and Shikamaru: worst 20 dip losses, one fixed change tested on the other losses; wait 1, 3 days, hold 3, 10 days, depth sizing. L: gross against net, and power, for each failure. Shadow Clone only through the bench.

## Amendments (made after the plan was committed, with the reason)
1. GOLD-SILVER: the sessions round a futures contract change are taken out of signal and profit. Reason: Yahoo joins contracts without adjusting, and as planned these jumps WERE the profit (+0.95 points; -1.74 without them). Both results are kept.
2. CARRY-K2, K5: the premium of dated contracts is cut by the same .354 as funding, and price gaps of up to 5 days are filled. Reason: uncut, K2 showed a false +2.1, and a gap ended the window in 2023.
3. CARRY-K8: no doubled-cost version exists (it changes a funding rate, not a trade). The other carry swaps have no separate one-day-late version, except FUNDING-PARK.
4. Market counts that were guesses in the plan: 84 funds for dips and 78 for momentum (not about 65), 21 share indexes (not 24), 128 markets for value (not about 150).
5. NEWS-FADE71: the B3 part of MINT's rules has no keywords, so only B1, B2 and B4 give calls.
6. BIGWIN-HOME, REV1-SIZE: the pool is 529 markets (372 coins, 157 others) instead of the 42 funds and futures of the old study; clues about earlier trades and trading volume are left out, because MINT's own trades do not have them in the same form.
7. BIGWIN-BTC: sizing starts in January 2020, not 2019: fewer than 150 coin trades had closed before that.
8. After looking: the best-minus-worst-third measure for the two learned scores with its check on buyable markets, the split of dips by the number of funds falling together, and the combination without fast streams. A comparison of dips with ordinary weeks by period was added too. All are labelled as added later.
