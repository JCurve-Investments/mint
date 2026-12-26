Two scheduled runs, standard library only, on branch `claude/project-thread-1c393d`:
- **Decision:** days 21 to 28 of each month at 12:17 and 15:17 New York time: `python3 -B research/p226/monthend_forward/monthend.py run`. It acts only on the decision day (the fifth-last session) or, if that failed, the session after. 12:17 serves days with an early close, 15:17 all others. NOT TODAY, WAIT and ALREADY RECORDED need nothing.
- **Result:** the 4th of each month: `python3 -B research/p226/monthend_forward/monthend.py settle`, which also rewrites REPORT.md.

Commit only `log/` and `REPORT.md`. Never edit monthend.py or FWD_MONTHEND_PREREG.md (that breaks the rules hash) or earlier rows, and never fill in a missed month.
Verdicts: `monthend.py verdict` in January 2030 and January 2032 only.
Before the start: `check.py` (same results as the Project 226 research) and `test_live.py` (dry runs with made-up prices).
