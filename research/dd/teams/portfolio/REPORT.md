# Team 3 (portfolio): other streams, hedges and splits, 24 Dec 2026
**Result: none of the 8 tests supports a change. One (INCOME-BUNDLE) is positive but unproven; seven do not help.** Paper research, October 2015 to June 2025. The ruler (rpf) is return above T-bills per point of worst fall: MINT has 1.47 in the typical redrawn history. Errors are in brackets. Most tests could only have shown gains of .35 to .58 (funding .05, collar .93).

| Test | rpf gain | p | At doubled cost | Return / worst fall at own size (MINT 29.1 / 16.3) | Worst fall at MINT's return | Second evidence | Class (my reading) |
|---|---:|---:|---:|---:|---:|---|---|
| INCOME-BUNDLE | +.13 (.17) | .22 | +.06 | 31.9 / 17.3 | 15.8 | none possible: same years | Unproven |
| SPLIT-1/3 | +.05 (.23) | .40 | +.04 | 21.7 / 11.4 | 16.5 | 10 of 10 coins above 0; Ether with 6-hour prices +.04, p .39 | Unproven |
| FUNDING-PARK-X (actual funding, MINT 30.0) | -.01 (.02) | .84 | -.02 | 29.9 / 16.3 | 16.3 | 6 of 10 other coins gain | Harmful, tiny |
| HAVEN-TREND | -.12 (.16) | .78 | -.22 | 27.6 / 16.9 | 18.0 | lost before 2015 too | Unproven, negative |
| PUT-SPREAD-LARGE | -.19 (.14) | .93 | -.32 | 24.9 / 15.9 | 19.2 | Ether -.05 | Harmful |
| TREND-BOOK | -.22 (.17) | .91 | -.30 | 27.5 / 19.3 | 20.6 | real trend funds -.14 | Harmful |
| PUT-SPREAD-ALWAYS | -.30 (.17) | .99 | -.50 | 22.8 / 14.9 | 20.1 | Ether -.07 | Harmful |
| COLLAR | -.94 (.37) | 1.00 | -1.21 | 8.7 / 10.9 | cannot reach MINT's return | Ether -.61 | Harmful |

## Saved (+) or lost (-) in the five worst falls, points of the account
| Fall | Trend | Income | Haven | Put always | Put large | Collar | Split | Funding |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dec 2017 to Jan 2019, 16.3 | -3.0 | -.4 | +.8 | +1.5 | +.3 | +7.7 | +5.6 | 0 |
| Jan to Mar 2017, 11.1 | -1.4 | +1.5 | -.9 | -.1 | +.1 | +7.3 | +3.4 | 0 |
| May to Aug 2024, 10.7 | -2.5 | -1.2 | +2.3 | +1.3 | +1.3 | +3.4 | +3.8 | -.1 |
| Nov 2021 to Dec 2022, 10.4 | +1.8 | +3.2 | -2.0 | +.5 | +.7 | +3.8 | +5.6 | -.6 |
| Jun to Nov 2019, 9.7 | -.3 | 0 | -.7 | -.3 | +.4 | +5.5 | +3.9 | 0 |

## What was learned
- **Protection is dear.** Each point of worst fall avoided cost 4.7 points of yearly return with put spreads always on, 13 with puts only on large holdings, 3.8 with the collar. The split, which mainly holds less, cost 1.5. The puts lost 2.9 points a year even before costs, so cheaper trading would not rescue them. On real traded prices only (from April 2019) the result is worse, not better.
- **Why puts fail here (our reading, not tested):** MINT's falls are slow drips of many small losses. MINT sells before a monthly put has paid, then buys a new one at a higher price.
- **The collar** kept only 72% of the best months. MINT lives on a few very large rises.
- **The trend book** earned about zero before costs since 2015 (reward for risk -.02) and -.43 (.31) after. Seven real trend funds, after fees, had .03 (.33). From 2006 to 2015 our book had .19 (.29). This is a poor era, not proof that trend following is dead.
- **The income bundle** adds return, not shelter: about +2.1 points a year, spread evenly, and nothing in MINT's worst months. Its first half is a shade worse than MINT (1.76 against 1.77). Each stream left out in turn still gives +.08 to +.15.
- **What a new stream must earn** (looked at later): an unrelated stream at 3% volatility needs a reward for risk above about .25 just to break even, and about .5 to add .08. At 6% it needs about .4.
## When do they lose together?
- MINT's two halves are unrelated (monthly link -.02). Both lost in 15 of 117 months; chance alone gives 16. The Bitcoin half made 145 of the 153 points of falls; gold helped in only 5 of 19.
- In MINT's worst tenth of months the average result was: trend -.11, income 0, haven +.11, puts +.69 and collar +1.65 points. Only things that are the opposite of Bitcoin helped, and those cost the most.
- The trend book lost in 57% of MINT's losing months and 61% of its winning ones: a weak stream, not a linked one. Its link with MINT rises from .08 to .22 in the worst quarter of months.
- INDEX-DIPS is the hidden sharer: link .22, and it lost in 51% of MINT's losing months against 17% of its winning ones.
- The longest time both halves and the trend book were all below their level of 91 days before was 63 days, May to July 2018. Real trend funds were down for 62 of those days. All five (halves, trend, income, haven): 10 days in November 2019. All five lost in 5 months: Sep 2017, Sep and Nov 2019, Sep 2021, Jan 2022. Links measured only in bad months are bent by the way those months are chosen.
- Full table: `coloss.csv`, `results/_coloss.json`.
## Money needed
Free money is 24% of the account on average, 7.5% at least. The trend book buys and sells 62% of the account (118% at most), so it needs futures. The haven funds need 25%, more than is always free. The income bundle needs futures, share lending and option margin as well. Real trend funds held only with idle gold money: -.05.
## Checks and limits
- Future prices were changed after June 2022: no earlier decision moved. For the saved income streams only their sizing could be checked.
- Option prices before April 2019 are a stand-in from past volatility. The half-spread of 1 volatility point is assumed. The daily price curve misses traded prices by 2.1 volatility points on average.
- Doubled costs of the income streams are estimated from their old records. Coin prices in the SPLIT check are daily and mostly from 2022 on, years when gold rose strongly.
- Best-looking neighbour, not chosen: the fear fund VIXY held only while rising, worst fall 13.7% but rpf +.01 (p .46). One path, no evidence.
## Faults in dd.py
1. `full()` doubles or delays MINT's own trades only; costs inside `extra` stay single. We repaired this for our tests in `run.py`.
2. `real('actual')` has true funding only from January 2020, not September 2019 as written.
3. `account()` fixes the money at 50/50, so another split needs the correction in `cands.split`.
