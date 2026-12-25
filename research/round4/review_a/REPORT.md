# REVIEW-A of ROUND4 (25 December 2026)
Own programs from raw prices and the written rules; first numbers committed (49b27da1ad) before I opened the teams' code. Simulated, nothing after 30 June 2025. Points = percent of the account a year; errors in brackets. "Bad fall" = the ten-year fall that 1 history in 20 exceeds. "Middle fall" = the typical one. My MINT: 25.1 / 11.05 and 29.2 / 16.3, equal to the bench. Earlier rounds registered 218 tests, about 616 on real markets.

## Verdicts
| Claim | My number | Verdict |
|---|---|---|
| 1a. The 10% floor gives +1.8 at the same bad fall | +1.76 without costs. With costs, a halving day and MINT at 12: **+1.0 (.03)**; if the trend can also die, +.8 | **Direction holds, size too strong** |
| 1b. +.8 at the same middle fall | +.9 without costs, **+.3 (.02)** with them. For the larger portfolios with floors of 7.5% or more it is mostly zero or negative | **Too strong** |
| 1c. It plans 7.5 with a bad fall of 8.4 | 7.4 / 8.5 at 14%; **6.1 / 8.4 at 12%**; 1 in 100 falls 10 | Holds only at 14% |
| 2a. Plan MINT at 12 (4.7), not 14 | One allowance for luck gives 13.8 to 15.6; their two give 11.0 to 12.4 | **Holds as a cautious choice**, not as a measurement |
| 2b. With all doubts 11 (-2 to 29) | 10.3 (-3 to 27); at today's T-bills 11.1 (-2 to 28) | **Holds**, but it counts fading twice |
| 3a. The lock-out is a fault | The documents say "halve size" and "avoids paying costs for tiny changes" | **Holds** |
| 3b. Repair worth +.06 (.06) Sharpe | +.07 (.07) on 102 of their coins, +.06 (.08) on 384 Binance coins; only half the coins gain | **Holds as "cannot tell"** |
| 3c. The brake's cost is a measuring fault; "free insurance" | Real -.070, shuffled -.053 (.012). Across histories the true cost is 0 without drift and .020 (.002) with it | **Mostly holds; "free" is too strong** |
| 4a. 26.7 / 9.5, free cash never under 12.4% | 26.6 / 9.5; lowest **12.8%** (12.2 at real funding); one short day since 2015 | **Holds** |
| 4b. The lower fall rests on two episodes | Summer 2024: 11.9 to 9.5. 2021-22: 11.5 to under 7. With 250 days 11.7, with 300 days 11.9 | **Holds** |
| 4c. No advantage at equal swing | Against refined GROWTH -.18 (.09); refined MINT +1.0 (1.4); refined CORE -.1 (1.2) | **Holds** |
| 4d. 11.2 inside the day | Not rebuilt | Not checked |

## Claim 1: what the floor really does
**Why PF2 lost.** It is a different rule. PF2 cuts from full size to nothing between a 4% and an 8% fall, which is 25 times the cushion; the new rule uses 5.5 times. In my simulator PF2 loses 3.5 at the same bad fall, almost all of it trading cost (-.25 without costs). It also forgets old highs after 180 days, so its limit does not hold.

**Theory agrees.** Grossman and Zhou (1993) proved that holding a multiple of the cushion is best for an investor who must never fall below a share of the high. The idea is known and needs no skill. For steady markets I get +1.7 / +.7 at 14% and +1.1 / +.45 at 12%, same bad / middle fall, without costs.

| 10% floor on MINT, attacked one at a time (6-hourly trading, 14%) | Same bad fall | Same middle fall |
|---|---|---|
| Base | +1.2 | +.3 |
| Independent 6-hour steps | +1.0 | .0 |
| Halving day at 1% a year | +1.1 | +.3 |
| Trend dies at 5% a year | +1.0 | +.3 |
| **MINT earns nothing from the start** | **-.2** | **-.2** |
| MINT loses 5 a year | -.6 | -.3 |
| Three times the costs | +.1 | -.8 |
| Checked weekly, traded when 5 points off | +1.4 | +.5 |

- **Is it the measure?** Largely. A floor cuts off the worst histories, and "bad fall" rewards exactly that. At the same *average* size it earns only .15 more in the middle and .4 more in the mean. At the same *average* time-under-water it earns .2 less. Its poor case (5%) is .25 a year worse than the rival's.
- **Terminal wealth, honest form:** middle 6.1, mean 6.7, poor case 1.9 a year.
- **Cash lock** is no problem while T-bills pay: size is under a tenth .4% of the time. With T-bills at 0 it is 17%.
- **Real days.** From 457 weekly starts since 2015 it gained .4 on average at the same past fall and won 79% of the time. Over three-year windows it won 55%. For GROWTH the gains were .1 and -.2. Redrawn real days give +1.0 (1.0). The starts overlap, so this proves nothing.
- **Floors of 5, 7.5, 10, 15%** (MINT at 12, halving day, trend may die; cushion multiple by belief), gain at the same bad / middle fall: MINT +.3/+.2, +.6/+.2, +.7/+.2, +1.0/.0. MINT + 200-day +.4/.0, +.6/.0, +.8/-.1, +1.1/-.4. GROWTH +.4/.0, +.7/.0, +.8/-.1, +1.2/-.5. CORE +.5/.0, +.7/-.1, +1.0/-.2, +1.6/.0. Full trend + crash +.4/+.1, +.7/.0, +.9/-.1, +1.2/-.4.

## Claim 2: the level
**Evidence, mine:** Bitcoin half 1.62 (.37) since 2015 but 1.31 (.55) since 2020; 385 coins .35 (.25), dead ones included; true spread between coins .33. Gold rule .60 (.32) before 2015.
- **Double counting.** The team subtracts .27 for choice *and* halves the record's weight. Each allows for a flattering past. Together they cost about 3 points against one alone. "The trend dies at 3% a year" then takes off about one more.
- **Pulling the other way:** the record since 2020 is weaker, and Bitcoin was studied because it had won. I therefore keep 12 and do not lower it again.
- **T-bills at 4.3%, not in the team's figure.** MINT earns T-bills only on idle gold money. With 4.3 instead of the past 2.0 its total rises by .75, or about 1 with funding also at 4.3. Its lead over T-bills *shrinks* by about 1.5. Small mixes gain most from higher T-bills, MINT least.

**One planning figure for AP: 12% a year for full-size MINT. Range for any 5.5 years: -2 to 28. Typical worst fall 21 in 5.5 years and 25 in ten; one ten-year case in five is worse than 33.** Eleven is the cautious reading of the same evidence, not a second estimate.

**Frontier, constant size** (MINT + 200-day, up to a tenth in crash orders, rest T-bills; MINT at 12, halving day in; no reserve)
| Typical fall in 5.5 years | 1 | 2 | 3 | 5 | 7.5 | 10 |
|---|---|---|---|---|---|---|
| Planned, T-bills 2.65 | 3.9 | 4.9 | 5.8 | 6.8 | 7.9 | 9.3 |
| Planned, T-bills and funding 4.3 | 5.6 | 6.7 | 7.5 | 8.5 | 9.6 | 10.7 |
| 90% range at 4.3 | 4 to 7 | 4 to 10 | 4 to 12 | 3 to 15 | 3 to 18 | 2 to 21 |
| Trend share at 4.3 | 11% | 20% | 28% | 40% | 52% | 66% |
| Plan team at 12 | 3.6 | 4.7 | 5.4 | 6.6 | 7.8 | 9.0 |

**Floor against constant size, ten years** (best of 42 floor settings, so slightly flattered)
| | 3 | 5 | 7.5 | 10 | 15 |
|---|---|---|---|---|---|
| Limit on the **bad** fall, T-bills 2.65: constant / floor | 4.8 / 5.2 | 5.4 / 6.0 | 6.1 / 7.1 | 6.6 / 8.1 | 7.7 / 10.2 |
| The same, T-bills 4.3 | 6.7 / 6.8 | 7.3 / 7.6 | 7.8 / 8.7 | 8.5 / 9.7 | 9.5 / 11.6 |
| Limit on the **typical** fall, 2.65 | 5.5 / 5.6 | 6.4 / 6.6 | 7.5 / 7.5 | 8.5 / 8.7 | 10.5 / 10.2 |
| The same, T-bills 4.3 | 7.2 / 7.2 | 8.1 / 8.1 | 9.2 / 9.1 | 10.0 / 10.0 | 11.8 / 11.6 |

The floor earns more under a limit on the bad fall because it *uses* the limit: at 10 its typical fall is 8.8, the constant's 5.2.

## Claims 3 and 4
- **Repair:** support EVENT for future versions because of the documents, not for profit.
- **Brake:** about three quarters of the measured cost also appears on shuffled days. The rest is what any changing size costs when the income is real.
- **Full trend + crash orders** is GROWTH held a little larger. The version 2 team's warning is a different question and stands: after an exchange failure, cash can run short.

## What to plan on
1. MINT 12% (-2 to 28), typical fall 21 to 25. Do not quote 26.
2. Choose the size by the typical fall from the frontier. Use a floor only if AP names a loss that must rarely be passed. Then check weekly, trade at 5 points off, and expect about +1 a year against a constant size of equal bad fall and nothing against one of equal typical fall. A jump can still go through it.
3. Goals of 30% with a fall of 1% remain out of reach.

## Limits and my own faults
My first ledger booked gold a day late; mended. The weekly floor was chosen after looking. My blocks do not wrap round, so "12" gives 11.2 for MINT in the middle. CORE's trend is my exchange form. Crash, reserve and insurance income are taken as recorded. Hourly gaps enter only as lows inside 6-hour steps. The frontier with a dying trend ran out of time. The 4.3% cases assume that MINT's price gains do not change with interest rates. Code `code/`, numbers `out/`, experiments `LEDGER.csv`.
