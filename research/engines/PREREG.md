# ENGINES-1: two separate engines, the whole range of market conditions (30 December 2026)
Written before any result of this study. Brief: AP, 30 Dec 2026, 07:01 UTC. Paper only. Nothing dated 1 July 2025 or later is read. No paper test is touched.

## Questions
Q1. Which market conditions exist, which were ever seen, and how likely is a condition nobody has seen?
Q2. For each condition: which simple specialist earns, who pays for it, and what does it cost when the condition is misread?
Q3. How much would perfect knowledge of the condition add to the present engine (upper bound), and how much of that can (a) a realistic selector and (b) a fixed mix that predicts nothing capture?
Q4. Does any Bitcoin engine or any gold engine beat the matching half of fused MINT (E1) at equal risk in hidden markets and then on real prices?
Q5. Do the best two engines together beat fused MINT?

## What is new and what is not
New: the condition map with a measured chance of unseen conditions; generated combinations instead of a hand list; specialists against conditions; the oracle / selector / fixed mix comparison; learning the selector in many made-up markets and on 40 other real markets, never on Bitcoin or gold.
Not repeated: news, macro, order flow, option, chart and event signals, exits, meta-labels, funding timing (closed in earlier studies; quoted from there).
Known beforehand (must not be sold as new): shorts lost on unseen data (REV-1); dips in an up-trend were a lead (Holm .22) and have their own paper test; a yearly choosing engine gave +.4 (1.6); funding pair as profit rejected; crash orders +.5 a year planned.

## Parts
- cond.py: seven measurable dimensions of a window (direction, volatility level, path, jumps, change of volatility, speeding up or slowing, start near a high or deep below). Frequencies from Bitcoin, gold and 420 other markets; share of never-seen conditions by the Good-Turing estimate.
- worlds.py: 12 dimensions for Bitcoin, 11 for gold, levels as in AP's table, drawn on log scales. Recipes from a covering design: every PAIR of levels must occur, most triples; share covered is reported. Two noise sources (real blocks; own swing-and-tail model).
- spec.py: specialists with fixed textbook settings, all sized the same way (40% a year for Bitcoin, 12% for gold, cap 85%, change only beyond .2), T-bills on what is idle, costs, delays, outages, failure of the exchange. Settings are not tuned; one setting each, averaged over nearby lengths.
- Banks: train (seeds 1), development (seeds 2), hidden exam built by another person who sees only the interface, hostile markets built by a third person.

## Measures
Return a year at the same typical (median) fall as a smaller E1 of that asset, main measure; also at equal swing. Errors between worlds. Two weightings of the worlds: equal, and by how often their realised conditions occurred in real markets.
Knowledge value: oracle (knows the hidden phase of the generator, not the noise) minus E1; captured share = (selector - E1)/(oracle - E1).

## Pass marks
- An engine goes to the exam only if it beats a smaller E1 by two errors in development under BOTH weightings.
- It passes the exam only with a gain above two errors there (Holm over the forms entered, per asset), not worse than -.5 a year in the hostile markets, and no loss at equal swing on the real past beyond one error.
- Even then: "promising", a paper challenger; planned returns do not rise.
- A selector must also beat the fixed mix; a fixed mix must beat E1 made smaller.

## Read of cycle 1 (development, before the exam is opened)
- Conditions: 972 cells. Direction of a quarter says nothing about the next in 51,396 real quarters (17/50/33, 17/51/32, 17/52/31 for down/sideways/up); swing does (62% of calm quarters stay calm; 38% of wild ones stay wild).
- Made-up markets: knowing the hidden direction is worth +36 (Bitcoin) and +12 (gold) log points a year; 5 days late +20/+6, 20 days late +8/+3.5, 60 days late +3.6/+2.2.
- Selector learned on made-up markets: Bitcoin +8.6 (1.0)/+11.3 (1.5), gold +1.7 (.5)/-.5 (.1) in development. On 49 other real markets it has no skill: link .01 to .03, before costs -.6 (.4) to +.6 (.5), after costs -2 to -5.5. The made-up markets hold phases that can be learned; real markets do not show them.
- Fixed additions of a quarter to E1: nothing passes both weightings. "hold" helps only where markets drift up.
## Cycle 2, written before running
Causes to remove: cost of moving, too many weak specialists, learning only from made-up phases. Forms: S2 six cheap specialists (cash, E1, hold, slow, short, dips), moves only when the predicted gain exceeds 5 points a year (sticky), learned on (a) made-up, (b) half of 421 real markets before 2013, (c) both; S3 no model: money follows the last year's best (softly). Test: the other half of the real markets after 2013, and bank 2. A form that is not above zero on the real half after costs is not "refined" further.

## Read of cycle 2 and freeze (exam still sealed)
- S2/S3 on 209 real markets never used for learning, after 2013: learned on made-up markets -.3 to -1.7 a year per 10% swing (shares) and -.3 to +.2 (futures); learned on real markets +.4 to +2.0, but plain holding gives +1.3 to +1.8 there: it learned "hold", not "choose". Following last year's best: 0.
- What is knowable (skill 0 to 1): coming quarter's swing level .17; direction .02; path .01; jumps .02.
- By the written rule (two errors in development under both weightings) only the Bitcoin selector learned on made-up markets qualifies, although it already failed on other real markets. It is entered so that the rule is kept, in two strengths: **BS1** (t=.03), **BS2** (t=.1). Holm over two.
- **Gold: no form qualifies.** Not entered; shown as description only: half E1 half hold (H50), gold selector (S), E1/slow/breakout thirds (T3). Same descriptions for Bitcoin, plus E1 with a quarter hold (H25).
- Exam: /home/user/exam6, 150 histories a family, hard and ordinary families reported apart; main measure = gain at the same typical fall against a smaller E1, families as units, hard families decide; plus no loss in ordinary ones. Then hostile markets and real prices, once.

## Read of the exam, repair and review (30 Dec 2026)
- First look (sealed): Bitcoin S1 hard +3.45 (1.98), ordinary -11.3 (4.0); S2 +4.86 (1.01), -2.9 (1.9). Gold: nothing entered.
- FAULT found by the reviewer: the selector's funding feature was the same day's. Repaired in runw.py and matrix.py; selector learned again. Rerun on fresh histories 200-349 of the same families (bank already open: a correction, not a sealed exam): S1 -.24 (1.79)/-17.97 (4.92); S2 +2.05 (.88)/-8.08 (2.72). Real Bitcoin at equal swing: S2 -7.8 (3.4) since 2015, -10.4 (4.3) since 2020; S1 -11.7 (5.1), -15.8 (7.1). FAILED.
- Development after the repair (arch_btc2.txt): selector t=.03 +8.0 (1.0) equal, +11.2 (1.5) realistic. Oracle rows unchanged. Hidden direction read: Bitcoin .18, gold .09.
- Wording corrected after the review: the oracle is NOT an upper bound; "no mix we tried", not "no mix"; the unseen share counts boxes, not danger.
- Gold averages 50/200 are calendar days (35/138 sessions), a lucky setting: 7.6 a year since 2015 against 6.3 for the middle neighbour. Plan with about 6.
- Verdict: nothing adopted. The two halves of E1 stay the strongest engines. exam6 is spent.
