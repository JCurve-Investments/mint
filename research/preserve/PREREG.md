# Plan, written before any result of this study (time in the commit)
Ruler: points a year of the whole account; errors between worlds, not between histories. Rivals, always both: (a) the whole version made smaller, (b) only the Bitcoin half made smaller. Real history before July 2025 is used up: it can refuse a rule, it can't prove one.
## A. Protective refinements (versions 2, 3, 4, 6)
Known: the smaller start (F1: size x min(30-day move / one usual 30-day swing, 1)) lowers falls and return.
| Id | Refinement | Why it could win back return |
|---|---|---|
| A1 | F1 with the yearly target raised from .40 to .47 (.40/.85, the mean saving of Bitcoin holding in training) | the freed risk is put back where the rise is proven |
| A2 | half dose: size x (1 + F1)/2 | cost of doubt may grow faster than its worth |
| A3 | no stacking: size x min(F1, brake x 200-day factor) instead of the product | three cuts answer one fact |
| A4 | A1 with A3 | they answer different losses |
Question first for CORE: is 16.5/5.7 to 16.9/4.5 real? Every start month from October 2015 to January 2022, to the end of June 2025; against (a) and (b); 91-day blocks.
Pass as "promising risk improvement": at the same typical fall it earns at least as much as the better rival, in training, hidden bank and on the past since 2015 (not worse than one error), and the past fall is lower. Pass as "promising profitability improvement": beats the better rival by two errors between worlds in the hidden bank and isn't below zero on the past from either start.
## B. Crash from a calm market
Forensics in the reviewer's market cap_and_gap (playground/review_a/attack.py), 200 histories: remove one cause at a time and all orders of removal (Shapley shares) for: size above its long-run level in calm markets, gold falling too, crash-order losses, bad hours and wide costs, orders one step late; also the share of Bitcoin's loss that falls before the next possible order.
| Id | Refinement of an existing part | Cause |
|---|---|---|
| B1 | size by the larger of the 20-day and the 365-day swing | calm markets inflate size |
| B2 | cap .85 to .60 for Bitcoin (existing cap, only binds in calm markets) | same, blunter |
| B3 | crash dollars halved while the Bitcoin holding is over half (the academy's C1, refused there on profit, read here as insurance) | three losses on one day |
| B4 | crash dollars .05 always | the plain rival of B3 |
| B5 | B1 with B3 | |
| B6 | gold and Bitcoin share one limit: together at most .60 of the account, both cut in proportion | both at full size |
Judged by exchange rate: points of ordinary return given up for each point less of typical fall in the crash markets, against smaller size giving the same crash fall. Pass: cheaper than the better rival by two errors in the hidden bank, and cost on the past since 2015 not above the rival's by more than one error.
## C. Learner, D. Reopening fault
Own plans in learn2/ and repair/.
## E. Hidden bank
Built by a specialist outside this folder (/home/user/exam2), sealed, opened once after the freeze. At most three candidates of A and three of B enter.
## F. Classification
Seven classes of the brief. Standards per kind of improvement are written in STANDARDS.md before the hidden bank is opened, then checked by a reviewer.
Stop: no second settings for a failed rule; at most two cycles, each with a new cause.

## Read of training, past and forensics, and freeze (before the hidden bank was opened)
Training 26 markets x 60, past since 2015 and 2020, 76 start months. A1 loses on the past from 2015 (-1.6 (2.0)) and in most start months: out. A3 (no stacking) keeps 84 to 93% of great winners, F1 79 to 87%. A2 is best on CORE's past (+.9 (.9), +1.4 (.8), smaller fall). B1, B2 and B6 lose or tie on the past and in training against smaller size: out. B3 costs .03 to .11 a year on the past, B4 .15 to .35.
Forensics: the market has 3.9 crashes of 43% (two days) in three years. One crash costs version 6 13.5% of the account on average, 25.5% at worst; the 34% is several in a row. Shapley shares of the typical fall of 34.1 (12.1 with every cause gone): crash orders 7.4, size above its long-run level 4.5, gold 4.1, late and dear orders 3.5, no exit inside the fall 2.6. The crash-order loss (30% of their dollars) is assumed; the worst real day was .3%.
**Into the hidden bank, 200 histories a world, one look: A2, A3, A4, B3, B4, B5; F1 as reference.** Marks as in STANDARDS.md. Main question named now: CORE with A2 (risk), full trend with A3 (risk), full trend and CORE with B3 (insurance). Everything else is description. Expected: A2 and A3 tie with the rivals (within .3), B3 passes only if crash orders lose.

The commit that holds this freeze was made while the hidden bank was running and before any of its results was read (a first commit command failed).
