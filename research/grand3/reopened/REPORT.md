# Four reopened ideas, run once (25 December 2026)
**Answer.** None passes and none adds to MINT. Two came out below zero (coin trend, funding on more coins), two cannot be told from zero. One useful by-product: the funding reserve should stay with Bitcoin and Ethereum. Data to 30 June 2025, paper only, past data that others have used before. Points = % a year; brackets hold one standard error. PLAN.md and the code were committed (13cc5fac4) before the four looks.

## Registered tests (one-sided, Holm over four)
| | Result | p / Holm | Double cost | Power, said beforehand | Word |
|---|---|---|---|---|---|
| **T1** old weekly coin trend beside MINT, equal swing, 2022 on | **-.52 (.79)**; the book alone: Sharpe -.02 (.40) | .75 / 1 | -.58 | 19% | **fail** (below zero) |
| **T2** crash-order depth by the option forecast less depth by past movement, August 2020 on | **+.06 (.15)** on 10% of the money | .33 / 1 | +.07 | 12 to 26% | **cannot tell** (at most .3) |
| **T3** funding pairs while the known rate pays, over T-bills charged in full, 300 contracts outside the lead's 30, 2022 on | **-.42 (1.47)** on its own money | .61 / 1 | -2.04 | 32% | **fail** (below zero) |
| **T4** same, less the frozen reserve rule | **+.53 (.35)** on its own money | .06 / .25 | L -2.04, frozen rule -3.17 | .65 found 8 times in 10 | **cannot tell** |

"Fail" follows the plan's words. With this power it means "no sign of it", not "proven absent": the 95% upper ends are still +.8 (T1) and, for a fifth of MINT's money, +.4 (T3).

## In MINT
| | Full past effect | At half effect |
|---|---|---|
| T1, a fifth of MINT's swing | -.52 | -.57 (still costs: it adds swing and no income) |
| T2, on 10% crash money | +.06 | +.03 |
| T3, a fifth of the money, against MINT thinned with T-bills | -.10 (.29) | -.06; raw return falls 2.8 points |
| T4 instead of the frozen rule, a fifth of the money | +.11 | +.05 |

## Why, cause under the cause
**T1. What was left of the old gain since 2022 sat outside the 100 most traded contracts.** I rebuilt the old test and got its yearly figures again (.9, -1.5, 6.2, 2.4 points of the book). Split by coin: those with a contract in the monthly top 100 gave nothing (Sharpe -.02 (.41)), all others .28 (.41), itself not proven. So neither dead contracts nor funding (-.5 (.4)) nor costs (-.2) is the fault: *price* gave only +.6 (3.7). Below that: 86 coins a day are about 8 separate bets, so the book is nearly one bet on the whole coin market turning slowly. That paid in 2019 to 2021; since 2022 the long side made +1.1 and the short side lost 1.0. Without its ten best days the Sharpe is -.74. 223 contracts were used, 40 of them now dead.
*Remedy:* none in this data; long only gives -.61 (.62) beside MINT, because it repeats MINT (link .51).

**T2. The forecast is right about the wrong thing.** It lowers the forecast error by 16% again, but changes the depth on only 18% of days and the result on 7 to 12 days in five years. **Even knowing the day's movement in advance** gives just +.25 (.36) here, +.56 (.42) on the spent sets. Reason: the orders live only once a crash is running, and depth 8, 12 or 16% earns about the same (2.9, 2.8, 2.8 on average): fewer fills, more a fill. The second use the audit named, sizing MINT by the forecast (description only): -.6 (.7) against past movement, and even the true movement would cost 10 points. MINT's wild days are its paying days. *Hard limit: width is not direction.*

**T3. The rate is real, the pair around it is not cheap enough.** When the rule opens, the 7-day rate is 11.5% (median); the next 30 days pay 9.6%; 9.8% is needed to cover T-bills and one round trip. Then two leaks:
| Points a year, 2022 on | Margin can run dry | Margin never runs dry |
|---|---|---|
| With costs | -.42 (1.47) | 1.42 (1.17) |
| Without costs | 1.19 (1.53) | 2.83 (1.25) |

A small coin that jumps 31% in a day uses up the 25% margin: 239 times in 3.5 years; TRB alone lost its own money once over. *Remedy tried (seen data):* half coin, half margin: one such day, but only +.39 (.70), and -.55 at double cost, since the idle margin loses the T-bill. The two cures work against each other. By year: 2021 +34, then -5.1, .6, 4.4, -1.5 (half year).
**T4. The lead was mostly a mismeasured rival.** Its 2.2 (.9) was against always holding, not against T-bills. Its entry moves with T-bills (at 5% it asks for 11.7%), so it is nearly the reserve's rule. On Bitcoin and Ethereum the two are equal: -.02 (.14). On small coins the higher door saves some costs (+.5), in 2020 and 2021 it lost .5.
**So:** keep FWD-RESERVE2 as it is. Do not add coins: its own rule makes -.96 (1.39) on them, against +1.40 (.85) on Bitcoin and Ethereum.

## What was seen before
T1: the same rule, days and mostly the same coins; this corrects the old figure, it is no new evidence. T2: these sets served three other forms in Round III, and half or more of the fills repeat old crash moments. T3, T4: the 300 contracts were not in the lead, but CARRY-K6 (top 30) and FUNDING-PARK (top 50) touched the larger ones with sister rules. Ranks 51 to 100 alone: -1.58 (1.65). No unused years are left.

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | Old coin trend pays on contracts | T1 | -.52 (.79) | Old gain came from small coins | Rebuild the old test, split it | top 100: 0; others .28 (.41) |
| 2 | Options tell how deep to bid | Rehearsal, T2 | +.20 (.19), then +.06 (.15) | Depth hardly matters | Perfect forecast as ceiling | +.25 (.36) |
| 3 | The screen rate is enough | T3 | -.42 (1.47) | Margin and costs | More margin | +.39 (.70), not enough |
| 4 | Better than the reserve rule | T4 | +.53 (.35) | Lead measured against holding | Same two coins | -.02 (.14) |

**Controls.** T1: calls moved in time with new signs -.3 (1.3), planted drift raises the Sharpe by .66. T2: another day's depth -.1 (.3). T3: another coin's signal -1.1 (.5); planted 5% funding found as 1.22 of 1.24; my engine gives FWD-RESERVE2's published 1.4 since 2022 again (7.1 against 7.4 since March 2020).
**Fault mended before the looks:** 38 contracts miss five days in the archive (February and April 2022); my first version booked false margin calls there. **Limits:** daily bars; nobody adds margin during the day; coin spreads set at 1.5 times the contract's (an assumption); no exchange failure in any figure; not reviewed by a second agent.

## Is anything left among the 338?
**No, nothing of size that free data to June 2025 could still settle.** 91 entries are formally open. 55 carry a figure with an error: 33 are above zero, the middle error is .93 points, and to find a true half point 8 times in 10 that error would have to be .2, about 21 times as much history. Only two stand above two errors: funding gaps between exchanges (.59 (.22), then shown to depend on real spreads that no free archive holds) and patient orders (.1 (.03), a cost saving already supported). The next four (crowded leverage .27, two ways of selling Bitcoin volatility, the day before Fed decisions) are on spent data, and the last three are on the brief's list of dead ends. Entries without a figure mostly lack the data (dealer positions, news with true times), or are methods without income. Three things can still change an entry, and none is old data: the liquidation archive (about mid January 2027), live spreads and fills, and the paper records that start on 1 January. I base this on the ledger's own figures and the audits, not on running the other ideas again.
