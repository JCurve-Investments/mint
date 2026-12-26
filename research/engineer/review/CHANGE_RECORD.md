# Change record: repairs approved by AP on 26 December 2026, 06:14 UTC (decision 27)
| Step | What | Where | Commit |
|---|---|---|---|
| 1 | Faults planted, patches written | `faults/` | this branch |
| 2 | First reviewer: three patches changed, one further fault mended | `review/patches/` | this branch |
| 3 | Third person: one line of `mix.py` made worse by the patch, one wrong sentence; both corrected | `review/verify/` | this branch |
| 4 | FWD-REFINED frozen 06:54:32 UTC | `claude/project-thread-xkvkx8` | a76c1433e |
| 5 | FWD-MIX frozen the fourth time, 06:54 UTC | `claude/project-thread-vfmj4x` | 12a69f74e |
| 6 | Daily check widened, fingerprints renewed; only six entries changed, all of these two tests | `claude/project-thread-sac4s0` | see branch |

After the last change: `test_mix.py` 52 of 52; fault suite 80 pass, 10 known and open; clean runs equal row by row (third person, two own markets; the last line was tried in the same way). Old files: `before_repair_26dec/` in each test's folder. FWD-V1, FWD-LONG200 and all other running tests: no file touched. No row of either repaired test had been written.
Not testable before the first day: real answers of the sources. The runs of 2 to 5 January 2027 must be read by hand.
