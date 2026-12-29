# INSTITUTE-1: MINT's fused form refined with documented methods of professional firms (29 December 2026)
AP's brief: improve the strongest existing strategy, not find new ones. Investigate, implement, test, refine. Paper only.

**Baseline E1** (fusion/rules4.py, CANDS['H2']): half Bitcoin, half gold. Bitcoin: 20 books (4 hours x trend lengths 20,25,30,35,40 days), size 40%/yearly swing (half-life 20 days), x(1+strength)/2, half under the 200-day average, half when the book is 15% under its high, cap 85%, a book trades when off by more than .2. Gold: 50-day average above 200-day, size 12%/swing, same brake. Coins 37.5% + short contract earns funding (3% assumed), crash orders 10%, rest T-bills. Past 28.66/9.46 since 1 Oct 2015, 25.84/6.74 from Jan 2020 to 26 Jun 2025. Rivals: X0 Full Trend 31.56/11.79 and 27.43/9.60; X1 with gentler start 29.01/10.44 and 26.64/7.92.
Read fusion/REPORT.md, fusion/PREREG.md, preserve/STANDARDS.md, preserve/LEDGER.csv first. Prices: rules4 loads /tmp/ext and /tmp/e8/raw through eng.world().

## Rules for everyone
- **Nothing dated 1 July 2025 or later may be read, scored or plotted.** No live paper test, log or page may be touched (also not /mnt/project-files/live_paper).
- Write a plan with the main measure in your folder BEFORE seeing results; add each experiment as a line to LEDGER_<your folder>.csv (id, question, method and source, result with error, verdict). Say what was tried and failed too.
- Rival: a smaller E1 at equal swing AND at equal worst fall. A smaller fall that a smaller E1 gives as well earns no credit. State errors (blocks of months on the past, between worlds and mechanisms in made-up markets).
- Count of tries matters: past prices have been used for hundreds of tests; a past gain under 2 points a year cannot be proven there. Never tune on hidden banks (exam2, exam3, exam4 are spent; exam5 is sealed: do not open).
- No new trading strategies; refine parts that exist. No paid service, no account, no order. Never put the user's name, the project's name or an email in any request to outside services.
- GitHub cannot be written: work only in your own folder. Never kill a process you did not start. 4 processors are shared: use one process.
- Already tried and closed (do not repeat unless the cause of failure is truly removed): 25 other exits, 24-hour checks, options, put spreads, collars, stepwise brake, later brake release, yearly floor, account brake, limit on Bitcoin size, shared limit with gold, size by the year's swing, quicker storm cut, risk splits other than 50/50, weight moving between speeds, meta-labels, chart patterns, news, order flow, funding crowding, macro factors, on-chain, partial trading, resting orders (+.10 a year, waits for its paper test), funding pair as profit, coin share by funding, borrowing, learners P1 (98% of cuts repeat the brake).
- Plain short English. Errors in brackets.
