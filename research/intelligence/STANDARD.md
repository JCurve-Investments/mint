# MINT's intelligence, learning and evaluation standards
Written 26 December 2026 for AP's brief of that day (Parts A, B and E). It sits on top of `research/standards/TEST_STANDARD.md`, adopted by AP on 24 December. **Running paper tests keep their own frozen rules, dates and pass marks.** Paper only.

One idea runs through everything: *a forecast is only intelligence if it adds something to what MINT's trend rule and a plain past average already say, and it is only useful if that addition is large enough to pay.*

## Part A. Predictive intelligence
### How every forecast is made
- Bitcoin is forecast at 00:00 UTC, gold at the last finished New York close. The program writes the forecast down hours later, and **the window it is about starts at the next close**, so no answer can be partly known.
- Three numbers are kept each time: MINT's own forecast, the simple baseline, and whether MINT dares to speak.
- Forecasts learn only from windows that are over. An outcome that touches the days between 1 July 2025 and the first scored day teaches nothing, because those months are locked.
- **Direction and risk are scored on days when the trend is on.** Only then can MINT act on them, and only there does a link mean something the trend rule did not already say. MINT's own direction forecast *is* the trend rule, so it cannot pass by itself: it is the bar a new forecast has to beat.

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
Made-up forecasts of known strength were laid over MINT's real past trades (`worth.py`). The planted forecasts are scored exactly like real ones, and the pass mark is the scored link that is worth **one point a year for the whole of MINT at the same yearly swing**, after costs, with the best gentle use. No pass mark was taken from MINT's past score. Where even near-perfect skill is worth about one point or less (three gold trade questions, because gold gives about one trade a year), there is no pass mark: the figure is tracked and never acted on. For the size of moves the 5% mark is a judgement, because its money value is close to nothing.
A new forecast is not part of this program. If one is ever proposed, it is registered as its own test and must beat the baseline **and** MINT's present forecast in the same row.

### AP's six success criteria, reviewed
| AP's criterion | Kept as | Why |
|---|---|---|
| More net profit at comparable risk | Gain at the same yearly swing, against the frozen twin | More size always earns more in good years. That is not skill |
| Keep 90% of the profit of exceptional winners | Hard rule before any lesson is tried: best tenth of finished trades, at least three | Can be checked at once on past trades; on new days it needs about three years to collect three such trades |
| Better confidence than a simple baseline | Gap no larger than an honest forecaster saying the same numbers would show 19 times in 20 | A baseline that always says the past share is already nearly honest, so "better" would reward noise. Honesty can be refuted, never proven |
| Save more than is given up | Follows from the gain at equal swing after costs; the accounts show both sides | Unchanged |
| Information beyond the trend rule | The link is measured on what the forecast adds, on days when the trend is on | Unchanged, now measurable |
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
3. **Reversed.** When its own trial days put the chance at 20% or less (after 60 days on which it acted), when all days together fall under 50%, at once when the trial has really cost 2% of the asset's book, or when three looks brought no proof. Not retried for 250 sessions.
4. **Confirmed.** Only by trial days, only after 250, 500 or 750 sessions, corrected for all looks and for every trial so far.

"Always hold half" follows a separate reading, the chance that the trend has stopped paying. It starts at 80% and ends under 50%. It goes before every other lesson, and the limits on days, trades, great winners, cost and waiting do not apply to it: a dead strategy has no winners to protect.

Lessons found in the past start their trial again at the launch. Only new days can confirm or undo them.

Every change is written with: what was learned, the evidence, the decision it changes, the date, the expected gain, and what later days say. A decision that was not written down in time counts as "no change".

### Nine abilities, each with a pass mark
Tested in made-up worlds where the truth is known (`worlds.py`, `tests/`), then followed on new days. The marks were set after practice worlds and before the reported ones, and are for Bitcoin. Gold is reported beside them: it trades so rarely that it learns far more slowly. Results: `abilities.json`.

| Ability | Test | Pass mark |
|---|---|---|
| Learns from finished decisions | A lesson worth 20 points a year of the book is planted | in force after 5 years in at least 60% of worlds |
| Tells mistakes from ordinary losses | 300 planted faults of five kinds; hundreds of honest losing trades | at least 95% found, at most 2% of trades wrongly blamed |
| Finds repeated success | A situation that deserves far more is planted (15% more there is worth 5 points) | in force after 10 years in at least 60% |
| Notices that a strategy is dying | The trend turns from its past reward to losing 30 points a year | warned within 4 years in at least 80%; at most one false alarm in 20 years, also when the trend earns half as much |
| Notices a changed market | The swing doubles from its usual level | noticed within 30 days in at least 90%; at most one false alarm a year |
| Confidence follows evidence | Lessons of random true worth | when it says 75% or more, at least 65% are truly useful; when it says under 25%, at most 35% |
| Refuses unreliable lessons | Nothing to learn | confirmed in at most 5% of worlds; cost at most 0.25 points a year of the book |
| Undoes what stopped working | A good lesson turns bad after 10 years | undone within 4 years in at least 90% |
| Knows that evidence is missing | All worlds; also a lesson of 1 point, too small to see | no trial under 100 days or 10 trades (dying strategy excepted); the small lesson is confirmed in at most 5% |

Passing these shows that the machine learns honestly. It does **not** show that real markets hold lessons worth learning. The confidence test is partly circular: its true lessons are drawn from the learner's own starting belief.

## Part E. Evaluation
| When | What | What may be said |
|---|---|---|
| Every day | records complete, in time, unaltered; accounts agree with Best MINT's log to 0.0003% | faults only |
| Every month | all scorecards, accounts since the start, lessons begun and undone | numbers with "collecting". No verdict, nothing turned into a yearly rate |
| After 12, 24 and 36 complete months | planned looks | the four words below |
| After 36 months | end, or a new test registered beforehand | |

- **Minimum observations.** 30 separate windows for direction, size and risk; 60 days on which the shadow really differed; 20 finished trades for the trade questions; 100 separate forecasts for the live news program. Overlapping days never count twice.
- **Statistics.** One-sided 5%, shared over nine judged skills and three looks (2.90 standard errors). For the shadow: the monthly gain over the frozen twin **at the same swing**, one-sided 5% over three looks (2.13 standard errors), and it must also beat both controls. Every look is worked out once, from whole months, and stored.
- **Words.** *Confirmed*: passes at a planned look on new days alone, survives doubled costs, and a second person rebuilds it. The program only ever prints "passes, waits for a second person's rebuild". A proven skill under the useful level is called "real but too small". *Lead*: at least an 80% chance of being above zero. *Cannot tell*: neither. *No*: even the hopeful end (95%) is below the minimum.
- **Risk failure, at once.** For the shadow: worst fall 3 points deeper than the twin's, or 2 points lost against it. It is then stopped at size 1 and stays in the record. For the portfolios: the limits in their own frozen rules.
- **Inconclusive.** "Cannot tell" changes nothing. It leads to more observation, never to looser marks. More than 5% of days with a remark, or without a forecast, means no verdict.
- **More observation** is justified for a lead that costs nothing to follow, or when the waiting time to the next look is under two years.
- **An upgrade may be proposed** only if all hold: confirmed at a planned look; at least half a point a year at equal swing; 90% of the best trades' profit kept; worst fall no more than 1 point deeper; gain not from one trade or one month; second person's rebuild agrees. It then becomes its own paper book, and AP decides. Nothing upgrades itself.
- **Days before the first scored day never count as proof**, however good they look.

## Honest limits
- Waiting times are in `standards.json`. A skill at the useful level needs between about 4 and more than 60 years of new days for an 80% chance to pass. Three years can catch very strong skill only. That is a fact about Bitcoin and gold, not about the program.
- The learner's rules were settled while looking at practice worlds (seed 77) and at MINT's past to June 2025. Two early faults were corrected there: it first took "hold more" for skill, and it first could not see a dying strategy. Two reviewers then read everything (26 December 2026) and found 28 points, among them pass marks in the wrong unit, a leak from the locked months and a misplaced gold cost. All were corrected, and the reported worlds use new seeds (79).
- FWD-V1 ends on 22 December 2027. From then on, or after 7 silent days, the program reads the same rule from FWD-LONG200, as FWD-REFINED does. That test must run until 2 January 2030. The move is made once and never undone.
- Corrected on 26 December 2026, before any scored day: a gold trade cost can no longer be missed when a close reaches Best MINT's log late, and the word for the market's state now turns to "stormy" at 1.4 times the usual swing instead of 1.5. That word is a report. It never sets a size.

## Pre-launch period
AP asked on 26 December 2026 for a start the same day, or a separate pre-launch period if that disturbs the protocol. It would: looks count whole months from 1 January 2027. So a second record runs beside this one, in `early/`, with the same program and rules.
- It starts on 26 December 2026 at 18:00 UTC with $10,000 and ends on 1 January 2027 at 00:00 UTC, like the paper accounts it is shown with.
- Sizes are written down a day ahead, so the first own size for Bitcoin is for 27 December. For gold it is for the first session after 28 December's close. Until then it equals Best MINT.
- **It never counts as proof**, no look is taken on it, and the official learner does not learn from it. The official record starts on 1 January 2027 as planned.
- `runs.json` in both folders shows the whole account, and Bitcoin and gold alone, each with its own $10,000: that asset's half of Best MINT, on twice its weight. On a day whose remark says that our recount differs, or that the source moved, the split between the two can be off; the whole is right.
