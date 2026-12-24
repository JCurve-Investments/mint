# Outside checks on the paper tests

Approved by AP on 24 December 2026, 15:28 UTC. Nothing here trades, changes a test or judges a result.

| File | What it does | When |
|---|---|---|
| `daily_check.py` | Looks at every test's branch and asks whether the expected rows exist, whether rule files and fitted settings still match `fingerprints.json`, and whether earlier rows are unchanged. Adds one line per check to `log/checks.csv`. | daily, 13:21 UTC |
| `late_entry.py` | Works out the Bitcoin result of Hybrid, SH-1, SH-2 and the funding tests a second time, trading at the first hourly price after the decision was saved. Writes `log/late_entry.json`. | Mondays, in the same task |
| `../collect/spreads.py` | Saves what it really costs to trade the coins of the funding gap on KuCoin, Hyperliquid and Binance. Files in `../collect/spreads/`. | daily, 00:52 UTC |

When AP approves a change to a test's rules, run `daily_check.py freeze` and say why in the commit. A new test needs its rows
added to `checks` and its files to `RULES`. The list of New York holidays (`CLOSED`) ends on 1 January 2028.

What the repairs changed in each test: `REPAIRS.md` in `research/hybrid/forward` and `research/v3/shadow`
(branch `claude/project-thread-evowtm`) and in `research/hybrid/carry/forward` (branch `claude/project-thread-ee9zkn`).
