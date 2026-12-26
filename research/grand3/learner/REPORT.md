> **After review, 25 December 2026:** T1 is .95 (.35) at equal swing, half of it known momentum among factors; T3 does not pass; nothing in it helps MINT today. See ../review/minds/REVIEW.md. The text below is the team's own and was not changed.

# A learner that notices death but keeps slow incomes (25 December 2026)
Data to 30 June 2025. **One point = 1% a year at a 10% swing (.1 Sharpe).** Brackets hold one standard error, from one-year blocks with all incomes together. PLAN.md and the frozen choice were committed before the confirmation families were opened.

## Answer
1. **Two parts, not one.** *Who gets the money* matters more than *when to stop*. Sharing a family's money by believed Sharpe added 1.46 (.37) points on families never opened for this question. Stopping alone added .43 (.26), and that pass is borderline.
2. **A simple rule is as good today.** Sharing by the plain average of the last 3 years did 1.02 (.36). The filter's lead over it, .44 (.18), was all earned before 2003 (.08 (.26) for 2003 to 2014, .04 (.25) since). **Recommendation: share by the 3-year average, renewed quarterly; use the filter only as a paper monitor.**
3. **For MINT's engines nothing changes.** Since 2022 the filter would never have left MINT, either reserve, either crash book or SHRIX: cost 0, protection 0. It left only the funding book (28% of days, +.2 (error about .4) on its own money).

## Data: 212 admitted incomes, 57 that later died
Kenneth French's library and openassetpricing.com are refused by the network. Used instead: Global Factor Data (153 published US share anomalies, daily, from 1950, with publication years), 17 currency trends, 22 index trends, 64 coin signals, 22 raw material and gold trends, 15 currency carries, funding on 30 coins, 31 sector funds. Built 354; admitted 212 (5 years of history, coins 2, t of 2). After the fact 57 died, 89 lived, 66 are unclear. Development 95 (9 families), confirmation 117 (11 families). Real deaths include accruals (1989 to 2000), investment and debt issuance (1998 to 2008), currency trend (1985 to 2015), residual momentum (2005), copper and platinum trend (2008).

## Registered tests (one look, Holm over three)
| Test | Result | Holm p | Word |
|---|---|---|---|
| T1 share by filter less HOLD | **+1.46 (.37)**; share anomalies 1.51 (.39), the rest 1.42 (.43) | <.001 | pass |
| T2 same less share by last 3 years | +.44 (.18) | .017 | pass, but nothing since 2003 |
| T3 stop filter less HOLD | +.43 (.26); since 2003 .84 (.24) | .0445 | **pass by a hair**: other random seeds give .052 and .057, longer blocks .06 to .09. Treat as promising, not proven |

T1 holds in every period, but costs decide it: twice the switching cost .95 (.38), four times -.08 (.40).

## Rules compared (points less HOLD; the last three columns are confirmation)
| Rule | Development | Confirmation | Living income kept | Dead incomes earn (HOLD -2.7) | Months to first stop |
|---|---|---|---|---|---|
| Share by filter | 1.26 (.30) | 1.46 (.37) | 131% | -.9 | 14 |
| Share by last 3 years | .77 (.40) | 1.02 (.36) | 117% | -1.2 | 21 |
| Stop by filter | .43 (.25) | .43 (.26) | 97% | -1.1 | 26 |
| Stop after a fall of 30%, back after a good quarter | .08 (.13) | .26 (.14) | 106% | -2.4 | 33 |
| CUSUM, back / for good | -.06 / -.53 | -.06 / -.90 | 84% / 40% | -1.2 / -1.1 | 55 / 46 |
| Last 6 months above zero | -2.06 (.39) | -1.65 (.42) | 67% | -2.6 | 2 |
| BAYES 50% / 95% | -.99 / -3.76 | -.91 / **-2.20 (.61)** | 78% / **27%** | -2.1 / -.3 | 5 / 0 |
| Cash | -5.57 (.92) | -2.99 (.71) | 0 | 0 | 0 |

- **Round II's 95% mark is refuted as a general rule:** it throws away 73% of living incomes.
- **A stop must be reversible.** The same filter without return lost 3.2 (.75) on development.
- **No gain from:** brothers of the family (.41 against .43: they share the same noise), publication year (.41), a 10% probe (.38; paper measuring is free, so a probe is worth paying for only where fills cannot be simulated), a hedge of two experts (-1.2 to -1.9).
- **The cause:** for currency carry the interest gap says nothing about death (.0). For coin funding a 7-day rate switched 20 times a year and lost 4.0. With a gap (in above 5%, out below 0) it made 2.2 (.9) against .9 for the filter. Seen data, a lead only.

## The hard limit
Telling a dead income from a living one needs time in proportion to 1 / Sharpe squared. The best possible rule, with one false alarm in 20 years, needs this many months:

| Sharpe falls from | .5 | 1 | 1.5 | 2 | 3 |
|---|---|---|---|---|---|
| to 0 | 80 | 40 | 25 | 17 | 10 |
| to -.5 | 40 | 25 | | 12 | |

On the 57 real deaths the filter took 23 months (middle case) where theory allows 15. In clones where all incomes die it saved .64 points; a rule told every true level saved .83, perfect knowledge 1.86. **So most of the loss is the limit, not the rule.** Only better evidence helps: less noise, more independent bets, or a cause read directly.

## Clone worlds (diagnosis; points less HOLD, scored on true averages)
| | Steady | Half die | All die | Reversing | Slow fade | Crash, recovery | Cost shock | All linked | False signal | No signal |
|---|---|---|---|---|---|---|---|---|---|---|
| Stop filter | -.5 | .1 | .6 | 4.8 | .0 | -.6 | 2.3 | .6 | .8 | -.2 |
| Share by filter | 1.1 | 3.3 | 1.5 | 5.5 | 1.1 | 1.1 | 2.8 | 1.0 | .4 | -.3 |
| Share by 3 years | 1.0 | 3.1 | 1.6 | 5.5 | 1.1 | 1.0 | 2.9 | 1.1 | .5 | -.3 |
| BAYES 95% | -8.8 | -5.3 | -1.6 | 2.9 | -4.1 | -8.9 | .6 | -.9 | 1.8 | -.2 |

A stop costs .5 to .6 points while nothing dies and pays only when the dead income turns negative. Placebo: the filter's stops moved to other years lose .7 to 1.0 on real data.

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | A prior learned from other families beats a guess | Fit by likelihood, 9 families | -2.93 (.40), 15 switches a year | It learned links from day to day, not life and death; costs ate them | Fix the death rate at one in ten years | +.43 (.25) |
| 2 | More evidence helps (family, publication, probe) | 30 variants | All .3 to .5 | Family noise is shared; settings do not matter | Use belief for sizes, not only for stops | 1.26 (.30) |
| 3 | The gain is the filter's | Plain averages as rivals | .72 to .77 | Half or more is plain sharing | Harder rival written into T2 | T2 .44 (.18) |
| 4 | Clones: what can be had? | 10 worlds, told-levels rule | 77% of the possible | Limit binds | Frozen, one look | Table above |
| 5 | Usable for MINT | Seven engines | Nothing stopped; reserve deaths take years | Returns are too slow a witness | Print the cause beside the word | MONITOR.md |

**Faults mended.** The likelihood prior above; a crash in the leave-one-family table, found on the dry run; two "doubtful" marks: 35% gave false doubt within three years to 84% of incomes at half of MINT's Sharpe, now 50%.
**Limits.** Turnover of the anomalies is my assumption (PLAN.md); today's costs in all years; anomalies before publication were not tradable, so this tests a rule, not an income. Development and confirmation share calendar years and one share market. Closed sector funds are missing. "Dead" is set with hindsight. Sharing among MINT's four engines gave +2.6 (1.2) since 2022, on seen data and mostly by more crash orders, whose size is capped: not a finding.
**Untested:** sharing by 3 years with quarterly renewal on fresh data (seen data: .88 and 1.01); the monitor after June 2025.
**Files:** MONITOR.md (specification), build.py, rules.py, c1 to c3.py, worlds.py, limit.py, confirm.py, fragile.py, engines.py, extra.py, last.py, out/*.json.
