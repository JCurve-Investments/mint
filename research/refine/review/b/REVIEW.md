# REVIEW-B: Devil's Advocate on decide, adapt, falls, intel, alloc (25 December 2026)
Own code, data to 30 June 2025, errors in brackets (91-day blocks). **The five main answers stand: change no exit, setting or split for profit.** Three numbers are wrong, several sentences are too strong, and the lock-out repair should not go into the 200-day version. Past figures flatter: plan on 14% a year for MINT (7 to 22).

| # | Claim | My number | Verdict |
|---|---|---|---|
| 1 | One saved point costs one missed point without drift | Two exits, two driftless worlds: .90 (.10) to 1.09 (.07); 1.6 to 2.1 with drift | **Holds**, for *expected profit* at a fixed size. It says nothing about Sharpe or falls, so I ran the full rule |
| 1 | No exit helps | Full rule, brake and re-entry on, 607 new markets: trailing stop -.013 (.021) Sharpe, 20-day low -.056 (.028); old markets -.021 (.025), -.039 (.034). Falls no smaller | **Holds** for these two; the best case left is about +.02 |
| 2 | Best planner only .11 to .20 better | At the stronger trends Bitcoin's own facts allow (spread 2.5 to 3), which the report left out: .16 to .28. Worlds where drift and swing move together show the same trade facts and a gap near **.6** (6 of 64 settings match every fact; .60 on new draws) | **Too strong.** It is a limit of two simple models |
| 2 | The gain vanishes against the repaired rule | They repaired the rule *and* removed its brake. Repair alone: +.015 (.056); coins -.05 (.11), others **+.075 (.040)** | **Partly wrong.** Cannot tell; a true .11 is found 62% of the time, ceiling .11 |
| 2 | (new) A richer planner, 2 to 4 joint states, tuned on half the old markets | New markets -.094 (.092) against the repaired rule, -.03 (.07) against MINT | No reachable gain found |
| 3 | The brake locks books out, 3.9% of Bitcoin's trend time, 1% of gold's | **.95%**, 2 days a year per book, none since April 2020; gold **never**. 77% of their count is a book waiting for its own hour | **Fault real, size wrong by four.** The live function agrees with the bench to .0001 |
| 4 | Worst fall is what luck implies | 16.5 (11.8 to 24.3) against 16.3 | **Holds**, but the range is so wide that an excess of 5 points would not show |
| 4 | Removing clusters does not help | At the 14% level: 26 with, 23 without (their own file says this too); 23.5 and 22.5 when the lower income is taken by risk held | **Too strong:** 1 to 3 points |
| 4 | Planning fall 26 (18 to 42) | Reproduced: 26.1 (17.3 to 41.0). It charges idle days as well, and uses only the shape since 2015 | **Use 22**, see table |
| 5 | Learning gains nothing | Pulled learner +.010 (.007), theirs +.008 (.006). Even one that knows all *other years, future too*: +.011 (.009) | **Holds. A true ceiling** for these 15 settings. The learner is also blunt: a lasting .2 earns it .04 |
| 5 | 23 months to notice death | 23.5 (12 to 41) | **Holds for one case.** 15 from Sharpe 1.3; 15 with a false alarm every 5 years, 9 every 2 years |
| 6 | 50/50 is best | Best Bitcoin share 16 to 65% over eight beliefs | **Holds only for beliefs near a ratio of 2.4** |
| 7 | One false print costs 1.8 on average, 9.3 at worst | 1.7 (.1), worst 8.6 since 2016; 1.8 and 10.7 since 2018 | **Holds** |
| 7 | The guard removes any one-venue fault | Average left .001 to .015, worst .7 | **Holds, now simulated** |

**Lock-out, exact condition.** A book holding nothing may not buy when its trend is up, its own index is 15% or more under its peak, and its yearly volatility is **100% or more** (5.23% a day). Without the brake the mark is 200%; gold 30% and 60%. "Today's rules" (band .10) lock at twice these marks. On 30 June 2025 volatility was 31 to 35% and the four books stood 7 to 13% under their peaks, so no brake was on. From there one day of about 27%, or a run of days near 5%, is needed. The forward test's books started new peaks at launch. I did not open its log.

**One table of falls** (typical, 90% range; half days since 2015, half since 2020; doubt about the 14% included; lower income taken in proportion to risk; at daily closes)
| Size | Planned return | 5.5 years | 10 years | One in five is worse than (10 years) |
|---|---|---|---|---|
| 100% | 13.7 | 19 (12 to 34) | **22 (14 to 39)** | 29 |
| 80% | 11.5 | 15 (9 to 27) | 18 (11 to 31) | 23 |
| 60% | 9.2 | 11 (7 to 20) | 13 (8 to 23) | 17 |
| 40% | 6.9 | 6.9 (4.3 to 13) | 8.1 (5.1 to 15) | 11 |
| 20% | 4.5 | 3.0 (1.9 to 5.3) | 3.4 (2.2 to 5.9) | 4.4 |
| 10% | 3.4 | 1.3 (.9 to 2.1) | 1.4 (1.0 to 2.3) | 1.8 |

Why 26 and 23 differ: taking the lower income by risk removes 2.7 points, using days since 2020 another 2.8. Doubt about the 14% widens the range, not the middle. alloc's 19 and 23 are the better pair. A sudden loss (falls/, part 4) comes on top.

**Split under other beliefs** (Sharpe Bitcoin / gold: best Bitcoin share, points a year lost by 50/50). .50 / .20: 51%, 0. Gold strong, .40 / .60: 19%, 1.7. Report's belief with a link of .3: 65%, .1. Only what other coins showed, .29 / .41: 20%, 1.0. **Bitcoin's income fading** by half every four years, .42 / .39: 30%, .4; fading on top of the shrunk record, .22 / .39: 16%, 1.3. The record leans to fading, -.27 (.16) Sharpe a year since 2015, but +.02 (.26) since 2018: cannot tell. 50/50 is a fair choice; a share of 30 to 40% costs little if the report is right and saves up to about 1 point if Bitcoin fades.

**Guard** (Coinbase, Binance and Deribit since September 2018, 300 dates each; not in intel's test). A print at half or ten times the price leaves .002, 10% low for a day .006, frozen for 72 hours .011, 1.5% high for a week .015 (the alarm sees only 4% of these). Running on it without any fault changed MINT by -.8 (.8) points a year since 2018: cannot tell from zero (intel, with other venues, +.27 (.20)). **It fails when two venues are wrong together:** 1.5 on average, 9.8 at worst; add a stop when no two agree and a move is above 25%. With one venue missing .07. A venue was over 2% off on 6 days a year since 2018, never since 13 March 2020. **The live rule has no guard: `record()` keeps the first price it sees for ever, even when the source corrects it.** I would do this repair first.

**9. The question nobody asked: what does the lock-out do to MINT + 200-day, the version inside GROWTH and CORE?** It halves twice, so with both halvings on it locks from **50%** volatility. It was shut out 9.3% of trend time, 20 days a year per book, ten times MINT. The one-line repair gives -.4 (.4) points a year at equal risk and a *larger* worst fall (11.1 to 12.8); on 185 new coins +.11 (.08) Sharpe. There the fault works as a second brake. **Do not write the repair into the 200-day version without its own test.**

## Sentences stronger than their evidence
| Report | Says | Should say |
|---|---|---|
| decide | "close to the best that price allows" | "no better rule was found; two simple models allow .11 to .28 Sharpe, richer ones more" |
| decide | "that gain disappears once a small fault in the comparison rule is repaired" | "it falls to +.015 (.056) once the fault is repaired, and to -.03 (.05) if the brake is removed too" |
| decide | "It binds on 3.9% ... 1% of gold's" | ".95% of Bitcoin's trend time, never in gold" |
| decide | "Write the one-line repair into any future version" | "... into versions without the 200-day rule" |
| decide | "structurally unsuitable. There is no free exit" | "no free exit in expected profit; 25 exits gave no gain in tests" |
| adapt | "none can be better by more than .03" | "none of these seven learners, over 15 settings of length and volatility memory" |
| adapt | "Best possible test: 23 months" | "... from Sharpe .77 to 0, with one false alarm in ten years" |
| falls | "removing all clustering ... does not lower the fall" | "lowers it by 1 to 3 points at the planning level" |
| falls | "confirmed by calculation" (ledger F6) | "consistent with luck; cannot show a small excess" |
| intel | "By construction it removes any one-venue fault"; "supported" | "leaves about .01 in simulation; does not cover two venues" |
| intel | "A 2% gap never occurred ... since September 2019" | "not between Coinbase and Binance; Deribit was 3.2% off on 13 March 2020" |
| intel | Crash clue "supported by independent historical evidence" | "promising": p .06 with money a day late and without March 2020 |
| intel | News adds nothing "not even as an alarm" | "0 of 18 halts, so up to 15% may be seen" |
| alloc | "equal money is the best split" | "... if Bitcoin's Sharpe is about 2.4 times gold's" |
| alloc | "Chance of 30% a year: 0" | "none in 4,000 draws of my model" |

**Records.** Plans and amendments were committed before the results they govern, as far as commit times show. Picks after looking are labelled. `decide/out/validity.json` is an old run (trades of 57 days) that contradicts the report; rerunning the script gives the report's numbers. On old non-coin markets 19 of 25 exits lay below break-even, on new ones 2 of 25: the report should show this fade. alloc's ledger differs from its report by .1 in three lines. Do not add adapt's guard gain to intel's, nor the lock-out repair to any income: each is one item.

**My own faults, mended:** the first planted learner test forced winners to lose; my guard first took a missing venue for a disagreement. **Limits:** the 64 worlds were a search, proving that such a world can exist, not that ours is one. The 607 markets were already used by two teams. Deribit is a futures price. Code `code/`, numbers `out/`, experiments `LEDGER.csv`.
