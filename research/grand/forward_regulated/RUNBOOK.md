# Monthly run (22nd of the month)
1. In a fresh clone: `git clone -q --filter=blob:none --single-branch --branch claude/project-thread-vfmj4x <repo> r && cd r`.
2. `python3 research/grand/forward_regulated/regulated.py run`. Needs Python and curl, query1.finance.yahoo.com, api.exchange.coinbase.com and fred.stlouisfed.org. "Could not download" means try again the same day or the next one: the contract expires on the last Friday of the month and its prices then disappear.
3. If it prints STOP or FAILED, change nothing and report it.
4. Commit only `research/grand/forward_regulated/log/` and push. Never edit RULES.md, regulated.py or old rows.
5. After 12, 24 and 36 periods (22 December 2027, 2028, 2029) also run `regulated.py look` and report the result. Never look in between.
