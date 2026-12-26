# How much rests on statistical assumptions? (24 December 2026)
Plan committed first (51f0bf5ac), my numbers (89c7b8631) before I opened the other thread's feasibility work. I had already read the project's published figures, so this is not blind. All returns are simulated; nothing after 30 June 2025 was read. My fast engine equals the independent rebuild to the last digit. "Error" is one standard error. All claims with ranges: `assumption_map.csv`.

**In short.** The aim is out of MINT's reach under every ordinary assumption. Most of MINT's past gain came with Bitcoin's rise; its timing is probably real over ten years and unproven since 2020. About 14% a year is a fair centre, but the range should be 7 to 22. Falls shown for the 200-day rule and the candidates are on the lucky side. "Not proven" mostly means "could not have been seen".

## 1. Does 30% with a fall below 1% need a Sharpe near 8?
**Yes for ordinary payoffs; the number itself is a model result.** A formula and a transfer matrix, not simulation, gave 8.0 with the other thread's settings (they: 7.9), 9.3 for nine chances in ten (9.1) and 6.7 for one year (6.6).
- *Length, chance and cash rate:* 6.3 to 10.7. Continuous instead of daily marking adds about 0.9.
- *Fat tails:* 8 to 17. *Bursts of volatility:* 11 to 12. *Links between days:* 7.6 to 11.5 (all three without cash income).
- *Best possible sizing:* on smooth paths with steady opportunities, growth can never exceed the allowed fall times half the squared Sharpe, plus the help of cash. That is mathematics. It still needs 7.2 without cash income, 5.5 with 4% cash.
- *What breaks it:* rare large wins with small steady losses. A Sharpe of 1 to 4 is then enough, but each dollar lost must bring back 7 to 65 dollars. Insurance or a floor at a fair price does not do that.
- *Marking less often hides falls.* MINT's 17.0% ten-year fall reads 12.6% on calendar months and 10.5% on quarters; since 2020 it is 11.0, 8.2 and 8.2%. For the 200-day rule 11.1% becomes 6.3%. Heavily smoothed monthly values (0.9) show no fall at all and a Sharpe above 4. The aim marked monthly needs a Sharpe of only 5.6, quarterly 3.3 (5.5 years, no cash income).
- *Real funds:* no free daily series has a very high Sharpe; the best of nine had 1.2, so the formula is untested at 8. Four of the nine fell further than its 95% limit, so it is too kind. Medallion [reportedly lost about a fifth in days in August 2007](https://thereformedbroker.com/2016/11/21/the-billion-dollar-lesson/) and still ended that year [far up](https://en.wikipedia.com/wiki/Medallion_Fund). Virtu reported [one losing day in 1,238](https://investinglive.com/news/!/1-day-loss-in-1238-trading-virtu-14-november-2014-20141114/), but that is a trading firm's income, not a return outsiders can buy. (Reported, from search extracts.)

## 2. How much is luck of choosing?
I built 972 neighbouring rules. Over ten years MINT ranks 280th on growth (29.4% against a middle of 27.1%); since 2020 it ranks 185th (26.8% against 23.2%).
- **Being in the market is not overfitted:** the best rule of one half falls below the middle in the other half 22 to 39% of the time, and the reality check gives a chance of luck of 1.6% or less.
- **The timing part cannot be told from choosing:** 44 to 54%, a coin toss. Its reality check gives 0.5 to 4% over ten years but 12 to 28% since 2020.
- **Counting trials** (ten years). MINT above T-bills stays 95% likely real with 338 trials of spread .4, but only 41% with spread .6. MINT above constant size: 87% with 100 trials of the grid's own spread, 21% with spread .4. The spread of the project's hundreds of trials was never recorded, so this cannot be settled.
- **Forward.** Past Sharpe above cash is 1.7. Discounts give 0.5 to 1.4, or 10 to 26% a year. With a duller Bitcoin (part 4), my judgement is **a Sharpe of 0.75 and 14% (7 to 22)**. One five-year stretch in ten would earn below 3% a year; the chance of trailing cash over five years is about 12%. The project's 14% stands; its lower end of 9 is a little high.

## 3. Error bars (yearly simple averages; range over 17 methods, chance of luck also studentised)
| Claim | Gain | Error | Chance of luck |
|---|---|---|---|
| MINT over T-bills, ten years / since 2020 | 24.8 / 22.1 | 5.0 to 6.9 / 6.0 to 8.9 | under 0.1% / up to 0.7% |
| MINT over constant size | 7.7 / 5.5 | 2.3 to 3.6 / 2.9 to 4.7 | 0.04 to 3% / 3 to 14% |
| 200-day rule over MINT, equal risk | 1.7 / 0.6 | 1.0 to 1.3 / 1.0 to 1.6 | 4 to 8% / 28 to 35% |
| Crypto reserve, all / since 2022 | 8.6 / 1.5 | 1.1 to 4.6 / 0.4 to 1.2 | up to 3% / up to 11% |
| Regulated reserve, all / since 2022 | 1.4 / 0.9 | 0.3 to 0.5 / 0.3 to 0.4 | up to 0.6% / up to 1.1% |

Block length matters most for the crypto reserve: 7-day blocks make its error four times too small. On made-up linked data every method gave false alarms too often (9 to 23% instead of 5%), so read borderline results one step weaker.

## 4. Skill or Bitcoin's rise? (3% funding, October 2015 to June 2025; since 2020 in brackets)
| Bitcoin's average daily return, a year | MINT | Same size held always |
|---|---|---|
| 87%, as it was | 28.5 (25.3) | 18.7 (17.8) |
| 20% | 14.6 (11.7) | 5.7 (5.5) |
| 10% | 13.0 (10.8) | 4.6 (4.6) |
| 0% (Bitcoin then loses 21% a year) | 12.0 (10.2) | 3.6 (3.6) |

- Over half of MINT's growth goes when Bitcoin's rise goes. The 8 to 10 points over constant size stay, because the test keeps the past's long trends. With the days shuffled they vanish (-1.5 on average; none of 200 orders matched the real figure). So the "skill" is that Bitcoin trended for weeks. Nothing guarantees that it will again.
- Half the swings with a 20% average gives 11.4 (10.0); with half the average 19.7 (18.8).
- The two-year Sharpe ran from 0.0 to 2.7 and was below 1 for 24% of the time. No proven break in MINT's average (chance of luck 15%), though it earned 52 points above T-bills before December 2017 and 17 after. Bitcoin's daily moves fell by a third from mid 2022 (3.6%). The crypto reserve broke in May 2021 (0.9%): 26 points before, 2.8 after.

## 5. What could the tests have seen?
Smallest gain found four times in five: 8.5 points for MINT over constant size, 2.5 for the 200-day rule, 2.2 for the crypto and 0.8 for the regulated reserve since 2022. A true 1 point from a typical idea is found 28% of the time, 3 to 4% after Holm. New years until a decision, if the past gain is real / half of it: **200-day rule 21 / 83; crypto reserve 7 / 29; regulated reserve 3 / 11.**
The test standard rightly says "not significant is not no". ROOT_CAUSES does not follow it: "News earns nothing" and "Learning earns nothing" should read "not shown". For news, "no" holds only within the first hour.

## 6. Is Holm too strict?
For finding small gains, yes; for claiming profit, no. If true gains spread by 0.3 to 0.7 points, Holm finds 10 to 15% of the useful ideas, a 20% false discovery rate 17 to 29%, and "80% likely positive after shrinkage" 17 to 56%. **The looser rules rescue little here:** none of the 29 ideas passes even at 20%, and one of 21 usable repaired ideas does (CARRY-K6, +1.1 after shrinkage, 94% likely positive).
All 29 listed ideas have a positive past gain, which suggests that they were listed because of it (my assumption). An equal basket of them shows +0.76 a year raw, +0.32 after shrinkage, and **-0.1 (-0.6 to +0.2) once that is corrected**, before doubled costs take another 0.3. The 21 repaired ideas give -0.3. Expect about zero from a basket, at most half a point. The project's own +0.19 average is inside this range.

## Limits
The redrawn histories assume that the future resembles 2015 to 2025. Bitcoin's drift was moved while its trends were kept, which flatters the rule. Exchange failure is in no error bar. The deflated Sharpe is harsher than a 5% test. The forward figure is judgement built from several discounts, not a measurement.
