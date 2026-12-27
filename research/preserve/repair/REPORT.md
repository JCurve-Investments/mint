# The reopening fault: verified, repaired, and what it means for the paper tests (27 December 2026)
Paper only; no price after June 2025 used. All figures are from my own runs unless marked "calculated".

**Answer.** The fault is real, and it is a software fault of the research engine. It touches no result on real prices: no forced closing happens there. The academy's repair (reopen after 24 hours) is **not enough**: with too few T-bills the loop goes on. `engine.patch` stops it and changes no number where nothing is closed.
Of the six running paper programs only refined MINT can reopen without cash. Its written rules say so, it needs a rise of about 2.5 times within days, and it has not happened. **I advise against changing it.** Waiting for cash, the obvious repair, is often worse there, because the coins then stand without a hedge.

## 1. What happens
- **Closing:** the exchange closes when the hour's highest price x gives .95 x coins + dollars + result of the short < 1% of the short. From a fresh balance with no Bitcoin wanted that is a rise to **2.49 times**; with dollars and coins already at the edge of their range 1.72 times (calculated).
- **Loop:** a closing at the limit leaves the exchange account at about zero. A new short of the same size passes only if the price is already some 2% higher. So it is closed again within the hour, until cash comes: 25 to 48 closings with a 24-hour transfer, 218 with 197 hours.
- **Smallest case:** price flat at 100, one jump to 260, flat again (first jump row in section 2).
- **Ruined histories:** wide_range 2033 (version 6 with shield): 38 closings in 38 hours, account 1.55 to .05. After the first closing the fees took 6% of the account and selling low and being closed at the hour's worst price took 56%. crash_and_failure 2047 (versions 2, 4, 6): transfers there take 197 hours, and 392 to 477 closings end in ruin.
- **How often:** 2 of 1,440 exam histories have any closing in versions 2, 4, 6 or 6 with shield.

| Software fault | Intended |
|---|---|
| Selling a short that must be closed at once | Being closed, and its fee |
| Reopening at a fixed hour although too little cash came (academy) | No hedge until cash comes (costly, see 3) |
| | The loss in the crash itself |

## 2. The repair (`engine.patch`: eng.py, base.py, run.py, rules.py; not applied)
After a closing nothing is sold until a transfer has arrived. Then only as much short as the coins and dollars there carry at the strategy's own lower limit, until the exchange account is back in its range. No new number. `refill=0` gives the old behaviour.

| Test | As it was | Academy | Repair |
|---|---|---|---|
| Real prices to June 2025, versions 2, 4, 6, with and without shield | | | identical, bit for bit |
| 360 exam runs and 2,548 random paths without a closing | | | identical |
| Jump to 2.6 times, half the gold money free: closings / end value | 45 / .68 | 1 / .99 | 1 / .99 |
| The same, gold full | 45 / .68 | **22 / .76** | 1 / .99 |
| Transfers frozen for ten days | 237 / -.12 | 10 / .89 | 1 / .99 |
| 400 random jumps: lost over 10% | 385 | **269** | 0 |
| wide_range 2033: fall | 97% | 45% | 45% |
| crash_and_failure 2047, versions 2 / 4 / 6: fall in the measured years | 100% | 21 / 25 / 28% | 21 / 25 / 28% |

`python3 -B test_repair.py`: 17 checks, 11 seconds.

## 3. Waiting is not free
Much of the 45% above comes from coins without a hedge while the price falls back. **Option** (`refill=2`, off by default): while waiting, sell the coins at the exchange that the rules don't want.

| After a jump to 2.6 times the price... (end value) | As it was | Repair | Option |
|---|---|---|---|
| stays | .68 | .99 | .99 |
| falls back after 20 hours | .15 | .39 | .77 |
| doubles again | .67 | 1.96 | 1.34 |
| wide_range 2033, fall | 97% | 45% | 26% |

This is a change of strategy, not a repair, tested only on artificial paths. I would adopt the option, after the coordinator's own test.

## 4. The running paper tests (branches as of 27 December, morning)
Real classes, artificial prices, hour by hour, 82 starting hours over three weeks with two holidays. "Worst" = as it is less repaired (wait for the refill), share of the starting money, after jumps to 2.55, 3 and 4 times.

| Test | Forced closing possible? | Reopens without cash? | Worst cost against waiting | Recorded so far |
|---|---|---|---|---|
| **FWD-REFINED** | yes, at 2.49 times | **yes**, every 6 hours until the next New York session, up to 19 times. RULES.md says so | price flat -2%; hourly swing 1% -19%; falls back between -29% and **+85%**, average +37 to +65% **in favour of today's rule** | no row; starts 1 January |
| **One-market refined MINT, Bitcoin** (early.py), and combined in the early period | yes | **yes**, same rule, twice the size | flat -4%; swing -35%; falls back -57% to +172%. After a jump to 2.55 times and back the account is below zero and still trades (up to 104 closings) | 1 day, 0 closings, lowest cover 60% (limit 1%) |
| FWD-COMPARE GROWTH and full trend, and their one-market accounts | yes | no, wait for the refill. Up to five days without a hedge: end value .46 and .40 when the price falls back | none | early 1 day, 0 closings; official not started |
| Refined CORE, FWD-MIX | no: funds, no short held against coins (read, not run) | no | none | nothing to record |
| FWD-V1, FWD-LONG200 | not modelled: the coins with a short are only a yearly charge. Jump to 5 times run: no closing, no loss | no | none; they are silent about this danger | 4 and 3 days |
| FWD-LEARN | no account of its own, reads their rows (read, not run) | no | none | nothing to record |

- The two ruined exam histories close **nothing** in any paper program, from 14 starting days each: the programs refill faster than the 197 hours, or start fresh.
- On real prices the largest rise to an hourly high was 1.28 times in one hour and 1.66 in five days (July 2015 to June 2025).
- `refined_NOT_APPLIED.patch` makes FWD-REFINED wait like GROWTH. 2,400 rows without a closing are identical. It ends the loop, but average end values are lower whenever the price falls back (.45 against .90 after 2.55 times and 20 hours). Waiting **and** selling coins gives .80, and .99 in the swinging case (today .93). A change would also break the file marks that FWD-COMPARE and early.py check.

## 5. Relatives, checked by running
| Finding | Weight |
|---|---|
| An account below zero goes on trading, in the engine and in the paper programs. Falls over 100% and missing returns come from this. Not repaired | medium |
| The engine's 1% closing fee is not in its column "cost" (loss 1.1%, cost .4%), so doubling the costs doesn't double it | low |
| Exchange failure: the refill comes after 24 hours even when the setting says 197, and most of the short is back at the next midnight, before the money. No closing follows from that alone | low |

## Decisions
1. Coordinator: apply `engine.patch`; results without a closing stay valid.
2. AP: leave FWD-REFINED and the one-market accounts as they are; if a closing ever happens, read the rows with section 4. If AP wants a change, use waiting **and** selling coins, before 1 January, with a new freeze of all programs concerned.
3. AP: the option (section 3) for research, and later for a new challenger only.

**Limits.** One price for both exchanges; real exchanges close in steps and may also sell the coins; jumps of 2.5 times are invented, so the averages in section 4 say which way the risk points, not how likely it is.
Files: PLAN.md, lib.py, trace.py, options.py, relatives.py, paper_test.py, paper_paths.py.

## Corrections after review 2
- The patch **is applied** to the research engine of this branch (not to any paper program). It broke engineer/lab/lab.py, which is mended.
- Lowest trigger 1.55 to 1.60 times at the edges of every range (1.72 with dollars and Bitcoin's coins there); up to 20 reopenings, not 19.
- One-market GROWTH also ends below zero (-.08 on average) after a jump to 2.55 times and back after 20 hours. Neither rule is better in general: if the price doubles again, reopening ends at 1.15 and waiting at 1.78; if it falls back, .90 and .52.
- With 24-hour transfers no path closes twice; over all delays 8 of 621 close 2 to 5 times.
