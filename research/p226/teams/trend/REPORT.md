# Team trend: report on 37 entries (24 Dec 2026)
All 37 entries were tested with the real rules on real prices to June 2025. All money figures are points a year over best MINT at equal risk, with the error in brackets. MINT's trades here are 527 on Bitcoin (four books, so many overlap) and 11 on gold.
## What we learned
- **No entry adds money we can trust.** The best estimate is +0.68 (0.81). None of the 33 entries that would change MINT has a range that excludes zero on the good side. Ten have a range fully below zero.
- **MINT's money comes from a few big winners.** Any rule that touches them loses. Selling at a profit target costs 8 to 13 points, and leaving after ten decisions costs 15.
- **Entry timing nearly cancels out.** Waiting, half sizes and thirds all save on losers and pay it back on winners.
- **Slower or cleverer trend rules are not better** than the 30-day rule on Bitcoin and the 50/200 rule on gold. This holds for one, three and twelve months, a vote of four speeds, the 52-week high, the jump model and the slow-drift model.
- **News-day direction is not there.** About 1,100 release days on Bitcoin and gold, and 152 other markets, show no follow-through.
## Already inside MINT (0 extra)
| Part | MINT against MINT without it | Elsewhere |
|---|---|---|
| Four decision hours | +0.53 (0.11) over the average single hour | ten coins +0.56 (0.30) |
| 30-day Bitcoin trend | +4.36 (2.86), range -0.50 to +9.03 | 162 markets +0.19 (0.80) |
| 50/200-day gold trend | +0.01 (0.95) | the same test |

REV1-STATE belongs to both trend rows. Trend days are not better days to start a trade with a trailing exit: .006 (.046) on 164 markets.
## Best leads (all chosen from many, all weak)
1. **SCALE3**, Bitcoin in thirds within one normal day's move: +0.68 (0.81). It survives double cost, a day's delay and the loss of its best year. Other markets and coins lean against it, -0.25 (0.18).
2. **SCALE2 and SCALE1-PROOF as protection.** The worst fall goes from 16.0% to 12.0% and 12.9%. Part of this is simply holding less. The income change is inside the error.
3. **JUMPS as a forecast.** After a sudden move, prices go on for 24 hours by .054 (.021) of a day's volatility. Rises continue on all eight other coins, but that reading was chosen after looking and includes the normal rise of coins. Costs take it all on Bitcoin (-0.74).
4. **A one-move stop** (EXITS): +0.54 (0.63), only +0.04 without its best year.
## Decisions compared on MINT's 527 Bitcoin trades (Shikamaru, Poker)
Average result of a trade, before adjusting for risk; the error of each is about 0.6.
| Buy at once (MINT) | Wait 12 h | Half first 10 days | Half until ahead | Thirds, stop | Half while behind | Trailing stop | Leave after 10 |
|---|---|---|---|---|---|---|---|
| 3.36% | 3.27% | 3.07% | 3.11% | 3.21% | 3.44% | 3.09% | 0.59% |

Skipping earns nothing, so entering at once is right on average. **Return by Death:** most changes help the ten worst trades by 2 to 10 points each. On the other 308 losers they help by less than 1 point, and the winners pay for it. Break-even stops never touch the ten worst trades.
## Faults found in old work
- SPLIT1's +3.4 compared with midnight, an unlucky hour. The honest figure is +0.53.
- BRK-1700 was one hour picked out of 24. Since it was picked it loses 0.6, and choosing the best past hour each January loses 0.7.
- PATTERNS: the falling wedge was the best of 16. On markets and years never scored before it is -.025 (.024).
- Q5-FROG was tested as timing, but it is a rule for ranking shares. As published it is -2.07 (0.93) here.
- S4-DERISK traded every weekday. On true release days only, it still loses 4.1. Postponing purchases costs nothing and gains nothing (-0.02, error 0.24).
- **For the verdict script:** GOLD-MA, TM-BTC1M, SPLIT1 and REV1-STATE show 0 extra with no range, because they are inside MINT. Judge `real.ablation`, or they would be rejected by mistake. No fault was found in bench.py.
## Failures, stand-ins and limits
- My first simulator was only approximate for gold. I saw its results, then rebuilt it to match MINT exactly and reran everything (PLAN, amendment 1).
- The first made-up market for resting orders was too coarse and was redone.
- The full coin file never arrived. SLOW-DRIFT was fitted on eight big coins as a stand-in, PATTERNS left coins out, and "ten coins" are all survivors.
- Q5-FROG uses only shares that still trade today.
- Resting orders are judged from minute highs and lows, so the queue is not seen.
- With 37 primary tests and over 100 neighbours, one or two good-looking results are expected by luck. No lead here passes a correction for that.
- Most errors are 0.6 to 3 points. Effects under about 1 point can be neither shown nor ruled out for most entries.
