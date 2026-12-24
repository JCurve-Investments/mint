# Team lab: stress tests in made-up markets (24 Dec 2026)
**Answer.** No protection tested here makes MINT clearly safer everywhere. Averaging several nearby trend speeds is the one idea that looks good in almost every made-up world, but real history does not confirm it (p .28 to .40, and other markets lean slightly the other way). Stops, account volatility targets, profit trims, brakes on the account and bought or sold options do worse than simply holding less. A laboratory shows weakness; it proves nothing.

**Score (rpf):** return above T-bills per point of worst fall. Errors in brackets cover luck between 60 paths, not the chance that the made-up markets are wrong.
## Do the made-up markets look real?
Base world against real 4-year windows, middle values (200 paths; `results/calibration.txt`).

| | Real | Made up | | Real | Made up |
|---|---|---|---|---|---|
| MINT return a year | 25.5% | 25.9% | Bitcoin volatility | 74% | 73% |
| MINT Sharpe | 1.72 | 1.82 | Fat tails (daily kurtosis) | 11.8 | 6.6 |
| MINT worst fall | 10.7% | 13.9% | Volatility memory, 1 / 20 days | .14 / .06 | .19 / .07 |
| MINT volatility | 13.8% | 13.6% | Gold volatility | 15% | 15% |

Misfits: extreme days are too rare, falls are deeper, and four-year results spread more widely (return 9 to 52% against 18 to 32%). Redrawing real blocks also gives a fall of 13%, so 10.7% was probably kind luck. The real windows overlap and hold only about two and a half independent ones.
## How MINT itself does (60 paths, 4 years)
| World | Return a year | Worst fall: middle / 1 in 20 | | World | Return a year | Worst fall: middle / 1 in 20 |
|---|---|---|---|---|---|---|
| Real blocks | 24.6% | 13 / 18% | | Fall together | 15.9% | 15 / 26% |
| Bull | 55.2% | 12 / 19% | | Extreme volatility | 13.1% | 14 / 21% |
| Bear | 1.3% | 16 / 26% | | Illiquid | 23.0% | 15 / 21% |
| Sideways | -1.3% | 20 / 27% | | Adverse funding | 20.6% | 17 / 27% |
| Crashes | 10.1% | 17 / 26% | | No edge | -0.7% | 18 / 26% |
| Crash and recovery | 13.7% | 15 / 23% | | | | |

**Sideways markets with false breakouts hurt most, more than crashes.** Falls of 25 to 30% are possible for MINT.
## Our own clones
Laboratory: average rpf gain over conditions 1 to 10 against MINT with smaller holdings (its rpf averages 1.1).

| Clone | Laboratory rpf gain | Weakest world | Real rpf gain, p | Real return / worst fall (MINT 29.1 / 16.3) |
|---|---|---|---|---|
| LEARNED | +.105 (.022) | bear -.05 | +.08, .40 | 27.1 / 13.8 |
| ENSEMBLE, three speeds | +.061 (.019) | sideways -.09 | +.09, .38 | 28.0 / 14.2 |
| DDCTL, smooth account control | +.034 (.011) | sideways -.02 | -.02, .59 | 25.1 / 12.2 |
| PLACEBO, random trims | +.001 (.007) | none | -.02, .57 | 27.7 / 15.0 |
| STRETCH, trim stretched trends | -.018 (.013) | bull -.07 | -.04, .66 | 27.9 / 15.0 |
| CATSTOP, crash stop | -.034 (.009) | real blocks -.30 | -.20, 1.00 | 27.2 / 20.5 |
| NOBRAKE | -.056 (.017) | bull -.19 | -.10, .71 | 32.0 / 22.6 |
| VOLTGT, 12% account volatility | -.167 (.022) | bull -.44 | -.27, .89 | 19.6 / 13.9 |

- **Random trims fall as little as clever trims on real history** (15.0% both). A smaller fall alone means nothing.
- **CATSTOP** helps in worlds with planted crashes (+.07) and fails on real blocks. Our reading: real crashes often bounce.
- **The existing brake earns its place**, except in sideways and crash-and-recovery worlds.
- **DDCTL** buys calm with return: -.5 points a year at equal volatility.
- **Real halves:** LEARNED and ENSEMBLE beat MINT in the first half (1.95 and 2.05 against 1.77) and lose in the second (1.30 and 1.34 against 1.75). ENSEMBLE is slightly negative on coins (-.04, error .07) and other markets (-.005, error .003). LEARNED had no test on other markets.
- **Practice against exam (LEARNED):** the winner of the first round scored +.149 on 8 paths. The frozen one scored +.107 (.030) on 40 practice paths and +.085 (.022) on 60 fresh ones. The exam came from the same maker, so it is a mild one. The real gain, +.08, cannot be told from zero.
## The other teams' rules (26 scored, all four teams)
All rows are in `results/table.txt`; details by condition in `results/<team>.json`.
- **Best:** SPREAD (five speeds) +.085 (.015), not negative in any of the ten worlds with an edge. SCALE2-RE +.062 (.023), weak in sideways worlds.
- **LONGSTATE**, the only promising rule on real history: +.023 (.013). It helps in bear worlds (+.11), hurts in sideways ones (-.09, 81% of the best months kept), and earns .2 points a year less at equal volatility.
- **CONT** +.028 (.011), COOL +.014 (.006): small.
- **Worst:** COLLAR -.72, CONTRA -.18, GIVEBACK -.11, quant STRETCH -.09, PUT-SPREAD-ALWAYS -.07.
- **Do not count FUNDING-PARK-X** (+.154). It feeds on my invented funding, which is easier to foresee than real funding. With real blocks it loses.
- **LIQ is untested here:** made-up markets have no volume.
## No free money
In the world without any edge, 300 paths at zero cost, MINT and all nine clones earned between -.13 and -.01 points a year above T-bills (errors .17 to .37). No clone makes profit from nothing. With costs MINT loses 1.4 points. The other teams' rules were run there only with costs and 60 paths; none earned more than T-bills.
## Faults and limits
- **My registered ruler was too strict.** SIZE70 scored -.05 instead of 0, because smaller holdings leave the futures hedge in place instead of buying T-bills. The registered "harmful" flag hit 30 of 35 rules, SIZE70 included. After seeing this I added the fairer comparison used above (Amendment 2). It still flags 28, mostly for one weak world, so read the sizes and not the flag. LONGSTATE, SCALE2-RE, ENSEMBLE and LEARNED are flagged by it; SPREAD is not.
- The first version of that second flag also marked SIZE70 for a rounding error. I added a floor of .01.
- Trends in the made-up worlds have random lengths, which may favour mixing speeds by construction. "Real blocks" is the same used history again.
- High funding usually pays MINT, because it is a net seller of futures. Condition 10 therefore makes sellers pay.
- Late fills in the illiquid world affect Bitcoin only. Costs inside option streams are not raised there.
## Run it
From /tmp/work/lab with the BRIEF settings: `python3 /home/user/mint/research/dd/teams/lab/lab_run.py <team> [NAME ...]`, about 5 seconds a rule (options 30).
