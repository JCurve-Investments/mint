# Third-cycle mix, builder A (2 January 2027)
Paper only, nothing after June 2025. Simulation: 6 seeds of 8,000 ten-year histories, same histories on both sides. Errors in brackets are simulation errors only.

## Answer
**Not solved. Partial in the spec's words:** marks met only with MINT planned at 10%, and planned reward .31, not .35.

## Main table (MINT .50; 15% disaster bonds, 25% pair, month end up to 40%)
| | Mark | MINT 14% | MINT 10% |
|---|---|---|---|
| Typical fall, same median | -10% | **-1.9 (.4)** missed | **-13.5 (.2)** met |
| Typical fall, same average growth | -10% | **-1.4 (.3)** missed | **-12.3 (.2)** met |
| Losing years, same median | -3 points | **-1.2 (.04)** missed | **-3.4 (.05)** met |
| Losing years, same average growth | -3 points | **-1.2 (.03)** missed | **-3.2 (.04)** met |
| Mix: planned return / fall / losing years | | 10.0 / 13.4 / 18.1 | 8.0 / 14.6 / 22.9 |
| Size of the rival MINT | | .58 | .62 |

- **Planned reward together: .31** (.89 points over a swing of 2.84), missed at both plans. After the shared bad day .27.
- **Ten worst MINT months: -.29 of a yearly swing, allowed -.50: met.** But it is weak: from 2018, when all three payers exist, it is -.53.
- **Redrawn pasts (6):** at 10% the fall mark holds in 3 of 6 (-3 to -14%); at 14% never.

Halves above 4% bills: gold +3.3 points, Bitcoin +19.1 (14% plan) or +12.0 (10%). Lowering gold's plan too changes nothing.

## The exchange fault
Halves are equal on both sides, so it hardly matters. Worse of the two comparisons, fall / years:
| Failures | 14% | 10% |
|---|---|---|
| Fixed (main): 1.9% a year, loses 17% of a full-size account, Bitcoin money only | -1.4 / -1.2 | -12.3 / -3.2 |
| Old rule, gold charged too | -2.0 / -1.2 | -12.9 / -3.3 |
| Gold's charge simply dropped (half the loss) | -.6 / -1.1 | -11.4 / -3.1 |

## Shown, no verdict (worse comparison, fall / years)
| | 14% | 10% |
|---|---|---|
| Without disaster bonds | **-7.9 / -1.8** | **-16.7 / -3.5** |
| Without pair | +.3 / -.9 | -9.7 / -2.7 |
| Without month end | +4.3 / +.1 | -.4 / -.7 |
| Disaster bonds at 2.0 | -4.9 / -1.8 | -16.6 / -4.0 |
| Month end at .18 | +6.2 / +.1 | -2.4 / -1.5 |
| Payers pay nothing | +31.6 / +3.7 | +35.3 / +3.9 |
| Link .3 | +14.5 / +1.5 | +2.2 / -.5 |
| $1 an order, $10,000 | **+30.6 / +3.5** | **+33.7 / +3.7** |
| $1 an order, $50,000 | +4.0 / -.3 | -5.4 / -2.0 |
| MINT at .35 / .60: fall | +5.6 / -2.8 | -10.2 / -11.7 |
| The same: years | -.9 / -1.1 | -3.9 / -2.7 |

- If the payers pay nothing, the mix plans 9.0% (14% plan) against 9.2 for MINT .50 alone, with a fall of 14.3 against 11.5.
- **Orders:** about 87 a year, 54 from the pair. At 10%, $3 a year on $10,000 already breaks the years mark.
- **Known years, October 2015 to June 2025, equal swing:** +1.6 (.6) points a year, with $1 orders at $10,000 +.7 (.6). The payers earned 2.1 points a year then, against .9 planned.
- Size grid (information only): no size passes at 14%.

## Why it misses
**Too little pay for the swing it brings.** Disaster bonds plan 1.2 points for a swing of 10.5 (reward .11), and the shared bad day takes .35 of that. What remains hardly covers their link with MINT (.13). **They make the mix worse at both plans.** The month end does nearly all the work, and nobody knows who pays it.

**Break-even at 14%, one number changed:**
| | Now | For the fall mark | For the years mark |
|---|---|---|---|
| Reward of the three together | .31 | **.43** | .45 |
| or disaster bonds alone, points | 1.2 | 3.3 | 3.7 |
| or pair alone, points | .53 | 1.8 | 2.1 |
| or month end alone, reward | .31 | .48 | .51 |
| or link with MINT | .1 | about 0 | about 0 |

**The missing number is reward: .12 short.** Size cannot supply it. The .35 mark lacks .10 points a year.

## Faults and limits
- After the seal: a separate setting for the MINT link, and "only one payer" lines, as information. Nothing in the main test changed.
- My choices, not the spec's: loss per failure, 3% bad day on full-size MINT (6%: -1.8 / -13.2), pair money idle when the pair is out (month end averages 38%).
- The disaster-bond record is SHRIX, not ILS.
- All real years were seen before.

Files: table.csv, out_table.txt, out_real.txt, daily_real.csv; programs simA.py, run.py, agg.py, real.py.
