# MINT's intelligence, learning and evaluation standards
Written 26 December 2026 for AP's brief of that day (Parts A, B and E). It sits on top of `research/standards/TEST_STANDARD.md`, adopted by AP on 24 December. **Running paper tests keep their own frozen rules, dates and pass marks.** Paper only.

One idea runs through everything: *a forecast is only intelligence if it adds something to what MINT's trend rule and a plain past average already say, and it is only useful if that addition is large enough to pay.*

## Part A. Predictive intelligence
### How every forecast is made
- Bitcoin is forecast at 00:00 UTC, gold at the last finished New York close. The program writes the forecast down hours later, and **the window it is about starts at the next close**, so no answer can be partly known.
- Three numbers are kept each time: MINT's own forecast, the simple baseline, and whether MINT dares to speak.
- Forecasts learn only from windows that are over. Outcomes between 1 July 2025 and the first scored day teach nothing, because those months are locked.

### The eight capabilities
Exact questions, baselines, pass marks, worth and waiting times for Bitcoin and gold are in `standards.json` (built by `standards.py`).

| # | Capability | Question | Horizon | Simple baseline | What MINT has today |
|---|---|---|---|---|---|
| 1 | Direction | Higher 5 days on? | 5 days | past share of rises | trend on or off |
| 2 | Size of move | How large, up or down? | 5 days | 365-day swing | 20-day swing |
| 3 | Trend continuation | Does waiting for the rule's exit beat leaving now? | to the exit | past share | strength of the trend |
| 4 | False breakout | Will this new trade lose after costs? | whole trade | past share of losers | swing high or low |
| 5 | Profit after costs | What will this trade earn per unit of swing? | whole trade | past average | average of its swing group |
| 6 | Risk | A close 10% (gold 4%) lower within 10 days? | 10 days | past share | that share, given today's swing |
| 7 | Honest confidence | Does "60%" happen 60 times in 100? | as above | always the past share | chances stated in 1, 3, 4, 6 |
| 8 | Knowing when it can't know | Has this forecast beaten the baseline by more than chance? | as above | always speaking | silence below 95% certainty |

### The score
**Link** (1, 3, 4, 5, 6): correlation between what the forecast adds to the baseline and what the baseline missed. It is zero for a forecast that only repeats the baseline. **Skill** (2): how much smaller the error of the stated sizes is. **Gap** (7): average distance between said and came. Hit rate is shown but never judged.

### Where the pass marks come from
Made-up forecasts of known strength were laid over MINT's real past trades (`worth.py`). The pass mark is the link that is worth **one point a year for the whole of MINT at the same yearly swing**, after costs, with the best gentle use. No pass mark was taken from MINT's past score. Where even near-perfect skill is worth about one point or less (three gold trade questions, because gold gives about one trade a year), there is no pass mark: the figure is tracked and never acted on.
A new forecast must beat the baseline **and** MINT's present forecast in the same row.

### AP's six success criteria, reviewed
| AP's criterion | Kept as | Why |
|---|---|---|
| More net profit at comparable risk | Gain at the same yearly swing, against the frozen twin | More size always earns more in good years. That is not skill |
| Keep 90% of the profit of exceptional winners | Hard rule before any lesson is tried: best tenth of finished trades, at least three | Can be checked at once on past trades; on new days it needs about three years to collect three such trades |
| Better confidence than a simple baseline | Gap at most 5 points and no larger than the baseline's | A baseline that always says the past share is already nearly honest, so "better" alone would reward noise |
| Save more than is given up | Losses avoided divided by profit given up, above 1 after costs; both shown | Unchanged |
| Information beyond the trend rule | The link is measured on what the forecast adds | Unchanged, now measurable |
| Report every improvement | Every row, also failures, with its error | Unchanged |

A direction hit rate, a news label score or a good volatility forecast never counts as profit.

## Part B. Adaptive learning
### Frozen twin and shadow
- **Frozen twin:** Best MINT's own official paper log (FWD-V1). No second copy is started and nothing is written to it.
- **Adaptive shadow:** the same decisions, times a size between 0.5 and 1.15 that the learner sets one day ahead. It lives in `live/` on its own branch and cannot reach any portfolio.
- **Controls:** (a) a learner without information, the same program fed with situations from 400 days earlier; (b) Best MINT at the shadow's own average size, with no learning; (c) T-bills.

### What it may learn
Nine lessons per asset and no others: hold half, or 15% more, when the market is *stormy*, when the trend is *young*, when it is *weak*, after following it has *lost* for 120 days; and hold half *always*, if the trend seems dead. All five situations are readings MINT already has. The range is small on purpose.

### Life of a lesson
1. **Watching.** Evidence is the gain at equal risk on Best MINT's finished days. Before any evidence a lesson is worth 0, give or take 2 points a year of that asset's book.
2. **On trial.** Needs 100 days and 10 trades of experience, an 80% chance of being useful, and 90% of the best trades' profit kept. One lesson per asset at a time. Its size grows with the evidence in quarter steps.
3. **Reversed.** When its own trial days put the chance at 20% or less (after 60 days on which it acted), when all days together fall under 50%, or at once when the trial has cost 2% of the asset's book. Not retried for 250 sessions.
4. **Confirmed.** Only by trial days, only after 250, 500 or 750 sessions, corrected for all looks and for every trial so far.

"Always hold half" follows a separate reading, the chance that the trend has stopped paying. It starts at 80% and ends under 50%.

Every change is written with: what was learned, the evidence, the decision it changes, the date, the expected gain, and what later days say. A decision that was not written down in time counts as "no change".

### Nine abilities, each with a pass mark
Tested in made-up worlds where the truth is known (`worlds.py`, `tests/`), then followed on new days.

| Ability | Test | Pass mark |
|---|---|---|
| Learns from finished decisions | A lesson worth 20 points a year of the book is planted | in force after 5 years in at least 60% of worlds |
| Tells mistakes from ordinary losses | 300 planted faults of five kinds; hundreds of honest losing trades | at least 95% found, at most 2% of trades wrongly blamed |
| Finds repeated success | A situation that deserves more is planted (worth 5 points) | in force after 10 years in at least 60% |
| Notices that a strategy is dying | The trend turns from its past reward to losing 30 points a year | warned within 4 years in at least 80%; at most one false alarm in 20 years, also when the trend earns half as much |
| Notices a changed market | The swing doubles from its usual level | noticed within 30 days in at least 90%; at most one false alarm a year |
| Confidence follows evidence | Lessons of random true worth | when it says 75% or more, at least 65% are truly useful; when it says under 25%, at most 35% |
| Refuses unreliable lessons | Nothing to learn | confirmed in at most 5% of worlds; cost at most 0.25 points a year of the book |
| Undoes what stopped working | A good lesson turns bad after 10 years | undone within 4 years in at least 90% |
| Knows that evidence is missing | All worlds; also a lesson of 1 point, too small to see | no trial under 100 days or 10 trades; the small lesson is confirmed in at most 5% |

Passing these shows that the machine learns honestly. It does **not** show that real markets hold lessons worth learning.

## Part E. Evaluation
| When | What | What may be said |
|---|---|---|
| Every day | records complete, in time, unaltered; accounts agree with Best MINT's log to 0.0003% | faults only |
| Every month | all scorecards, accounts since the start, lessons begun and undone | numbers with "collecting". No verdict, nothing turned into a yearly rate |
| After 12, 24 and 36 complete months | planned looks | the four words below |
| After 36 months | end, or a new test registered beforehand | |

- **Minimum observations.** 100 separate windows for direction, size and risk; 20 finished trades for the trade questions; 100 separate forecasts for the live news program. Overlapping days never count twice.
- **Statistics.** One-sided 5%, shared over nine judged skills and three looks (2.90 standard errors). For the shadow: the monthly gain over the frozen twin, one-sided 5% over three looks (2.13 standard errors), and it must also beat both controls.
- **Words.** *Confirmed*: passes at a planned look on new days alone, reaches the minimum, survives doubled costs, is rebuilt by a second person. *Lead*: at least an 80% chance of being above zero. *Cannot tell*: neither. *No*: even the hopeful end (95%) is below the minimum.
- **Risk failure, at once.** For the shadow: worst fall 3 points deeper than the twin's, or 2 points lost against it. It is then stopped at size 1 and stays in the record. For the portfolios: the limits in their own frozen rules.
- **Inconclusive.** "Cannot tell" changes nothing. It leads to more observation, never to looser marks. More than 5% of days with a remark means no verdict.
- **More observation** is justified for a lead that costs nothing to follow, or when the waiting time to the next look is under two years.
- **An upgrade may be proposed** only if all hold: confirmed at a planned look; at least half a point a year at equal swing; 90% of the best trades' profit kept; worst fall no more than 1 point deeper; gain not from one trade or one month; second person's rebuild agrees. It then becomes its own paper book, and AP decides. Nothing upgrades itself.
- **Days before the first scored day never count as proof**, however good they look.

## Honest limits
- Waiting times are in `standards.json`. At the minimum level most skills need 3 to 30 years of new days to be confirmed. Three years can catch strong skill, weak skill can only be described.
- The learner's rules were settled while looking at practice worlds (seed 77) and at MINT's past to June 2025. Two early faults were corrected there: it first took "hold more" for skill, and it first could not see a dying strategy. The reported worlds use new seeds (78).
- If FWD-V1's log ends (365 days at most), the twin moves to FWD-LONG200's copy of the same rule, as already written in FWD-REFINED's rescue rule. That is a new version and needs a new freeze.
