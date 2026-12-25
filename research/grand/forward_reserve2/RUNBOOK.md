# Monthly run (5th of the month), right after the original
1. In a fresh clone: `git clone -q --filter=blob:none --single-branch --branch claude/project-thread-vfmj4x <repo> r && cd r`.
2. `python3 research/grand/forward_reserve2/reserve.py run`. Needs Python only, data.binance.vision and fred.stlouisfed.org. "Not published yet" means try again on a later day; nothing is lost.
3. If it prints STOP or FAILED, change nothing and report it. A WARNING is copied into the report.
4. Commit only `research/grand/forward_reserve2/log/` and push. Never edit RULES.md, reserve.py or old rows.
5. After months 12, 24 and 36 (January 2028, 2029, 2030) also run `reserve.py look` and report the result. Never look in between.
