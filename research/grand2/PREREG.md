# GRAND-2: Breakthrough Round II (24 December 2026)
AP's briefs of 24 Dec 2026, 15:10 and 15:12 UTC. Written before any number of this round was computed. Follows research/standards/TEST_STANDARD.md. Paper research only. Nothing dated 1 July 2025 or later is read for development. No frozen test, portfolio or live file is changed.

## What this round asks
Round I found that 30% a year with a fall below 1% needs a reward for risk (Sharpe) near 8. Each limit it named is taken as an assumption to attack, not as a law.

| Part | Question | Kind |
|---|---|---|
| Z Feasibility | Which assumptions make the figure 8? What changes with other payoff shapes, floors, serial links, more independent bets? | calculation |
| A Releases | Does an official US release (CPI, jobs, claims, Fed), read within one minute and compared with a forecast saved before it, leave a move in Bitcoin or gold big enough to pay? | registered, releases/PLAN.md |
| B1 Intraday | Is there market-neutral income in 5-minute to 8-hour price differences between about 100 crypto contracts, after real fees and spreads? This is the one place with enough separate bets a year to reach a Sharpe far above 2. | registered, intraday/PLAN.md |
| B2 Reserves | Do the regulated futures reserve and catastrophe funds survive real contract sizes, margin, fees, loss events and valuation delay? | registered or descriptive, reserves/PLAN.md |
| C1 Learning | With millions of observations instead of dozens, do learners beat simple frozen rules on later, unseen months? | registered, learning/PLAN.md |
| C4 Validation | Can the running paper tests, or new ones, decide sooner without bending the rules? | calculation and planted tests |
| D Audit | Which Round I investigations were shallow, unfinished or never followed to their cause? Its gaps become the second wave. | audit/ |
| V Review | A fresh reviewer tries to disprove whatever looks best, with own code. | review/ |

## Fixed rules for every team
1. PLAN.md (hypotheses, exact rules, costs, data split, pass marks, number of tests) is committed BEFORE outcomes are computed. Changes afterwards are dated amendments that say what had been seen.
2. Data: nothing from 1 July 2025 on. Intraday panel: design on 2020-01 to 2022-12, choose on 2023-01 to 2023-12, one single look at 2024-01 to 2025-06. The last block is opened once, with the rule frozen and committed.
3. Costs: contract taker .05% a side, maker .02% a side (entry level), coin .10%, each plus half the real spread where measured; every result also at double cost. A maker fill is counted only when the price trades through the order.
4. Words: confirmed / lead / cannot tell / no. "Confirmed" needs untouched data and a corrected p below .05 (Holm over all registered tests of this round, count kept in LEDGER.csv). Past data already looked at gives a lead at most.
5. Everything is compared with MINT, a smaller MINT, and a skill-free copy (shuffled signal, same trading).
6. Every failure ends as one of: tested remedy, other route, exact fundamental limit, or named missing evidence.
7. At most about three correction rounds for one idea unless a new cause appears.
8. A new method must find a planted effect and stay quiet on noise before it is used on real data.

## Final challenger
Built only from parts with a positive record on data not used to choose them, weights by shrunken reward for risk, compared with MINT, 60% MINT + T-bills, and the Round I candidate at equal risk. Rules written into challenger/PLAN.md before its numbers.
