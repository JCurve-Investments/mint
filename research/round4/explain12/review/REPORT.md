# REVIEW: is 12% the right forecast for full-size MINT? (26 December 2026)
Simulated, never traded; nothing after 30 June 2025. Points = percent of the account a year. "Reward" = yearly return over cash divided by yearly swing (Sharpe ratio). Errors in brackets.

## Verdict
1. **Neither figure is the best estimate. Mine is 15.5% a year for original MINT and 16% for refined MINT.** Half of my belief lies between 12 and 20, 80% between 8.5 and 23.5 (original).
2. **A large cut from the past is justified.** The true level is above 26.6 with a chance of only about 1 in 20.
3. **12 is a cautious figure, not the middle or the most likely one.** It is about the lower quarter of my distribution. It is not a disaster case either: one reasonable reading of the evidence gives 10.5.
4. The main fault is one doubt charged twice (choice deduction plus half weight), about 3 to 4 points.

| Chance that the true level is above | 12 | 14.5 | 20 | 26.6 |
|---|---|---|---|---|
| Original (middle 15.5) | 73% | 57% | 23% | 4% |
| Refined (middle 16) | 76% | 60% | 25% | 5% |

Mean, middle and most likely value nearly agree (15.8, 15.5, about 15). These are beliefs, not measured frequencies.

## 1. Blind forecast, and why I lowered it
Made and hashed before I read any earlier forecast (`out/blind_forecast.stamp`): **17.9%, 90% of belief 8.5 to 29.** I then ran three more tests and lowered it to 15.5. I had seen the earlier 12 by then, so the second figure is not blind.
- **Good past rewards hardly carry over.** Across 19 to 264 coins and five cut dates, one more point of past reward went with only .07 to .16 (.07 to .14) more later.
- **Forecasting Bitcoin from earlier data only, 2017 to 2023:** its own record was .92 too high on average, my joint model .25 too high, the team's recipe .08 too high. My model had the smaller typical miss (.44 against .53). The periods overlap, so this is one or two real tests. It counts for the team's caution.
- **In the same years (since August 2017)** Bitcoin made 1.19, all coins .30, and coins alive throughout .56 (survivors, so flattering).

## 2. The evidence
| Question | Result |
|---|---|
| Past, original MINT | 29.1 since October 2015, 25.0 since 2020. **26.6 is refined MINT since 2020** |
| Bitcoin half / gold half since 2015 | reward 1.65 (.39) / .58 (.27) |
| Choosing the look-back each year from earlier data | -.12 (.15) from 2017; +.02 (.16) from 2012 |
| Choosing all four settings (288 mixes) by reward | -.05 (.13); +.02 (.14). By raw return: -.36 (.26) |
| Resampling: how much a "best" pick flatters | .14 (look-back), .21 (288 mixes) |
| Lead of 30 days over the average look-back | 1.65 against 1.51 = **.14** |
| Four books against one | 1.65 against 1.59, a gain of about 4% |
| Bitcoin 2011 to September 2015 | 1.97 (.79); 2015 to 2019 1.60; 2020 on 1.31 |
| 404 coins, ended ones included | mean .30; ended .28, live .31 |
| Same, first brought to Bitcoin's swing | also .30: the one-book lock-out is not the explanation |
| True spread between coins, estimated | about .04 on all coins; .2 to .4 on the 20 largest at the time |
| Bitcoin's reward from the joint model | .52 (same years only), .74 to 1.05 (most versions), 1.15, 1.24 to 1.36 (allowing for size) |
| Gold rule 2001 to 2015 | .58 (.26), the same as later; other funds .11; joint model .24 (.16) |

My inputs: Bitcoin reward .88 (.37), gold .40 (.25), swings 13.0 and 4.8, T-bills 3.0% (1). **Judgement:** choosing .88 inside .52 to 1.36; gold between its own .58 and the joint .24; T-bills between the past 1.8 and 4.05 after fees. Bitcoin before October 2015 belongs in the evidence, because the rule was not chosen on it, but its error is large.

## 3. The six steps
The arithmetic is right: I get 28.67, 24.17, 16.14, 13.63, 12.56, 12.13. The first figure uses average swings of two windows. It is therefore neither 29.1 nor 26.6, and the owner's "26.6 to 12" compares refined with original MINT.

| Step | In order | Taken out of the final 12.1 | Order-free share | Kind |
|---|---|---|---|---|
| .27 off for choice | -4.5 | -1.3 | -2.6 | Formula on assumed inputs: 50 *unrelated* tries, all differences luck. **Too large:** data support 0 to .14 |
| Join with coins | -8.0 | -10.4* | -9.6 | Measured coin reward, **model choice** (spread .25, errors unlinked). Justified in direction |
| Bitcoin record at half weight | -2.5 | -2.5 | -2.7 | **Judgement** |
| Gold joined with 22 funds | -1.1 | -1.5* | -1.2 | Measured, model choice |
| Gold record at half weight | -.4 | -.4 | -.5 | **Judgement**, and gold's early record was not used to choose |

*Taken out together with its half weight. With .14 off and no half weights the team's own formula gives **16.0**; with .10 off, 16.3.

## 4. Counted twice?
| Item | Verdict |
|---|---|
| Choice deduction and half weight | **Yes.** Both answer "the past flatters". Joining with coins is already a third answer |
| Coins sharing the same years | Shared noise is in the coins' error. **Missing:** the link between Bitcoin's and the coins' errors, and Bitcoin's extra good years 2015 to 2017. These partly cancel |
| Trading costs and funding | No. They are inside the rewards once; the 1.45 is other income |
| Swing cost (volatility drag) | No. The simulator adds it back before taking it off |
| "All doubts": trend dies at 3% a year | **Largely yes**: fading is already in the half weight. Use as a stress test |
| "All doubts": Bitcoin -50% day at 1% a year | Partly; the coins' record holds such days. The rate is assumed |
| Company failures | **No.** Absent from the 12; rates assumed. Show separately |
| 12 goes in, 11.6 comes out | **Not a second cut.** Recentred days make exactly 12.0. The middle of 5.5-year paths is about .2 below their average because good years are large; the rest is mainly chance in 6,000 draws (24,000 draws: 11.7) |
| -2 to 29 over 5.5 years | Correct for one future, but it mixes doubt about the level (about 5 points) with luck (about 7). Do not read it as doubt about the level |

## 5. Not counted
- **Lowering:** loss of an exchange (about .5 a year off the *average* for original MINT at the assumed 1% a year and 50% loss, almost nothing off the middle); Bitcoin rising more slowly (with a holding reward of .5 to .7 instead of 1.26, the rule's reward is about .70 to .84); a calmer Bitcoin (swing 11 instead of 13: -1.7); Bitcoin was studied because it had won; tax; live errors.
- **Raising:** higher T-bills (+.7 at 3%); real funding instead of 3% (+.9 in the past; I add nothing); four books on the coin side (about +.3); Bitcoin's size and depth, if they matter.

## 6. How sensitive
| Changed | Middle, original |
|---|---|
| Bitcoin .52, same years only | 10.5 |
| Bitcoin .75, my model's past miss taken off | 14.0 |
| Bitcoin 1.0, blind | 17.9 |
| Bitcoin 1.25, allowing for size | 22.0 |
| Gold .31 / .58 | 15.0 / 16.5 |
| T-bills 1.8 / 4.05 after fees | 14.8 / 16.1 |

**Levels for the candidates (true level of original full-size MINT):** low **8.5**, central **15.5**, high **23.5** (one in ten below, one in ten above). Keep 12 as a labelled *cautious* case. Stress: 0.4, no trend skill. The past repeated (25 to 29) is a reference, not a forecast. For one 5.5-year period with luck, original MINT: 1 to 32 (90%), middle 15.5.

**What would change my mind.** Down to 12 or lower: a proper record of the rule on large coins or after June 2025 with a reward under .5, or proof that Bitcoin's lead over coins was only its rise. Up to 20: evidence fixed in advance that size makes trends pay, or several more years with a reward above 1.2.

**Limits.** One crypto history, few independent years; the linked-error model uses one shared factor; the coin list holds survivors; my last step from 17.9 to 15.5 is judgement. Code in `code/`, printed results in `out/`.
