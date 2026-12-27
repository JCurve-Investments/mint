# Final audit of REFINE-1 (25 December 2026)
Simulated, never traded; data to 30 June 2025. I took no part in the round. I had the coordinator's summary of AP's brief, not its text. safe2/ is left out (unfinished).

**Verdict.** The round's numbers can be trusted as records of what was computed; I found no wrong figure in the final table. It makes MINT cheaper and safer against a failing company. It does not make MINT smarter. No new trading skill was confirmed, and 30% a year with a fall under 1% stays out of reach. Quote 14% a year for MINT as planned, about 14.5% refined, with a typical worst fall of 19 to 22%. Several earlier reports still carry figures their reviewers corrected, so quote only from `out/quote.json`.

## 1. Coverage (27 items: 19 in depth, 8 partly, none missing; `out/coverage.csv`)
| Partly covered | What is missing |
|---|---|
| Compounding | No rule for taking profits out was tested. Cost in the past computed here |
| Missed chances | Only waiting, buying again and selling at a 4% loss |
| Twelve kinds of loss | Eight measured inside the falls; liquidity only through delay and order-book depth |
| Adaptive allocation | Moving weights on two assets since 2020; the rest was left to Round III |
| Six value measures for news, volatility, charts | All six for only 7 of 41 pairs, the net effect for 37; 4 pairs untested |
| Independent review | Planning simulator, ablation, tax on every win and CORE's level have one author only |
| Shared registry | Out of date: seven rows still "active" or "planned"; safe, final and audit missing |
| Survivors | Named in the reports, not corrected |

## 2. Checks
- **Twenty numbers drawn at random:** 20 agree, 6 of them recomputed, the rest traced to saved files or to a stated assumption (`out/twenty_numbers.csv`).
- **Candidates:** growth, fall, Sharpe, Sortino, swing, all years, worst day and month, and tax on the net gain: 144 cells, none off by more than .005. Planning and tax columns are consistent with each other. Planned returns lie .2 to .4 under a simple sum of their parts (review B's simulator does the same). Not rebuilt: gross return, falls inside the day, tax on every win, and company losses, which are typed-in constants.
- **Low funding rule, own program:** all 12 assumed paths agree. Bitcoin -.092 (.074), coins 31 to 60 +6.49 (1.88), 27 of 30 better. The full-ledger -.16 was not rebuilt.
- **Dates:** 344 files, no data after 30 June 2025. **Edits:** none outside research/refine, in the net change or in any commit.
- **Order:** every team's plan was committed before its results, except review A, whose plan and first numbers share one commit.

## 3. Multiple testing (`out/tests_holm.csv`)
REFINE-1 logged 1,654 lines; 527 are tests on real markets and 129 were registered. With Rounds I to III there are 218 registered tests, 616 in all.
- **Standing within REFINE-1 (129):** four warnings (price far above its average, high funding, large size, old trends) raise the chance of a fall. None makes selling right, so they earn nothing.
- **Just missing:** the low funding rule on unused coins (.056, two-sided) and the coins' range for crash money (.062).
- **Standing over the programme (218):** 20. Sixteen come from Rounds II and III (event bids, thin pairs, wrapped coins, the fund gap, crash orders, sharing money inside a family, option prices as a risk forecast); four are the warnings above. The rounds report event bids as closed to AP by law and all fills as unproven.
- **Nothing that changes MINT's entries, exits, sizes or settings stands.** Cost savings are arithmetic and need no test.
- Counted from the ledgers; nine reserve forms without a p value count as failures. Older ideas and Round III's shared book are left out.

## 4. Gaps filled now (description; the labels need hindsight)
| Refined, points a year above T-bills | Bull quarters (45% of days) | Sideways (46%) | Bear (9%) | All |
|---|---|---|---|---|
| MINT | +25.2 | -1.0 | -2.2 | 22.0 |
| GROWTH | +21.2 | +.2 | -1.7 | 19.7 |
| CORE | +14.1 | +.1 | -.9 | 13.2 |

- **Source (MINT, T-bills included, 24.6):** Bitcoin trend 19.1, gold 5.4, cheaper form 1.3, idle gold money .4, funding .1, trading costs -1.7. GROWTH and CORE also earn .8 from crash orders, of which .5 is above T-bills.
- **Trade length:** MINT's 58 Bitcoin trades over 30 days earned 25.3 a year after costs; the 239 shorter ones lost 7.2. GROWTH (+20.8, -5.1) and CORE (+13.7, -3.8) show the same.
- **Links:** Bitcoin trend and gold trend .09 (.04) on all days, .08 (.05) inside MINT's falls, -.05 (.03) in bear quarters. The parts do not move together more in bad times, but only two quarters were bear quarters. Bitcoin makes 81 to 84% of the loss on the worst twentieth of days in all three.
- **Compounding:** sweeping each year's gains into T-bills would have cut MINT from 26.6 to 20.1% a year.
- **Frontier:** Sharpe, shortfall and worst month added (`out/frontier_measures.csv`).

## 5. Which figure to quote (all 27 in `out/quote.json`)
| Subject | Quote | Not |
|---|---|---|
| MINT past, original / refined | 25.0% with a fall of 12.5 / 26.6% with 11.9 | 25.1 to 26.8 with 11.0 to 11.2 (gold future) |
| Saving | past +1.2; plan on +.4 to +.5 | "about 15%" or 15.4 (cost, safe, alloc) |
| Planned fall, 5.5 / 10 years | 19 / 22 | 26 (falls), 18 / 21 (alloc) |
| Planned return at a fall of 1, 5, 10% | 3.9, 7.4, 11.0 | 4.3, 7.7, 10.6 (alloc) |
| One company fails, refined | about 21; 30 to 40 with a shared cause | 16 to 17 (safe) |
| Forced closings, safe form | none only with coins of .24 or an unwritten step | "none" (safe) |
| Lock-out | .95% of trend time; do not repair the 200-day version | 3.9%; "write it into any future version" (decide) |

**Before anything is frozen:** mark the corrected figures in decide/, falls/, alloc/ and safe/; put review C's seven changes into the specification; have a third person rebuild the planning simulator, because every planned figure rests on it.
