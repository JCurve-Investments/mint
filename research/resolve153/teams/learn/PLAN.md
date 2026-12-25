# RESOLVE-153 learn: plan for 25 ideas (24 Dec 2026, written before any outcome below was computed)
Paper research, nothing dated 1 July 2025 or later. Seen before writing: all Project 226 numbers for these ideas, and coverage (names, dates) of the files below. No price below was compared with a clue.
## The question we can answer
Most ideas say "learning beats its frozen or simpler copy" or "this score picks better trades". Both are comparisons of two versions on the same days, so the noise of the market mostly cancels. They are run on hundreds of markets that no learner here has seen.
## Data
- **Practice (used before):** 421 markets of the old technical study, macro series from the same file. Pooled learners learn only here.
- **Reserve 1, NEW:** 388 markets bought today for this purpose, never in any study: 355 large shares of 15 foreign groups, and 33 gold and silver miners ("gold-like"). Silver, platinum and palladium futures sit beside the miners but were used before and are reported apart. Weakness: today's surviving large shares, which flatters buying in both versions alike.
- **Reserve 2, new for the question only:** 542 Binance coins without Bitcoin, dead ones included, traded only while the 30-day median turnover is above 5 million dollars. Used before for coin studies and to train REV1-SIZE, never for the other learners. This is the "Bitcoin-like" group.
- **Reserve 3:** 20 futures outside V2-SIGNALS' list (PL PA HE GF OJ ZO ZR ZM ZL RB YM RTY 6C 6S 6N 6M ZF ZT NKD KE). An earlier study (EDGE-1) fitted a model on them, so "partly used".
- The reserve is opened once per frozen rule. No setting is chosen on it. A bug found after opening is fixed and listed under Amendments.
## One machine for all
- Decision each Wednesday after the close, filled at Thursday's close, held to the next Thursday. 12 public clues: m1 m3 m12 (trend), w1 (last week), volchg (10 against 60 day swings), hi (distance from the year's high), calm (swings against their own usual), volume, dollar 3 months, fear index, US shares 3 months, US short rate 3 months. Outcome: next week over own volatility, cut at 3, past average removed.
- **Pooled learners** (learn on practice markets only, 5 independent markets a week, penalty 300): frozen at end 2004; monthly; forgetting (half-life 36 months, yearly refit); judged 2005 to June 2025. **Own-market learners** (each reserve market on its own past; penalty 60 weeks): frozen after 8 years (coins 2 years), monthly, daily style (recursive least squares, memory .99 a week), regime (calm or stormy, pulled to the common weights); judged after the freeze date.
- **Book** (= T1): score against its own last two years, equal risk per market, weekly, costs a side .05% shares, .15% coins, .04% futures. Two books are compared by their reward for risk. Error: 13-week blocks redrawn for all markets together. Points for MINT = 2.8 x the difference (a book at 20% of MINT's 14 points of risk); this is a translation, not a measurement on MINT.
- **Forecast link:** rank link inside each market, same blocks.
- **Own history:** the idea on Bitcoin and gold. If Project 226 already ran it as a separate book (T1) its saved account is reused. Sizing and replacement ideas are rebuilt as T1: weekly book of the score, or of "idea's holding minus the plain rule's holding". Gold is counted in sessions, so a Friday clue is filled on Monday.
- **Three failure checks for all learners:** best possible linear learner fitted on the exam itself (ceiling); link in training against exam; the same learner on shuffled outcomes; T1 against T2 against T3.
## One line per idea
Primary = first comparison named; all primaries are one-sided and corrected together (Holm) as this team's confirmatory family. "4c" = rule 4(c) may answer, "4b" = equivalence may answer.
| Idea | Who should lose the money, and primary test on the reserve | MINT's own use | Rule |
|---|---|---|---|
| CLONES-FOUR | Late breakout buyers. Four ridge clones (patterns, false breaks, trend facts, all) trained on 55-day breakouts of practice markets to end 2004; reserve 1 breakouts 2005 on; trend-facts clone, better half minus all breakouts of the SAME direction, 2 weeks. Others with Holm | saved book | 4c |
| Q7-EXPERTS | Slow trend buyers. Fixed-share weights over 12 speeds, own market, long or flat, minus the single 250-day speed (reserve 1); second: minus equal vote | saved book | 4c |
| DIR-H6 | Coin traders slow to react. The original formula (trend, volume, funding, shares minus fear) with its sit-out rule on coins, next day, book alone above 0 | saved book | 4b |
| DIR-H10 | Haven buyers arriving late. Original formula on 33 miners, next day; own link against the link costs require | saved book | 4b |
| V2-SIGNALS | Hedgers paying speculators. The six votes on reserve 3 with CFTC positions; the four price votes on reserve 1; against plain trend votes | saved book | 4c |
| FULLMODEL-GOLD | Trend trades sized (.5 to 1.5) by the frozen pooled score, 50/200 trend, reserve 1, minus the same trades at equal size | T1 | 4c |
| FULLMODEL-BTC | Same on coins with the 30-day trend | T1 | 4c |
| GOLD-LEARN | Pooled monthly minus pooled frozen, 33 miners (all reserve 1 second) | T1 | 4c |
| ENGINE | Eight simple books in each of 15 country groups; yearly weights from past reward for risk minus equal parts | saved book | 4c |
| HYB1-REGIME | Own-market regime refit minus the same model without regimes (frozen second) | T1 | 4c |
| HYB1-INTONLY | Macro clues only, own-market monthly, held long or flat, minus the 50/200 trend rule | T1 | 4c, 4a |
| TRANSFER-BTC | Pooled frozen model on coins, book alone above 0 | saved book | 4b |
| TRANSFER-ADAPT | Pooled forgetting minus pooled frozen, reserve 1 | saved book | 4c |
| C5-DIPS | Forced sellers. Original dip model trained on practice shares to end 2004; better half minus all dips, reserve 1 | saved book | 4c |
| MI1-A-GOLD | Pooled success chance and past pay-offs; trend trades (50/200) kept minus all trades, reserve 1 | original | 4c |
| MI1-E-OTHERS | Expert weights over five rules minus the 30-day rule, coins (reserve 1 second) | T1 overlay | 4c |
| MI1-E-DIST | Whole-distribution holding minus the plain rule: 40 longest coins and 33 miners | T1 overlay | 4c |
| PLANNER-BTC | Planner minus the 30-day rule: 40 longest coins | T1 overlay | 4c |
| S6-H8 | 100 most similar past weeks from a library of 30,000 practice weeks, book above 0, reserve 1 | T1 | 4b |
| V2-LEARN | Own-market monthly minus own-market frozen, reserve 1 | T1 | 4c |
| U3-LEARN | Success chance refitted quarterly minus frozen at 2004, sizing trend trades, reserve 1 | T1 | 4c |
| TM-RLS | Own-market recursive learner minus own-market frozen, reserve 1 | saved book | 4c |
| U-MIND | Pooled monthly judge minus equal fixed-sign votes of the same 12 clues, reserve 1 | T1 | 4c |
| S2-CLUES | 22 clues, alone and times the direction of the latest shock (44 tests, two-sided) on practice markets to June 2025, highest-of-all correction (blocks) at 5%. Survivors, sign frozen, one-sided with Holm on reserve 1 and coins; then money | T1 of survivors | 4b |
| REV1-SIZE | Ridge on the old study's 59,381 trades (all closed before each January), 30-day trend trades of reserve 1: best minus worst third of scores (that lead was found after looking; here it is frozen) and sized minus equal | T3 | 4c |
Small boosted trees (yearly, 60 rounds, 4 leaves, random_state 0) are run beside the pooled ridge as a check, not as an idea.
## Shadow Clones
Seeds 8,100,001 up. 20 linked made-up markets (common factor, changing volatility, crashes), 12 clues, one real or none, three false early signals, stretches with no signal. The same learner code as above. Output per learner: gain over its frozen or no-learning copy at link 0, .01, .02, .03, .05, .08, .12, and the link at which the design starts to pay and is seen 80% of the time.
## Amendments
1. **Practice panel** has 414 of 421 markets (gold itself and pure index quotes left out); three energy futures keep small contract jumps. Written after the first run.
2. **Follow-up test, registered after looking at reserve 1 and before its data were bought.** Seen: the pooled learners know almost nothing about the direction of a market in time (link .02, no money), but they rank shares inside a country (link .030, error .004), gross reward for risk 1.45, net .43 (.24), and nothing left at doubled costs because the book turns over every week. New question for U-MIND ("one judge over all inputs"): the judge used to RANK. **Frozen rule RANK-1:** pooled monthly ridge learned on the practice markets only, score against the average of the same country that week, position = mean of the last 4 weekly ranks, long and short, equal risk per share, .05% a side (.10% as doubled cost, .20% shown because foreign shares cost more). **New data, reserve 4:** about 300 further shares of the same and other countries that are not in any file here. One primary test: net reward for risk above 0, one-sided. The same rule on reserve 1 is reported as "after looking". Known weakness: today's surviving shares flatter buying losers; checked by removing the worst-ranked tenth of long positions after falls of more than 30% and by charging one failure (-70%) for 1% of names a year on the side that holds the losers.
3. **S2-CLUES** has 46 tests (23 clues, each alone and times the shock), not 44. Bitcoin and gold's own T1 use its strongest survivor.
4. **REV1-SIZE, registered before running.** Seen: the frozen rule passes on reserve 1 (.054, error .017) and reserve 4 (.057, .019), but two thirds of it is WHEN trades start (US shares weak over 90 days), which all markets share, in the same years 2005 to 2025 in which the lead was found. New markets in seen years are not enough. Decisive test: weights fitted on the old pool's trades of 2005 to 2025 only, frozen, on trades of reserve 1 and 4 shares that began before October 2004, years in which this rule was never judged. Primary: best minus worst third above 0, one-sided. Second: inside months only.
5. **Trend-day scores and the success chance as separate books on the reserve** (T1) are added, because T1 is their use on Bitcoin and gold.
6. **Rule 4c** is read on the primary comparison as planned; the comparison on Bitcoin and gold must not contradict it by 2 errors, and the pooled number with the extra .15 spread is shown beside it.

## Amendment 7 (written after the outcomes; a record, not a registration)
- The comparisons were repeated on reserve set 4 as a check. This removed a class 4 that Q7-EXPERTS would otherwise have had.
- The pooled result with between-market spread is shown beside rule 4(c).
- Project 226's saved accounts for C5-DIPS and ENGINE were rescaled to 20% of MINT's risk, matching its own corrected numbers.
- Futures prices and CFTC positions were fetched again because the old copies were missing.
- The separate-book and ranking checks that were not registered are labelled as looked-at in the entries.
