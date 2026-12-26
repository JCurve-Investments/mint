# Deep resting orders in market-wide falls: tested on markets not used before
**Status: confirmed by the marks set in advance, but small.** It passed in other coins, in plain coin trading without a contract account, on a second exchange, and in 2018 to January 2020. Limit: from 2020 on these are mostly the same crash days as in the first study. Wholly new time is only 24 crash episodes. "Points" are a year on the whole account; brackets hold the standard error.

## Rule (PLAN.md, committed before any result)
Orders 8% below the last finished 5-minute price, live only while a quarter of the 100 leading coins are down over 2% in 15 minutes; no coin down over 40% in a day. Out at half the rebound or after 4 hours. All orders together are at most 10% of the account. One change, required by the task: every price behind an order is one full minute older than in the old code. Whole months of 1-minute bars were fetched for every coin, so no fill was preselected.

## Task 1: registered tests
| | T1 both, half each, 2018 to June 2025 | T2 contracts ranked 101-250, 2021 on, Bitcoin hedge | T3 coin pairs, 2018 to Jan 2020, no hedge | Coin pairs, all years, no hedge |
|---|---|---|---|---|
| Points a year | **1.02 (.17)** | **.78 (.19)** | **.13 (.05)** | 1.57 (.27) |
| p after Holm over three | < .0001 | .0003 | .007 | not registered |
| At double cost | .89 | .63 | .12 | 1.39 |
| Without the best 5 days | .77 | .48 | .06 | 1.18 |
| Years above zero | 8 of 8 | 5 of 5 | 2 of 2 | 8 of 8 |
| Worst day / worst fall inside a month, minute closes | -.3% / not computed | -.3 / -1.1% | -.02% / not computed | -.3 / -2.2% |
| Months idle | 14 of 90 | 18 of 54 | 9 of 25 | 16 of 90 |
| Link with MINT | -.13 | -.05 | none (MINT starts 2020) | -.15 |

p is the worse of day and month errors. T3 is small because only 5 to 80 pairs existed; per fill it earned 2.7%, as in later years (2.0 to 3.7%).
- **Not just Bitcoin:** Bitcoin bought at the same moments earned .48; the coin pairs beat it by 1.09 (.17), to January 2020 by .07 (.02). Hedged from February 2020: 1.19 (.23), double cost .88. Random times lose .2.
- **Second exchange (added after the tests passed, not registered):** Coinbase, the 40 days with the most gate minutes, chosen without looking at returns. 360 fills earned 4.1% each (by day 3.0, error .9); Binance on the same coins and days 3.7%. With fees of .40 and .60%: 3.3%.
- **Hard version of coin pairs:** only minutes with over $20,000 traded, gains cut at 6%, prices .5% worse: 1.18; also missing 30% of winners: .73. For the contracts: .55 and .28.
- **Delay:** orders built on prices 3 or 5 minutes old: 1.87 and 1.68 (coin pairs), .98 and .68 (contracts). Speed is not the source of the profit.
- **Weak points.** Contracts 101-250 lose their profit if every price is 2% worse. The first half of 2025 gave only .3 (coin pairs) and .1. On days when the old study had no fill the pairs earned .10 a year since 2020: small, but above zero (t 3.4).
- **Trades checked one by one:** in 59 contract and 55 pair fills taken at random, over $1,000 traded .1% beyond the order in 95 and 91%. Before 2020 it was 79%, so very small accounts only. Some of the best fills are too good (RSR sold 14% lower in reality); cutting gains at 6% costs .07 points.

## Task 2: attack on the first study
- **It reproduces exactly.** I read its code first, then wrote my own: all 3,587 deep fills and all 8,230 fills at 5% agree, with zero difference. Raw daily files for 30 big event days give the same 2,157 and 2,920 fills. F in the final block: 1.19 points, double cost -.39. Deep: 1.57 / 1.25 / 2.32 (all of 2020 to June 2025: 1.7).
- **No lookahead in the gate.** Scrambling the future changed none of 50 orders tested. One more minute of delay: F 1.47, double cost .05; deep 1.57 / 1.13 / 2.00.
- **Outages.** 19 May 2021, 5 August 2024 and 3 February 2025 have no missing minute, and Bitcoin traded every minute (14.8, 13.9 and 9.4 million trades). Price files cannot show refused orders. On 5 August and 3 February most fills came in one to three minutes; without those three minutes the day earns nothing. The table line without the best 5 days is the fair stress.
- Up to 134 of 150 contract orders filled in one minute, so the 10% cap was nearly reached.

## Task 3: use in MINT
**Best form: coin pairs, no hedge, .1% of the account an order, 10% in all.** No borrowing and no contract account. Its price is that 10% must lie ready in dollars and earns no T-bill interest (about .27 points a year, taken off below). The contract form frees most of that money but needs margin. Do not stack the forms: they earn on the same days (link .82 with the old contract rule).

| 2020 to June 2025 | Return | Worst fall (daily) | Sharpe |
|---|---|---|---|
| MINT | 24.9% | 12.6% | 1.45 |
| With coin pairs, as in the past | 27.2% | 11.4% | 1.58 |
| With half the past effect | 26.0% | 12.0% | 1.52 |

In MINT's five worst falls it added +1.4, +.8, +.3, +2.3 and +.8 points (half of that after shrinking). **Expect about .5 to 1 point a year:** since 2022 it averaged about 1.5, halved for missed fills and fading, less idle cash. It is bursty: 2021 gave 4.2, 2022 and 2023 .9 each, 2024 3.2. It does not bring a fall below 1%: open positions alone lost 2.2% within May 2021. If all coins halved without a bounce, a full book would lose about 5%.

## Faults made and fixed
(1) I first ranked contracts by the wrong column; a check against the old top 100 showed it, and the files were deleted before any fill was computed. (2) My 5-minute marks were one minute off the clock; the exact comparison with the old fills showed it. Results were similar even so (deep 1.5 / 1.2 / 1.8). (3) The first Coinbase run stopped on a date error before reading prices.

## Untested
Refused or late orders in a real crash, queue position, minimum order sizes, use after June 2025, how much money the pairs can take. **Next step:** a paper test of the coin-pair form that records seconds and order-book depth.
**Files:** `out/daily.csv`, `out/tests.json`, `out/report.txt`, `out/stress.txt`, `out/hard.txt`, `out/coinbase.txt`, `out/trades_check.csv`, `out/replication_*.json`, `out/event_day_quality.csv`, `out/fit.json`; bars (12 GB) in `/home/user/w/data/r2/forced2`.
