# Practical weaknesses of fused MINT (E1), 31 December 2026
Paper only, nothing from July 2025 on. Pairs: since October 2015 / since 2020. Points = percent of the account a year. Errors in brackets. Account sizes are scenarios; no residence is assumed. Not independently rebuilt.

**Answer.** The smallest-order problem is solved by engineering from $5,000. The hedge earns almost nothing at today's kind of funding. Other markets do not show decay sooner. None of this raises the plan figure.

## 1. Smallest orders: solved
**Rule R**
1. Hold ONE net position per market, not 20.
2. At 00, 06, 12, 18 UTC compute wanted = half x mean of the 20 books x account. Difference = wanted less held.
3. An order becomes due when a book changes, or at 00:00 when the difference is over 2% of the account.
4. Round the difference to the nearest lot. If it is at least the smallest order, send it.
5. If too small, it stays due and is worked out afresh at the next decision. After an order is sent, the rest waits for the next due moment.

Change against E1 without a minimum (contract, .05% fee; hedge and crash orders left out):

| Account, smallest order | Return | Worst fall (ideal 9.5 / 7.2) | Swing of the difference | Orders a year |
|---|---|---|---|---|
| **20 separate books, small ones lost:** $10,000, $100 | -1.9 (1.2) / -.8 (1.4) | 12.1 / 9.9 | 3.5 | |
| **Rule R:** any size from $5,000, $5 or $10 | 0 to -.04 / 0 to -.01 | 9.5 / 7.2 | .1 | 471 to 514 |
| $5,000, $100 | -.17 (.21) / -.15 (.23) | 9.4 / 7.2 | .6 | 113 |
| $5,000, .001 Bitcoin ($107) | +.13 (.18) / -.01 (.26) | 9.5 / 7.3 | .6 | 197 |
| $100,000 and $1 million, any | 0 | 9.5 / 7.2 | 0 to .1 | 493 to 514 |

- With $100 it is too rough under $5,000 (falls to 11.4). With $10 it works from $1,000.
- Spot is alike. Two exchanges double the smallest account.
- My first form kept the rest due, chased prices and lost .3 to .5. Point 5 is the repair, made after looking.
- Fund, whole shares against parts: within .14. Trading once a day in New York: -.6 (.5) / -1.4 (.6), which is timing.
- Zones of 1 and 2%: -.3 / -.1; 5%: -.1 / +.4, but fall 11.5. One decision hour: 0 on average, but the hours differ by 2.5 / .9.

**Minimums.** Read today from public interfaces: Kraken spot .00006 Bitcoin; Kraken contract in steps of .0001; Coinbase $1; Deribit $10; Bitfinex .00004 Bitcoin. Binance refused; [its help page](https://www.binance.com/en/support/faq/360033161972) says $100 in one version and $5 in another (search extract only).

## 2. Costs by size

| Fee | .02% | .05% | .10% | .25% | .40% |
|---|---|---|---|---|---|
| Fee, four times a day | .09 / .10 | .23 / .25 | .45 / .51 | 1.1 / 1.3 | 1.8 / 2.0 |

Spread and slippage add .4 at any size. A 2% zone starts to pay at .25% (0 / +.2) and .40% (+.3 / +.5).

Fixed money, points:

| Scenario | $5,000 | $10,000 | $25,000 | $100,000 | Under .5 points from |
|---|---|---|---|---|---|
| Program $20 a month + 8 moves of $5 ($280) | 5.6 | 2.8 | 1.1 | .3 | **$56,000** |
| Fund, $1 an order | 4.1 / 3.9 | 2.1 / 1.9 | .85 / .8 | .2 | about $43,000 |

With T-bills at 4% the plan of 14% earns 10 over T-bills. $280 a year eats all of it at $2,800. So **bills, not smallest orders, are the limit for small accounts.** [One broker](https://www.interactivebrokers.com/en/pricing/commissions-stocks.php) lists both $1 orders and a free tier (search extract).

## 3. Hedge income
E1 with hedge less E1 in plain coins; T-bills lost on collateral and all costs counted.

| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 half | All |
|---|---|---|---|---|---|---|---|
| Funding while short, % | 8.8 | 24.6 | 4.0 | 5.4 | 6.6 | 4.0 | |
| T-bills less .25, % | .2 | 0 | 1.8 | 4.8 | 4.7 | 4.0 | |
| **Hedge earned, real funding** | 1.5 | 6.4 | .7 | .2 | .5 | .2 | 2.15 (.90) |
| At 3% funding | .5 | .6 | .3 | -.2 | -.2 | 0 | .24 (.12) |

- 2021 made most of it. Since 2023: **+.4 a year.** No data before 2020.
- **Break-even funding is the T-bill rate less about .3.** With T-bills at 4% and funding at 3% the hedge loses .2 to .3.
- A switch by known funding was refused earlier (-.11 / -.19); closed.
- **Verdict:** drop it from the plan as a profit source. Keep it only if coin fees are high (at .25% / .40% it saves about 1.6 / 2.7 a year) or if, at opening, long-run funding is expected above T-bills. Plan: about 14 with it, 13.7 without at the plan's old T-bill level; 14.2 without at T-bills of 4%. Rounding.

## 4. Failures
Loss in points if everything there is gone, average / highest day since 2015. The crash (Bitcoin -35%, crash orders filled, no rebound) alone costs 7.8 / 18.4.

| Company | Share | With the crash |
|---|---|---|
| Only one exchange | 36 / 43 | 40 / 47 |
| One of two exchanges, crash money at a third | 13 / 17 | 21 / 28 |
| Half in funds, one of two exchanges, crash money at a third | 6 / 8 | 14 / 23 |
| Crash money (exchange or stablecoin) | 10 / 11 | 15 / 25 |
| Coin fund's keeper, one / two | 13 / 18, 6 / 9 | 16 / 28, 12 / 23 |
| Gold issuer, one / two / three / five | 27 / 45, 13 / 22, 9 / 15, 5 / 9 | highest 61, 39, 32, 26 |
| Broker, a tenth missing | 7 / 7 | 14 / 25 |
| Bank or stablecoin, if it held the T-bill money | 26 / 57 | 33 / 70 |

**Cheapest package for one failure alone** (total loss at exchange, issuer or keeper; a tenth missing at the broker):

| Limit | Package | Highest | Yearly cost |
|---|---|---|---|
| 25% | Two exchanges, crash money at a third; two gold funds; two coin keepers; T-bills never in a bank or stablecoin | 22 | about 0, plus moves |
| 15% | The same, half of the Bitcoin through two US coin funds; three gold funds | 14.9 | 0 at 3% funding, about .3 at 6%; .2 in hard markets |
| 10% | The same with three coin keepers, five gold funds, crash money in two places | 9.8 | the same + about .05 (my guess) |

- **No package holds these limits when the crash comes too:** the crash alone can take 18. Half in funds keeps an exchange failure plus crash at 23.
- Total loss at the broker (65 / 71) is outside this table. US insurance covers $500,000.
- Different funds may share a keeper. Check before trusting the 10% line.

## 5. Watching for decay
Look once a month, on the first day:

| Sign | Do | False alarm in 5 / 10 years, plan holds | Seen in 3 / 5 years if profit is gone | Middle time |
|---|---|---|---|---|
| Fall 20% or 24 months without a high | look for causes | 33 / 62% | 63 / 86% | 29 months |
| Fall 25% or 36 months | half size | 12 / 29% | 37 / 66% | 45 months |
| Fall 30% | stop | 2 / 4% | 18 / 40% | 74 months |


**New idea: the same rule on other markets.** A market's next year of profit on the last two years of 418 others, 37 years: slope -.22 (.24). **Rejected** in Yahoo: carrying on by half is excluded. On its own last two years: +.08 (.05), cannot tell.
- Gold's rule: -.10 (.25). 191 coins, few years: 4.1 (3.5), cannot tell.
- **Even planted decay is seen no sooner:** middle time 43 to 79 months in the pool, 50 for MINT alone. Cause: the pool's reward for risk is only .5 to .9, because markets move together. The panel holds mainly surviving shares.
- Do not add this to the monitor.

## 6. Paper records (structure only)

| Test | Missing for good | State |
|---|---|---|
| FWD-V1 | 27 Dec 12:00; 28 Dec 00:00; 28 Dec 06:00 (both markets) | 13 later decisions kept, not on GitHub. 2 bad days; **a fourth ends the test** |
| FWD-LONG200 | the same three | 13 kept, not on GitHub; 28 Dec marked void |
| FWD-COMPARE, early run | none of CORE's; trend rows after 27 Dec 06:00 not copied | waits for the two above |
| Live paper test | **none** (69 decisions, all within 9 minutes) | all chains whole |
| REFINED, MIX, LEARN, collectors | unknown | nobody has reported |

**Repairs without filling in:** reconnect GitHub, push the kept commits in order before any scheduled run writes. Copy trend rows late, marked late. Add an alarm from a second place when no line exists 30 minutes after the hour.

## Gaps left
Smallest orders: **closed**. Fixed bills: account size. Hedge: independent income is needed. Company failure: engineering plus the owner's limit. Decay: more evidence, over years.

Files: `small.py`, `tiny.py`, `hedge.py`, `places.py`, `decay.py`, `pool.py`, `plant.py`; tables `out_*.csv`, `*.txt`. 177 lines in `LEDGER.csv`.
