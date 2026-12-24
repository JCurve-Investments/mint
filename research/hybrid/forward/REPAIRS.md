# FWD-HYB repairs, 24 December 2026

Approved by AP on 24 December 2026, 15:28 UTC ("Repair the three faulty paper tests, documenting any resets or changes").
Faults found by the audit in `research/grand/audit/REPORT.md` on `claude/project-thread-vfmj4x`.

**Nothing is reset.** Start date (22 December 2026), verdict date (21 December 2027), rules, decision code, fitted settings, logged
rows and rules fingerprint `e48eed5c8a355a3c` are all unchanged. The paper gold positions carry on as they were.

| Fault | Repair |
|---|---|
| Bitcoin rows came a day late, because Yahoo has no Bitcoin close yet at 05:37 UTC | The daily run moves to 09:41 UTC. A second run on 24 December at 15:44 UTC added that day's Bitcoin rows (all flat, except buy-and-hold). |
| Scoring used an assumed funding cost of 8% (Bitcoin) and 5% (gold), although section 4 of the rules promises Kraken's real rates | `score.py` fetches the real hourly rates, keeps them in `data/`, and calls the unchanged `evaluate`. Use it in place of `fwd_hybrid.py evaluate`. The assumed rate remains for a day with fewer than 20 hours of data, as the rules say. No interim figure had been published with the wrong funding. |
| Returns count from 00:00 UTC, hours before the decision is saved | A second Bitcoin figure enters at the first hourly price after the decision was saved on GitHub. It is worked out every Monday by `research/forward_checks/late_entry.py` on `claude/project-thread-sac4s0`. Gold already fills at the next close, after the decision. The verdict rule still uses the original figure; a pass that disappears in the second figure must be reported as not usable. |
| Rows filled in later were not shown separately | `score.py` lists them, and the second figure ignores any that a newer decision had replaced. |
| The fitted settings had no fingerprint of their own | The daily check compares their fingerprints from outside this test. |

Known limit: `fwd_hybrid.py evaluate` still works and still uses the assumed rate. It was left alone because editing it would
change the rules fingerprint and stop the test.
