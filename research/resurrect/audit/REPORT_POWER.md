# Audit part 3: what MINT's tests could see, what skill is worth, and what 542 p-values say
Planning arithmetic on used history. **No counted p-values.** Points = points a year at equal risk on the best system (Oct 2014 file, usable from 20 July 2015 to June 2025; 26.7 a year, risk 14.2, Sharpe 1.88). Rules and six amendments: PREREG_POWER.md. All levels, gold and years: out/.
## 1. Money tests are weak; forecast tests are not
Chance (%) of seeing a true gain, 5% one-sided, 10 years of Bitcoin:
| Change | Error | +.5 | +1 | +2 | +3 | +5 | +10 | +3 with 20 / 300 tests | Years for +1 / +3 (80%) | +3 in 1 / 3 / 10 new years |
|---|---|---|---|---|---|---|---|---|---|---|
| Trade size ±25% | 0.8 | 15 | 35 | 80 | 98 | 100 | 100 | 83 / 56 | 39 / 4 | 32 / 66 / 98 |
| Trade size ±50% | 1.7 | 9 | 15 | 33 | 56 | 91 | 100 | 16 / 4 | 172 / 19 | 14 / 26 / 56 |
| Daily overlay ±25% / ±50% | 0.9 / 1.8 | 14 / 9 | 29 / 14 | 71 / 30 | 95 / 52 | 100 / 88 | 100 | 69 / 39; 13 / 3 | 51 / 6; 193 / 21 | 27 / 57 / 95; 13 / 24 / 52 |
| Filter skipping 20% / 33% of trades | 2.3 / 3.2 | 8 / 7 | 11 / 9 | 22 / 15 | 37 / 24 | 71 / 47 | 100 / 93 | 7 / 1; 3 / 0 | 315 / 35; 633 / 70 | 11 / 18 / 38; 9 / 13 / 24 |
| Stop, 15% / 30% of days given up | 2.0 / 3.1 | 8 / 7 | 13 / 9 | 26 / 16 | 44 / 25 | 80 / 49 | 100 / 94 | 9 / 2; 3 / 0 | 249 / 28; 594 / 66 | 12 / 20 / 44; 9 / 13 / 25 |
| New income, 10% / 20% / 25% of risk | .5 / 1.1 / 1.4 | 26 / 12 / 10 | 65 / 23 / 17 | 99 / 57 / 40 | 100 / 87 / 67 | 100 / 100 / 97 | 100 | 100 / 99; 48 / 20; 24 / 7 | 15 / 2; 73 / 8; 126 / 14 | 61 / 95 / 100; 22 / 45 / 87; 16 / 31 / 68 |
| Fill prices | 0.14 | 98 | 100 | 100 | 100 | 100 | 100 | 100 / 100 | 1 / 0 | 100 / 100 / 100 |

+20 is always seen (100%). One hundred minus the chance is the risk of rejecting a useful idea. Gold alone (20 years, own 9% risk): errors .3-.8 for sizes, .9-2.2 for filters, .6-1.2 for stops.
**Forecasts.** Error of the rank link: next day .016-.019, 5 days .034-.040, per trade .078. A +1 gain needs links of about .06, .09 and .28, so the chance of seeing them is 94-98%, 73-85% and 98% (with 300 tests 34-56%, 9-18%, 53%). Variance loss: smallest visible improvement 8%.
**Really independent evidence.** Bitcoin: 160 trade decisions, worth 21 when weighted by money, 40 blocks. Gold: 22 trades, worth 7. 21 futures = 9.6 markets; 40 coins = 2.5; 107 shares and funds = 4.8. Clues that move together have 1.6 (futures) to 4.8 (shares) times the simple error.
**Useless tries.** An average useless change loses points: -0.8 to -2.5 for sizing, -2 to -6 for filters and stops. Best of N useless tries of all kinds:
| N | 1 | 5 | 20 | 50 | 100 | 300 |
|---|---|---|---|---|---|---|
| Best gain | -3.2 | 0.0 | +0.9 | +1.4 | +1.8 | +2.6 |
| Best looks good (+1 and p < .05) | 0% | 2% | 7% | 17% | 30% | 57% |
| Survives Holm | 0% | 0% | 0% | 0% | 0% | 0% |

Best chosen on the first half, then p < .05 on the second: about 1-2%. **In 2021-25 the best of 20 useless size changes shows +2.2 and of 50 +3.0, so luck alone can produce the +2.6 result after a few dozen tries** (I did not count how many were made).
## 2. Ceilings: points a year if the skill were real, best bet strength, after costs
| Skill (link) | .02 | .05 | .10 | .20 | .30 | 1 = impossible lookahead |
|---|---|---|---|---|---|---|
| Bitcoin direction, next day / 5 days | 0 | .2 | 3.8 / 1.2 | 19 / 5.7 | 37 / 12 | 170 / 72 |
| Gold direction, 5 days (gold book) | 0 | 0 | .5 | 3.4 | 7.8 | 43 |
| Volatility beyond today's estimate | 0 | 0 | 0 | 0 | 0 | -0.3 (gold +1.1) |
| Exits | 0 | 0 | 0 | .3 | 2.3 | 21 (28 selling every top) |
| News on 5 / 10 / 25% of days | 0 | 0 | .2 / .4 / .7 | 1.2 / 2.2 / 5.0 | 2.5 / 4.7 / 11 | 12 / 22 / 50 |
| Waiting 6 h with orders | 0 | .1 | .4 | .8 | 1.2 | 3.6 (best price in 24 h 9.7; 0.10% cheaper +.7) |

| Skill (AUC) | .52 | .55 | .60 | .70 | 1 = impossible |
|---|---|---|---|---|---|
| Spotting big winners | 0 | 0 | 0 | .2 | 5.6 |
| Skipping losers | 0 | 0 | 0 | .5 | 8.8 |
| Crash warning (worst 5% of weeks) | 0 | 0 | 0 | .3 | 7.6 |
| Choosing dips (dips at 20% of risk) | 0 | .3 | .9 | 2.2 | 7.8 |

New income at its best share, no correlation: Sharpe .2 +.2, .4 +.6, .7 +1.8, 1.0 +3.5. At correlation .4 all but the last add nothing (+.3).
**Missing the biggest winners.** Link .2 falls from +5.7 to +3.1 if wrong during the 3 biggest winners, +2.4 for 5. Skipping losers at AUC .70 goes from +.5 to -2.8 and -4.5.
**Worked example.** 160 trades, 42% win, average win +13%, average loss -4%; the top tenth make 112% of the profit. Right on **55%** of trades but wrong on the top tenth: **-19**. Right on **45%** but keeping the top tenth: **+2.2**. Right on 55% with errors anywhere: -4.4.
**Against INTEL-1** (Bitcoin book, 2018 on). Agree: perfect direction 138 (theirs 137); +1 needs a link of .055 (.070), +3 .092 (.103). Differ: (a) perfect loser-skipping is +22, not +38, because their simpler book lacks the real book's loss brake (their rules in my code give 38.4). (b) Their AUC targets are too easy: +1 needs about .62, not .55. Part of this is the brake; part is that their score also knew the size of the result, which a yes/no classifier does not.
## 3. Map of 542 registered p-values, 42 studies (80 two-sided ones kept apart)
| Kind | Tests | Below .05 | Above .95 | Average z (90% range) | True effects, either sign |
|---|---|---|---|---|---|
| Forecast: volatility | 57 | 23% | 16% | +.15 (-.32, +.80) | about 47% |
| Forecast: direction, trades | 213 | 14% | 6% | +.21 (-.05, +.44) | about 25% |
| Changes to a MINT book | 132 | 8% | 13% | **-.31 (-.56, -.06)** | about 21% |
| Ideas on their own | 60 | 17% | 28% | -.22 (-.85, +.41) | about 53% |

- The spread is wider than luck even if tests inside a study correlate .5 (0-0.4% of made-up worlds). It comes from both ends: some real forecasts, and costly rules that truly lose. The last column is rough: luck alone can show 18-33%, so the 21% for changes is hardly more than luck.
- **No hidden positive average for changes; they lean harmful.** 48 changes with a stored error average -0.6 (90% range -1.2 to -0.1); 38% are positive. This fits costs and lost winners.
- Direction forecasts may hold a tiny average link of about +.007 (-.002 to +.015), a tenth of what +1 point needs.
- Limits: studies share the same history, so real errors are larger; forecasts include weak baselines; my sorting into kinds is a judgement.
## 4. Which failures were never testable?
| Test kind | Could it see +1? | Meaning of an old failure |
|---|---|---|
| Filters, stops, sizes ±50%, own bets, new income at 20%+ | no (8-23%) | money result alone is **inconclusive**, unless its 90% range ends below +1 |
| Sizes and overlays ±25% | no (29-35%), but +3 yes | rules out +3, not +1 |
| Whole-system swaps (errors 3-15) | no, not even +5 | uninformative unless disastrous |
| 40 coins, 3.6 years | link under .11, Sharpe under 1.3 invisible | inconclusive |
| Daily and 5-day direction links on Bitcoin | yes, one at a time; no after 300 tests | mostly a fair rejection of useful skill |
| Trade classifiers | yes: +1 needs AUC above .70, error .05-.08 | fair, and the ceiling is the problem |
| Volatility sizing on Bitcoin | not needed: perfect knowledge is worth nothing | strategy mismatch |
| Order costs | yes | fair |

Of the 48 changes with a stored error, 34 had under a 50% chance of showing +1 and 13 under 50% for +3. Still, 25 are firmly below +1 (one of them, N10, was itself an invalid test); 22 are inconclusive; one (idle money in T-bills) is positive.
