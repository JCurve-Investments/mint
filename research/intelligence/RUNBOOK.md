# Daily run of the learning shadow (FWD-LEARN)

AP approved it on 26 December 2026: "Daily adaptive learning in an isolated shadow version", with the official paper portfolios kept frozen.
Rules: `STANDARD.md`. Frozen on 26 December 2026 (again at 11:08 UTC after AP asked for the last corrections; no day had been scored), first scored day 1 January 2027. Paper records only.

1. `python3 -B research/intelligence/live.py run` once a day, after 06:20 UTC (Best MINT's own run is at 06:04). Needs numpy and scipy.
   Until 2 January 2027 also `INTEL_LIVE=early python3 -B research/intelligence/live.py run`: the pre-launch period of 26 to 31 December (STANDARD.md, last part). It stops by itself.
2. Commit only `research/intelligence/live` and `research/intelligence/early` to branch `claude/project-thread-9qlxga`.

A second run on the same day is safe: it never writes the same row twice. A missed day is marked, never filled in by hand.

- Nothing in the folder except `live/` and `early/` may change after the freeze; a change prints RULES CHANGED and stops the run.
- RECORDS ALTERED or RECORDS BROKEN: stop and look at the git history of `live/`. Never repair a row.
- TELL: something for a person to read. The run still saved what it could.
- `launch` and `early` are never used again.
- The run writes only in `live/` (or `early/`). `runs.json` in each is for the pages. It reads the logs of Best MINT on branches 1hg7pr and 5ehhq1 and never writes there.
- Looks at the results come after 12, 24 and 36 whole months (January 2028, 2029 and 2030), and the program makes them itself.
