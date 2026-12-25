# Review of `kraken` and `reopened` (25 December 2026)
Rebuilt with my own code from the raw trades. I had read their engine first; day, pair and block lists and the Binance bars are theirs. Sums are % of the account, errors by crash episode in brackets. Paper only, data to June 2025.

## Kraken
| Claim | Verdict | My figure |
|---|---|---|
| Form C, 32 days, at .85 / 1.20 | **stands** | 5.43 / 5.16 (1.6), p .0026 / .0029; the same 155 fills, no entry or exit differs |
| Rival R1 | **stands** | 4.72 / 4.21 (1.0), p .0003; the same 145 fills |
| Income ratio to Binance 1.01 (.08) | **stands on these days** | 95% range .82 to 1.14; .92 without Binance's five best days |
| 2.9 a year on all crash days | **stands as a Binance figure** | 2.9 (.6), range 1.8 to 4.1 |
| Planning .6 | **stands smaller** | **.5 (0 to 1)**, in place of Binance's crash income, not on top |

**What the p-value shows.** Before the test, Binance was known to pay 8.0% a fill on these coins and days (t 4.4). So a pass was nearly sure; the news is the ratio, not a new proof of crash income.

**Attacks**
- **Fixed beforehand: yes.** The day list was committed at 12:40, unchanged since; pair rule 12:40, pair list 12:57; first trade file 13:00. The 32 days are exactly the first 32 of the drawn order. Gate minutes rebuilt for three months: identical. That no result was opened early rests on the author's word.
- **4% filter: no sign of flattery.** 143 of 155 fills come from blocks where Binance fell 8% or more. The 286 blocks at 4 to 5% gave 2 fills, both good. Falls on Kraken alone are missed, which probably understates the sum.
- **Failed positive control: does not matter for the pass.** With the average gain taken out of the real fills, the test passes 2.6% of the time (2.5% intended).
- **18 episodes: p is fair.** Sign flips give .0002, the reported t test is the stricter one; bootstrap .002; by 13 months .002. None of these can see a crash without a rebound: orders were marked down as far as 48%, and up to 10% of the account can be in at once.
- **2021 gives 2.84 of 5.16.** Without it 2.32 (.96), t 2.4, only 7 episodes. Without the best three episodes 2.23, t 2.9.
- **Fills and sales.** Five seconds late 4.92; price must go .5% through the order 4.81; sale at the minute's average bid price 5.02; all three **4.49, p .0045**.
- **Missed winners are the real danger.** All losers kept, 30 / 50 / 70% of winners missed: 3.41 / 2.24 / 1.07.
- **Scaling.** Drawing all episodes again, factor included, the error is .6, less than the .9 reported, because the venues move together. But since 2022 Kraken itself showed 2.3 of the 7.1 that Binance made, so about 70% of the planning basis is borrowed.

**Planning.** Since 2022: 2.0 (.5) a year. Their stated cuts (half, less .27) give .74, not .6. T-bills paid 4.05% since 2022, so idle money costs .40, not .27: .6. With my harder fills (.87 of the sum): **.47**. Exchange failure is not priced.

## Reopened: failures are real, not coding faults
| Test | Theirs | My simple form |
|---|---|---|
| T3 | -.42 (1.47), 239 dry margins | **-.31 (1.55)**, 220 dry margins |
| T3 without costs / margin never dry / double cost | 1.19 / 1.42 / -2.04 | .76 / 1.77 / -1.60 |
| T4 | +.53 (.35) | +.28 (.28) |

My T3: fresh margin daily, no resizing, same 300 contracts; same pattern by year.
**T1:** for ETH, SOL, DOGE, XRP and LINK I worked out the signal by hand on 182 Mondays each: the sign of the position never differs, it earns from the next day, longs pay positive funding, cost is .05% plus half the spread on each change. Costs are too small to explain the miss.
"Fail" means no sign of a gain; with 19 to 32% power none is excluded. T2 was not rebuilt.
