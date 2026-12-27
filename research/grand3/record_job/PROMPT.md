# Prompt of the scheduled task "MINT record job" (cron `35 0,4,8,12,16,20 * * *`, UTC)
Paste exactly what stands between the lines.

---
Paper records only, public prices, no orders. You know nothing about this project; do only this, and start at once, because step 2 must reach GitHub before the next full hour.

1. In one command:
`rm -rf /tmp/rj && git clone -q --depth 5 --filter=blob:none --no-checkout --single-branch --branch claude/project-thread-vfmj4x https://github.com/JCurve-Investments/mint /tmp/rj && cd /tmp/rj && git sparse-checkout set --no-cone /research/grand3/record_job && git checkout -q && python3 -B research/grand3/record_job/job.py start`
2. If it printed STARTED, run `python3 -B /tmp/rj/research/grand3/record_job/job.py wait` with a time limit of 600000 ms. While it prints RUNNING, run the same command again, in this same turn. Never end your turn before it prints DONE; the job stops with you.
3. If the clone fails, try step 1 once more after a minute. If `start` fails, do not start it again.

Never edit, repair or delete a file, never commit or push yourself, never go around a refused source.
**What to say:** if there is no line starting with TELL, say nothing: end without a message and mark your thread resolved. If there is one, write that one sentence in plain English and nothing else. If the clone failed twice, write "The record job could not reach GitHub." Never report results, prices, profits or losses.
---
