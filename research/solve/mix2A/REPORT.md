# Fourth-cycle mix, builder A (2 January 2027)
Paper only, nothing after June 2025. 6 fresh seeds of 8,000 ten-year histories, same histories on both sides. Simulation errors in brackets.

## Answer
**Not solved. Partial:** every mark is met with MINT planned at 10%; at 14% both are missed. The 10% pass is fragile.

| | Mark | MINT 14% | MINT 10% |
|---|---|---|---|
| Typical fall, same median | -10% | **-7.7 (.3)** missed | **-19.1 (.4)** met |
| Typical fall, same average growth | -10% | **-7.7 (.2)** missed | **-18.7 (.1)** met |
| Losing years, same median | -3 points | **-2.4 (.03)** missed | **-4.4 (.05)** met |
| Losing years, same average growth | -3 points | **-2.4 (.03)** missed | **-4.4 (.02)** met |
| Mix: return / fall / losing years | | 10.1 / 12.8 / 17.1 | 8.2 / 13.9 / 22.0 |

- **Planned reward together: .41**, mark .35 met (1.03 points, swing 2.52). After failures and the shared bad day: .33.
- **Ten worst MINT months since October 2015: -.21 of a yearly swing**, met. But from 2020, when all three payers exist: **-.88, missed**.

## Shown (worse comparison, fall / years)
| | 14% | 10% |
|---|---|---|
| Without crash orders | -7.8 / -1.8 | -16.6 / -3.5 |
| Without pair | -6.1 / -2.0 | -16.3 / -3.9 |
| Without month end | -2.4 / -1.0 | -7.6 / -1.9 |
| Crash orders at 0 | +1.0 / -.8 | -7.6 / -2.3 |
| Crash orders at 1.0 for 10% | -15.2 / -3.8 | -27.9 / -6.4 |
| Month end .18 | -.5 / -1.1 | **-9.6 / -2.6** |
| Link .3 | +1.0 / -.7 | -10.9 / -2.8 |
| Payers pay nothing | +29.1 / +3.3 | +34.7 / +3.8 |
| $1 orders, $10,000 | +20.4 / +2.1 | **+20.7 / +2.0** |
| $1 orders, $50,000 | -3.0 / -1.5 | -12.9 / -3.2 |

**Real days January 2020 to June 2025, equal swing:**
| Crash orders | Gain, points a year | Ten worst months |
|---|---|---|
| None | +1.0 (.7) | -1.06 |
| At plan | +1.3 (.7) | -.88 |
| As recorded | +3.4 (.8) | +.42 |

## Why 14% is still missed
The crash orders leave the typical fall where it was and cut losing years by half a point. They earn on crash days (measured link with MINT -.02), but the assumed 3% loss and the failures turn the link to +.08.

**Break-even, one number changed:**
| | Now | 14%: fall / years | 10%: fall / years |
|---|---|---|---|
| Reward together | .41 | .45 / .47 | .32 / .33 |
| Crash orders, points on the account | .30 | .40 / .44 | .07 / .11 |
| Month end reward | .31 | .36 / .38 | .19 / .21 |
| Links | .1 | about .05 (extrapolated) | .32 / .27 |

Missing at 14%: **.10 points a year (fall) or .14 (years)**.

## Is .30 fair?
**Fair before the rare loss, too kind after it.**
- The .5 for 10% is the reviewer's figure: record since 2022, halved, dear fees, idle interest off; range 0 to 1. It holds no exchange failure and, as far as I can find, no crash without rebound.
- The spec puts the 3% loss inside. It costs .30 a year, so the other days must earn **.60, or 1.0 for 10%: the top of the reviewer's range**.
- **Income is lumpy.** On 6%, recorded: 2018 .2, 2019 .5, 2020 2.9, 2021 4.3, 2022 1.9, 2023 1.3, 2024 2.7, half of 2025 .1. Ten days made 39% of it since 2020; 18 of 66 months gave nothing.
- "No exchange over 2%" is not true for the one that also holds MINT's Bitcoin: about 10.5% in my world.

## Single changes that break the 10% pass
| Change | Fall / years | Reward |
|---|---|---|
| **Rare crash loss on top, not inside** | -7.6 / -2.3 | about .29 |
| One more such loss in ten years | -6.6 / -2.2 | |
| Month end at .18 | -9.6 / -2.6 | about .31 |
| $1 orders under about $36,000 | missed | |

**Did not break it:** all crash dollars lost (-13.4), one dollar token behind all three (-15.9), failures twice as frequent (-14.6), loss also on MINT's own 35% crashes (-12.1), six redrawn pasts (-11 to -21). At 14% redrawn pasts give -2 to -11; two of six reach the mark.

## Faults and limits
- "Lower the other days" in the spec: the days are lowered from the record, but to .60. Another reading gives the first row above.
- 43% of simulated days come from before 2020 and take crash results unlinked with MINT.
- One combined stress line was added beyond the plan.
- All years were seen before; this is the second mix tried.

Files: table.csv, out_table.txt, out_real.txt, daily_real.csv, sim2A.py, run.py, real.py, agg.py.
