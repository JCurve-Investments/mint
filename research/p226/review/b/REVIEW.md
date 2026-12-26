# Review b: statistics, simulation, verdicts, combined test (24 Dec 2026)
Own code: r1 to r9 in this folder. Lab functions were called only where they are the thing under test.

| Claim | Their number | Mine | Result | Why |
|---|---|---|---|---|
| Zones follow PREREG + amendments | 0/3/30/15/121/2/55 | gains match on all 216 non-inside entries with a saved series (within .04) | holds | 7 inside entries use stored ablations or overrides, not recomputed (series exist for 6) |
| Error sizes | 91-day blocks | median ratio 30-day 1.01, 182-day .96, Newey-West 1.00 | holds | all entries, not only 15 |
| False alarms on zero-gain changes | 5% | 6.2% (1,200 trials); wrong "all below 0" 5.5% | holds | slightly generous |
| Holm / FDR on money | CARRY-K1K4, SPLIT1 | same | holds | 190 forecast p-values were never corrected |
| Shrinkage prior | mean -.65, spread .75 | t prior -.90 / 1.15; normal -1.15 / 1.45 | wrong | fitted with t tails, applied as normal; up to 6.6 points off |
| Lab: useless / .07 / .15 clue, Bitcoin size | -1.4 / +1.3 / +4.0 | -1.4 / +1.3 / +4.1 (wild); -3.8 / -0.5 / +3.1 (real blocks) | corrected | arithmetic right, but the exam maker is not like the real market |
| Lab leakage | none | none: gain negative at zero strength in 12 of 12 set-ups | holds | |
| Planted link .15 | .15 | ordinary .125, rank .16 | holds roughly | clipped fat tails |
| `found` | 5% nominal | 0 to 3% at zero strength | holds, conservative | a useless clue loses money, so this is not a 5% test |
| Honest engine | -0.19 | -0.19, same picks all 7 years; causal sizes -0.21 to -0.53 | holds | full-history `added_risk` is a small lookahead that did not help |
| Hindsight +9.1 against luck +7.9 | share as good 25% | same rule for both: +8.9 (47 picks) against +8.0 (60 to 67 picks); luck held to 30 picks drawn at random from its winners +5.9, 5% as good | corrected | the two sides do not pick the same way |
| Double counting | link .005 | 1 pair above .4 (SCALE2/SCALE3); without it +9.2 | holds | |

**Lab realism.** Yearly risk: Bitcoin 82% wild, 75% blocks, 70% real; gold 18, 14, 15. Bitcoin growth 22% wild against 69% real. MINT's rule has a Sharpe ratio of .74 wild, 1.62 blocks, 1.71 real. The wild maker is separate code and no real day is reused, but it is a much poorer market for MINT, which flatters size and filter. On real MINT days a useless size clue costs 3.5 points on Bitcoin and 0.9 on gold, not "about 2".

**Rule 7 on useless and weak clues** (real MINT, planted): rejects 24 to 43% of useless clues, 2 to 7% at link .05, 0% at .10. Fair as a rule; the problem is what was tested.

## Changes that must be made
1. **Move 24 of the 55 rejections to 5 Inconclusive (31 stay).**
   - Keyword-only stand-in, MINT's AI and order-book votes missing: LIVE-A, LIVE-B, LIVE-D, FOLLOW-0, FOLLOW-R2, FOLLOW-R3, FOLLOW-R4, GATES, NEWS-FADE71. Say "the keyword-only version loses".
   - The idea's own comparison is not wholly negative: U3-LEARN (learning against frozen +.33, error 2.55), VO-EWMA (against the slow gate +1.09, 1.34), TM-RLS (-2.33, top +.25), U-MIND (-5.73, 3.72; inputs also a stand-in).
   - Bookkeeping or a part MINT already uses: TM-CARRY, CARRY-K8, CARRY-K2 (+.03, error .29, on funding as paid).
   - Assumed cost decides: MI1-D4 (alone it earns +1.1% a year at half the assumed cost). Only 133 days: OPT-DIR. Formula cost only: GBTC-MOOD (p .53). Stand-in with a link of zero: S6-H1 (p .55).
   - A different test: WARNING-GOLD (one clue for "all clues"), Q5-FROG (surviving large shares), COIN-DIPS (Bitcoin hedged out), S6-H8 (the size half works, link .066).
2. **Zone 4, take out 7:** CLONES-FOUR (its own text: no skill beyond up against down), BRK-WKND (.034, error .049, since 2017; 30 coins opposite), FG-DISP (new years .045, error .039), C5-DIPS (picked half did worse), MATCHED-YEARTREND (new shares p .13), REV2-FEAT (thirds .043/.029/.046, no order; costs 5.9 points), VV-FULL (FDR .12). Eight stay. MAG-GVZ and VV-GVZ are one finding.
3. **Zone 2:** FUNDING-PARK to 3: +.76 exists only under the 35.4% funding cut; on funding paid -.09 (.16). HYBD-CRASH to 3: lower end +.006, and -.02 with 30-day blocks, -.005 by Newey-West. SPLIT1 is already inside, so no new idea is in zone 2.
4. **Zone 3:** GOLD-MA (+.01) and S2-V1 are inside MINT: show 0 extra. S2-V1 has no doubled-cost figure, which zone 3 requires.
5. Replace all shrunken values and chances with shrunk_replacement.csv, or do not quote them. FUNDING-PARK .59 to .68, MI1-D1 .24 to .75.
6. Show lab gains for size and filter from both makers. A moderate Bitcoin clue is worth about -0.5 to +1.3 (size) and -1.2 to +0.7 (filter). Direction is stable (+1.1 to +1.3).
7. Hindsight: print +8.9 against luck +8.0 under one rule. Do not use +9.1 as evidence.
8. Rewrite the text of the 19 size-cut entries, which still quotes the first number (ANT-GAP: text -8.74, table +.88; its "1133 years" is also from the old error. The team's own sensible size gives +.5, error .5).

**Zone counts after 1 to 3:** 0 / 1 / 32 / 8 / 152 / 2 / 31.

## Fields
Nothing is empty. `evidence_needed` is one of about ten templates with the entry's own numbers in at least 171 entries. Shared wording in `fix` (11 news entries) and `why_unresolved` (FOLLOW-0, R2, R3, R5; NEWS-AI/RULES/LIB/DIR; LIVE-A/B/D). Too thin in `missing`: FULLMODEL-GOLD, SCALE1-PROOF, SCALE1-TIME, WAIT-BTC, SLOW-DRIFT, BEHIND-HALF, RISK-SPLIT, SWITCH, Q2-JUMP, Q6-HIGH, SHARES-BTC, TRANSFER-ADAPT, TREES-MONTHLY, U3-LEARN. In `fix`: DIR-H8, DIR-H10, S2-ABSTAIN.

## Judgement calls and fragile points
The moves in 1 and 2 are my reading of each entry's text, not a script. BIGWIN-HOME, GOLD-SILVER, LIRA-PREMIUM and V2-D3 stay rejected but their upper ends are within .2 of 0.

## Not checked
Team code for the news replay, options and CFTC links (read from the entries only). Whether the AI vote would change the news results. VO-1DAY's one-day option price: the 30-day index I had gives nothing for the next day (-.001, .021), +.035 (.014) for five days. On gold the option index helps in my own model (+.043, .016), fading to +.005 since 2023. The second placebo was rerun with 120 draws, not 200.
