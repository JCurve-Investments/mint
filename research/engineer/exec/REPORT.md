# Cheaper holding and trading, and what bad execution costs (exec, 26 December 2026)
Simulated on past prices, never traded; nothing after 30 June 2025. Points = percent of the account a year; errors in brackets (91-day blocks). "Past" = January 2020 to June 2025, gold as the fund, funding 3% unless said. "Plan" = MINT at 14%. No trading rule was changed.

## Answer
1. **Little is left to save.** Plain arithmetic at list prices gives **.02 to .06 points a year**: a cheaper coin fund and a cheaper T-bill fund. That is $8 a year on $25,000 for refined MINT.
2. **The exchange's coin fee matters more than every refinement.** The specification charges .10%. Kraken's entry fee is now .80%, which costs .45 to .53 points.
3. **For a small account the fixed bill is the largest line:** about 1.1 points at $25,000, .3 at $100,000.
4. **Execution trouble doesn't kill the past result.** In all 2,304 combinations refined MINT stayed above the original, and all six stayed above T-bills. Planned MINT falls from 14.2 to 9.7 with every ordinary trouble together.
5. **The refined form beats the original by 1.27 (.17), but only .49 (.17) is real.** The rest is the record charging the original too much. Review A said about .5.

My ledger returns the published money of all six candidates exactly, at both fundings, and accounts for every dollar.

## 1. The yearly bill (points; `out/bill.csv` has dollars for four accounts and real funding)
| | 1 Original | 2 Refined | 3 CORE | 4 GROWTH | 5 Full trend | 6 Brake | Basis |
|---|---|---|---|---|---|---|---|
| Contract fee .05% (CORE: fund commission) | .44 | .44 | .17 | .35 | .38 | .40 | public list (commission assumed) |
| Bitcoin slippage and spread | .79 | .70 | .30 | .53 | .59 | .62 | **assumed**, about 15 times what is measured |
| Coin fee at the exchange, .10% | in pair | .07 | 0 | .07 | .08 | .07 | list of the cheapest exchange |
| Coin fund trades; fund fee .25% | in pair | .03; .03 | in line 1; .02 | .03; .03 | .03; .03 | .03; .03 | assumed; list |
| Flat charge for the pair, 1% | .50 | 0 | 0 | 0 | 0 | 0 | assumed in the record |
| Gold trades; fund fee | .50; .11 | .06; .03 | .03; .02 | .05; .02 | .06; .03 | .06; .03 | assumed; list |
| Interest owed | 0 | .05 | 0 | .05 | .06 | .08 | assumed, T-bills + 5% |
| .25% off T-bills | .04 | .06 | .08 | .06 | .04 | .04 | assumed |
| T-bill income lost on idle exchange dollars; crash dollars | .33; 0 | .03; 0 | 0; .26 | .02; .26 | .02; .27 | .02; .27 | arithmetic |
| **Sum** | **2.7** | **1.5** | **.9** | **1.5** | **1.6** | **1.7** | |
| Funding received, net, at 3% / real | .61 / 1.81 | .61 / 1.86 | 0 | .60 / 1.93 | .67 / 2.14 | .64 / 1.99 | assumed / measured |
| Turnover: Bitcoin contract; coins; gold (x account) | 8.8; ; 1.5 | 8.8; .9; 1.1 | 0; 3.5; .7 | 6.9; .9; 1.0 | 7.7; 1.0; 1.1 | 8.0; 1.0; 1.1 | |

Not itemised: costs inside the crash-order and reserve series, tax, currency exchange.

**Fixed money** (assumed: $1 a broker order, $5 a move, $20 a month for the program), and the whole yearly bill for refined MINT:
| Account | Fixed, points | Whole bill, Kraken + a cheap second exchange | Both at Kraken's entry fee |
|---|---|---|---|
| $25,000 | 1.13 | about 2.8 points, $710 | 3.1, $785 |
| $50,000 | .60 | 2.3, $1,130 | 2.6, $1,280 |
| $100,000 | .30 | 2.0, $1,960 | 2.3, $2,270 |
| $1 million | .04 | 1.4, $14,400 | 1.5, $15,000 |

Candidates 4 to 6 are within .2 points of this. **Slippage:** the ledger charges about .08% an order. Books read on 24 to 26 December show .000 to .011% for $25,000 (two exchanges, 9 readings each). At .005% the bill would be .5 to .7 lower. This is caution to keep, not a saving: a few calm days are no proof.

## 2. Savings (all 15 lines with dollars, needs and risks: `SAVINGS.csv`)
| Change | Gain a year | Confidence | Status |
|---|---|---|---|
| Coin fund .15% for .25% | +.01 | high | operational improvement, tiny |
| T-bill fund .09% for the .25% deduction | +.01 to +.02, CORE +.05 | high | operational improvement, small |
| **Both together, re-run** (2, 3, 4, 5, 6) | **+.03, +.06, +.03, +.02, +.02** (.01) | high | the whole plain-arithmetic part; no overlap |
| Exchange with contracts .035%, coins .05% | +.12 to +.17 | medium | operational improvement if access is confirmed |
| Interest on crash dollars, half the T-bill rate | +.10 to +.13 (.03) | low | promising but unconfirmed |
| Coin corrections in funds only | -.05 to -.02 at .10%; +.23 to +.33 (.1) at .80% | medium | refined MINT only, at coin fees of .40% or more |
| Coins .30 instead of .375 | +.03 to +.05 at 3%; **-.7 (.2) at real funding** | high | risk improvement only |
| One order a day | cost +.03 to +.17; whole effect -.7 to +.7 (.5 to .8) | low | inconclusive |
| Zones of 5 points | cost +.02 to +.05; whole effect -.2 to +.4 (.3) | low | inconclusive |
| Resting orders (p226, not repeated) | .00 (.04) | medium | rejected |
| Netting coins with trend orders; weekly transfer check | -.02 to +.01 | medium | rejected |
| Second broker | costs up to $60 a year | high | risk improvement only |

- **Combined at a .80% coin fee** (funds, plus corrections in funds only): +.26 for refined MINT, .01 less than the parts added up. Adding half interest gives candidate 5 .14 more.
- **Corrections in funds drain the T-bills:** the lowest hour falls from 14 to 6 points in refined MINT and from 4 to 1 in candidate 5. So it is not for 5 and 6 unless coins are .30.
- **Coins .30** break even at funding of 3.6%, or about 5% with T-bills at today's 4.34%. October's funding was about 5% (Review A). In candidate 5 it lifts the lowest T-bills from 4 to 12 points and the short's worst cover from .37 to .52.
- **Second broker.** US insurance covers missing securities up to $500,000 ($250,000 cash), never price losses. With at most 80% at the broker it isn't exceeded below about $620,000 (candidates 5 and 6: $700,000). Below that a second broker only shortens a freeze. Rules differ outside the US.
- **Crash dollars** belong outside the hedged pair: the worst loss at one exchange is 28 points if all sit in it, 18 without them (round4/v2).

## 3. What each dollar does (average / lowest %, since 2020)
| | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Gold trend | 27 / 0 | 27 / 0 | 16 / 0 | 24 / 0 | 27 / 0 | 27 / 0 |
| Bitcoin trend, coins in funds | 16 in all | 8 / 0 | 10 / 0 | 7 / 0 | 7 / 0 | 8 / 0 |
| Bitcoin trend, coins at exchanges | | 9 / 0 | 0 | 7 / 0 | 8 / 0 | 8 / 0 |
| Hedged coins at exchanges (collateral) | 21 in all | 16 / 0 | 0 | 15 / 0 | 17 / 0 | 17 / 0 |
| Hedged coins in funds | | 5 / 0 | 0 | 5 / 0 | 6 / 0 | 5 / 0 |
| Crash orders | 0 | 0 | 10 | 10 / 9 | 10 / 9 | 10 / 9 |
| Kept for one refill after a failure | 0 | 12 / 12 | 20 (fund) | 11 / 11 | 11 / **4** | 11 / **3** |
| Other T-bills | 23 / 8 | 23 / 3 | 44 / 18 | 21 / 0 | 14 / 0 | 14 / 0 |
| Idle exchange dollars | 13 / 13 | 1 / 0 | 0 | 1 / 0 | 1 / 0 | 1 / 0 |

- **No dollar is counted twice:** in candidates 2, 4, 5 and 6 the jobs, less debt of about 1 point, add to the account every hour.
- **But some coins do two jobs.** 7 to 9 points of coins at exchanges, up to 28, carry the trend and are also security. That is how this collateral works. It isn't extra money.
- **T-bill income given up:** all exchange coins .58 to .66 points, crash dollars .26, exchange dollars .02 to .03. Hedged coins give up .47 to .52 and earn about .6 at 3% funding. At today's T-bill rate the crash dollars give up about .4.
- **Candidate 5 has under 12 points of T-bills in 37% of hours,** candidate 6 in 35%.

## 4. Unfavourable combinations (past growth / fall; plan)
| | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Base | 25.0 / 12.6; 13.6 | 26.6 / 11.9; 14.2 | 16.5 / 5.7; 9.8 | 24.3 / 8.5; 12.8 | 26.7 / 9.5; 13.9 | 27.4 / 9.6; 14.2 |
| Fees x3 | 22.7 / 14.6 | 25.4 / 12.6 | 16.0 / 5.8 | 23.2 / 8.7 | 25.5 / 9.7 | 26.1 / 9.8 |
| Slippage x4 | 20.3 / 17.4 | 23.7 / 14.2 | 15.1 / 5.9 | 21.8 / 8.9 | 24.0 / 9.9 | 24.5 / 10.0 |
| Orders 24 h late (CORE: next session) | 25.0 / 15.7 | 26.7 / 14.6 | 15.6 / 8.0 | 23.3 / 10.0 | 25.5 / 11.2 | 26.7 / 11.2 |
| 10% missed at random, repaired next day | 25.1 / 12.9 | 26.7 / 12.0 | 16.4 / 5.7 | 24.2 / 8.7 | 26.5 / 9.7 | 27.4 / 9.7 |
| Worst 5% missed (hindsight) | 21.1 / 18.1 | 22.8 / 16.9 | 14.5 / 6.6 | 20.7 / 9.9 | 22.7 / 11.3 | 23.2 / 12.5 |
| **Middling:** fees and slippage x2, 6 h late, 5% missed, transfers 72 h | 22.5 / 16.2; 11.3 | 25.2 / 14.1; 12.9 | 15.0 / 8.1; 8.4 | 22.8 / 8.7; 11.4 | 25.0 / 9.8; 12.3 | 25.4 / 9.7; 12.4 |
| **All ordinary troubles:** fees x3, slippage x4 (x10 in storms), 24 h, 10% missed, 168 h, funding 0 | 17.3 / 22.9; 6.5 | 21.7 / 18.9; 9.7 | 14.0 / 9.1; 7.4 | 19.0 / 13.3; 8.0 | 20.9 / 14.9; 8.7 | 21.8 / 15.2; 9.1 |
| **Lowest cell:** the same on time, but the worst 5% missed; plan | 13.4; 3.1 | 17.9; 6.3 | 12.7; 6.2 | 16.6; 5.7 | 18.1; 6.1 | 18.3; 6.1 |

- **What hurts:** slippage and a few missed key orders, then fees. Slow transfers cost nothing in the past (under .02). The short was never closed; lowest cover .26. Joint losses are close to the sum of the single ones.
- **Refined less original** is +1.5 to +4.7 over the record in the factorial. With the true-cost original, no break was found in any sweep (coin fee to 8%). Against the record it ends at a coin fee of 1.9%.
- **Where the edge over T-bills (2.5%) ends,** fees and slippage together, past / plan: 9.9 / 5.6 times (1), 17 / 9.3 (2), 24 / 13 (3), 19 / 9.8 (4), 19 / 9.9 (5), 19 / 9.8 (6).
- **Delay has no break point within 60 days, and that proves nothing:** Bitcoin rose, so late orders still earned. Refined MINT made 23.5 at 5 days late, 21.9 at 10 and 17.0 at 30, with falls of 14, 20 and 23.
- **Look-ahead:** late sizes are sizes decided earlier; changing later prices left them unchanged.

## 5. Small accounts
The middle trend order is 5.5% of the account: $1,360 at $25,000, or $680 at each exchange. A lot of .001 coin is $49. Rounding every order changes the result by -.08 to +.06 (.03 to .08) at $25,000 and under .05 at $50,000. Lots are no obstacle; fixed money is.

## Cycles
| Weakness | Why | Deeper why | Correction | Result | Status |
|---|---|---|---|---|---|
| Coin fee .10% is not what Kraken charges | corrections trade at the exchange | the dollars won stand there | correct in funds | +.23 to +.33 at .80%, but T-bills drained | refined MINT only |
| T-bills drained | purchases no longer use exchange dollars | .375 coins leave little spare | .30 coins | lowest 4 to 6 instead of 1 (5 and 6); gain .14 to .19 | risk improvement only |

## Limits
Fees come from search extracts; Kraken's and Deribit's pages can't be opened here. Whether collateral coins count towards Kraken's lower fee steps is unknown, as are the user's country and access to US funds. Contract minimums are assumed. Crash-order costs are scaled by a rule of thumb (8% less income at double cost). The plan column takes the past loss off the planned figure. "Worst 5%" is chosen by the next day's loss, so it isn't a strict lower bound. Fund trades are priced at 00:00. The plan said 2,880 cells; the grid has 2,304. One author.

**Sources:** [Kraken fee change, July 2026](https://support.kraken.com/articles/cross-platform-fee-tier-changes) (.80% entry, .30% from $100,000 on the platform; its [older page](https://www.kraken.com/help/fees) still says .40%), [Kraken collateral](https://support.kraken.com/articles/4843323030164), [Deribit fees](https://support.deribit.com/hc/en-us/articles/25944746248989), [Deribit dollar rewards](https://insights.deribit.com/exchange-updates/usdc-rewards-available-in-more-countries/), [coin fund at .14%](https://finance.yahoo.com/markets/crypto/articles/bitcoin-etf-morgan-stanley-msbt-171343557.html), [coin fund at .15%](https://www.fool.com/investing/2025/12/20/3-best-bitcoin-etf-picks-for-2026), [gold funds](https://www.etfcentral.com/compare-etfs/IAUM-vs-GLDM), [T-bill funds](https://www.etfcentral.com/compare-etfs/SGOV-vs-BIL), [US insurance](https://www.sipc.org/for-investors/what-sipc-protects), [broker commissions](https://www.interactivebrokers.com/en/pricing/commissions-home.php).
**Files:** `code/led.py` (ledger), `c0` to `c6`, `out/`, `SAVINGS.csv`, `LEDGER.csv`, `PLAN.md`.
