# FWD-MIX: runbook and test results
| Command | |
|---|---|
| `mix.py check` | do all sources answer? names and dates only (tried 25 December: all twelve answer) |
| `mix.py freeze` | once, before 1 January 2027: SHA-256 of RULES.md and mix.py |
| `mix.py run` | daily; first useful day 2 January 2027. Saves inputs, adds every complete day, catches up, says what it waits for |
| `mix.py verify`, `mix.py report`, `mix.py look` | check both files; risk report; the judged comparison after 12, 24, 36 months |

Exit words: STOP = something was altered or the program broke off, change nothing and tell AP. Do not switch off the tasks of FWD-LONG200 or of the record job when their own tests end: this record needs FWD-LONG200 until 1 January 2030. LATE = more than three days behind. REVIEW MARK / STOP MARK = a fall reached a mark in RULES.md. It needs the crash record in `../record_job/log/crash` (same branch) and reads the branches of FWD-V1 and FWD-LONG200 by `git fetch`; it never writes there.

## Prompt of the scheduled task "MINT FWD-MIX" (cron `40 12 * * *`, UTC: after the 06 UTC runs, before the 13:21 daily check)
---
Paper records only, public prices, no orders. You know nothing about this project; do only this.
1. `rm -rf /tmp/mx && git clone -q --depth 5 --filter=blob:none --no-checkout --single-branch --branch claude/project-thread-vfmj4x https://github.com/JCurve-Investments/mint /tmp/mx && cd /tmp/mx && git sparse-checkout set --no-cone /research/grand3/forward_mix /research/grand3/record_job/log/crash && git checkout -q && python3 -B research/grand3/forward_mix/mix.py run`
2. If it printed no line with STOP: `cd /tmp/mx && git add --sparse research/grand3/forward_mix/log && git commit -q -m "FWD-MIX daily rows" -- research/grand3/forward_mix/log; for i in 1 2 3 4 5; do git push -q origin HEAD:claude/project-thread-vfmj4x && break; sleep $((i*3)); git fetch -q origin claude/project-thread-vfmj4x && git merge -q --no-edit FETCH_HEAD; done; git fetch -q origin claude/project-thread-vfmj4x; git diff --quiet HEAD FETCH_HEAD -- research/grand3/forward_mix/log && echo SAVED`
Never edit a file, never repair a row, never go around a refused source; a missing price is written on a later day.
**What to say:** nothing if SAVED was printed and there was no line with STOP, LATE, REVIEW MARK or STOP MARK. Otherwise that line in one plain English sentence, or "FWD-MIX could not be saved to GitHub." Never report profits.
---

## Test by replay (`replay.py`, January 2020 to 29 June 2025, research inputs)
| Account | Program: return / worst fall | Research | Difference a year | Same days linked |
|---|---|---|---|---|
| Best MINT | 24.85 / 12.60 | 24.85 / 12.60 | 0 | 1.000 |
| MINT + 200-day | 24.32 / 9.66 | 24.32 / 9.66 | 0 | 1.000 |
| 60% Best MINT + T-bills | 15.77 / 7.08 | 15.83 / 7.02 | -.05 | 1.000 |
| GROWTH | 24.35 / 7.92 | 24.36 / 7.92 | -.01 | 1.000 |
| CORE, the original | 18.69 / 4.74 | 18.47 / 4.93 | +.22 | .858 |
| CORE without SHRIX (judged) | 17.98 / 4.95 | - | - | - |
| SPREAD, crash orders at zero | 23.61 / 9.75 | 23.59 / 8.83 (crash orders at .5) | +.04 | .961 |

**Correction, 25 December 2026, evening.** The figures first printed here for the fund accounts came from the program before its review (kept in `out/replay_before_review.json`); this table shows the program that is frozen. The changes come from the reviewer's mends, not from the new choice of the judged form.

(This paragraph was measured before the review.) **Why CORE's days differ by up to 3.1% while the level agrees.** The research series moves Bitcoin on Saturday and Sunday; a fund has no price then, so the program books the weekend on Monday. Summed from session to session the link is .995 and the largest gap .6% (23 February 2021). The rest: the research puts sizes back every day, the program lets them drift until a change or the 1st; whole shares and the T-bill fee cost .2 points a year. SPREAD: .997 by session, same reasons.
**Started in cash on the first day, as it will be live,** the original CORE gives 19.7 / 4.7: a book without a past has no brake and no old position. One start date, no meaning beyond luck.
**These returns carry Round II's crash orders at full past effect.** At zero, as the live accounts start: CORE without SHRIX 15.6 / 5.8, the original CORE 16.1 / 5.7, GROWTH 21.8 / 8.7.
Before January 2024 the Bitcoin fund, and before June 2022 BITI, are models made from the coin and the futures.

**Unit tests** (`test_mix.py`, made-up sources): 52 of 52. Among them: a run every day gives the same rows as one run after 50 days; refused prices wait and are caught up equal; a gap is said, not filled; an unplanned closing; splits and payouts; a silent test; crash sales counted once, also when known late; altered, removed, half and re-chained rows, changed rules here or in the running tests all stop the program.
**Mended while building:** two result columns shared a name with two exposure columns (would have added the exposure to the profit); closes before a share split come restated from Yahoo and are now put back to their own day; FRED sends its history since 1954 when asked for a day it does not have yet, which would have filled the inputs file; an hour without any Bitcoin trade has no candle and would have blocked the record for ever.
**Not tested:** a complete day on live data. That is only possible from 2 January 2027, because no price after June 2025 may be scored before.
