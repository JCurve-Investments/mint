# Second independent review of FUSION-1: E1, 29 December 2026
I built nothing in this study. Points are points a year of the whole account. Errors in brackets are between worlds unless named. X1 is Full Trend with gentler entry, one trend length of 30 days. E1 is the same with five lengths (20 to 40 days). Pairs are return / worst fall. No market day after 30 June 2025 was used. No rule was changed.

## Verdict
**The claim holds. Its best description is "same return, slightly smaller falls", not "more return".** At its own size E1 earns the same as X1 in the hidden bank (-.01 to +.01) and its typical fall is about half a point smaller (10.0 against 10.5).
- Against the project's rival (all of X1 made smaller) the gain is +.59 (.09), and +.57 (.11) on 300 histories a world that nobody had run.
- **Against a stricter rival the project did not run, X1 with only the Bitcoin half smaller, it is +.31 (.07).** STANDARDS.md asks for the better rival, so this is the figure to quote.
- Half to three quarters of the gain also appears in markets with no trend at all. It is smoothing of size, not better forecasting.

## 1. The hidden exam
The frozen file has the stated checksum. All 126,000 rows are there. My code gives the same numbers.

| Ruler, E1 against smaller X1 | Stress | Families above 0 | Ordinary |
|---|---|---|---|
| Median closing fall (project) | +.59 (.09) | 25 of 26 | +.66 |
| Mean closing fall | +.54 (.08) | 26 | +.69 |
| 90th percentile fall | +.52 (.09) | 26 | +.75 |
| Median inside-day fall | +.47 (.09) | 26 | +.59 |
| Equal swing | +.37 (.04) | 26 | +.39 |
| Paired in each history, fall | +.46 (.07) | 25 | +.50 |
| Paired in each history, swing | +.36 (.04) | 26 | +.36 |

- **Mechanisms:** splitting tree +.49, news +.63, traders +.59. Redrawing worlds and histories together gives a 95% range of +.38 to +.78.
- **The ordinary error of .03 means little.** It comes from two worlds. By mechanism, o1 runs from -.75 to +1.06.
- **New histories (150 to 449):** +.57 (.11), 24 of 26 above zero, ordinary +.67, equal swing +.35 (.05). They come from the same worlds, so they test luck of the draw only.
- **Where it is about zero:** sideways, no trends, gradual decline, both crash, exchange failure. Largest: strong bull, +2.1 to +2.4.

**Bias of the interpolation.** At sizes from .40 up, the placebos give -.02 to +.02. The full-size claim is clean. Below size .30 the straight line to T-bills is wrong: X1 at .25 "beats itself" by +.15, E1 at .10 "beats itself" by +.18. **The table's gains of about +.14 to +.18 for E1 at sizes .05 to .20 are this artefact and must not be quoted.**

**Stricter rival, 150 new histories a world:**

| X1 with only the Bitcoin half smaller | Stress | Families | Ordinary |
|---|---|---|---|
| Same typical fall | +.31 (.07) | 22 of 26 | +.44 |
| Same 90th percentile fall | +.32 (.07) | 21 | +.53 |
| Same swing | +.23 (.04) | 22 | +.31 |

By mechanism, same fall: +.29 (.06), +.34 (.10), +.40 (.13).

## 2. Where the gain comes from
**Averaging does it, not the choice of lengths** (60 new histories a world, same typical fall):

| Form | Against X1 | Equal swing |
|---|---|---|
| E1, 20 to 40 | +.57 (.10) | +.35 |
| Mean of its five single lengths | -.02 (.07) | +.02 |
| So averaging adds | +.59 (.11) | +.33 (.05) |
| 10 to 30 | +1.33 (.33) | +.93 |
| 15 to 60 | +.75 (.15) | +.44 |
| 28 to 32 | +.21 (.04) | +.15 |
| 30 to 50 | -.25 (.18) | -.20 |
| 30 days, five copies 0 to 4 hours apart | -.06 (.05) | -.02 |
| 30 days, five copies 0 to 4 days late | -.43 (.40) | -.13 |

- Not any set works. The result is the averaging gain plus the luck of which lengths suit the market. Short lengths suit bank 4 and fail on Bitcoin since 2020. Nobody may now switch to 10 to 30.
- Copies of the same length at other hours give nothing. The books must disagree about the signal.

**No-trend worlds.** Two kinds: a pure random walk, and each world's own days with a fair coin for the sign.

| World | Same fall | Same swing |
|---|---|---|
| Random walk, no drift | +.30 (.04) | +.21 (.03) |
| Coin-flip days, no drift | +.27 (.05) | +.16 (.03) |
| Random walk, upward drift of 40% a year | +.44 (.08) | +.30 (.04) |
| Coin-flip days, same drift | +.39 (.07) | +.26 (.05) |

So most of the gain needs no trend. Average holding is the same, but it is spread more evenly over time. The mean square of the holding is about 10% lower. That is real, and it is as mechanical as spreading money over two shares.

**By part,** arithmetic points at the same typical fall, total +.48 (.09):

| Part | Points |
|---|---|
| Trading cost | .00. Without any cost the gain is +.56 instead of +.57. Turnover is 9% lower |
| False starts (X1 holds up to 10 days) | +.12 (.01) |
| First 10 days of longer holds | +.19 (.03) |
| Later days of longer holds | +.32 (.06) |
| 15 days before X1 buys | +.06 (.02) |
| **15 days after X1 sells (later exits)** | **-.29 (.01)** |
| Between two close holds | +.10 (.01) |
| Other flat days | -.05 (.00) |

Later exits cost money. Fewer costs play no part. Most of the gain is that E1 may hold about 5% more for the same fall. The parts leave .04 for funding, interest and rounding.

## 3. Real history, own account
Written new from the rules and raw files. Only the crash income is the project's.

| Usual hours | Since Oct 2015 | Since 2020 |
|---|---|---|
| Project E1 | 28.66 / 9.46 | 25.84 / 6.74 |
| Own E1 | 29.00 / 9.44 | 26.12 / 6.73 |
| Own E1, no crash income | 28.67 / 9.43 | 25.45 / 7.02 |
| Own X1 | 29.40 / 10.34 | 26.98 / 7.88 |

The project's figures are confirmed. My .3 more is lower costs, as in the audit.

| E1 less X1 over 24 order hours | Since 2015 | Since 2020 |
|---|---|---|
| Equal swing, mean (range of six shifts) | +.68 (-.11 to +1.55) | +.21 (-.11 to +.50) |
| Block error, 20 / 91 / 180 days | .97 / .93 / .77 | 1.27 / 1.33 / 1.07 |
| Against X1 with a smaller Bitcoin half | +.74 | +.20 |
| Worst fall smaller than rival of equal swing | 1.2 points, all six shifts | .9 points, all six shifts |
| 24 books with one order hour each, above zero | 22 of 24 | 15 of 24 |

- **At the same size E1 earned less at the usual hours:** -.4 a year since 2015, -.9 since 2020. Over all hours 0 and -.8.
- **Start months** (105, October 2015 to June 2024): at equal swing E1 leads in 87%, middle +.44, range -.40 to +3.13. The fall is smaller in all. Plain return is higher in only 34%. All 14 losing starts lie between June 2020 and November 2021. The starts overlap, so 87% is not a probability.
- **Trades:** without the two trades where E1 gained most over X1, +.12 since 2015 and -.32 since 2020 (log points). Without the two trades that earned most in all, +.58 and .00.
- **Years:** without its best year (2017) +.41 since 2015. Since 2020 without 2025, or without 2024, -.20. The year 2023 cost 4 points.
- Averaging adds about +.7 over the mean of the single lengths in both windows. That agrees with the worlds. Since 2020 the sets 10 to 30, 15 to 60 and 30 to 50 all lose to X1 (-1.0 to -1.3). The centre near 30 was chosen on this same past.
- The past allows E1. It does not prove it. My inside-day falls leave out gold and crash orders inside the day.

## 4. Other markets
My code gives the first reviewer's numbers.

| Points at a 10% swing | Ten coins | 419 others |
|---|---|---|
| Five lengths less 30 days | -.73 (.69), 3 of 10 up | +.36 (.08), 67% up |
| Five lengths less the mean of its five single lengths | +.58 (.23), 9 of 10 up | +.29 (.04), 96% up |

On the coins 30 days happened to beat 20, 25, 35 and 40. Averaging gives up such luck, good or bad. Against a length picked without knowledge it helps everywhere. **So E1 is insurance against having picked the wrong length.** Against 30 days itself the coins give no support, and they are Bitcoin's closest relatives. The 419 move together and probably lack vanished shares.

## 5. Standards
| Standard, step "found" | Result |
|---|---|
| Risk reduction: better rival, two errors, worlds | Pass: +.31 (.07) |
| Risk reduction: two errors, mechanisms | Pass: +.29, +.34, +.40 |
| Risk reduction: smaller past fall than the rival of equal swing, both starts | Pass, all six shifts |
| **Risk reduction** | **Found** |
| Profitability: both rivals, two errors | Pass: +.57 (.11) and +.31 (.07) |
| Profitability: past not below zero by more than one error | Pass: +.68, +.21 |
| **Profitability** | **Found by the letter. The planned return must stay as it is** |

The profitability pass is a gain for the same risk. At its own size E1 earns no more. It becomes return only if AP holds about 5% more. "Confirmed" asks for half a point a year at equal swing on new days. The worlds promise .2 to .4, so E1 will probably never reach that bar. With the past's noise (about 2.9 points in one year), two errors on a gain of .36 would take some 260 years. **Neither standard is "confirmed". File E1 as "promising risk", a small one.**

**May be told to the owner:**
> "Using five trend lengths instead of one made falls about one twentieth smaller in invented markets, at about the same return. For the same fall that is worth about .3 to .6 points a year there. Real history fits this but can't prove it, and since 2020 the new version would have earned a little less. It's a small gain in steadiness, not a new source of profit."

**Must not be said:**
- that E1 earns more, or that the planned return rises
- that it is proven, confirmed or "Superior" without the stricter rival's +.31 beside it
- that +.59 is a forecast for real money
- that it predicts trends better, saves costs or avoids late exits
- that ordinary worlds are certain to .03
- that it works in other coins
- that small sizes of E1 gain +.15 to +.18
- that any five lengths would do

## Limits
- All worlds are invented and tuned to Bitcoin's past. They come from one bank.
- The stricter rival and the no-trend worlds are my additions after the exam. They use the same 26 families.
- In the no-trend worlds only Bitcoin has no trend. Gold keeps its world's path, and crash income is zero.

## Files
a_raw.py (raw pickles); b_sim.py, c_decomp.py (new histories, parts, no-trend worlds); e_kb.py, g_kb.py (stricter rival); d_past.py, starts_E1.csv (own account); f_other.py (other markets). Output beside each as txt.
