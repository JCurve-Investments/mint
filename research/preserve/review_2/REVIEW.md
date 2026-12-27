# Review 2: engine repair and learner P1-D (27 December 2026)
Independent; I developed neither. Own scripts in `code/` (scratch in /tmp/rv2), own seeds 61000 to 64250. Paper programs were read from `git archive`. Nothing after June 2025 used. Errors in brackets.

## Answer
- **Repair: right, keep it. "Confirmed software repair", once one thing is mended:** the changed engine breaks `research/engineer/lab/lab.py`, which no longer starts. It ends the loop and changes nothing without a closing. It does not make a jump safe.
- **"Leave the frozen paper tests as they are": sound**, but the report's reasons are one-sided and one danger is missing (faults 2 and 3).
- **P1-D: "promising learning improvement", no more.** Abilities, harm and replay hold on my seeds. No money may be counted.
- **"Real lessons are too small to pay" is not shown for Bitcoin.** The .15 and the .6 come almost wholly from gold. Say "too small to see".

## A. Repair
| Claim | My figure | Verdict |
|---|---|---|
| Loop existed before | commit before the repair: up to 982 closings on one of 1,500 random jump paths, 24 in a day | right |
| Loop is gone | none of 135 closed paths closes twice with a 24-hour transfer. Over all delays (6 to 197 h) 8 of 621 close 2 to 5 times | right; "at most one closing" holds only for their flat paths |
| No change without a closing | 17 real or plain runs, 300 random-walk paths (also with exchange failure, frozen transfers), 879 jump paths: identical. Switch off = old engine | right |
| Trigger 2.49 from a fresh balance | 2.488 in all five paper accounts tried, 2.483 in the engine. After a slow rise the total is still 2.49 | right |
| 1.72 at the edge | **1.722** by running the real class. With the coins also at their upper edge (41.25%) **1.60**, and with the net zone used up **1.55** | right, but not the lowest level |
| FWD-REFINED reopens every 6 hours without cash, up to 19 times | yes; **20** (closing Thursday 14 January, 16:00 hour, before a long weekend). Their scan took every fifth hour | right, off by one |
| early.py the same at twice the size; GROWTH and full trend wait | early.py 20 times, same trigger; GROWTH 0 of 432 starting hours, full trend 0 in one jump | right |
| Account below zero trades on | engine: yes. One-market refined MINT: 28 days below zero, 156 orders | right |
| Closing fee missing in "cost" | loss 1.40%, cost column .41% | right |
| Largest rise on real prices | 1.28 in an hour, 1.66 in five days | right |
| Nothing recorded so far | 0 closings, lowest cover 60% | right |

**Is leaving them alone sound?** Yes. The rule is written in RULES.md, a change breaks the file marks of three programs, and a rise of 2.5 times in days has never occurred. My average end values:

| Jump to 2.55 times, then | FWD-REFINED, reopens | GROWTH, waits (size .9) | One-market MINT | One-market GROWTH |
|---|---|---|---|---|
| flat | 1.00 | 1.00 | .99 | .99 |
| hourly swing 1% | .99 | 1.00 | .97 | 1.00 |
| back after 20 hours | **.90** | .52 | .79 | **-.08** |
| half back | .95 | .76 | .89 | .46 |
| doubles again | 1.15 | **1.78** | 1.30 | **2.74** |

So neither rule is better in general: reopening limits the bet, waiting is an open bet on a further rise. That is the reason to leave it, not that today's rule wins.

## B. Learner P1-D
| Claim | My figure | Verdict |
|---|---|---|
| Limit off = P1 | 272 series equal to the last digit; file hash matches | right |
| No look-ahead | 120 tests with all later rows wrecked: 0 earlier sizes moved | right |
| Weak lesson in use after 10 years, today / P1 / P1-D | A 41 / 64 / **69%**, B 43 / 76 / **76%** | right |
| Months to notice a reversal | A 47 / 5 / **5**, B 40 / 5 / **6** | right |
| False proof, no lesson | A 4.5 / .7 / **.7%**, B 2.5 / .2 / **0%** | right |
| Harm, days as they are | A .09 / .02 / **.07**, B .07 / .07 / **.05** (.01) | right. In A P1-D is worse than P1 by **.049 (.005)**, in B better by .015 (.004) |
| Harm, old shuffle | B .06 / .15 / **.114 (.010)**, C .10 / .11 / **.104 (.011)** | right, but in B still twice today's learner |
| "One day may change the odds between any two sizes at most 2.7 times" | the limit acts on each size against "no lesson"; between a plus and a minus size it is **7.4 times** | **wrong wording** |
| Mark "no jump over 8 points" failed, largest 35, 14, 36 | the 35 and 36 are the first reading after 100 held days (belief shown as 0 until then). Without it: A 1%, B 0%, C **14%** of histories, largest 10.6 | failed in C only; less bad than written |
| Past: 292 to 239 cut days; jump 37.5 to .6 | the same | right |
| Real lessons .15, 95% limit .6 | both assets .15 / .6. **Bitcoin alone: most likely 0, limit 2.2, a one-in-four chance of more than 1.8.** | right sum, wrong conclusion |
| Ceiling, perfect learner, on the account | own formula: .00 at .15, .09 at .6, 1.1 at 2.3 (theirs .01, .15, 1.2) | right |
| replay.py | runs for live and early; repository and folder unchanged. 1,100 made-up rows each for Bitcoin and gold: running rule equals the original learner; changing later rows moves no earlier size | right |

**Is "each day keeps its own size" fair or convenient?** Fair, slightly mild. The old shuffle creates wild days that did not exist (tail measure 17.9 against 14.6 in B). The cleanest test keeps the book untouched and only rotates the situations against it:

| Harm in B | as is | old shuffle | own size | blocks of 30 days | rotated |
|---|---|---|---|---|---|
| P1 | .077 | .150 | .078 | .093 | .076 |
| P1-D | .059 | .114 | .057 | .077 | .068 (.008) |

All are far under .15. The change of test came after the miss, but nothing hangs on it: P1-D passes the old test too. Use rotation from now on. In C rotated situations still "gain" .38, so C can't measure harm without a shuffle.

**On the lesson size.** (1) Four gold estimates with errors of .2 to .6 outvote four Bitcoin ones with errors of 1.2 to 2.6; pooling assumes both markets have equally large lessons, which nothing shows. (2) The estimates are after costs, but the planted sizes before costs; before costs the pooled value is .3, limit .75. (3) The limit is one-sided and treats four overlapping situations as independent. "No money yet, and probably not because of the learner" should read "not known".

## C. Standards and status
| | Standard | Status it deserves |
|---|---|---|
| Repair | Reproduced by a second person (this review), a test fails before and passes after (their 17 checks pass here), same results otherwise: **met**. "Daily check" does not exist for the research engine | **confirmed software repair**, after fault 1 |
| FWD-REFINED's reopening | declared rule, not a fault of the program | intended behaviour, known weakness |
| P1-D | "Found" is **nearly** met: false proof and harm pass, but the error under .005 was not reached in A (.007) or C (.0053). "One day decides a belief" has no number, so it can't refuse anything. "Confirmed" not met: no forward rows | **promising learning improvement** |
| The day limit by itself | "operational improvement" is not one of the status words | part of P1-D, no status of its own |

The learning standard was written at 08:06, after the learner's results (08:00, file times), and its limits are those the learner had just met. Fair in content, but not a test in advance: say so.

## Faults
**Serious:** none.
**Medium**
1. The repair breaks `engineer/lab/lab.py`: it patches the engine's text and stops with an AssertionError (starts before the repair, not after). Its own patch is now the engine's default, so drop the patch or let it read the old engine.
2. One-market GROWTH and full trend share the waiting rule at twice the size, but the report gives only the combined end values (.46, .40). One-market GROWTH ends **below zero** (-.08 on average, lowest -.19) after 2.55 times and back. AP should know before a page shows it.
3. Section 4 leaves out the case that speaks against today's rule (price doubles again: 1.15 against 1.78).
4. The repair more often leaves the account below zero than the loop did: 72 against 28 of 621 closed paths (24-hour transfer: 13 against 7 of 135), because the coins stand unhedged. The option (`refill=2`): 0. State it beside "0 lost over 10%", which is for flat prices.
5. The lesson-size conclusion for Bitcoin (above).

**Low**
6. The engine charges 1% for a forced closing, the paper programs .05%. Not mentioned; their closings look about 1 point cheaper each.
7. "Not applied" in the repair report is out of date. The new default `refill=1` also makes the academy's switch S1 the same as the base version.
8. Wrong wording of the day limit; 19 should be 20; 1.72 is not the lowest level.
9. replay.py ignores the running learner's own loss stop and rows that arrived late, so on such days its sizes will differ from the logged ones. Its hash covers soft2.py only, not replay.py or jl0.py.

**Not checked:** abilities in world C, the 5-point waterfall, L1/L2/W, the forward table, the overlap table, CORE, FWD-MIX, FWD-V1, FWD-LONG200, full trend beyond the trigger and one jump.
