# Team entry: can other entries and exits make MINT fall less? (24 Dec 2026)
Real prices, October 2015 to June 2025, all costs. MINT earned 29.1% a year with a worst fall of 16.3%. **Score** = return above T-bills per point of worst fall; MINT scores 1.47 across the redrawn histories. Holding less does not raise it. All 8 tests were fixed in PLAN.md first. No past price here is new, so nothing is proven.
## Answer
One rule out of eight is **promising**: hold Bitcoin at half size while its price is below its 200-day average. None is supported. Exits that try to protect a winner's profit did not work.

| Rule | Return / worst fall | Score gain (error) | p | Fall at MINT's return | Other coins; other markets (score gain) | Class |
|---|---|---|---|---|---|---|
| **LONGSTATE**: half below the 200-day average | 29.6 / 11.1% | +.23 (.28) | .14 | 10.9% | +.008 (.055); +.001 (.006) | promising |
| SCALE2 again: thirds with a stop | 28.1 / 12.0% | +.24 (.38) | .24 | 12.5% | -.022 (.076); +.009 (.010) | unproven |
| DEADZONE: small zone round the trend line | 30.3 / 15.7% | +.15 (.22) | .20 | 15.1% | -.014 (.054); -.006 (.006) | unproven |
| SPREAD: five neighbouring speeds | 28.7 / 13.4% | +.13 (.28) | .28 | 13.6% | -.023 (.060); .000 (.003) | unproven |
| COOL: half size after three losers | 29.1 / 14.5% | +.03 (.09) | .26 | 14.5% | +.005 (.019); +.001 (.001) | unproven |
| ASYM: sell half at a 10-day low once well ahead | 27.5 / 15.8% | -.06 (.12) | .72 | 17.0% | +.037 (.041); -.006 (.007) | only holds less |
| STRETCH: trim very stretched trends | 27.3 / 14.7% | -.06 (.18) | .66 | 15.9% | -.034 (.036); +.002 (.002) | only holds less |
| CRASH: sell all after a sudden fall | 27.5 / 15.5% | -.14 (.13) | .93 | 16.7% | +.006 (.014); +.001 (.009) | harmful |

Signs do not change at doubled cost or six hours late. The smallest gain found 80% of the time is .69 for LONGSTATE and .21 to .95 for the rest, so most true gains would be missed.
## Points saved in the five worst falls (own size)
| Fall (MINT's loss) | LONGSTATE | SCALE2 | DEADZONE | SPREAD | COOL | ASYM | STRETCH | CRASH |
|---|---|---|---|---|---|---|---|---|
| Dec 2017 to Jan 2019 (16.3) | +6.8 | +5.3 | +.6 | +3.1 | +2.2 | +.4 | +1.6 | +.7 |
| Jan to Mar 2017 (11.1) | .0 | -.9 | +.3 | +2.9 | .0 | -.2 | +2.0 | -.4 |
| May to Aug 2024 (10.7) | +2.3 | +7.5 | .0 | +3.6 | .0 | +.9 | -.1 | -.3 |
| Nov 2021 to Dec 2022 (10.4) | +5.1 | +2.1 | +1.5 | -2.3 | +.8 | .0 | +.1 | +.3 |
| Jun to Nov 2019 (9.7) | -.4 | +2.5 | +.1 | +.1 | +.1 | -.8 | +.3 | -.7 |
| All other days, points a year | -1.3 | -2.8 | +.6 | -1.2 | -.4 | -1.4 | -2.1 | -1.2 |

## What to know about LONGSTATE
- **For it:** settings of 100 and 150 days give +.22 and +.25, and 300 days +.02. Both halves of history gain. The best months are kept (102%). It gains +.15 without 2018 and +.16 without 2022.
- **It is more than holding less (checked after looking).** MINT with the same average Bitcoin holding falls 14.8%, not 11.1%. When the rule's timing was slid to 200 random places, only 1 copy did as well.
- **Against it:** the second evidence is above zero by a hair only, so "promising" is met by the letter. On 356 coins, dead ones included, the gain is +.09 (.16). On Bitcoin from 2011 to 2015 it is **-.23 (.47)**. The saving comes from two bear markets. Its longest time below a peak grows from 512 to 646 days.
- The 11.1% is one path. Across redrawn histories the typical fall at equal risk goes from 15.3 to 13.4%. That is the fairer promise.
## What else we learned
- **Giving profit back is mostly the price of the winners.** ASYM sells half after a broken low, saves about nothing in the falls and loses 1.4 points a year elsewhere. All six neighbours lose too.
- **SCALE2's calmer path is not only a smaller holding.** Its twin with equal holding falls 13.9%, not 12.0%. On one account of the 356 coins it gains +.31 (.17), checked after looking. It costs 1.1 points of return a year. The two related old rules also lean the right way: SCALE1-PROOF +.15, BEHIND-HALF +.12.
- **DEADZONE is probably luck.** Half the zone gives -.04 and double gives -.07.
- **SPREAD** gains from Bitcoin (+.19 alone); gold's part loses (-.04). It was worse in 2022.
- **COOL** is right-sided with all four neighbours (+.02 to +.11), but very small. Without 2018 it is zero.
- **CRASH** loses with all five neighbours. Bitcoin of 2011 to 2015 liked it, but 356 coins did not.
## Limits, failures and faults
- SCALE2 uses past volatility instead of option prices, so that it runs on made-up markets.
- My first table of falls missed each fall's first losing day. It was corrected; no test number changed.
- The checks marked "after looking" (early Bitcoin, 356 coins, twins, shifted copies, 365-day blocks) were added after the results were seen. They change no class.
- **dd.py, 91-day blocks** cut the 13-month bear markets into pieces, so they understate slow falls. With 365-day blocks LONGSTATE gains +.37, p .12 (after looking).
- **dd.py, `late_6h`** delays Bitcoin only, not gold.
- **episodes.json** dates a fall from its first losing day, not from the peak. Slices must include it.
- Look-ahead test: prices after 24 marks were changed, and no earlier holding moved, for all rules and the panel forms.
## Suggested next step
LONGSTATE is the only candidate for Combined-P. If AP wants it, run it as a separate forward paper test beside MINT, never as a change to MINT.
