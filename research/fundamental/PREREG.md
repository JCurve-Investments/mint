# FUNDAMENTAL-1: is MINT held back by how we look? Rules written 24 Dec 2026, before any new test
AP's brief of 24 Dec 2026, 10:06 UTC. Paper research. No earlier file, model, portfolio, forward test or verdict file is changed.
## Seen before writing
Project memory, the reports of Project 226, RESOLVE-153, RESURRECT-1, the profit audit, RESTING-1 and STRENGTH-1. Checked today: best MINT reproduces (25.68% a year, Sharpe 1.731, worst fall 10.59%, 1 Jan 2020 to 26 Jun 2025). No new test was run.
## Hard rules
- Nothing dated 2025-07-01 or later is requested, read or printed as market data. Cut while reading. Running paper tests are not opened. No paid or signed-in source.
- Bitcoin and gold history to June 2025 is used history: anything found there is **estimated** only. **New evidence** means markets or years no earlier MINT study used for that question; the plan says which and why.
- Clues act only after they were public, plus one trading step. Costs a side: Bitcoin .10%, gold .05%, funds and shares .05%, index futures .03%, other futures and currencies .04%, other coins .15%. Doubled costs always shown.
- Each team writes PLAN.md with every test (rule, settings, data, window, one primary number, sign) and commits it BEFORE computing outcomes. Later changes go under "Amendments" with the reason and with what had been seen.
- At most 4 **confirmatory** tests a team, each marked C1 to C4 in the plan with one one-sided p. Everything else is **exploratory** and says so.
- Every method, learner or engine is run on a positive control (planted advantage of known size) and a negative control (none) before its real result is believed. The rate at which it finds each is reported.
- Neighbouring settings are shown for every positive finding. Signs are never turned after looking.
## Yardstick
Extra points a year against best MINT after scaling to MINT's risk (p226/bench.py `evaluate`, `add_stream`, `multiply`), 91-day block error, 90% range, doubled costs, worst fall, by year and by market state. A longer or different window is allowed when both sides use the same one. Income is measured above T-bills.
## Verdicts
1. **Confirmed**: confirmatory test passes Holm over ALL confirmatory tests of the six teams, on new evidence, own-history gain above 0, still above 0 at doubled costs, no neighbour reverses it, and the Devil's Advocate reproduces it.
2. **Lead**: positive after costs and at doubled costs, chance of being truly positive at least 80% after shrinkage, not confirmed.
3. **No gain shown**: everything else; "ruled out" only when the upper end of the 90% range is below +0.5 points.
Past tries count: about 340 earlier entries and several hundred exams exist. A result with t below 3 on used history is never called more than a lead.
Method findings (track 1), costs (5) and the rebuild (6) are judged by reproduction and by the controls, not by a profit test.
## Combination
Only confirmed or lead items enter; one honest engine (sizes from earlier years only), against the same engine on skill-free copies. If neither beats MINT beyond its error, the proposal is "no change".
