# SPLIT-1: should MINT split its Bitcoin trade into four parts across the day?
Registered 23 Dec 2026 before any result. Past data to 30 Jun 2025; paper only. Requested by the coordinator; AP chose to keep improving version 1. MINT decides on Bitcoin once a day at 00:00 UTC, so its entry and exit depend on one moment.
**Rule (one version):** four equal books, each running version 1's Bitcoin rule unchanged (30-day momentum, sizing, brake, 0.2 band, 0.85 cap) on prices taken at its own hour: 00:00, 06:00, 12:00 and 18:00 UTC. Each book decides once a day. Same costs per unit traded, 3% a year financing.
**Data:** hourly Bitcoin closes, Coinbase 20 Jul 2015 to 16 Aug 2017, then Binance. Scored 1 Oct 2015 to 30 Jun 2025. The old rule is the 00:00 book on the same data. Profit is marked every 6 hours and added up by UTC day for all books.
**Measure:** gain at equal risk = (new Sharpe - old Sharpe) x old volatility, points a year, on MINT's Bitcoin half alone.
**PASS needs all four:**
1. gain over the 00:00 book > 0, one-sided block bootstrap p < 0.05 (91-day blocks, 10,000 draws);
2. gain over the average of the four single-hour books at least 0.5 points a year. This removes the luck of 00:00 having been a good or bad hour, and is the gain to expect in future;
3. better than the 00:00 book in at least 60% of calendar years, and gain still above zero without the best year;
4. on version 1's whole account (gold half unchanged), worst fall no deeper than with the 00:00 book.
One look. No other number of parts or hours is tried. Reported without a mark: each hour alone, trades, costs, and the smallest gain the test could reliably see (2.5 standard errors).
**Not independent:** this Bitcoin history has been studied many times, and FILTER-1 used 2-hour to 8-hour charts of it, for a different question. No split or decision hour has been scored before.
**Tries so far on 23 Dec to improve version 1 after its try 3:** FILTER-1 8 tests, MARKETS-1 4, NEWS-1 4, BREADTH-1 1, SCALE-1 4, all failed. This is number 22.
