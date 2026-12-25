# Audit, Round III: the learner and the speed claim, rebuilt (25 December 2026)
Data to 30 June 2025. "Points" are a year at a 10% swing unless said; brackets hold the standard error. Completeness of Round II is in ROUND2_AUDIT.md. PLAN.md was committed before I read the team's code. Nothing here is fresh data.

## 1. Verdicts
| Claim | Verdict |
|---|---|
| BAYES beat fixed weights by 16.8 (7.9), p .017 | **The sum is right, the evidence is weak.** Replica 16.8 (8.2), p .020. My own build, swing set from past data only: 20.0 (10.9), p .033. But **holding cash beats fixed weights by the same 16.8 (9.0)**. The test shows that the old book lost, not that the learner is good |
| It protects, it creates no income | **True for 2024 on** (0.0 (2.8), in the market 8% of days). The 16.8 is a cost bill: before costs the fixed book made .2 (8.9), its trading cost 17.0. In the first half of 2023 the learner did earn more, by choosing better signals |
| It keeps an income while it lives (steady world 3.3 against 3.0) | **False for incomes of MINT's size.** The team's steady world planted a very strong income. See section 3 |
| Kept .5 of .7, 1.4 of 2.1, dropped the reserve | **Numbers right; the comparison was left out.** All three together: holding 4.2, BAYES 1.9, last 180 days 3.0, simple stop (CUSUM) 3.5. The team's own output file has these rows |
| Pairing: 8.3 years instead of 162 | **Arithmetic right, meaning small.** See section 4 |

By the words fixed in my plan the learner "survives". That mark was too easy: it did not ask for more than cash on the registered test.

## 2. Attacks on the learner
- **No lookahead found.** 3,000 returns recomputed from the 5-minute panel agree; the premium ranks use finished bars; weights use days to yesterday. Letting it see the day itself would give 22.4. One more day of delay: 15.3 (8.6), p .037.
- **Scaling is honest:** one constant from 2020 to 2022, no future volatility. But "same swing" is loose: the fixed book really swung 9.2%, BAYES 5.1%. Forced to an equal 10% with hindsight, my build gives 13.6 (9.3), p .07.
- **Settings.** The 95% mark hardly matters (80 to 99%: 16.8 to 18.0; 50%: 12.3 (7.8)). The prior does not matter. **The assumed drift decides everything:** none 1.2 (.8), half 13.8, as used 16.8, double 21.0, four times 17.0.
- **Start.** Frozen at six dates, July 2021 to January 2024: ahead each time, by 14 to 21. The windows overlap and the signals were designed on data to 2022.
- **One income, not 32.** 13 signals have weight and count as 3 separate bets; 92% of the weight is on forms of one thing, the contract's premium and funding. Without that family the learner did not trade at all from 2023. So there is **one death** in this evidence.
- **Simple rules** on the fixed book:

| Rule | Against fixed, 2024 on | Itself, 2023 to June 2025 | Worst fall |
|---|---|---|---|
| BAYES | 16.8 (8.2) | 6.8 (3.8) | 5.5 |
| CUSUM, for good | 16.8 (9.0) | 3.1 (2.8) | 4.9 |
| Stop after a 5% fall | 16.8 (9.0) | 2.9 (2.8) | 5.4 |
| Last 180 days above zero | 10.3 (8.1) | -.2 (3.7) | 13.0 |

  BAYES leads these by 4 to 8 since 2023 (errors 2 to 3.5), all earned in 2023. That lead is choosing among signals: **asking of each signal that its last 90 days be clearly above zero (t over 1.645) does as well**, difference 0.0 (3.2) at equal swing.
- **Shuffled time** (300 orders of 30-day blocks): difference -1.4, range -11 to +8; never 16.8.
- **One fair look?** One test, plan and code committed two minutes before the result. But the block had been opened by the same signals' own team, and the plan says the income "then lost". "Lead" was the right word at most.

## 3. What the protection costs
One income alone, five years of history, then three years (4,000 made-up histories):

| True Sharpe | Share of income kept: BAYES 95% | BAYES 50% | CUSUM | Days in the market in year 2 to 3 after death: 95% / 50% / CUSUM |
|---|---|---|---|---|
| 1 | **10%** | 85% | 93% | 1 / 52 / 56% |
| 2 | 39% | 98% | 96% | 1 / 53 / 34% |
| 3 | 78% | 100% | 98% | 1 / 55 / 18% |

With many experts on real days, income that never dies: Sharpe 1 keeps 3.7 of 8.2 points, Sharpe 2 15.4 of 20.2, from Sharpe 3 nothing is lost.
- **When does it pay?** A dead income that merely earns nothing gives a stop rule nothing to save, whatever the rule. If death turns +1 Sharpe into -.5, BAYES needs a yearly chance of death of 41%, CUSUM 15%. Fast trading is that case, because dead signals go on paying costs. MINT's reserve and crash orders are not.
- **On MINT's incomes since 2022** (points on the reserve's own money; crash lines on the account): BAYES less holding is -.2 (.8) for funding, **-1.3 (.5)** for the regulated reserve, **-.7 (.3)** for crash dips, **-.7 (.2)** for crash orders on coin pairs, **-.7 (.3)** for the fund reserve. It helped none.

**What to believe.** An income that costs money to run needs a stop, and any sensible stop would have saved most of the 17 points. The 95% mark asks slow incomes for proof they cannot give. **Remedy to test next, not proven:** hold by the rate on the screen where there is one, otherwise CUSUM or a 50% mark, and stop faster the more a dead income costs. Test it on many deaths, for example the 17 currencies and 21 indexes whose trend income died about 2004, not on this block.

## 4. Pairing
- **Rebuilt:** 8.0 against 158 years (team 8.3 and 162). The gain is exactly 1/(1 - link) when both books swing alike. Here the link over 91 days is .95.
- **Conditions:** same days, equal swing, a stable link, and a difference that itself lasts. 162 years compares books recorded at different times. Nobody does that: the running tests already measure against T-bills on the same days, so **nothing gets 20 times faster**.
- **"8.3 years" rests on the past gain of 3.2 (1.6).** One error up or down: 3.6 to 30 years. By year the gain was 2.7, 9.7, 3.0, .4, 3.8.

| Link | .99 | .95 | .9 | .8 | .7 | .5 |
|---|---|---|---|---|---|---|
| Times faster | 100 | 20 | 10 | 5 | 3.3 | 2 |
| Years for 2 points, swing 9% each | 2.5 | 12.5 | 25 | 50 | 75 | 125 |

Unequal swings also cost: at link .95, 20 times becomes 14 if one book swings 80% of the other, 6 at 60%.
- **Fat tails** change little (3 degrees of freedom: 5.7% false alarms, same power). Rare large losses give 6.6%, bursts 4.8%. **Serial links matter more:** .1 costs 22% more time, .2 50%. Day errors would say 2.0 years where 91-day errors say 8.0.

**Months until a true advantage is found four times in five** (one-sided 5%; all years' error / error since 2022)

| Test, points on what | 1 point | 2 points | 3 points |
|---|---|---|---|
| Regulated reserve less T-bills, reserve money | 155 / 71 | 39 / 18 | 17 / 8 |
| Funding reserve, Bitcoin and ether, reserve money (approximate) | 2,840 / 178 | 710 / 44 | 316 / 20 |
| Fund reserve, reserve money | 58 / 17 | 14 / 4 | 6 / 2 |
| 200-day rule less MINT, account | 990 / 677 | 248 / 169 | 110 / 75 |
| Crash orders, account | 88 / 46 | 22 / 11 | 10 / 5 |
| CORE less MINT at equal swing, account | 872 / 604 | 218 / 151 | 97 / 67 |

The two reserve tests use stricter marks (p .0167 at each look, errors x 1.5): false alarms .2%, but 2.6 times these months.
- **Planned looks.** Three strict looks: 16% shorter on average if the gain is real, 2% longer at worst, none saved if it is not. With a stop when the record is below zero: 22% and 37% shorter, power 77% instead of 80. Useful, never decisive.

## 5. Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | The claim depends on code or lookahead | Own build | 20.0 (10.9) | Hours stamped in seconds, read as milliseconds: 3 days instead of 1,826 | Fixed before any learner ran | Claim holds |
| 2 | The learner is better than doing nothing | Cash, simple stops | Same 16.8 | Test cannot tell a learner from cash | Compare since 2023, switch and choice apart | Lead comes from choosing signals; a 90-day rule equals it |
| 3 | Protection is free | Incomes that never die | First run: none lost | Real rises and deaths stayed inside my blocks (the team's worlds have this too) | Averages removed per half-year | 55% of a Sharpe 1 income lost |
| 4 | It suits MINT | One income at a time; MINT's own | Keeps 10% at Sharpe 1 | 95% mark | 50% mark, CUSUM | Keep 85 to 93%, stop far later |

**Other fault:** a variable overwritten in checks.py gave wrong monthly figures; caught because 18 of 18 months were up; now 13 of 18. **Added after the plan:** single-income histories, 90-day rule for each signal, half-year averages. The placebos use the team's formulas.
**Untested:** a second real death; netting of trades between signals; use after June 2025. I am a copy of the same AI as the team.
**Files:** experts.py, own.py, attack.py (parts 1 to 5), attack2.py, placebo.py, single.py, incomes.py, checks.py, paired.py; out/*.json.
