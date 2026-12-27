# Completeness audit of Round II (25 December 2026)
**Verdict.** Round II did what it promised in nearly every part, and the headline figures I recomputed from its saved series agree: pooled crash orders 1.02 (.17 by day, .20 by month), contracts .78, early pairs .13, crash dips 1.19, fast coin trading -11.48. The gaps are in review, in one unused rule of its own plan, and in two mechanisms nobody ever tried. "Points" are a year on the whole account; brackets hold the standard error.

| Investigation | Class | Best next experiment | Worth, my estimate | Data |
|---|---|---|---|---|
| Z, what Sharpe is needed | fully executed (arithmetic, agrees with Round I) | | | |
| A, nine release rules | fully executed; not reviewed, but negative, so little is at stake | | | |
| A10, Fed days follow the first minute | **limited by missing data**: 96 events in all | none before about 150 more Fed days; record only | .3 (10 at full size x 5% of money x half), 20% chance | no |
| B1, fast coin trading | fully executed; not reviewed, negative | | | |
| F, buying 5% dips | fully executed, replaced by crash orders | | | |
| S, stepping out of the hedged pair in a crash | **not independently reviewed** (lead, 17 event days) | same rule, second by second, on pairs outside the 12 used; then with orders that wait instead of race | .3 to .5, and only if a pair stays on an exchange; nothing for CORE | yes: single trades of coin and contract |
| T1 to T3, crash orders | passed, **not independently reviewed**: the fills on the new markets were seen only by their own team | second engine on raw minutes, one trade path per fill, one shared cash limit | keeps or removes .5 to 1; the largest value at stake | yes, 12 GB on disk |
| P: T, M, R1, R2, S, B | fully executed. R2 leaks (hours to a recorded close); it claims nothing | | | |
| P: W, weather contracts against a forecast | **limited by missing data**: promised, never run | forecasts issued before the event, against price | $1,000 to 4,000 a year, 15% | only if an archive of old forecasts answers |
| R3, N, event bids | fully executed and reviewed. Open: cancelled trades, queue | live record of the public tape and books | keeps or removes $3,000 to 7,000 a year | live only |
| A, C: fund reserve, catastrophe fund | fully executed; rebuilt by the challenger review | | | |
| D1 to D4, four other incomes | **not independently reviewed**; D4 (convertible and arbitrage funds) kept +3.2 (1.7), 1.4 without its share-market link | the same on funds of the kind not looked at, dead ones counted | .1 to .2 at 10% of money | partly; dead funds are missing |
| B, MINT without an exchange | fully executed and reviewed; cannot tell | | | |
| E, why funding fell | partly investigated: basis against funds and hedged coins, "can't be told apart" | none that changes a decision | 0 | |
| C1, C2, learner | **partly investigated**: one income that had died, no review, no test against simple stops or cash | task 2 is done (REPORT.md); next: the same rules on many real deaths, such as trend on 17 currencies and 21 indexes after 2004 | 0 income; on MINT's own incomes it cost .2 to 1.3 on their money | yes |
| C4, faster answers | partly: "a prior that shrinks" was promised, never done; no review | done, REPORT.md section 4 | time, not income | yes |
| V1, V2, runaway orders elsewhere | fully executed; not reviewed; both failed | leave when selling lasts over a second, on another exchange or years before 2021 | under .3 | partly |
| Challenger CORE, GROWTH | reviewed, **partly investigated**: the plan of the round said "weights by shrunken reward for risk"; the mix used hand-set weights | do what was promised: weights from shrunken figures, with a limit per exchange and company, Round I's exchange version in the race | .3 to 1 at equal risk | yes |
| Closed-end funds bought at an unusual discount, hedged (Round II auditor's gap 5) | **promising but never tested**. No entry of the 338 covers it either | gap against its own year, weekly, matched bond or share funds sold | .3 to .8 if it works, 15% chance: about .1 | about 24 municipal funds with asset values on disk; others from Yahoo, slowly |
| Gold event interactions (gap 7) | **promising but never tested** | one frozen rule on silver and miners | .1 to .2, 5% | yes |

## Faults and omissions
1. **Four survivors are two incomes.** T2 is half of T1. 94% of N's fills lie in events R3 also fills. After Holm over 38 I get T1, T2, N, R3b and R3 below .05; T3 is .23. Count two mechanisms, not four or five.
2. **T1's test is mostly not new time.** 98% of its points fall in 2020 or later, on crash days the rule had seen in other coins. New markets: yes. New crashes: 24 episodes. 2024 alone gives 2.8 against .75 in 2023. The ten best days make 40%.
3. **Rule 5 of the round asks for a skill-free copy of everything.** The learner has none, and it was compared only with a book known to have lost.
4. The learner's plan and code were committed at 18:10, its results at 18:12. The plan itself says the income "then lost". So the sign of the test was known when it was written.
5. The planning figure for CORE left out the 1% exchange failure its plan names (found by the reviewer).

## The 91 open ideas of earlier rounds, by why they should pay (`group.py`)
| Mechanism | Open | Above zero, of those with a figure | Reading |
|---|---|---|---|
| Reading news faster or better | 18 | 1 of 9 | closed in substance: A shows the price is done in seconds |
| Releases, calendar flows | 5 | 4 of 4, best 1.4 errors | small; month-end already runs on paper |
| Other trend rules and filters | 16 | 6 of 11, median .07 | same bet as MINT |
| Carry and hedged income | 9 | 4 of 6, median .4 | real, fading, needs an exchange |
| Options | 12 | 3 of 7 | selling fades; the forecast of volatility is real |
| Flows of others | 6 | 3 of 4 | first tests on fresh markets found nothing |
| Learners, clue mixes | 12 | 2 of 2 | nothing to learn from |
| Sizing, stops, exits | 13 | 10 of 12, median .3 | leftovers of a large search |

**Worth reopening, four, not five:**
1. **CARRY-K6 / FUNDING-PARK, a different hypothesis:** hold funding by the rate printed on the screen, not by its past average. Round II's learner failed exactly here (it dropped the reserve). .3 at most since 2022.
2. **V2-V3, a different use:** the option forecast of volatility is 13 to 17% better, confirmed on ether. As sizing it lost. Try it as the size of the crash orders' depth, or as the fall forecast in the portfolio. .1 to .3.
3. **DIR-H1, a better experiment:** weekly trend on coins other than Bitcoin, .83 (.36), was the best single clue of 25. Round II's contract panel now has dead contracts, funding and spreads in one place (whether the old test charged funding I could not check). Prior is low (it lost in 2023): .1 to .3.
4. **LIQUIDATION, new information:** Round II found that market-wide falls pay and lone ones do not. Liquidation data as the gate instead of prices. Blocked until the free days reopen, by their own answer about mid January 2027.

I would not reopen anything on headlines, chart rules or more learners.
