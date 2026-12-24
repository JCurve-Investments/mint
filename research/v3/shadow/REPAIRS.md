# SH-1 and SH-2 repairs, 24 December 2026

Approved by AP on 24 December 2026, 15:28 UTC ("Repair the three faulty paper tests, documenting any resets or changes").
Faults found by the audit in `research/grand/audit/REPORT.md` on `claude/project-thread-vfmj4x`.

**Nothing is reset.** Start date, verdict date (21 December 2027), rules, code, frozen model, logged rows and rules fingerprint
`a58012ff7b0bdc45` are unchanged. Every position so far was zero.

| Fault | Repair |
|---|---|
| Returns count from 00:00 UTC, but decisions are saved 9 to 13 hours later | A second Bitcoin figure enters at the first hourly price after the decision was saved on GitHub. It is worked out every Monday by `research/forward_checks/late_entry.py` on `claude/project-thread-sac4s0`. Gold already fills at the next close. The verdict rule still uses the original figure; a pass that disappears in the second figure must be reported as not usable. |
| The rules promise that rows filled in later are also reported separately, but `evaluate` does not do it | `late_entry.py` lists them for each strategy. None exists so far. |
| `frozen_model.json` had no fingerprint of its own | The daily check compares it from outside this test. |

The daily run stays at 09:00 UTC, when Yahoo's Bitcoin close is out. Funding stays at the assumed rates, because these rules say so.
