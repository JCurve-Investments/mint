# Working notes for the FINAL-109 teams
AP wants the 109 open ideas SETTLED, not measured again the same way. Read PREREG.md, status.py, ../resolve153/BRIEF.md (data map, traps, tools, cost of machine time: all still valid) and, for each of your ideas, ../resolve153/teams/*/entries/<CODE>.json plus the audits in ../resolve153/devil/.
Your ideas: `teams/<team>/codes.json`. You own that folder and nothing else.

## Steps
1. **Sort first** (about 15 minutes). For each idea answer in one line: is there evidence that was NOT used before and that could settle it? Three piles: *new test* (say what is new), *settled by reasoning already possible* (equivalence with all evidence pooled properly, best fair use, mechanism fails), *no evidence obtainable*. Look hardest for wrongly built old tests: the audit found old verdicts limited by "a small gain for Bitcoin or gold cannot be excluded"; ask whether the idea's best fair use was ever measured (separate small book, extremes only, slower trading, lower-cost market, ranking many markets instead of timing one).
2. **PLAN.md**, committed before outcomes: the rule, data, new part, primary number, cost, reserve, and the results that would mean supported, rejected or open. Aim at a few strong tests that settle groups of ideas sharing a mechanism, not many weak ones.
3. **Run**; reserve once.
4. One file `teams/<team>/entries/<CODE>.json` per idea with keys: code, status (supported | supported as a forecast | rejected | awaiting | exhausted), why_open (one of: too little data, wrong method, weak signal, costs, wrong implementation), why_open_text (precisely why earlier tests could not settle it), new_work (what was done now that was never done; "none" plus the reason when nothing new was possible), new_data, result (plain, with errors), est, se, x2 (points a year for MINT at equal risk, best fair use; null only if it cannot be put in points), est_from ("new test", "RESOLVE-153", "all evidence pooled"), upper95, chance (status.shrink), confirm_p (or null), confirm_what, years_to_settle, missing (exact evidence, where, how many, how long), why_not_now, reopen_if, next_step, mechanism (who pays, one sentence), methods (list), changed_from_before (true/false + reason).
   If money on MINT's days changed, save the daily account to /tmp/e8/raw/f109/<CODE>.parquet the way res.put does.
5. **REPORT.md**, at most one page: what was settled and how, faults found in earlier tests, what surprised you, failures. Commit only your folder:
`cd /home/user/mint && git add research/final109/teams/<team> && git commit -q -m "FINAL-109 <team>: ..." -- research/final109/teams/<team>` (retry if git is locked), ending with
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013ibQ3NsEjAF6LHr9XauCmo

## Limits
Python from /tmp/work/f109_<team>/, never inside research/. 4 cores for five teams: one process at a time, about a minute a script, under 2 GB, at most 8 downloads at once. New files: /tmp/e8/raw/f109_<team>/. No subagents, branches, pushes or messages to anyone. Private headlines are never committed or quoted. About an hour in all.
Plain English in every text field: AP is not a programmer. No verdict may be forced; "rejected" needs rule 2 and "exhausted" is an honest answer.
Requests must END at 30 June 2025 in the request itself. If a source cannot be cut at the source, do not use it.
Free sources checked today: Deribit's free trade history does NOT go back before November 2024; Tardis free first-of-month files and large Hugging Face files redirect to hosts this machine may not reach (permission is being asked; if they start to work I will tell you); datasets on github raw work (gold monthly since 1833: raw.githubusercontent.com/datasets/gold-prices/main/data/monthly.csv, useful from 1971); Binance option hourly summaries with real bid and ask, May to October 2023 (data.binance.vision/data/option/daily/EOHSummary); marked liquidations on coin-margined contracts June 2023 to October 2024; order book depth since 2023 (um and cm).

## Final message to me
At most 300 words: count of ideas (must equal yours), statuses, confirmatory tests with p, strongest findings, verdicts you are least sure of, what you did not do.
