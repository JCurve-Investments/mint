# Plan of the hidden bank 3, study FUSION-1. Written before any code or number of this bank
Hidden from the coordinator until the candidates are frozen. Paper research. Real data only up to 30 June 2025, for measuring realism and as raw material of one mechanism.
**28 worlds:** f01 to f26, one for each of AP's families in the given order, plus o1 (like the past, moderate pace) and o2 (mature, slower). Three counted years, same shape as exam2.
**Three mechanisms, h % 3**, none used before in this project (used: block and week bootstrap, stochastic swing with one or two memories, GARCH, binary cascade, borrowed-long crowd, shocks that set off shocks, look-alike days, path-made swing, herd):
- R rough swing: the log of the hourly swing is a power-law sum of all past noise (roughness about .1), with trend from the price's own past moves at several lengths
- L two-sided order flow: buyers and sellers split large orders of power-law length; dealers foresee part of the flow; depth is eaten by moves and refills at three speeds
- B stationary bootstrap of real days inside a semi-Markov regime: six states (trend x swing), spells of random length, blocks of random length on the right weekday
**Shapes** are laid over the mechanism: a spell a..b is moved to a drawn total, in uneven clumps, days in proportion to their own variance. All lengths are drawn on a log scale; no world has a fixed period. Number, place and size of events are random, also zero in some histories where it is plausible.
**Helpers copied from exam2:** limits, wicks, ladder of crash orders, income of ordinary days, bills, funding rule. Link with gold: a slowly wandering number, not a constant.
**Operations:** costs through hurt (by day), late orders through bad/late, exchange failure through ev (as academy exchange_fails), funding set by spell, frozen prices followed by a gap, missing gold sessions.
**Severity:** planned one-day falls mostly 12 to 35%, seldom up to 45%; days beyond -50% rare. Squeezes 15 to 50% within hours. Costs 1.5 to 6 times. Negative funding -2 to -35% a year for months, deeper only for days or weeks.
**Targets in o1** (real three-year spans, low to high): every middle inside the range; if missed, said in realism.md.
**Checks:** finite, repeatable, high/low, no shared path, irregular legs, speed under 60 ms, unchanged versions 2, 3, 4, 6 run without a break. No candidate with switches is run. Tuning looks only at realism measures and shape of prices, never at how a version earns, except that nothing breaks.

**Changes while building (before any candidate was run), 29 December 2026:**
- L rebuilt once: its depth switched between two extremes; then the share of flow that dealers foresee was set so that the 30-day variance ratio and the pace with the signal on lie in the real range.
- R: a hidden link between noise and swing inside the same hour gave a false negative drift; removed. B: pull of the states made milder.
- Day limits are drawn day by day, so that worst days do not pile up at one number. Deepest seen in 99 histories a world: -52% (one world, -46% to -47% in the next ones).
- Worlds changed after the first table: f01 (too many corrections), f03 (rallies cancelled the bear), f06 and f13 (still trended), f10 and f23 (milder), f11 (wilder), f25 (frozen prices at most 48 hours).
- **Departure from the plan:** that table also showed what unchanged versions 2, 3, 4, 6 earn. In f06 and f13 their earnings were part of the reason to say the world did not yet match its name. No version with switches was run or read.
