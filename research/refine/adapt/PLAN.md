# PLAN, team ADAPT (written 25 Dec 2026, before any outcome was computed)
Seen before writing: PREREG, BRIEF, decide/ (report, plan, code, two output files), Round III's learner report, its monitor and the review. No outcome of my own. Data end 30 June 2025, asserted on load.
**Question.** Can MINT improve its own settings from experience, or does adaptation chase noise? Kind of finding: *paired choice* (same bet, other handling); the belief about MINT's Sharpe is a *description*.
**Not repeated:** sharing money among incomes and stopping dying incomes as an income of its own (Round III). The stay-out learner here is about whether MINT's rule is used on a market at all, with a prior learned from other markets.

## Common parts
**Frozen rule.** MINT's rule per market as in decide/, with the lock-out repaired (a first purchase always trades), brake kept. Coins: 30 days, 40% risk; others: 35/140 sessions, 12% risk, one session late. Costs .15% a trade for coins, .05% others; doubled beside it. Every learner gets the same repair, so no challenger is flattered.
**Library of settings (15).** Trend length x 1/3, 2/3, 1, 2, 3; volatility half-life 10, 20, 40. The brake is left out of the learners, because decide/ already looked at it on the test markets; it is measured in part 1 only. The learned holding is the weighted average of the holdings of the 15 books; costs are charged on its real changes, including changes of setting.
**Score.** x = net daily return over the rule's daily risk target.
**Learners (settings fixed now from theory, none tuned on outcomes).**
- YEARLY: once a year take the setting with the best own past average (after one year).
- SHRUNK: same choice, but only the share a = .2^2 / (.2^2 + error^2) of the money moves; the rest stays frozen (prior: true differences in Sharpe have spread .2).
- POOLED: once a year; difference to frozen per market pulled to the average of all markets of its group, spread between markets estimated by moments; moves only if the pulled difference less one error is above zero.
- MIX: multiplicative weights, rate .1 per unit of daily risk (sqrt(2 ln 15 / ten years) over a difference spread of .4), monthly; start and floor: half on frozen, half on the others; 20% of the money always stays at this start mix.
- MIX-FORGET: same, evidence loses half its weight in two years.
- ROLLBACK: YEARLY, but returns to frozen for one year when it is .35 yearly risk units (5 points at MINT's swing) below its best lead over frozen.
- GATE: frozen setting; monthly; out while the belief about the rule's Sharpe on this market is below zero; prior from the group's other markets, half-life of evidence four years; measured on paper while out.
- COST (worlds only, there are no fills on real panels): mean cost of its last ten fills plus one quote a month; picks length or cash by prior income (.5; .45 at x2; .40 at x3 and x2/3; .35 at x1/3) less turnover x cost.

## 1. What could be learned (development markets)
Per setting group: true spread between markets by odd against even half-years (products of the two halves are free of noise); gain of a learner with perfect sight; standard deviation of the yearly difference to frozen; years needed for 80% power at 5%, for one market and for the pool. Risk level and staying out by formula with the spread of true Sharpe; cost by the noise of fills.
**Said beforehand.** Hopeless alone within ten years: volatility memory, brake, trend length, risk level. Slow: staying out (4 to 10 years for one market). Easy: cost level (weeks). Pooling may make trend length visible but its gain will be under .05 Sharpe.

## 2 and 3. Worlds, then markets
**Worlds.** 40 linked coin-like markets, 12 years, 6 draws each: steady; steady but slow trends (another setting is right); changing (fast and slow trends in turn, three years each); fading; reversing (moves are taken back in the second half); stop for two years and return; misleading (first two years favour the wrong setting); crashes; liquidity shock (costs x 10 for two years); corrupted data (false prices in 1% of days; decisions and scores see them, money does not); mixed markets (half fast, half slow); no income. Also a premium without trend.
**Reported:** gain in Sharpe at equal risk; damage; months until more than half the money sits where truth is better; false adaptations in ten years (episodes with over half the money on settings truly worse than frozen by .05 or more); first year after an old regime returns. Truth per setting and regime is the average over all draws.
**Development markets:** the 454 old markets of decide/ (`fit.old`), 900+ days for coins and 1,500+ for others. Correction cycles, at most three, use worlds and these only.
**Confirmation, one look:** the 607 markets of decide/ ("unused" and "fresh"; same length limits). They were used for exits, planner and brake, never for choosing or learning settings. Code and learners are frozen by commit before the look.
**Registered tests (7, Holm):** each of YEARLY, SHRUNK, POOLED, MIX, MIX-FORGET, ROLLBACK, GATE less FROZEN. Main number: average difference in yearly Sharpe at equal risk, coins and others half and half; one-sided; 91-day blocks over all markets together. **Pass:** Holm p < .05, same sign at double cost, neither group below -.05. A learner replaced in a correction cycle is replaced in this list, not added, and the change is an amendment.
**Clue beside it:** link between a setting's past advantage and its advantage in the next year, inside markets and for the pooled average.
**Power.** decide/ found errors of .025 to .07. Expected .035, so .09 is seen in 80%. If the perfect learner of part 1 gains less than that, the look is exploratory for gains but still informative for harm.
**Neighbours:** SHRUNK spread .1, .4; MIX rate half, double, floor 0 and 50%; forget 1 and 4 years; ROLLBACK limit half, double; GATE memory 2 and 8 years; POOLED margin 0 and 2 errors.
**Placebo.** Learners fed with scores of another market (own trades, foreign evidence) must gain nothing beyond the group average. Causality: later prices changed, earlier weights must not move.

## 4. Belief about MINT
Prior for the yearly Sharpe above T-bills: normal, middle = planning 14% a year at full size less T-bills over MINT's swing, spread from the range 7 to 22 read as 80%. Two beliefs: *fixed* (truth never changes) and *living* (each year a 10% chance that the truth is drawn anew, half of the draws around zero). Shown through history from Oct 2015 for the account and the Bitcoin half (used, flattering history). Detection by 91-day blocks of MINT's own days moved to the wanted Sharpe: from planning level to 0 and -.5; best detector (CUSUM) as limit; false alarms at the same mark. Best action: size with the highest expected growth for the belief, at full and at half Kelly, never above 1.
**Cause check** in worlds like Bitcoin (drift half-life 40 days, spread 2, falling to 0): return of the rule; number and length of trades; share of short trades; memory of prices; the likelihood of a trend model on prices; the same evidence from ten linked coins. Months to detection at one false alarm in ten years. On real coins: does a change in the trend reward of others tell anything about Bitcoin's or a coin's own next year?
**FWD-V1:** fixed reading days and marks written as text; the test is not touched and its rule "running totals only" is respected.
## 5. out/LEARNING_SPEC.md
## Amendments
