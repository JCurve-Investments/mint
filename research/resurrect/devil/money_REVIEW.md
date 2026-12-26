# Devil's Advocate, money results (23 Dec 2026)
Own code (money_*.py, output in out/). **Independence was not complete:** the targets were given to me; I saw inv1.json before my first run, inv1/run.py before my 2012-18 version, dips.py before my dip version and RESULTS_CARRY2.md before the K8 run. The mix engine was written from PREREG.md alone. dips_income's REPORT.md was read last. No p-values. Gains in points a year at equal risk, error in brackets.

| Claim | Theirs | Mine | Verdict word |
|---|---|---|---|
| Sizing, published 2021-25 monthly | +2.6 | +2.63 | |
| Sizing 2019-25 against MINT / twin | -0.43 (2.37) / -0.97 (2.34) | -0.43 (2.3) / -0.97 (2.3) | **inconclusive** |
| Core plus overlay 2019-25, 2012-18 | -0.69 (1.6), -0.69 (1.75) | -0.69 (1.6), -0.78 (1.8) | inconclusive |
| Sizing 2012-18 against twin | -12.8 (6.0) | -10.1 to -11.9 (5.5-6.0) | **test not valid, inconclusive** |
| Mix alone 2006-25 / since 2018 | .79 (.29) / .49 | .78 (.29) / .48 | **promising but unconfirmed** at their costs only |
| Mix added at 20% | +0.97 (1.45) | +0.95 (1.43) daily, **-0.2 (1.3) weekly, -0.4 (1.3) monthly** | **inconclusive** |
| New-share dips / since 2018 | +1.76 (.40) / 0.0 | +1.76 (.41) / 0.0 | **predictive but not profitable** |
| CARRY-K8 | +9.0 | +9.0 (2.3), +9.8 at equal risk | **promising but unconfirmed**, already inside MINT |

## 1. Big-winner sizing
- **2012-18 is no refutation.** Computing-power growth sits 4.4 training deviations up on average; 68% of trades are outside its 1-99% training range and 44% hit the cut at 3. It has the largest weight, so 59% of trades get size zero. Without that clue: +1.0 (3.0). Scores recentred on their own past: -8.8 (7.3).
- **Rank link +.24 (.13) and lost money both hold.** Five trades make 77% of the profit; three of them got size 0. Shuffling the same sizes loses more (-16.2 on average; 78% of shuffles are worse). The loss comes from skipping most trades, not from ranking them wrongly. The link is .35 before 2015 and .06 after.
- **Fault:** in `early()` a size starts one day after entry; every trade opens at full size. Correct: -11.9 with their average size. Also, -12.8 is on the Bitcoin book at the small twin's risk, not "on the whole account".
- **Exposure:** sizes break version 1's cap (.85 of the Bitcoin half) on 389 of 1,539 active days, up to 1.70. An overnight -40% would cost 34% of the account; the loss limit is 20%. With the cap kept: -1.07 (2.3) against MINT, -1.71 (2.1) against the twin. Worst fall -16.7% against -10.6%.
- Costs are slightly low (0.30 a year charged, 0.40 at true exposure); the 2019-25 twin is right. Rules were committed 49 seconds before results, so git can't prove the order.
## 2. Income mix
- Three streams rebuilt from raw data match (link 1.00), with no wrong-day shift and no dead-coin effect; the other 24 were only read. No single stream or group carries it alone.
- **The added gain depends on daily measurement.** Link with MINT is .15 daily, .28 weekly, .32 monthly.
- **Costs are below PREREG.md** (Bitcoin dips .05%, coins .10%, funds and shares .03%, coin funding .15% for two legs). At the listed costs, funding legs .15% + .04%: alone .63 (.28), since 2018 .23, added +0.2 (1.4) daily, -0.8 weekly.
- **Shares:** weekly link .46, beta .31. Beyond shares 5.1 (2.5) a year since 2006, 1.0 (4.4) since 2018. Gross positions are large.
- Hindsight stays: most rules were chosen on these years, 72 shares are today's members, and one stream was replaced after C1 was seen (+0.02).
## 3. Dips
- **The +1.76 compares unequal risk:** 3.8% against 2.1%. At equal risk above T-bills: **+0.4 (.5)**, since 2018 -0.6 (.9). Same money on the same days: +0.6 (.2), since 2018 -0.3 (.4).
- 50 funds, where no firm can vanish: +1.2 (.6) as they measure, 0.0 (.7) at equal risk. All 98 other markets: -0.3 (.2).
- Fills are honest (next open; next close +1.6). One dip in 200 ending 50 points worse, missing because failed firms are missing, erases the gain. The 189 shares act like about 19; block errors handle this.
## 4. CARRY-K8
- **Not a gain for MINT.** Version 1 already holds this one book. The +9 is against a trend model whose idle cash earns nothing. Against T-bills on all its cash: +7.1 (2.6), since 2022 +2.2 (1.2), last 12 months +2.8 (1.5).
- 2021 gave 21 of the sleeve's 45 points. Raw funding: 31% in 2021, 4.4% in 2025. After 75% use and 1% upkeep that is 2.3%, against 4.2% on T-bills.
- MINT's own funding book (funding cut to 3% a year by its safety factor) adds +0.6 (.15) against idle cash and -0.8 (.3) against T-bills.
## Locked period
No price bar, trade or funding payment from 1 July 2025 on was found in dated files. Faults: all 195 Yahoo files carry a header with a **current quote**; no reader I saw uses it, but strip it. `um_metrics.csv` has one row stamped 2025-07-01 00:00. `skew.jsonl` has labels of that day but no later trades. Zip files were checked by name only; pickles were not checked.
