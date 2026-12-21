# Forward latency collection runbook (LAT-1 FL-1/FL-2/FL-3) — for scheduled fresh sessions

Repo JCurve-Investments/mint, branch `claude/project-thread-tjn2iv` only. Paper research, read-only on sources.
Never touch main, live settings, portfolios or other branches. No paid services.

## Collection window (daily scheduled task 12:47 UTC, ~3 hours; this file shows the 5-pass form, the task runs 18 passes)
```
git fetch origin claude/project-thread-tjn2iv && git checkout -B claude/project-thread-tjn2iv FETCH_HEAD
cd research/hybrid/latency
RUN=$(date -u +%Y%m%dT%H%MZ)
for i in 1 2 3 4 5; do timeout 590 python3 collect.py --run $RUN --loop 60 --minutes 9; done   # ~45 min, 1 poll/min
cd ../../.. && git add research/hybrid/latency/forward/runs/$RUN
git commit -m "FL-1 forward latency window $RUN" && git push origin claude/project-thread-tjn2iv
# if the push is rejected: git fetch origin claude/project-thread-tjn2iv && git merge --no-edit FETCH_HEAD && git push
```
Each run writes only its own folder `forward/runs/<RUN>/`, so runs never conflict. The first poll of every run is
backlog (`initial=true`) and is excluded from delay statistics.

## Scheduled release capture (FL-2)
`python3 release_watch.py --at <UTC> --name <id> --url <primary page> [--url ...] --before 90 --after 180`
then commit `forward/releases/`. Start the session at least 5 minutes before the release time.
