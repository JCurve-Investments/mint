# Hidden bank 4: plan, written before any code (29 December 2026)
Read: fusion/BRIEF.md, exam3.py for interface and helpers, stats.py, realism.py, the heads of the four older generators (to avoid their mechanisms). Not read: PREREG, reviews, results, exam3's reports.
## Three price mechanisms (h % 3)
- **S splitting tree.** The whole history is one span with one budget of swing. A span is cut at a random point; the budget is shared unevenly, and the move of the whole is shared out with a random shift at the cut. This goes on down to the hour. No forward simulation and no state. Shifts at larger spans can be a little larger than chance.
- **N news that spreads.** Stories arrive at random. Each spreads at its own speed (days to more than a year), with its own profile (early, even or late). The drift is the sum of all stories. Each story also starts a dispute that lifts the swing and fades at its own speed.
- **T traders with thresholds.** Many traders, each with an own threshold. Followers and contrarians turn when price has moved by their threshold from the last extreme, and work the order over hours to months. Swing rises with the trading of recent hours, days and months.
None is a bootstrap, GARCH, Hawkes, multifractal Markov switching, look-alike days, camp-copying, rough swing, order flow against depth, or drift that is an AR sum.
## Shape
- A phase lasts 5 to 400 days, drawn evenly on the log scale. Its move is laid over all its days by a smooth random profile (early, late, humped, hollow), symmetric in time, so on average neutral. No gamma lumps.
- Only events that are sudden by name (crash, squeeze, failure) come within hours.
## Realism target
o1 medians near the median of real three-year spans to June 2025: swing, tails, memory, 30-day variance ratio, entries a year, pace with signal on and off. If they cannot all be met, prefer the side less friendly to trend rules.
## Discipline
No return, fall or rank of any trading version is computed for reading. Version 6 is run for finiteness only: pass or fail.
Checks: repeatable, finite, high/low, no shared path, day falls beyond 50% rare, under 60 ms, trend lengths, neutral profile. Then FROZEN.txt.
