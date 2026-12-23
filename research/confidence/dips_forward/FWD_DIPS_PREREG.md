# FWD-DIPS: two dip ideas on new days, on paper only
Registered 23 Dec 2026, before the first decision (24 Dec 2026, 00:00 UTC). AP approved separate paper tracking at 11:14 UTC on 23 Dec. No account, key or order exists here, and no portfolio is touched.
## Rules (frozen; the hash of dips.py and this file is written on every row)
Buy when the close is above its 200-day average and the last 5 days fell by more than one normal 5-day move (60-day volatility). Hold 5 days, longer if the sign shows again. Otherwise cash.
- **Account A, Bitcoin:** decided at 00:00 UTC on Coinbase daily prices, filled at the live ask or bid, plus 0.05% a side.
- **Account B, share funds:** SPY, IWM, EFA, EEM, QQQ, EWG, EWU, EWJ, EWH, EWA, XLF, XLK, one twelfth each. Decided after the close, filled at the next official open, plus 0.03% a side.
Idle money earns nothing here; results are compared with T-bills.
## Judging (evaluate.py, frozen with the rules)
- On time means logged within 60 minutes of 00:00 UTC (A), or before the next open (B). dips.py logs the position the rule wants. The position **held** is worked out by evaluate.py: an on-time row sets it; a late or missing row leaves the old one in place until the next on-time row.
- Missed days: A counts days, B counts New York sessions (weekend rows that repeat Friday's session count once). More than 5% missed in an account makes its test invalid.
- Result per day: A from one 00:00 UTC close to the next, B split at the open. Costs are charged on every change, plus the live spread for Bitcoin. T-bill interest is taken off money that is invested.
- Loss limit: 55% (A) or 15% (B) below the peak: stop, failed. In past data the worst falls were 52% and 13% with all of the account's money used, so a tighter limit would stop even the past record. The Bitcoin rule is far too risky to use at full size; a tenth of the money was the size studied. Checked every day after the record; it prints only whether the limit was reached, never the profit.
- One verdict each on 24 Dec 2028. Pass needs both: (1) one-sided t-test on 28-day averages, p < 0.025 (two accounts, 5% together); (2) the average result on held days beats at least 95% of 2,000 random timings. A random timing slides the whole pattern of all assets together by the same number of days, at least 10, and keeps only days when the asset was above its 200-day average.
- Rules never change. Honest odds: even if the past results are true, A passes within two years about 1 time in 6 and B about 1 in 8. The test is mainly there to catch ideas that do worse than the past, wrong costs and errors.
Changed on 23 Dec 2026, before the first row, after an independent review: missing-bar and duplicate-bar checks, the held position, the t-test (the earlier block bootstrap passed useless rules 5.5% of the time instead of 2.5%), the random-timing rule, and the daily loss check.
