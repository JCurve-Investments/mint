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
## Outcome (23 Dec 2026, scored once): PASS, with a small expected gain
Bitcoin half, equal risk: +3.40 points a year over the 00:00 book (se 1.74, p 0.031); **+1.00 over the average single hour** (se 0.22); 7 of 11 calendar years better; +3.02 without the best year.
Whole account Oct 2015 to Jun 2025: 29.7% a year against 28.2%; worst fall -16.0% against -17.1%. (The daily engine, on Yahoo closes, gives 28.7% and -15.3% for the same period, so the price source alone moves the worst fall by about 2 points.)
Read it carefully:
- About 2.4 of the 3.4 points come from 00:00 having been the worst of the four hours. That is luck and should not be expected again. The gain to plan for is about 1 point on the Bitcoin half, or about half a point a year on the account.
- p = 0.031 is not corrected for being number 22 today and would not survive that. The gain over the average hour rests on averaging out timing noise, which has a known cause; its sign is close to guaranteed by arithmetic, and the test measures its size.
- check.py: a from-scratch rewrite gives +3.44 / +1.00. Trading one hour late gives +2.33 / +1.05. The gain over the average hour is +1.16 in the first half and +0.83 in the second.
**Decision:** the four-part day joins version 1 as a design change (try 4). Version 1's failed marks (top-three share, flat year, cash days) are not affected, so it has still not passed and the locked data stays closed. The daily simulator cannot test it.
## What this history can still prove (2.5 standard errors = 80% power, one-sided 5%)
| Kind of idea | Smallest gain a test can reliably see | Evidence |
|---|---|---|
| Change to when or how much MINT buys | 3 to 4 points a year | SCALE-1 coins 3.1, SPLIT-1 against 00:00 4.4 |
| Averaging or cost change that follows the same trades | about 0.5 | SPLIT-1 against the average hour 0.55; costs can be counted directly |
| New income not tied to trend | Sharpe about 0.8 over 10 years (2.5 / sqrt(10)) | none found so far: volatility selling and fund trends failed |
| Risk forecasts | months of data are enough | option-price volatility, already in a forward test (FWD-VOL) |
