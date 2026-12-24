# TRACK-2: the 29 small-positive ideas, alone and together. Rules written 24 Dec 2026, before any new test
AP's brief of 24 Dec 2026, 12:31 UTC, Track 2. Paper research. MINT, earlier files, portfolios and running paper tests are not changed.
## Seen before writing
Project memory; the reports of Project 226, RESOLVE-153, FINAL-109, FUNDAMENTAL-1, DRAWDOWN-1; all 29 entry files; coverage (dates only) of the new downloads. Known answers that touch the tests below: always selling index volatility loses -.5% a year (.4) on 16 indexes at the assumed cost; buying index volatility when the forecast is above it loses 1.67 volatility points (.60) on 18 indexes; month-end rebalancing worked in 11 of 11 foreign indexes 2002-2025, and was -.05% (.11) for US medium bonds 1970-2002; currency carry from 1986 on has a reward for risk of .55 (.26).
## Hard rules
Nothing dated 2025-07-01 or later is used (long series are cut on disk to the test window). Clues act only after they were public. Costs a side: Bitcoin .10%, gold .05%, index futures .03%, currencies and other futures .04%, other coins .15%; doubled costs shown. Signs are never turned after looking. Failures are listed. No idea is rejected because its gain is small.
## Part A. Fresh evidence (adopted standard: judge the clue first, on markets or years not used for it). Five confirmatory tests, one one-sided p each, Holm over the five
| No | Idea | One primary test | Window and markets, why fresh |
|---|---|---|---|
| A1 | MI1-D2, sell volatility only when it is dear | Mean result a cycle of months KEPT minus months SKIPPED, covered one-month pair hedged daily (`fly`, frozen settings, cost .5 and 1 volatility point), kept when the 21-day price forecast is below the index one day earlier; average over markets by entry day, error from 91-day blocks | 17 option indexes without gold. The skip rule was frozen on Bitcoin and Ethereum. **Partly seen** (see above), so it can become at most a lead |
| A2 | V2-MONTHEND | The stored foreign test unchanged (side against the month's winner, index against US long bonds, last 4 sessions), mean over markets a month | 10 foreign share indexes, first date to July 2002; bond = par 30-year bond priced from the 30-year yield. The old window began in August 2002. Control: same trade ending 10 sessions earlier |
| A3 | V2-PREFED | S&P 500 fund, close before a scheduled decision day to that day's open, minus other nights | 48 scheduled meetings 1994 to 1999 (the old test began in 2000) |
| A4 | Q8-CARRY | The registered rule (rank of the interest gap, equal risk by 60-day volatility, monthly) in month-end data: rate known a month before, volatility from the last 24 months, .10% a side; reward for risk above 0 | April 1973 to December 1985, every currency with a rate on file (about 15). The old window began in 1986. On-shore rates and capital controls make this a STAND-IN |
| A5 | TRENDFUND-BTC | Rank link of the frozen clue (expected 5-day change of trend funds' holding, look-backs 21/63/126/252) with the next 5 days' return, pooled | 20 futures without gold, 2000 to June 2025, and beside it the 30 most traded coins without Bitcoin. Money beside it: a long trend holding cut to half when the clue is below 0, against the same average size |
Exploratory beside them: A3 at index-future costs (.01% a side) on all years; A1 at half and double cost; neighbours of A5.
**Reading.** Confirmed as a clue: Holm p < .05. Supported direction: p < .05 alone. Fresh evidence against: estimate at or below 0. None of these alone changes MINT.
The other 24 ideas get no new market test: each already has a result on 10 or more other markets, or its data cannot grow (one asset, few events). Their stored evidence is used, and that is written in the table.
## Part B. Each idea alone
One row for each of the 29: mechanism, who pays, reason it could persist; gain at equal risk with error, doubled costs, without best year; evidence elsewhere; capital; link with MINT. One posterior for the reward for risk of the idea's own part (new account minus MINT), above its link with MINT: prior fitted by maximum likelihood on ALL traded entries of Project 226 (so choosing 29 winners is paid for), then the money evidence, then Part A or stored other-market evidence where it is in the same unit. Classes by the posterior chance of a positive truth: 80% and more **lead**; 50 to 80% **weak**; below 50% **more likely zero or negative**.
## Part C. Together
Each idea is a small separate part: its difference with MINT, scaled to its own risk. Overlays enter at the same small risk as streams, so no full resizing. Total added risk at most 30% of MINT's.
- **C1, headline, honest:** each January 2019 to 2025 the engine sees only earlier days, estimates every idea's reward for risk (at least 2 years of history), fits the prior on that same past, and gives each idea a weight in proportion to its shrunken value (zero if below 0). Universe: all traded Project 226 entries that are not already inside MINT. Judged on the following year. One one-sided p, own Holm family of one.
- **C2:** the same engine fed with only the 29. Contaminated: the 29 were chosen with the whole history. Fair ruler: 500 skill-free copies (each difference loses its return beyond its link with MINT, then all are redrawn together in 91-day blocks), in which the best 29 are chosen the same way.
- **C3:** equal small weights of the 29, against the same ruler; overlap: average link, number of independent bets, groups of ideas that are the same bet.
- **C4, what may be expected:** draws from the posteriors of Part B with the real links, for the 29 and for the ones with a posterior mean above 0.
- **C5, planning table:** MINT's days redrawn in blocks with N planted unrelated streams of true reward for risk .1 to .5 after costs, added risk capped: change in yearly return at equal risk, and chance of 25% a year with a fall below 10% over ten years; once on MINT's past level and once on the 14% plan.
## Part D. Independent recheck
The strongest findings are recomputed with separately written code before anything is reported.
## Yardstick
Best MINT, all identified costs, Jan 2020 to June 2025: 25.6% / 1.63 / 11.3%. Extra points a year at equal risk, 91-day block error, worst fall, Sharpe, recovery time.

## Amendment 1, 24 Dec 2026, after the first runs of parts A and C were seen
- **A4 was upside down.** The exchange-rate file gives dollars for one unit; the code inverted it, and the first run showed a false reward for risk of 2.66. The 1980 levels printed for this purpose showed it. Corrected: -.02 (.33). Both are reported.
- **C1 and C2 broke their own risk limit.** Parts that were quiet in earlier years grew when they woke up (added risk .98 instead of .30 for the 29). The mix is now held to its planned risk by its own last 180 days. First results: C1 -.08 (1.12), C2 +1.95 (3.51).
- **Evidence from other markets** counts with an extra error of .25 in reward for risk, because another market is not MINT's market. The plan did not state this. BRK-MONTH also gets the stored result of 261 shares since 2005.
- Added after seeing: control for simply holding Bitcoin and gold; check whether shrunken estimates foretell later years.
- AP's written standard (research/standards/TEST_STANDARD.md) arrived after the plan. Its statuses are used: confirmed, lead, cannot tell, no.
