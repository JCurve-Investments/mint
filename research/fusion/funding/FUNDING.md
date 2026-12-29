# Funding, collateral and custody (FUSION-1), 29 December 2026
Paper only. Real prices to 26 June 2025. Points = percent of the whole account a year. Windows start October 2015 / January 2020. Errors in brackets: 91-day blocks, or between markets where said. Past can refuse, not prove. Plan, fixed first: `PLAN.md`.

**Answer.** The hedge is worth about what funding pays above T-bills, on a fifth of the account. At 3% it adds .4 over plain coins. It is not a source of profit to count on. Two homes cut the loss from one failed exchange from 15.5 to 9.4 points (everything there lost), for about nothing at 3% funding and about .3 at 6%. The rule for the coin share is closed.

**Correction to the task and to my plan:** the funding file starts on 1 January 2020, not September 2019. Before that "actual" is an assumed 3%. So the 2015 rows with actual funding are half assumption.

## 1. What the hedge earns (Full Trend, .375 coins)
Plain = the same Bitcoin target in real coins, bought and sold every 6 hours, dollars always in T-bills. Funds = US coin fund, one trade a day.

| Funding | Return since 2015 / 2020 | Hedge less plain, 2015 | 2020 | Hedge less funds, 2015 | 2020 |
|---|---|---|---|---|---|
| 0% | 30.7 / 26.6 | -.42 (.09) | -.41 (.12) | +.9 (1.5) | +.9 (2.3) |
| 3% | 31.6 / 27.4 | +.43 (.08) | +.37 (.12) | +1.7 (1.5) | +1.7 (2.3) |
| Actual | 32.5 / 29.1 | +1.41 (.44) | +2.06 (.73) | +2.7 (1.4) | +3.4 (2.2) |
| -10% all the time | 27.9 / 24.0 | -3.26 (.21) | -3.09 (.25) | -2.0 (1.5) | -1.8 (2.4) |
| Fading, 10% to -2% | 31.8 / 27.1 | +.70 (.19) | +.01 (.21) | +2.0 (1.5) | +1.3 (2.3) |
| Linked, +12% in rises, -4% in falls | 31.1 / 26.7 | -.08 (.19) | -.33 (.26) | +1.2 (1.5) | +1.0 (2.3) |
| Squeezes, -30% for 14 days after a -12% day | 30.7 / 26.9 | -.45 (.24) | -.16 (.23) | +.8 (1.5) | +1.2 (2.4) |
| Plain, for comparison | 31.1 / 27.1 | | | | |
| Funds, for comparison | 29.8 / 25.7 | | | | |

**The split, January 2020 on** (2015 on is alike; `out/q1_split.csv`):

| Points a year | 0% | 3% | Actual | -10% | Plain |
|---|---|---|---|---|---|
| Funding received | 0 | +.66 | +2.34 | 0 | 0 |
| Funding paid by the short | 0 | 0 | -.27 | -2.19 | 0 |
| Funding on contracts bought on top of the coins | 0 | -.02 | -.08 | +.06 | 0 |
| Trading the contract, or the plain coins | -1.02 | -1.02 | -1.02 | -1.03 | -1.34 |
| Putting coins back to their share | -.10 | -.10 | -.10 | -.10 | 0 |
| Fee of the coin funds | -.03 | -.03 | -.03 | -.03 | 0 |
| Interest on dollars owed at exchanges | -.06 | -.08 | -.07 | -.05 | 0 |
| T-bill income | +.55 | +.55 | +.55 | +.53 | +.99 |

So the hedge gives up .44 of T-bill income, saves about .15 of trading and fees, and gets the funding. The short is 22% of the account on average. **One point of funding is worth .27 to .29 points a year.**

**Break-even funding**

| Against | Full Trend 2015 / 2020 | Gentler 2015 / 2020 | Read as |
|---|---|---|---|
| Plain coins, dollars in T-bills until used | 1.5 / 1.5% | 1.8 / 2.0% | about the T-bill rate, or up to .9 less |
| Plain coins, dollars waiting at the exchange without interest | -.6 / -1.1% | -.3 / -.6% | waiting dollars cost plain coins .6 to .8 a year |
| Funds, as the past ran | -3.0 / -3.4% | 0 / 2.8% | not usable: the timing error is worth 5 to 8% of funding |
| **Funds, costs only** | **3.4 / 3.6%** | **3.1 / 3.5%** | the fair figure |

- "Costs only": all costs of the funds form are 1.14 / 1.20. The hedge's whole net cost at 3% is 1.25 / 1.37, with the T-bill gap counted. The rest of the past lead over funds (1.8 a year) is there without any cost. It is once a day against four times a day, and weekends. Gentler since 2020 it nearly vanishes. I give it no credit.
- T-bills averaged 1.8% / 2.5% here. **With T-bills at 4% every break-even moves up by about 1.5 to 2 points.**
- Funding was lower exactly when the short was large: 9.5% while short, 13.5% on average.
- Exchange fee for coins: plain falls to 25.7 at .25% and 24.4 at .40% (from 27.1 at .10%). With a dear exchange, funds beat plain coins.

| Year | Funding | While short | T-bills less .25 | Net points to the account |
|---|---|---|---|---|
| 2020 | 17.2 | 9.8 | .2 | 2.0 |
| 2021 | 30.6 | 23.5 | 0 | 5.9 |
| 2022 | 4.2 | 3.9 | 1.8 | 1.3 |
| 2023 | 7.9 | 5.1 | 4.8 | .8 |
| 2024 | 11.9 | 6.0 | 4.7 | 1.0 |
| 2025, half | 4.4 | 3.8 | 4.0 | .8 |

The last column is before the T-bill income given up. **Two years, 2020 and 2021, made most of it. Since 2023 the short earned about 0 to 1.3% over T-bills.** The worst 30 days averaged -16% (to 10 April 2020). The lowest 365-day average was 4.0%. So -10% for good is a stress, not a forecast.

## 2. Collateral
| | Hedge | Plain coins | Funds |
|---|---|---|---|
| Dollars moved to or from exchanges, times a year | 1.9 / 1.6 | every change of size, or keep the dollars there | 0 |
| Size, mean / largest | 5.9 / 7.7 points | up to 45 | 0 |
| Coin refills a year; mean / largest | .5; 7.5 / 9.3 | 0 | 0 |
| Crash dollars moved, times a year | 2.4 / 1.8 | alike | alike |
| Forced closings in the past | 0 | impossible | impossible |

- Lowest cover on real prices: 38% of the short (20 July 2017); the exchange closes at 1%.
- **Rise that closes the short:** at the tightest hour 1.87 times the price (+87%). On the tightest 1% of days 2.09 times. Fresh account, no Bitcoin wanted: 2.49 times. Largest real rises: +28% in an hour, 1.58 times in five days.
- **Harsh terms** (coins valued at 80%, demand 5%): 1.47 times at the tightest, 1.43 with 72-hour transfers. No closing either. Transfers of 72 or 240 hours alone: 1.86, 1.81.
- The day after an exchange failed it was +45% (round4, not run again).

| Planted jump, 50 days with a short | Short closed | Account 30 days later against no jump, all cases | When closed |
|---|---|---|---|
| 1.5 to 2 times, stays | 0% | +4 to +9 | |
| 2.6 times, stays | 26% | +14 | -1 |
| 2.6 times, gone after an hour | 24% | -14, worst -69 | **-60** |
| 2.6 times, gone after 20 hours | 26% | -14, worst -72 | **-61** |

**The closing itself costs little. The danger is the way back:** the coins stand without a hedge when the price returns. About 40% of the account is left. Jumps of this size are invented. In these runs the trend kept its old targets and did not react to the jump. Two homes halve this loss. Funds have none.

## 3. Custody
Held, mean / highest since October 2015, % of the account. Two exchanges carry the hedge, the crash dollars lie on those and a third.

| | One main exchange | All exchanges | Coin funds | Gold funds | Everything at the broker |
|---|---|---|---|---|---|
| Full Trend | 15.5 / 19.4 | 34 / 42 | 13 / 18 | 27 / 45 | 66 / 72 |
| Two homes | 9.4 / 11.4 | 22 / 26 | 15 / 30 | 27 / 45 | 78 / 81 |
| All funds + crash orders | 3.4 / 3.7 | 10 / 11 | 16 / 46 | 27 / 45 | 90 / 91 |
| All funds, no crash orders | 0 | 0 | 16 / 46 | 27 / 45 | 100 |
| Plain coins, two exchanges | 11.3 / 25.5 | 26 / 54 | 0 | 27 / 45 | 74 / 91 |

With only **one** exchange Full Trend has 34 / 42 there. After Bitcoin halves, one exchange holds 14.8 / 20.9 (the short's winnings replace the coins).

**Loss of the whole account, 50 start days 2016 to 2024, ledger run again, two days, mean / worst.** After 90 days it is the same within .1.

| | One fails, half lost | One fails, all lost | Both fail, half lost | Both, all lost |
|---|---|---|---|---|
| Full Trend | 7.8 / 9.3 | 15.5 / 18.4 | 15.6 / 18.6 | 31 / 36 |
| Two homes | 4.7 / 5.5 | 9.4 / 10.9 | 9.5 / 11.0 | 19 / 22 |
| All funds + crash orders | 1.7 / 1.7 | 3.3 / 3.5 | 3.3 / 3.5 | 6.7 / 6.9 |

**Expected cost a year, half lost / all lost** (every exchange has the chance shown):

| Chance per exchange | .5% | 1% | 3% |
|---|---|---|---|
| Full Trend | .09 / .17 | .17 / .34 | .52 / 1.03 |
| Two homes | .06 / .11 | .11 / .22 | .33 / .67 |
| All funds + crash orders | .03 / .05 | .05 / .10 | .15 / .30 |

**The other side, honestly.** Two homes do not remove risk. They move 12 points from exchanges to the broker.
- A tenth missing at the broker costs 6.6 / 7.8 / 9.0 on average (Full Trend / Two homes / all funds), before insurance. At a chance of .1% a year that is under .01 a year. The US limit is $500,000 for each customer.
- One coin-fund keeper losing half: 6.5 / 7.3 / 8.0 on average, highest 9 / 15 / 23. Fund shares are kept apart at the broker, but broker insurance does not cover coins stolen from the fund's keeper. At .5% a year: about .04 in all forms. Use two funds with different keepers. If a keeper also runs one of your exchanges, two homes lose much of their point.
- **Broker frozen for 182 days, against the same account not frozen**, mean / worst: Full Trend -.8 / -20.2, Two homes +.6 / -19.2, all funds +2.0 / -28.8. (Two homes counted as the plain mean of both.)
- Buying 9.4 instead of 15.5 by making Full Trend smaller needs size .61. It costs 10 to 12 points a year on the past. Two homes are the far cheaper way.
- All funds: US coin funds for real Bitcoin exist only since January 2024. Earlier days are Bitcoin prices with a fee.

## 4. Two homes on the past
Half the account in each form, evened when a side is off by a point (once in two years, .15% of what moves: .002 a year). "Smaller" = Full Trend made smaller to the same typical fall, or to the same swing.

| 3% funding | Return / worst fall 2015 | 2020 | Swing | Against smaller, same typical fall 2015, 2020 | Same swing |
|---|---|---|---|---|---|
| Full Trend | 31.6 / 11.8 | 27.4 / 9.6 | 14.6, 14.0 | | |
| Two homes | 30.7 / 13.1 | 26.6 / 9.8 | 14.1, 13.4 | -.8 (.7), 0 (1.1) | +.1 (.8), +.3 (1.2) |
| All funds | 29.8 / 14.3 | 25.7 / 10.0 | 14.9, 13.9 | -3.4 (1.6), -1.8 (2.3) | -2.4 (1.5), -1.4 (2.3) |
| Full Trend gentler | 29.0 / 10.4 | 26.6 / 7.9 | 13.6, 13.2 | +1.3 (1.0), +2.6 (1.3) | -.4 (1.0), +.7 (1.0) |
| Two homes gentler | 28.6 / 10.3 | 26.6 / 8.6 | 13.2, 12.7 | +.5 (1.2), +3.0 (1.8) | +.1 (1.1), +1.7 (1.5) |
| All funds gentler | 28.1 / 10.9 | 26.6 / 9.2 | 13.9, 13.2 | -1.9 (1.8), +2.2 (2.5) | -2.0 (1.8), +.8 (2.4) |

At actual funding two homes make 31.2 / 27.4 and gentler 29.1 / 27.6, so 1.3 / 1.7 and 1.0 / 1.0 less than the same form in one home. At -10% they make 1.0 / .9 (gentler 1.5 / 1.9) **more**. All funding levels: `out/q4_past.csv`.

Costs a year since 2015 / 2020, 3% funding, everything netted: Full Trend 1.25 / 1.37, all funds 1.14 / 1.20, two homes the middle.

**In the 26 training markets** (40 histories each, funding there averages 6.2%, errors between markets):

| | Return | Typical fall | Less Full Trend | Same fall | Same swing |
|---|---|---|---|---|---|
| Full Trend | 7.4 | 15.4 | | | |
| Two homes | 7.1 | 15.3 | -.29 (.12) | -.44 (.14) | -.11 (.08) |
| All funds | 6.8 | 15.5 | -.61 (.23) | -.96 (.30) | -.57 (.17) |
| Full Trend gentler | 7.0 | 14.0 | -.40 (.15) | -.14 (.11) | +.01 (.08) |
| Two homes gentler | 6.7 | 13.8 | -.64 (.21) | -.36 (.12) | -.09 (.09) |

The .3 fits the cost sum: (6.2 less 3.4) x .14 = .4. So the two homes bring no profit and little spreading (daily link .84, monthly .97). **They are insurance.** They pay by expected value alone only if an exchange fails about 2 to 3% of years with everything lost, at 6% funding. At 3 to 3.5% funding they pay always.

## 5. One rule for the coin share
Fixed first: on the 1st of each month, hedge if the last 30 days' funding is at least the T-bill rate, else plain coins. Gain against always .375, 2015 / 2020:

| Funding | New rule | Old rule (.375 or .30) | Always .30 | Always plain |
|---|---|---|---|---|
| Actual | **-.11 (.05) / -.19 (.07)** | -.01 / -.01 | -.52 / -.86 | -1.4 / -2.1 |
| 3% | 0 / 0 | +.05 / +.09 | 0 / +.1 | -.4 / -.4 |
| 0% | +.39 / +.38 | +.27 / +.29 | +.3 / +.3 | +.4 / +.4 |
| -10% | **+3.3 / +3.1** | +1.2 / +1.2 | +1.2 / +1.2 | +3.3 / +3.1 |
| Fading | +.20 / +.35 | +.13 / +.22 | -.1 / +.2 | -.7 / 0 |
| Linked | -.07 / +.02 | +.02 / +.07 | -.2 / -.1 | +.1 / +.3 |
| Squeezes | +.15 / -.01 | +.21 / +.17 | +.2 / +.1 | +.5 / +.2 |

It fails my own two tests: no gain at actual funding, and a cost above .1. Low months were followed by good ones, and 14 switches paid for nothing. **Refused.** The old rule costs nothing (.01) and gives a third of the protection. No better form exists that does not need tuning. **Closed.** Two homes also halve the loss from bad funding.

## Checks and limits
- My instrumented ledger equals the project's version 6 exactly (largest daily difference 0). Without costs and with funding set to the T-bill rate, hedge and plain agree within .07 a year.
- One price for coins, contract and fund. The contract's gap to the coin and the fund's gap to its worth are left out. Funding is Binance's; another exchange pays another rate.
- Plain coins assume dollars arrive at once; the line with waiting dollars is the realistic one.
- Failure chances and shortfalls are assumed. Exchange failures come in falls, so expected costs are a little too kind.
- Tax is left out. Selling plain coins or fund shares may be taxed differently from contracts.
- Not independently rebuilt. Scripts: `q12.py`, `q2b.py`, `q3.py`, `q45.py`, `extra.py`, `worlds.py`; `lib.py` holds the ledgers.
