# Best MINT: forward paper test and its dashboard page
**The version AP asked for (25.7% a year, Sharpe 1.73, worst daily drawdown 10.6%) is "Best MINT today" in RESURRECT-1, Report 2: version 1 + SPLIT-1, 1 January 2020 to 26 June 2025.**
It is the candidate in FWD-V1, which has run since 23 December 2026, 12:00 UTC (`research/ideal/forward/v14` on `claude/project-thread-1hg7pr`, rules fingerprint `e5448aef620766fe`). No second copy was started.

- `docs/paper/best/` shows that test as a $10,000 account. The log stores returns and weights, not dollars, and every cost is proportional, so $10,000 is only a scale. The page reads the log from the public repository and writes nothing.
- `replay_history.py` runs the frozen live code on past prices: 25.8%, 1.71, 10.6% for the same dates (prices from Coinbase and Yahoo, flat 3% funding). From October 2015: 29.2%, 1.85, 16.6%. It reads nothing after 30 June 2025.
- `recount_live.py` recomputes every live Bitcoin decision from Coinbase prices without using the live code.
- `check_page.py` runs the live code through 220 past days with a fake clock and compares all 14 figures on the page with a separate count.

Rules: never edit the test's `live.py`, `tracker.py`, `FWD_V1_PREREG.md` or its logs. Improvements run as separate challengers. The Sharpe ratio is shown from 30 finished days. Page figures are descriptive; only `tracker.py` gives a verdict.
If the branch `claude/project-thread-1hg7pr` is deleted, the page and the test both stop.
