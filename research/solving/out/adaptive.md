# Root cause 5: "MINT sees and does little" (adaptive intelligence)
28 Dec 2026. Tags: [E] measured here, or a named MINT study (taken from project notes unless a file is named). [A] reasoning. [U] unresolved. "(extract)" = seen only in a search result.
**Link** = correlation between a clue and the next result. **Reward** = yearly return per unit of swing. Reward +0.10 is about +1 point a year at a 10% swing.

## Short answer
**MINT's main shortage is independent cases, not cleverness.** Even a perfect learner, told the true odds, gains almost nothing (+.02 reward in ten years) with MINT's two sources and about 16 trades a year [E, simulation]. Three things change that:
1. Learn what gives fast answers: fills, costs, swings, faults.
2. Judge one idea across many **unrelated outcomes**, not merely many symbols.
3. Record dated forecasts now, because old ones cannot be recreated honestly.

## A. Why MINT learns so little
| Why | Deeper mechanism | Class |
|---|---|---|
| Few lessons | About 15 Bitcoin trades and 1 gold trade a year [E, BOTTLENECK-1] | MINT's own limit |
| Many markets do not mean many lessons | One rule in 416 markets counts as about 9 (E1). Shared money and fear move them together | Universal for shared moves; MINT's own limit for what it chooses to watch |
| Each lesson is faint | At a link of .05 the clue explains 0.25% of the outcome. Competition removes loud clues | Universal in liquid markets; UNTESTED in small niches |
| Lessons expire | Payers and rivals change. Slow proof may arrive after the edge has gone | Change is universal; its speed is unknown |
| It observes but cannot experiment | No small order can replay Bitcoin under other conditions. It **can** test fills, waiting and venues | Universal for direction; MINT's own limit for execution |
| Learns only from trades taken | **Mostly a false barrier.** Prices after a skipped trade are visible; fills on unsent orders are not | MINT's own limit |
| No private information | It has no customers, orders or network | Universal for an outsider; its own dated records are the substitute |

**Made-up markets do not help:** they reuse the same real past. Clones gained +8.7 on futures made from their training weeks and -0.4 on other weeks [E, CLONE-1].

## B. E1: how many independent markets are there?
Weekly Wednesday moves, all before 1 July 2025. No profit was calculated. Two measures: **learning count** (eigenvalue participation ratio, sampling noise removed) and **holding count** (from the variance of the average).

| Set | Markets | Learning count | Holding count | Panic week: learning / holding |
|---|---|---|---|---|
| Coins, 2022-25 | 10 | 2.0 | 1.4 | 1.2 / 1.1 |
| Futures, currencies, indexes, 2010-25 | 26 | 8.7 | 4.5 | 4.1 / 2.4 |
| Wide Yahoo set, 2010-25 | 416 | 6.6 | 3.2 | 2.4 / 1.8 |
| Everything, 2022-25 | 449 | 8.2 | 3.7 | 2.7 / 2.0 |

- Panic = worst 10% of weeks by an equal-weight index, with moves measured from the normal average. Most of the drop is not a special panic effect: a plain bell-curve world with the same links gives almost the same counts (2.6 instead of 2.4 in the wide set).
- Two-week moves agree. Three-year blocks range from 4.0 to 9.1 in the wide set.

### What matters for learning: outcomes of one rule across markets
Trend = direction of the past four weeks applied to the next week. Only the links between markets' outcomes were used. Ranges are 90%.

| Set | Trend on raw moves | Trend after removing 3 common factors | A separate random clue per market |
|---|---|---|---|
| Coins (10) | 2.7 (2.1-4.0) | 6.6 (4.2-16) | about 10 |
| Futures and others (26) | 10.9 (8.3-13.5) | 13.8 (11-17) | about 26 |
| Wide set (416) | **9.2 (6-14)** | **50 (31-89)** | about 416 |
| Everything (449) | 14.7 (11.5-20) | 51 (37-83), one year only | about 449 |

In panic weeks the wide set falls to 5 on raw moves and 28 after removing common factors.

**Meaning**
- Going from 26 to 416 symbols adds **no** independent evidence for a plain trend rule.
- Removing shared moves gives about five times more. The hedge used only earlier years.
- The best evidence comes from clues that **differ by market**: a coin's own unlock, a company's own offer, one event's own error. The last column is a ceiling, since real clues also overlap.

| True link | 1 market | 9 (raw trend) | 50 (neutral) | 200 (own clue) |
|---|---|---|---|---|
| .05 | 60 years | 6.7 | **1.2** | 0.3 |
| .03 | 168 | 19 | 3.4 | 0.8 |
| .02 | 377 | 42 | 7.5 | 1.9 |

*Weekly decisions, 80% chance of proof, one test. The last column is arithmetic [A].*

**Limits.** The shares appear to be today's survivors, so failures are missing. Coins cover 3.5 years without Bitcoin. Futures joins may add noise; extreme moves were capped. Neutral trading needs short positions and many small orders. This counts **learning opportunities, not profit**.

## C. E2: when does learning beat equal shares?
Made-up streams. Half the sources never worked. Real ones die at 15% a year. Numbers are gains in reward over fixed equal shares, for the whole period, at equal risk. "Ideal" knows the true odds. "Pooled" must learn them and shrinks each source toward the family average.

| Sources x decisions each a year | Link | 3 years: ideal / pooled | 10 years: ideal / pooled |
|---|---|---|---|
| 2 x 12 (like MINT) | .10 | .00 / -.06 | +.02 / -.01 |
| 10 x 52 | .05 | +.01 / -.08 | +.05 / -.01 |
| 10 x 52 | .10 | +.08 / -.05 | +.18 / +.10 |
| 20 x 250 | .05 | +.15 / +.02 | +.32 / +.23 |
| 50 x 250 | .02 | +.03 / -.16 | +.09 / -.02 |

### Decisions a year needed **per source** for a gain of +0.10
| Link | Learner | One source: 3 / 10 years | 10 sources: 3 / 10 years | 50 sources: 3 / 10 years |
|---|---|---|---|---|
| .02 | pooled | 5,000 / 5,000 | 5,000 / 2,500 | 2,500 / 1,000 |
| .05 | ideal | 1,000 / 500 | 250 / 250 | 250 / 52 |
| .05 | pooled | 1,000 / 500 | 500 / 250 | 500 / 250 |
| .10 | ideal | 250 / 100 | 100 / 52 | 52 / 12 |
| .10 | pooled | 250 / 250 | 250 / 52 | 100 / 52 |

*Coarse grid. Many sources reach +0.10 more easily partly because their total reward is larger.*

**So K of about 10 to 20 is a sensible minimum, with at least 52 independent decisions each at a link of .10, or 250 at .05. At .02, learning is close to hopeless.**

### Noticing a dead edge
One false alarm allowed in ten years of each working edge.
| Reward before it died | Alarm within 1 year | Within 3 years | Middle delay |
|---|---|---|---|
| **0.8 (MINT's plan)** | **28%** | 73% | 1.9 years |
| 1.0 | 38% | 82% | 1.3 years |
| 2.0 | 66% | 98% | 0.7 years |
| 3.0 | 88% | 100% | 0.5 years |

Part of the first column is simply the 10% false-alarm rate. An 80% chance within a year needs a reward near 2.6: about **680 decisions a year at .10, 2,700 at .05, 17,000 at .02**, all on that same edge. More sources help only if they die for the **same reason**. Stricter alarms take longer: earlier MINT work found 39 to 40 months [E, ACADEMY-1, GRAND-3].

### Where learning does not help
- **Sources equally good and lasting:** the ideal gain is zero, and practical learners usually lose .03 to .5 by chasing noise.
- **MINT today**, or any links near .02 at weekly speed.
- **Sources sharing shocks:** at a shared link of .2, going from 10 to 50 sources adds almost nothing at weekly speed.
- **Short, thin records:** pooling often lost to equal shares. A simple works-or-dead model did better there.

Outside evidence agrees: none of 14 optimising methods consistently beat equal shares ([DeMiguel and others](https://ideas.repec.org/a/oup/rfinst/v22y2009i5p1915-1953.html), extract).

## D. Fast and slow lessons
| Question | Cases needed | Speed |
|---|---|---|
| Is a price feed wrong? | Often one comparison | Same day |
| Fill rate, within 10 points | 165 fills | Months |
| Slippage saving of .02% (spread .10%) | 196 pairs | Months |
| Useful forecast of swing (link .20) | about 200 days | Under a year |
| Forecaster truly 10 points better than a 50/50 market | 785 separate questions | 1-3 years if broad |
| Only 5 points better | 3,140 | Many years |
| Direction, link .05 | 3,140 decisions | 60 years on one weekly market |

*80% power [A, arithmetic; spreads and overlap are assumptions].*

Better swing forecasts improve **risk reports**; resizing by them cost 3.7 to 5.1 points [E, RESURRECT-1].

### What could a brain honestly know?
| | Today's MINT | With solutions 1 to 5 below |
|---|---|---|
| **1 year** | Its costs and data faults | Fill rates, venue choice, swing quality; whether an event reader is badly calibrated |
| **3 years** | Still not whether trend works | Whether a neutral family with link near .03 to .05 exists; whether a reader beats the market by 10 points |
| **10 years** | A dead trend, probably; weak lessons, no | Which families deserve money, if there are 10+ sources with 52+ decisions each |

## E. What is missing, ranked, and the solutions
Scores: profitability / drawdown / yearly consistency / prediction / adaptive learning (0-3). Benefits are my shrunken guesses [A], in points a year. They overlap with other teams' figures: do not add.

**Missing, in order:** (1) independent cases; (2) execution experience; (3) its own dated records; (4) unrelated payers; (5) calibrated event reading; (6) dying-edge warning; (7) a cleverer model.

### 1. Fast-feedback brain (fills, costs, waiting time, swings, faults)
- **Benefit:** +.1 to +.5, centre +.3 (part of the known cost saving). **Scores:** 1/1/1/0/3.
- **Evidence:** halving costs is worth about 1.1 [E, GRAND-4]. Fast cases (section D).
- **Past:** patient orders gave about .1, because savings per order are tiny and MINT trades rarely.
- **Needs:** intended price, venue, order type, fee, result, missed orders.
- **Test:** paired live quotes, 200 pairs for .02%. Pass: lower 95% bound above zero after misses. 3-12 months. Running tests stay frozen.
- **Could fail:** paper fills flatter, because nobody reacts to an imaginary order.
- **Priority:** 1, high feasibility.

### 2. Judge families across unrelated outcomes, with pooling
- **Benefit:** 0 to +1, centre +.2. **Scores:** 1/1/1/2/3.
- **Past:** training on 19 futures and testing on 22 markets gave -.015 [E, EDGE-1]; 21 futures had a best link of .014, with .051 needed for proof [E, Clones V2]. With about 10 effective markets they could reject large links, not small ones.
- **Needs:** prices including dead companies and coins; borrowing and trading costs.
- **Test:** choose **one** mechanism and one clue first. Measure its link after removing common factors, on markets **and years** never used. Pass: Holm-corrected lower bound above the cost break-even (about .017 for futures; unknown for shares). Fifty effective markets give 80% power at .05 in 1.2 years and at .03 in 3.4. Weeks if unused history exists; forward otherwise.
- **Could fail:** neutral clues may be smaller and dearer to trade. Deeper: large neutral funds compete there, and their forced exits link "neutral" positions: 50 becomes 28 in panic.
- **Priority:** 1 for research, medium feasibility. First candidates: token unlocks, small commodity markets.

### 3. Dated ledger of **every** decision and event
- **Benefit:** 0 directly; prevents false lessons. **Scores:** 0/1/1/1/3.
- **Contents:** what was known and when; forecast probability; action or skip; suspected cause (a guess); result at fixed times.
- **Evidence:** suppliers rewrite old values [E, GRAND-4]; MINT once deleted 125 of 471 forecasts and learned from later facts [E, MI-1, repaired].
- **Past:** 38 trades were only 16 episodes [E, MI-1].
- **Test:** process only. Pass: 99% of decisions stamped before the outcome, no silent edits, a second program rebuilds any day. 3 months.
- **Could fail:** thousands of skipped trades look like thousands of lessons. Deeper: they share one market move, so count episodes, not rows.
- **Priority:** 1, high feasibility.

### 4. AI event reader, scored on dated forecasts
- **Benefit:** 0 now; 0 to +.5 later, centre +.1. **Scores:** 1/0/0/2/3.
- **Evidence:** MINT's reader identified event type correctly 98.3% and novelty 97.5% of the time, interim, 121 headlines. Direction was 58.2% against MINT's 55.7%, while always saying "down" scored 67% [E, news-reader report]. **It reads well; it has not shown foresight.**
- **Past:** news as bet size failed, but could not see links of .10 or less [E, CONF-1].
- **Test:** **forward only**, because models can recall the past even when told not to ([Memorization Problem](https://arxiv.org/html/2504.14765v2), extract). Ask narrow questions with clear answers ("approved by Friday?"), save the market's probability at the same moment, and use a proper score. Pass: beats the **market price**, not 50%, with the lower bound above zero after costs, at 785 independent questions.
- **Could fail:** prices already hold the news. Deeper: rivals run similar models. Each new model version also needs its own record.
- **Priority:** 2, medium feasibility.

### 5. Tiny real orders as experiments (**owner's decision only**)
- **Benefit:** 0 directly; settles whether the event-bid and crash-order incomes are real. **Scores:** 1/0/1/0/3.
- **Test:** randomise waiting time or venue among otherwise equal orders, within a fixed loss limit. About 165 fills give the rate within 10 points. 200 orders of $50 at .5% cost about $50, plus price losses [A].
- **Could fail:** tiny orders fill better than useful sizes. Deeper: size changes rivals' behaviour. It teaches **nothing** about direction.
- **Needs:** country, legal access, written permission. **Priority:** 2.

### 6. Early warning for a dying edge (warning only)
- **Benefit:** 0 to +.3; mainly a shorter long loss. **Scores:** 0/2/1/0/2.
- **Evidence:** at MINT's reward only 28% are noticed in a year. Pool only edges with one payer. Also watch the **cause** (who pays, funding) [A].
- **Past:** stopping after losses cost more than it saved [E, ACADEMY-1].
- **Test:** at most one false alarm in ten made-up years, rules frozen first.
- **Could fail:** it fires at the bottom. Deeper: bad luck and death look the same with few trades.
- **Priority:** 3, high feasibility.

### 7. Learner that shares money among sources: **later**
- **Benefit:** 0 now. **Scores:** 1/1/1/0/3.
- **Past:** sharing among similar incomes gained +.95 (.35) [E, GRAND-3], but MINT has one of each kind. Its trade learner gave -.06 (.10) on Bitcoin.
- **Gate:** at least 10 live sources, each with 52+ independent decisions a year and evidence of links near .10, or 250+ at .05. Until then use equal **risk** shares. FWD-LEARN runs on.
- **Could fail:** it chases recent winners. Deeper: differences between sources are smaller than their noise.
- **Priority:** 4.

### Not recommended as a source of edge
More clones, larger models or finer settings on the same Bitcoin and gold prices. Simulations are for finding faults.

## F. Order of work
Now: 3 and 1. Next: pick one market-specific mechanism (2) and save event questions with market prices (4). Owner: 5, yes or no. Money sharing (7) only after its gate.

**What would change my mind:** one proven source with a link of .10 or more and 250+ independent decisions a year. Learning then pays alone.

## Limits
The simulation uses bell-shaped noise, sudden deaths, equal links and no costs, so real learning is probably harder. Nothing here shows that a profitable clue exists.

Files: `adaptive_e1*.csv`, `adaptive_e2*.csv`, `adaptive_learning_speed.csv`; code and output in `adaptive_code/`.
