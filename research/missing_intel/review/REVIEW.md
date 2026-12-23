# MI-1 independent review (Devil's Advocate), 23 Dec 2026

I did none of the reviewed work. Scripts and outputs are in this folder. No strategy was tuned. My checks loaded no market outcome after 2025-06-30
except the live-record files Track B had already committed. My extra runs are diagnostics, not tests.

## Verdict
- **No fatal finding. D3 survives and is the only campaign pass.** It is a forecast result; no money has been shown.
- **D3 is about one third smaller than reported** once the model may also see that evening's price swings.
- **The other 20 tests fail Holm.** Several "no" answers are worded more strongly than their tests allow, mainly Track C.
- **Track B's bug report is right.** Its "duplicates" label for the 125 deleted forecasts is too kind, and "value is lost at the direction call" is mostly built into the method.

## Holm over all 21 registered tests (`holm.py`)
| Test | Raw p | Holm p | | Test | Raw p | Holm p |
|---|---|---|---|---|---|---|
| **D3** | 0.0002 | **0.0042** | | E2 | 0.776 | 1 |
| D4 | 0.0066 | 0.132 | | G2 | 0.779 | 1 |
| D2 | 0.0202 | 0.384 | | E1 | 0.785 | 1 |
| B3 | 0.0208 | 0.384 | | D6 | 0.802 | 1 |
| D1 | 0.0432 | 0.734 | | A1 | 0.814 | 1 |
| D5 | 0.284 | 1 | | A3 | 0.824 | 1 |
| B2 | 0.366 | 1 | | B1 | 0.923 | 1 |
| G1 | 0.664 | 1 | | E3 | 0.934 | 1 |
| A2 | 0.751 | 1 | | B4 | 0.955 | 1 |
| E4 | 0.761 | 1 | | A4 | 0.967 | 1 |
| | | | | G3 | 0.986 | 1 |

The full budget of 22 gives D3 0.0044. If later tests join this campaign, D3 stays under 0.05 up to about 250 tests. Its p sits at the floor of 5,000 resamples.

## Findings
| # | Track | Rating | Status | Finding |
|---|---|---|---|---|
| 1 | B | major | verified | **The 125 deletions are real, but they are not clean de-duplication.** 63 of 125 pointed the opposite way to the forecast that survives; 74 were made more than 24 h apart from it (median 31 h). Against the immediate merge partner: 28 of 124 opposite, 22 over 24 h apart. Merges chain: one gold event absorbed 43 forecasts. Grouping headlines is legitimate. Deleting a time-stamped, often alerted forecast is not |
| 2 | B | major | verified | **"The value is lost at the direction call" is built into a perfect-foresight ceiling.** Same step, same order: MINT -$47, always down -$43, coin flip -$66, always up -$88 per $10,000. A trader with no skill also loses most there |
| 3 | C | major | verified | **The Bitcoin information label is contaminated.** 58 of 78 INFO moves rest only on Binance EURUSDT, which also carries the USDT premium. 11 of the 58 happened while spot FX was shut. On large moves its correlation with Bitcoin is 0.39 with FX shut and 0.44 with it open. Only 20 moves had a scheduled release |
| 4 | C | major | verified | **"No" is too strong.** B1 could detect 0.55 units at p < 0.05, half of a typical forward swing. FORCED moves had only 1.4x the liquidations of others. THIN hours had a median 2.2x normal volume, so they are "less busy", not thin |
| 5 | D | major | verified | **D3's baseline lacked fresh price data.** The option price is read at 18:00-24:00; the baseline sees only whole-day variance. Adding variance of the last 1, 3, 6 and 12 hours cuts the gain from 0.0285 to 0.0204 [0.0138, 0.0279]; with release days too, 0.0182 [0.0119, 0.0252]. Still p 0.0002 |
| 6 | D | major | verified | **The stated mechanism is not shown.** CPI, payroll and FOMC dummies add only 0.0016 [-0.0017, 0.0047], and removing their effect barely lowers the option gain. "Writers price tomorrow's calendar" is a guess |
| 7 | A, D | major | times verified, content unknown | **Analysis code changed after results existed, without disclosure.** `ev_rule.py` was saved 5 s after `ev_rule.json` first appeared, which was then rewritten. `study.py` was saved at 07:07:09, after `results.json` first appeared at 07:04:33. Neither script was in its pre-registration commit. My own code reproduces A1-A4, D3 and D4, so I see no effect on those |
| 8 | B | major (procedure) | verified | **The holdout exception was stretched.** It covers MINT's own live record, Nov-Dec 2026. Track B's price file starts 10 Oct, and it scored the frozen Bitcoin trend rule and buy-and-hold over 17 Nov - 23 Dec. The rule was flat (0.0%), so little leaked, but those weeks are now opened for it |
| 9 | A | major | verified | **The test judges the formula and a bad probability together.** With the past win rate as p, the corrected rule equals the base rule on both assets. On gold the loss against C shrinks as p is shrunk to the past rate (-4.2%, -2.9%, -1.8%, 0). The right reading is "p is harmful", not "the correction does not pay" |
| 10 | E | major | verified | **"Can it learn?" was tested narrowly.** Only volatility weights and outcome shape could learn. E3/E4 say nothing about learning direction, causes or costs |
| 11 | all | major | verified | **The benchmark C was chosen on this same period,** which flatters it against every challenger. No track says so next to its C comparison |
| 12 | D | minor | verified | D2's p depends on the bootstrap block: 0.022 with block 3, 0.082 with block 1. Its costs-x2 gate is easy to pass, because skipping any trade saves cost |
| 13 | D, E | minor | verified | D ranks the option price as opportunity 1; E's own table values fixing a 20% volatility error at 0.8%/yr. D's sizing test lost 4.6%/yr. It belongs in risk limits, not in a profit ranking |
| 14 | A, B | minor | verified | B calls `gates.py:217` "the correct value"; A shows its p describes a different event. A is right |
| 15 | E | minor | verified | E1 could detect only 15.5%/yr. "Complexity does not beat C" means "was not shown to" |

## Answers to the nine questions
**1. Pre-registration.** GitHub's push log shows every pre-registration pushed before its results: A 06:43:56, E 06:47:05, D 06:56:50, C 07:41:25 (UTC). C and E also
pushed their outcome code first, and that code is unchanged since. A and D did not (finding 7).

**2. D3, look-ahead (`d3_check.py`).** I found none.
- The last option candle starts at 23:00 and closes at 24:00. Raw trades confirm the stamp is the candle start (97% price match, against 12% if it were the end).
- Stopping option trades at 23:00 gives 0.0277; at 21:00, 0.0243. Stale prices would hurt the gain, not create it.
- First expiry is 32 h ahead on 2,007 days, 56 h on 35 and 80 h on 35. Controlling for it changes nothing.
- The target starts at 00:00 and every input ends by then. My own 5-minute target correlates 0.99996 with theirs.
- 60-day blocks, weekdays only and weekends only all stay above zero. With evening variance included it is positive in all four years and in the already-seen window (0.023, p 0.022).
- Limit: related option-index results on 2021-25 were already known, so these dates are not fresh.

**2b. Other headlines.** D4 rebuilt from raw prices: +1.15 points, n 204. A1-A4, all 125 deletions and Track B's full output reproduce. C's five coefficients reproduce with spot outcomes.
D1 and D2 were recomputed only from the published cycle file; I did not reprice the options.

**3. Math (`math_check.py`).** W and L use only known outcomes and are sensible (Bitcoin 15.7% / 8.0%, gold 4.3% / 2.2%). My own simulator gives -3.8, -1.1, -1.9 and -4.2%/yr, as reported.
"Do not adopt" survives. The reason needs rewording (finding 9).

**4. Decision (`dec_check.py`).** The handicaps are real but do not decide the verdict. Four priors, T-bill-like funding, no unpaid margin and no shortfall cap gave negative alpha against C in every case, Bitcoin and gold.
Gold improves most from the margin assumption (2.5% to 6.0% CAGR) and still trails C (7.3%).

**5. Why it moved (`why_check.py`).** Matching is adequate for size, volatility and direction but not for date. Without weekend EURUSDT labels B1 is -0.25 [-0.64, +0.11]; with
scheduled releases only, -0.44 [-1.20, +0.24], 20 moves. What can be concluded: these labels showed no usable effect, and large effects of these labels are unlikely. "Cause does not matter" was not tested.

**6. Pipeline (`pipe_check.py`).**
- Order matters in size, not in ranking. Over all 24 orders: direction -$35 to -$51, exits -$12 to -$28, cost -$7, delay -$2 to -$6.
- **The learner claim is correct.** `gates.py:208` counts all organisations on the event when the record is written, `unified_learn.py` trains on that number, and live scoring (`signals.py:33`) counts only
  those found by forecast time. `supervisor.py:422-423` moves `earliest_report` back, and `gates.py:162` reads it. With decision-time facts the sources weight disappears and UB's 7 would-be trades fall to 0.

**7. Holdout.** Every downloaded market file in A, C, D and E ends by 2025-06-30. Only Track B went later (finding 8).

**8. Contradictions.** Findings 13 and 14. Otherwise the tracks agree with each other and with earlier work: better volatility forecasts have not become profit, and direction from news has shown no skill.

**9. A sceptical quant would say:** one five-year path has been used by dozens of studies; the champion was picked on it; the profit tests can see only effects of 5-15% a year; and the one pass improves a risk
number nobody has yet turned into money. The honest strength is that the nulls were published.

## False negatives to keep open
- **C, cause of moves:** weak labels, low power. Not closed.
- **D4, gold variance premium:** t 2.9 after a 1-point cost, still 0.93 points without 2008-09, but fails Holm and fades (0.79 since 2019). The open question is real cost.
- **D1 since 2021:** zero at the assumed cost, +0.34% per cycle at half that cost. The cost assumption decides it.

## Exact rewording
| Where | Replace with |
|---|---|
| B, answer 1 | "Against perfect foresight, most of the gap is direction (-$35 to -$51 of $71 depending on order). A coin flip would lose $66 at the same step, so this shows no direction skill; it does not locate a repairable fault." |
| B, answer 6 | "MINT deleted 125 of its 471 live forecasts (27%) when it merged headlines. Half (63) pointed the opposite way to the forecast that was kept, and 74 were made more than a day apart from it. They were separate forecasts and should have been kept." |
| B, section 6 | "The journal computes the right formula with a probability that describes a different event; no decision reads it." |
| C, answer | "Not shown. With the labels free data allows, 0 of 7 tests pass. The Bitcoin information label is partly a stablecoin signal, and effects below about half a normal swing could not be seen. This does not show that causes are irrelevant." |
| D, answer 1 | "The one-day Bitcoin option price improves next-day volatility forecasts (campaign Holm p 0.004). About a third of the gain is fresh evening price data MINT could compute itself; about 0.02 QLIKE is new information. No profit has been shown, and why it works is unknown." |
| A, answer 3 | "The corrected formula does not help because its probability is worse than the past win rate. With the past win rate it simply reproduces the base rule." |
| E, answers 1-2 | "The distributional layer was not shown to beat C, under any prior or funding assumption we tried. Learning volatility weights and outcome shapes did not improve forecasts; other kinds of learning were not tested." |

## Rerun or fix
1. D3 with evening variance in the baseline, frozen, scored forward. The historical version is done here.
2. C's B1 with a real EUR/USD source or without the EURUSDT label.
3. B's gate journal: save facts at forecast time, never delete a forecast, then refit UB.
4. A and D: disclose what changed in `ev_rule.py` and `study.py` after the first results.

## Most valuable next experiments
1. **Forward D3 in risk limits:** do ranges and stops built with the option price cover better than evening variance alone? Forecast scores can answer in about a year.
2. **Cause of moves on a panel of many coins,** with liquidation data and a clean dollar label. This is the only route to the 2,000 to 5,600 moves Track C says it needs.
3. **Gold variance cost check with real GLD quotes:** stop if a covered structure costs over about 2 points. It takes weeks, not years.
