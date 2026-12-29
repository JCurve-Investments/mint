# Forecasts, learning, and telling bad luck from decay (29 December 2026)
Paper only, nothing after June 2025. Errors in brackets. "Gain" = points a year against E1 made to the same swing. Plan written first (PLAN.md); changes after it are marked. One author, no second reader.

## Answer
1. **A better loss forecast exists for E1's account, but it earns nothing.** It corrects the level of the loss, not the day it comes.
2. **Learning trend failure on 427 markets does not carry over enough.** One hint on Bitcoin (+2.2 / +1.2) is unproven and absent on unseen markets.
3. **A warning table now exists. Decay is slow to see**: 2 to 3 years at best, or many false alarms.
4. **One candidate for the examination:** shrink E1 to the ratio we still believe. It is insurance against decay, not extra return.

## 1. Severe losses
Joint loss for line and shortfall at 5%, gain against the plain swing (above 0 is better).

| | Bitcoin 1 / 5 / 20 days | Gold | Ten coins | E1 account |
|---|---|---|---|---|
| Filtered history | .01 (.01) / -.01 (.02) / -.14 (.16) | .01 (.00) / -.01 / -.04 | .00 / -.01 / -.06 | **.02 (.01) / .07 (.03)** / .18 (.14) |
| Extreme value tail | .01 (.01) / -.01 (.02) / -.13 (.15) | .01 (.00) / .00 / -.04 | .00 / -.01 / -.06 | **.02 (.01) / .07 (.03)** / .19 (.14) |
| Tail by calm length | .01 (.01) / .01 (.03) / -.12 (.16) | .01 (.00) / .00 / -.05 | .00 / -.02 / -.07 | .02 (.01) / .07 (.03) / .19 (.14) |
| Better swing | .00 (.02) / -.04 (.04) / -.05 (.10) | .00 / -.02 / -.04 | .00 / -.01 / -.04 | -.05 / -.13 / -.07 |

- **Calibration is the real gain.** Bitcoin's 1% daily loss line was broken on 1.84% of days with the plain swing, .89% with filtered history. E1's 5% line over 5 days: 2.0% before, 4.6% after.
- Link of the severe-loss chance with the event, Bitcoin: .13 / .11 / -.01 for the plain swing; no other forecast is higher at 1 or 5 days. At 20 days Bitcoin had few such events (.8% of days).
- The plan's bar for "better" (Bitcoin and coins) was not met.

**E1's Bitcoin sized by forecast shortfall (5 days), gain:**

| | 2015 / 2020, mean of six hours | Same worst fall | 28 made-up markets |
|---|---|---|---|
| Filtered history | -.21 / +.50 | -1.8 / .0 | not run |
| Extreme value tail | -.28 / +.44 | -1.9 / +.1 | not run |
| Calm length | -.15 / +.55 | -.9 / +.3 | -.03 (.05) |
| Better swing | +.56 / +.40 | -.5 / -.8 | -.02 (.08) |

Errors on the past .4 to .9. **Refused.** Keep the plain swing for size; use filtered history when a loss risk is quoted.

## 2 and 3. Trend failure and favourable moments
| Link with the next 5 days while a trade is on | Direction | Bad event | Good event |
|---|---|---|---|
| Bitcoin 2016 on, pool of all markets (planned) | **-.064 (.032)** | .093 (.039) | -.062 (.024) |
| Bitcoin, pool without shares (added after) | .112 (.032) | .078 (.038) | .085 (.034) |
| Same, beyond E1's own size and strength | **.047 (.031)** | | |
| Gold 2006 on, all markets | .017 (.029) | .073 (.025) | -.009 (.030) |
| Ten coins, all / without shares | -.033 (.028) / .088 (.042) | .009 / .036 | -.064 / .023 |
| 152 unseen markets | .018 (.007); since 2013 -.004 (.008) | .035 (.006) | .062 (.006) |

- **Needed: .12.** The planned forecast has the wrong sign. The later one mostly repeats trend strength, which E1 already uses.
- On unseen markets the bad and good chances rise together: the model knows that a big move comes, not which way.
- Upper side: Bitcoin gain -2.9 / -1.2 (all markets), -1.0 / -.2 (without shares). **Refused.** 20 days is no better.
- Bitcoin's own part, shrunk to the pool: link .075 (.038), but -.03 beyond size; gain -1.6 / -1.2. **Refused.**

**The one hint: "bad event" from the pool without shares, size x (1 - .25 x forecast).**

| Test | Gain |
|---|---|
| Bitcoin 2015 / 2020, six hours | +2.2 / +1.2; errors 1.1 / 1.5 |
| Same worst fall | +6.0 / -.4 (hangs on one fall) |
| Made-up markets | +.15 (.15) |
| Ten coins, yearly ratio | +.10 (.09) |
| Unseen markets without shares / shares | -.02 (.02) / -.01 (.01) |

Found after about 16 tries on the same past, never two errors clear. **Inconclusive, not sent to the examination.** Coefficients kept in out/lead_coef_2025.csv.

## 4. Bad luck or decay
E1's days since October 2015: ratio 1.83 (.32), swing 13.2%. Real days reshuffled in 60-day blocks, mean moved to each ratio, T-bills 3%. Blocks of 180 days give the same table.

| True ratio | Years | Worst fall, middle / 1 in 10 | Months under water, middle / 1 in 10 | Losing years | Loses money overall |
|---|---|---|---|---|---|
| 1.7 | 1 / 3 / 5 | 7/10, 9/12, 10/13 | 5/9, 9/15, 11/18 | .0, .1, .2 | 5, 0, 0% |
| **.85 (plan)** | 1 / 3 / 5 | 10/15, 15/22, **17/25** | 6/11, 14/26, **19/36** | .2, .7, 1.2 | 23, 7, 3% |
| 0 (dead) | 1 / 3 / 5 | 14/21, 25/37, 30/45 | 8/12, 22/35, 34/58 | .5, 1.5, 2.4 | 48, 43, 40% |

**On the plan a fall of 17% within five years is normal.** The past's 9.5% is not the yardstick. With days from made-up markets, falls on the plan are about 1 point smaller.

### Warning table for a layman (E1 at full size, closing values)
Two numbers: real days / made-up markets.

| Sign | What to do | False alarm in 3 years, plan true | In 10 years | Dead strategy caught within 3 years |
|---|---|---|---|---|
| Fall 15% | nothing, normal | 48 / 40% | 92 / 83% | 95 / 84% |
| **Fall 20%, or 24 months without a new high** | look: check data, costs, orders | 22 / 18% | 70 / 55% | 80 / 68% |
| **Fall 25%, or 36 months without a new high** | **stop, or go to half** | 5 / 4% | 34 / 23% | 57 / 41% |
| Fall 30% | stop in any case | 1 / 1% | 8 / 6% | 35 / 18% |
| 12 months down 10% | nothing alone | 48 / 30% | 93 / 74% | 91 / 83% |

- If the past's 1.7 were true, a fall of 20% would come in 0 / 21% of ten-year spans. So 20% first says "the past was too good", not "dead".
- At another size the falls move with it: at half size use about half these falls. Months stay about the same.

### Detectors at equal false alarms (true .85, real days)
Months to see a sudden death, middle.

| | 10% false in ten years | 50% false | Months for a slow fade (50%) |
|---|---|---|---|
| Yearly return | **43** (limit: 12 months 23.5% under T-bills) | 24 (17.9%) | 41 |
| Fall | 50 (28.9%) | **21** (20.1%) | 39 |
| CUSUM (Page) | 62 | 26 | 42 |
| Likelihood ratio | 67 | 30 | 45 |
| Bayesian change point | 56 | 26 | 42 |
| Shrinking size (below half) | | 26 (49% false) | 42 |

A halved premium is hardly ever found at the strict level. In made-up markets the strict alarms mostly come after the ten years. **No clever detector beats a plain fall or yearly rule**: the information is not there. None of them would have fired on the real past.

### Money, over ten years
Mix assumed by me: stays 50%, halves 15%, dies 10%, fades 15%, dies for three years and returns 10%.

| Gain against a smaller E1 | Equal swing | Same typical fall | Same 1-in-10 fall |
|---|---|---|---|
| **Shrinking size**, real days / made-up days | **+.19 (.01) / +.08 (.01)** | **+.8 / +.3** | +1.7 / +1.0 |
| premium stays | **-.18 / -.26** | +.1 / -.3 | +.9 / +.3 |
| premium dies | +.77 / +.53 | +1.2 / +.8 | +1.6 / +1.1 |
| Fall alarm 20% | +.02 / -.09 | +.5 / +.1 | +1.0 / +.6 |
| CUSUM, loose | -.09 / -.03 | .0 / -.1 | +1.0 / +.6 |
| Yearly rule, loose | .00 / -.05 | +.4 / .0 | +.7 / +.3 |
| Shrinking, nine years of made-up markets as they are | +.21 | +.3 | +.5 |
| same, ordinary kinds only | -.04 | **-.7** | -.8 |

- Simulation errors only; the choice of worlds is far more uncertain.
- **Price:** 1.6 points of return a year if nothing is wrong (9.7 instead of 11.3 above T-bills). At equal swing it pays only if the chance of death within ten years is above roughly 20 to 33%.
- On the past it would never have acted (believed ratio .89 at the lowest, 1.24 at the end), so the past can neither help nor refuse it.

### Do other markets shorten the wait?
| 427 markets, same trend rule | |
|---|---|
| Independent witnesses | 5 to 6 with plain trend books, 8 to 9 once the market's own rise is taken out |
| Ratio of the pool since 2005, plain / timing alone | .73 (.22) / **-.12 (.22)**; without shares +.15 |
| Link of the pool with E1, weekly | .12 plain, -.02 timing alone |

- Most of the pool's profit is shares and bonds rising, not trend timing. A witness with nothing to lose can't report a loss.
- At the strict alarm level the wait is 61 months alone, 61 to 62 with a pool ratio of .15 to .3, 53 with .6. If only the pool dies, false alarms rise from 10% to 23%. **Refused.**

## Rule for the examination: "shrink to the believed ratio"
1. Keep a full-size paper E1 running (the shadow). Every 30 days: score z = its return above T-bills in those 30 days / (13.2% x root(30/365)).
2. Belief: Bayesian change point (Adams and MacKay), normal scores with spread 1. Yearly ratio of the first spell: .85, spread .35. Later spells: .6, spread .6. Chance of a change: 1/120 each month.
3. Size of the real E1 for the next 30 days = believed ratio / .85, never under 0 or over 1. Rest in T-bills. No other switch.
Code: watchlib.py, stats(), second result. Settings were chosen once, none tuned.
**Pass:** at equal swing above two errors in new ten-year histories with a stated chance of decay, and a loss of at most .3 where nothing decays. The user's view of the chance of decay decides, not the past.
No second candidate.

## Limits and faults
- Ten coins are today's survivors, from 2019 or later. Shares are survivors too.
- "Dead" means ratio 0; with trading costs a dead rule is slightly worse.
- E1's own brake is inside the reshuffled days, but it does not react to the reshuffled path.
- The pool without shares, its Bitcoin-only check and the table of combined signs were added after the first results. The strongest penalty in the grid was often chosen: the pool wants to say almost nothing.
- A scaling fault in e_trend3.py (gain on other markets too large by the root of a year) was found and corrected before this report.
Code: lib, e_loss, e_size, e_trend, e_trend2, e_trend3, f_pool, f_watch, watchlib, f_more, f_table. e_trend2 needs the run without shares, e_trend_notshares.py. Tables: out/. Worlds: fusion/scen.py with own seed 47001; no hidden bank opened.
