# FWD-DIPS: two dip ideas on new days, on paper only
Registered 23 Dec 2026, before the first decision (24 Dec 2026, 00:00 UTC). AP approved separate paper tracking at 11:14 UTC on 23 Dec. No account, key or order exists here, and no portfolio is touched.
## Rules (frozen; the hash of dips.py and this file is written on every row)
Buy when the close is above its 200-day average and the last 5 days fell by more than one normal 5-day move (60-day volatility). Hold 5 days, longer if the sign shows again. Otherwise cash.
- **Account A, Bitcoin:** decided at 00:00 UTC on Coinbase daily prices, filled at the live ask or bid, plus 0.05% a side.
- **Account B, share funds:** SPY, IWM, EFA, EEM, QQQ, EWG, EWU, EWJ, EWH, EWA, XLF, XLK, one twelfth each. Decided after the close, filled at the next official open, plus 0.03% a side.
Idle money earns nothing here; results are compared with T-bills.
## Judging
- A decision must be logged within 60 minutes of 00:00 UTC (A) and before the next open (B). Otherwise it is missed: the old position is held and the gap is counted. More than 5% missed days makes the test invalid.
- Loss limit: A 40% and B 15% below its peak: stop, failed.
- One verdict each on 24 Dec 2028 (two years). Pass = average daily result above T-bills with p < 0.025 (91-day blocks) and above buying the same assets on random up-trend days. No earlier profit verdict. Rules never change.
- Honest odds: even if the past results are true, A passes within two years about 1 time in 6 and B about 1 in 8. The test is mainly there to catch ideas that do worse than the past, wrong costs and errors.
