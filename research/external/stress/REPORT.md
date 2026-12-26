> **Added by the coordinating session after its own check, 24 December 2026.** The remedy "no hedged pair, idle money in T-bills" was recomputed with separate code: -.2 points a year since 2015 and +.8 to +.9 since 2022, as stated below. **But that assumes coins cost no more to trade than contracts.** Each .05% of extra coin fee takes off about .4 points a year (the Bitcoin half turns over 16 times a year). At .05% extra the gain since 2022 is +.3 (error .2), at .15% it is -.6, at .35% it is -2.5. It is protection that costs something, not extra profit.

# What can break these accounts, and what helps (24 December 2026)
Paper research, prices to 30 June 2025. Losses are shares of the whole account. Every scenario was laid on each of the 2,008 days from 2020 to June 2025, for all accounts alike. Sizes marked * come from real events (links in PLAN.md, read as search extracts); the others are assumed. All chances of failure are assumed.

## Result
**The tested falls of 5 to 11% say little about the largest danger, which is one company holding the money.** The crypto reserve makes this worse: when it is open, 70% of that account sits at one exchange, against 50% for Best MINT and 30% for the others. The accounts without an exchange lose nothing when one fails, but then depend on one fund custodian and one broker.

| Worst day, % lost | 1 Best MINT | 2 60% + crypto reserve | 3 + futures reserve, $250k | 4 + fund reserve | 5 funds only | 6 60% + T-bills |
|---|---|---|---|---|---|---|
| Exchange fails, nothing back | 50 | **70** | 30 | 30 | 0 | 30 |
| 17% back (Mt. Gox*) / 60% back (Celsius*) | 42 / 20 | 58 / 28 | 25 / 12 | 25 / 12 | 0 | 25 / 12 |
| Futures broker fails, 37% back (Peregrine*) | 0 | 0 | **20** | 0 | 0 | 0 |
| Fund custodian loses 20% / all coins | 0 | 0 | 5 / 23 | 4 / 20 | 10 / **48** | 0 |
| Bitcoin gap -30% / -50% | 13 / 21 | 8 / 13 | 8 / 13 | 8 / 13 | 8 / 13 | 8 / 13 |
| +40% while collateral is late, then back | 13 | 20 | 16 | 8 | 0 | 8 |
| Stablecoin at .88* / .07* | 6 / 13 | 9 / 24 | 4 / 8 | 4 / 8 | 0 | 4 / 8 |
| No orders for 3 / 7 days, real prices | 6 / 8 | 6 / 5 | 3 / 4 | 3 / 4 | 4 / 6 | 4 / 5 |
| Chain: crash, outage, exchange fails | 47 | 63 | 28 | 28 | 12 | 28 |
| Years to recover from an exchange loss at 14% a year (at past growth) | 5.3 (2.9) | 9.2 (6.4) | 2.7 (2.3) | 2.7 (2.3) | 0 | 2.7 (2.3) |

**Size.** At $10k and $50k no micro contract fits in account 3 (it needs $53,600), so it is 60% MINT with the 200-day rule plus T-bills. At $250k four fit. With $1 an order at the broker (assumed), fees are under .1 point a year from $28,000 (Best MINT), $58,000 (account 4) and $83,000 (account 5); at $10k account 5 pays .8 points.
**Small matters** (worst day): margin demands x3 under .1%, funding at -52% a year for four weeks 1.5%, 20% of orders missed .3 points a year.
**Being repaid is not being whole.** FTX's small claims got about 119% in dollars after 2.3 years; at 14% a year the wait still costs 12% of the money. The table leaves this out.

## When is short margin really needed?
Best MINT is net short on 81% of days, and fully short on 39%, when no trend position is on. In a trend its long contracts cancel much of the short. A full short is closed after a rise of 32%. The biggest 24-hour rise on such a day was 23%, so with a daily refill the pair was never closed. Without refills for a week it would have been closed from 7 starting days. **The crypto reserve is the weak spot:** it is open in rising markets, is not refilled daily, and could at times be closed by a rise of only 6%. Day highs would have closed one coin's pair on 7 coin-days. A week without orders would have broken a hedge from 128 of 2,008 starting days.

## How likely? A table, not one number
Ten-year chance (%) that an exchange failure costs over 10% / over 25%, and the average cost in points a year. A quarter of failures each return 0, 17, 60 and 100%.

| Failure chance a year | .25% | .5% | 1% | 2% | 4% | Cost at 1% / 4% |
|---|---|---|---|---|---|---|
| 1 Best MINT | 2 / 1 | 4 / 2 | 7 / 5 | 14 / 10 | 26 / 18 | .28 / 1.1 |
| 2 crypto reserve | 2 / 1 | 4 / 3 | 7 / 5 | 14 / 10 | 26 / 19 | .29 / 1.2 |
| 3, 4 and 6 | 2 / 1 | 4 / 1 | 7 / 2 | 14 / 5 | 26 / 10 | .17 / .7 |
| 5 funds only | 0 | 0 | 0 | 0 | 0 | 0 |

## Stressed maximum loss (2,000 ten-year clones, all failures arriving, same luck for all)
| | Fall in history | Median clone | 1 in 20 | 1 in 100 | 1 in 100, no failures | 1 in 100, all chances doubled |
|---|---|---|---|---|---|---|
| 1 Best MINT | 11.0 | 16 | 43 | **54** | 26 | 55 |
| 2 crypto reserve | 4.8 | 8 | 30 | **71** | 10 | 71 |
| 3 futures reserve, $250k | 4.8 | 8 | 25 | 32 | 11 | 34 |
| 4 fund reserve | 4.7 | 8 | 25 | 32 | 10 | 34 |
| 5 funds only | 5.7 | 8 | 12 | **14** | 12 | 16 |
| 6 60% + T-bills | 6.3 | 9 | 25 | 33 | 15 | 35 |
| 60% funds, no pair, no reserve | 5.8 | 8 | 12 | **14** | 13 | 16 |

If growth is lowered so that Best MINT earns 14%, the 1-in-100 falls are 59, 71, 36, 36, 24, 36 and 25. The growth given up by account 5 against account 4 is about .6 points a year with failures counted.

## Remedies on Best MINT
Cost in points a year, all years / since 2022 ("from 2020" where funds are needed). "Removed" = expected yearly loss removed at the assumed chances. The largest single loss is 50 without a remedy.

| Remedy | Cost | Removed | Largest loss | Repaired version | New risk |
|---|---|---|---|---|---|
| Two exchanges | .06 (assumed) | 0 | 25 | | fails twice as often |
| Coins outside, daily sweep | 1.1 / .7 | .17 | 21 | sweep after a 10% move: .6 / .3, removes .18 | late transfers |
| Funds only (from 2020) | .5 / 1.9 | .60 | 46 | | one custodian |
| **No hedged pair, idle money in T-bills** | **.2 / -1.0** | .55 | 42 | coin only as a fund: .8 / 1.9 from 2020, removes .61 | money must arrive in time |
| Resting stop 10 / 15 / 20 / 25% | 6.4 / 5.7 / 3.4 / 1.8 | 0 | 50 | 10% stop only after a day of silence: .07, removes .01 | sold at lows |
| Halve on data 24 hours old | .25 (assumed alarms) | 0 | 50 | | false alarms |
| Double margin at the exchange | .3 / .5 | 0 | **62** | coins back the contracts: free, removes .10 | more money there |
| Size by room before a 15% limit | 6.3 / 4.2 | .24 | 50 | only below half the limit: .9 / .7, removes .02 | stays small after a fall |

- **None dominates on everything.** Removing the hedged pair comes closest. Since 2022 the pair has earned 1.0 point a year less than T-bills would, so leaving it out would have paid. It needs dollars moved between broker and exchange within hours; if they wait at the exchange, the interest and most of the safety are lost.
- **Why remedies failed.** Stops sell on short dips and buy back higher: 264 hits at 10%. Gaps jump over them. Extra margin protects the hedge by enlarging the larger danger.
- **On account 2** only one remedy passes the rule in the plan: letting coins back the contracts (free here, .15 removed, the late-collateral loss of 20% gone). Removing pair and reserve cost 4.6 points a year since 2020, but .1 since 2022: the income being protected has mostly gone. A second try, holding the pair only while funding beats T-bills, failed (.3 to .5).
- One exit rehearsal costs .11% of Best MINT. Its benefit cannot be measured from prices.

## An architecture that works when no order can be sent for a week
**60% MINT with the 200-day rule in a Bitcoin fund and a gold fund, everything else in T-bills: no exchange, no contracts, no stablecoin, no short fund.** Nothing in it can be closed by force. Frozen from any day: average gain .2%, 1-in-20 loss 1.5%, worst 6.0%, no hedge broken (4.6% for account 6, which decides four times a day instead of once). Tested growth 15.1% a year, fall 5.8%, against 16.7% and 6.3% for account 6. Its weak point is the custodian: at most 25.5% of the account. Account 5 adds about 1 point a year but raises that to 48%.

## Limits
Failures of two exchanges are treated as independent, which flatters the split. A shortfall at the share broker (5% assumed) would in practice be covered at these sizes: [SIPC](https://www.sipc.org/for-investors/what-sipc-protects) protects up to $500,000, but not futures. Coins and margin at one exchange, the 1% closing level and ether at 1.2 times Bitcoin are assumptions. The clones know only 2020 to June 2025. The 10% price drop added when a hedge vanishes with its broker or exchange, and the second try on remedy 4, were not in the plan. Tax and theft from the owner are left out. All planted checks passed (checks.json).

Files: scenarios.csv, exposure.csv, clones.json, remedies.csv, small.json. Run order: model, stress, remedies, clones, small.
