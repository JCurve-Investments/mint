# A different engine: plan, 2 January 2027, before any result
Barrier 11 (problems 3, 5, 6). Paper only; nothing dated 1 July 2025 or later is read. "Reward" = return above T-bills per unit of yearly swing. Looked at so far: old reports, names, counts and first/last dates. In the American file I read the average of eight known styles to learn the sign rule (opened data).

## Searched before planning, and what is new
| On file | Result | New here |
|---|---|---|
| fundamental/pros C1-C3: share styles in 18 countries, by theme | before cost 1.73, after .40 (.24), since 2015 .07 | Single styles are EVOLVED for low cost on those 18; exam on all other countries of the source (about 50), never opened |
| pros E3: US factor funds less the index | -.38 (.30) | Style funds ABROAD (53 funds), never opened |
| round4/income_trad T2, T3, pros C4 | premiums across futures dead since 2013; bonds by carry .12 since 2015 | not repeated |
| V2-MONTHEND, fundamental info E4, grand3 P2: month end bonds AGAINST shares after good share months; auctions | 1.15 (1.07), absent 1977-2002; auctions weak since 2014 | Bond funds must lengthen at month end when new bonds enter their index (who pays: index holders, by rule). Bonds alone, no view on shares. Never tested here as its own rule |
| BRK-MONTH, MONTH-TURN, PREFED, tax season funds, weather, coin calendars | no or cannot tell | Only used as opened data |
| clones5, clones_v2, learner | no | Evolution here has a written payer for every gene, a null population and an unopened exam |

## Design 1: evolved share styles
- **Data:** Global Factor Data, 153 styles, monthly, big shares capped by value, signed as published. Development: the 18 opened countries. **Sealed: every other country, January 2005 on** (after most papers), a country counts once it has 12 styles of the genome's list or all of it.
- **Payers:** holders who overpay for stories, lottery shares and growth, and funds that may not borrow.
- **Gene:** a set of 1 to 12 styles, equal risk (36 past months), each less past beta x its own country's market. Countries equal. Cost per style a year = trades by theme (pros/PLAN.md) x cost a side + fixed cost. Development .10% a side + taxes, fixed 1.875%. **Sealed countries .20% a side, fixed 3.875%** (lending 3%). Doubled as a check.
- **Evolution:** 300 sets, 60 rounds, several starts. Fitness = mean net reward over four cells (two halves of the countries x before/after 2005) - half their spread - .03 a style.
- **Null population:** the same evolution on histories with every style's average removed and months redrawn in 12-month blocks, 30 times. Its best fitness is what luck alone gives.
- **Main test T1:** the winner's net reward in the sealed countries, equal risk. One figure. Error by 12-month blocks.
- **Form an ordinary account can hold, T2 (this decides the barrier):** the funds in names.py whose style is among the winner's themes (value, low risk, quality/profitability, momentum), each less past beta (252 days, one day old) x its index fund, equal risk by past 126 days, monthly, .05% a side, 1% a year on the fund sold. From the first month with 4 funds. Net of real fund fees by nature.

## Design 2: evolved calendars of obligation
- **Payers:** holders who must trade on a date: bond index funds at month end (length of the index jumps when new bonds enter), balanced funds at month end, foreign holders who renew currency hedges at month end, option sellers on the third Friday.
- **Gene:** class (government bonds, share indexes, dollar currencies), anchor (month end, quarter end, third Friday), first day (-8 to +4 sessions), length 1 to 8, side, condition (none, own month so far reversed or followed, sign of US shares' month so far). All combinations are tried, so nothing hides in the search.
- **Development (all opened):** TLT, IEF from July 2002; 24 share indexes and 9 dollar currencies of tech1 from 2000. Return above T-bills; cost a round trip: bonds .04%, shares .06%, currencies .04%. Fitness = mean of the two halves' yearly reward - half the gap - .05 if a condition is used.
- **Null:** each month's anchor moved by a random number of sessions, 200 times; the best fitness in a class must beat 95% of the null bests **of that class** to go on.
- **Sealed exam:** bonds: BONDS in names.py (US funds only to July 2002; abroad all years). Shares and currencies: lists in names2.py, written before the result. Each area (currency) equal risk, then equal; cost abroad .06% a round trip for bonds (fund spread), and .12% as a check. US funds 1986-2002: price change plus a level daily share of the past year's payouts, because these funds pay at month end and the raw series would fake the effect.
- **Main test T3:** the winning class's rule on its sealed markets. Other classes that pass the null: T4, T5.
- Check for date copies: the same rule 7 to 13 sessions away.

## Third design
Written after the first two have answered, from the cause of failure, sealed before its own result.

## Marks
Solved: net reward after shrinking .30 or more, over two errors after Holm, link with MINT under .2, for a form an ordinary account can hold, and not negative since 2015. Partly: .15 to .3. **Shrinking, fixed now:** planned = .5 x exam reward for what was published before the exam years, and never above the lower of (exam, exam since 2015); this also stands in for search luck, which the exam itself removes.
Since this half rule would need an exam reward of .6, I also show the plain Bayes figure (prior mean 0, spread .3): exam x .09/(.09+error^2). The mark is judged on the LOWER of the two.
## Power
Error of a reward over Y years is about 1/sqrt(Y): T1 20.5 years: .22 (found with 80% chance at two errors if true net is .63); T2 19 years: .23 (.65); T3 about 23 years of partly separate areas: .18 to .2 (.53). So effects under .4 can come out "cannot tell".
## Tries
Main tests: T1, T2, T3 and up to two more; Holm over all. Everything else is description. MINT only enters at the end: link by month and by 5 days, loss in its ten worst months, cost at $10,000.
## After the seal
1. (Development of design 1 seen once, exam shut.) The evolution exploited a hole in my cost table: its winner held `mispricing_perf`, which is filed under Quality (3.5 trades a year) but contains 12-month strength. Mended before any exam: `mispricing_perf` 8 trades, styles on quarterly earnings (names with niq/saleq) 7, `qmj*` 5; everything else unchanged. The first winner (fcf_me, mispricing_perf, niq_be, noa_gr1a; fitness 1.11, luck alone .48, 95% .70) is replaced by the winner of the repeat.
2. (After development of both designs, before any exam.) FROZEN1.json: fcf_me, mispricing_perf, niq_be, noa_gr1a. Fund styles for T2 therefore value and quality only. FROZEN2.json: bonds, month end, hold the LAST THREE sessions of each month, no condition (fitness .82; 200 histories with moved dates never reached it, their 95% .52). Shares (.45) and currencies (.20) do not beat their null, so T4, T5 are not opened. Main tests stay three: T1, T2, T3.
3. T3 details fixed now: only funds marked mid or long (the development funds are mid and long; with short ones cost is larger than the risk). Abroad the idle-money rate is the local 3-month rate of the month before (FRED), not the US one. Swing known two days before. Missing local rate: US one. Groups: US before August 2002; Germany with euro; Britain; Canada; Australia; Japan; Italy. Funds equal inside a group, groups equal in a month.
4. (After T1-T3 were opened once.) Results as sealed: T1 .20 (.26), since 2015 -.37; T2 -.42 (.27); T3 -.04 (.16). These stand as the main tests.
   **Fault found in T3, in my return building, seen because the yield series of the same years disagreed (.73 against -.09):** the old US funds pay capital gains or a yearly dividend in one lump (WHOSX -66% of a held month in December 1993, FGOVX three drops of 7 to 8% in 1983-84, VFITX -10% in December 1993). My level-payout rule spread the payout over the year but left the price drop on its day. Mend, same for all five funds: a payout over 1.5% of the price is added back on its own day; smaller ones stay level. Also the plan said 1986 on; the run used 1981 on. The mended figure is shown beside the sealed one and called "mended after the look".
5. **Third design, written before its data are fetched.** Cause of design 1's failure: the pay exists in all new countries (before cost 1.92) but a private account pays 4 points a year for a book that earns 4.6, and ready-made value and quality funds (T2) do not hold what the evolution chose: they use book value and dividends, not cash flow, profit and price strength together. So: funds whose written rule ranks by CASH FLOW or PAYOUT TO HOLDERS, or by SEVERAL of value, quality and strength together (names3.py, worldwide, from memory). **Main test T4:** built exactly like T2, all funds equal risk, from the first month with 4 funds. Holm over T1 to T4. Error expected about .25 to .28: a true .5 would be seen, .3 not.
6. Month-end bonds in the United States only: every year has now been looked at, so it can be "promising" at most. Its figures, its plan by the sealed shrinking rule, and its fit with MINT are description.
7. The first mend of note 4 was not enough (whole test .21 (.20)): Yahoo does not record some lump payouts at all. Second mend (clean.py): fund days over 2% away from the yield-implied move are replaced by that move, in every part of the month. Whole test .42 (.17). Both mends came after the look.
