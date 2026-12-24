# FWD-CARRY repairs, 24 December 2026

Approved by AP on 24 December 2026, 15:28 UTC ("Repair the three faulty paper tests, documenting any resets or changes").
Fault found by the audit in `research/grand/audit/REPORT.md` on `claude/project-thread-vfmj4x`.

- **V2 (one book against Hybrid alone) is void here and restarts** on 25 December 2026 as FWD-ONEBOOK2 in `../forward2`. This
  test read Hybrid's Bitcoin position before Hybrid had logged it, and kept the old value for good. Its V2 columns are still
  written, but no verdict may be drawn from them.
- **V1 (CARRY-2b against BC's rules) carries on unchanged** from 22 December 2026, with the same rules, rows, fingerprint
  `e31d09ca41ed667b` and verdict date (21 December 2027). It never used the Hybrid position.
- The daily run moves from 06:23 to 11:17 UTC, after Hybrid's.
- A second figure that trades at the first hourly price after the decision was saved on GitHub is worked out each Monday by
  `research/forward_checks/late_entry.py` on `claude/project-thread-sac4s0`.
- No file covered by the fingerprint and no logged row was changed.
