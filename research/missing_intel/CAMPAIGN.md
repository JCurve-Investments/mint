# MI-1: Finding the missing intelligence. Campaign rules (23 Dec 2026, written before any MI-1 outcome)

Requested by AP on 23 Dec 2026. Paper research only. Branch `claude/project-thread-2s4rjn`, cut from `claude/project-thread-ll06yn`.

## Tracks and test budget
| Track | Folder | Question | Max confirmatory tests |
|---|---|---|---|
| A Maths | math/ | Is an expected-value formula wrong in code, where is it used, and does correcting it pay? | 4 |
| B Pipeline | pipeline/ | Where does the live news pipeline lose its value, in dollars/percent? | 0 (forensic, live record already seen) |
| C Why it moved | why_moved/ | Does the cause of a move predict continuation or reversal? | 8 |
| D Missing information | missing_info/ | Which economic mechanisms are untested and reachable? | 6 |
| E Decision | decision/ | Which architecture best uses the whole outcome distribution, and can it learn? | 4 |

## Rules for every track
1. Read `research/v3/DO_NOT_REPEAT.md`. A listed idea returns only with a named methodological change.
2. Write `PREREG.md` in the track folder (hypotheses, data, split, metric, costs, pass rule, configuration count), then commit
   and push it BEFORE computing any outcome. Feasibility checks (counts, coverage) may come first; returns may not.
3. Development data: 2020-01-01..2025-06-30 (earlier data where unspent). The holdout, 2025-07-01 onward, is LOCKED: never
   load outcomes from it. Only exception: Track B audits MINT's own live record (Nov-Dec 2026), which is already seen.
4. All development results are labelled HISTORICAL. Nothing here is "unseen".
5. Holm correction runs across ALL confirmatory tests of the campaign. Tracks report raw one-sided p-values.
   Anything not registered is a LEAD, never a pass. A pass needs campaign Holm p < 0.05 AND positive value after costs.
6. Costs: sim.py cost model (fees, slippage, volatility slippage, funding). Report costs x1 and x2.
7. Report effect size, 90% block-bootstrap range, n and the smallest effect the sample could have detected.
8. Compare with the plain base rule (u3.base_signal with EWMA sizing), buy-and-hold and exposure-matched hold.
9. Do not edit files outside your track folder. Never touch main, other branches or the live shadows (SH, FWD-*).
10. Commit code and small result files only (< 1 MB each); raw downloads stay in /tmp/mi1/<track>/.
11. Mistakes found in earlier MINT work are reported with file:line evidence and a check that reproduces them.
