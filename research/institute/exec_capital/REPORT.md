# Execution and capital of E1, 29 December 2026
Paper only, nothing after 26 June 2025 scored. Points = percent of the whole account a year. Pairs: since October 2015 / since January 2020. Errors in brackets: 91-day blocks on the past, worlds or mechanisms (the larger) in training markets. The plan was written first (`PLAN.md`).

**Answer.** E1's trading is already close to as cheap as it can be. No band, edge, slicing or waiting rule makes it better. Bands save .14 to .4 of cost and lose more by being late. One small thing is real: keep the exchange's dollars nearer to zero (+.05 on the past, +.04 in training markets). It is housekeeping, not return worth an examination.

**Checks.** My ledger equals the project's to the last digit for E1, X1 and X0. All profit sources add up to the daily return (1e-15). One-minute prices equal the engine's price at every decision.

## 1. What the orders cost (Bitcoin, netted target)
510 orders a year, middle size .6% of the account, 4.5 / 5.0 times the account traded a year.

| Points a year | 2015 | 2020 |
|---|---|---|
| Fee | .25 | .27 |
| Spread, 3 bp (assumed) | .14 | .15 |
| Allowance for slippage charged by the engine (2% of the day's swing) | .28 | .29 |
| **Charged in all** | **.67** | **.71** |
| Delay 1 min, measured | | -.01 (.02) |
| 5 min | | +.05 (.03) |
| 15 / 30 min | | +.09 (.06) / +.16 (.08) |
| 60 min | +.01 (.10) | +.11 (.12) |
| 6 h | +.11 (.17) | +.15 (.21) |
| 24 h | +.36 (.40) | +.54 (.57) |
| Impact, account 10 thousand / 1 / 100 million | .02 / .18 / 1.77 | .005 / .045 / .45 |
| 5% / 10% / 25% of decisions missed | .02 / .07 / .09 | .02 / .05 / .01 |
| Funding received at the assumed 3% | +.72 income | +.70 income |

- Minute delays use August 2017 on: +.04 (.03) at 5 min, +.05 (.11) at 60 min. Of the six delays only 30 minutes since 2020 reaches two errors. That is what luck gives in so many looks.
- **The engine's allowance is enough.** Delay, impact and misses together stay under it up to about 24 million dollars at volumes since 2020 (about 2 million at 2015 volumes, where the volume before August 2017 is my guess of 10 million a day). Volume counted is Binance spot alone, which is strict.
- Gold: 7 orders a year, cost .06, next opening instead of the close -.03 (.15) / +.07 (.21), impact .02 at 1 million, .2 at 100 million.
- Other costs already inside E1: putting coins back to their share .13 / .11, funds' fees .06, interest owed at the exchange .06.

**Whole ledger run late** (against E1 at equal swing; mean of six order hours):

| | 1 h | 6 h | 12 h | 24 h |
|---|---|---|---|---|
| 2015 | -.01 (.15) | -.21 (.24) | -.21 (.37) | -.67 (.59) |
| 2020 | -.06 (.14) | -.22 (.30) | -.25 (.51) | -1.05 (.80) |

Exchange down 6, 24 or 48 hours at the 20 wildest hours: between -.00 and +.10, all noise, but the worst fall grows from 9.5 to 10.0. Only four of these events are after 2020.

**Does E1 buy into its own momentum?** Yes, slowly. It buys after a rise (29 / 41 bp in the 6 hours before). In the first hour nothing follows. After three days the price is 36 / 35 bp further in the order's direction, worth 1.6 (.6) / 1.8 (.9) a year, after a week 3.0 (1.1) / 2.8 (1.6). Buys carry it (+101 bp in three days), sells little (-25). This is the trend itself. So minutes do not matter, days do, and every rule that waits pays for it.

## 2. Cost-saving rules
Against E1 at equal swing. Past = mean of six order hours. Training = 28 markets, 24 histories each.

| Rule | Cost saved | Past 2015 | Past 2020 | Training, stress | Training, ordinary | Verdict |
|---|---|---|---|---|---|---|
| Band .02 to centre | .17 | -.04 (.22) | +.10 (.23) | -.12 (.06) | -.18 (.06) | refused |
| Band .02 to edge | .30 | -.49 (.38) | +.07 (.41) | -.41 (.09) | -.54 (.15) | refused |
| Band .05 to centre | .32 | -.48 (.64) | +.48 (.62) | -.46 (.11) | -.65 (.25) | refused, 2020 is luck |
| Band .05 to edge | .41 | -2.04 (1.05) | -.31 (1.29) | -.89 (.22) | -1.38 (.35) | refused |
| Band .10 to centre | .40 | -1.88 (1.26) | -.58 (1.34) | | | refused |
| Band .10 to edge (one hour) | .47 | -5.0 (2.2) | -1.6 (2.7) | | | refused |
| Slices over 3 h | -.01 | +.04 (.11) | -.04 (.10) | -.06 (.02) | -.04 (.04) | nothing |
| Slices over 6 h | -.03 | -.03 (.14) | -.08 (.16) | | | nothing |
| Wait until the target stood one day | .15 | -.33 (.48) | -.40 (.66) | -.64 (.12) | -.76 (.22) | refused |
| Wait 12 h | .05 | -.08 (.23) | -.10 (.29) | | | refused |

- **The saving is real, the total is not.** All band rules lose in all four price mechanisms. The edge saves more than the centre, as Davis and Norman say, but their proof has no trend in it. With a trend the edge is always behind on the way in and out.
- Worst falls also grow: 11.5 instead of 9.5 for band .05 to centre since 2015.
- 41% of the traded amount is undone within a day. It costs .27 a year. That is the most that perfect foresight could save. The waiting rule finds half of it and loses three times as much elsewhere.
- **Large accounts.** At 100 million, impact on top takes E1 to 26.1 / 25.0. Slices over 6 h then bring back 1.15 (.34) / .21 (.19), but only if each slice is priced as a separate order. Under the strict square-root law slicing saves nothing. Not proven, and not needed under about 20 million.
- **Small accounts.** If the smallest contract order is 100 dollars (from memory, check at the exchange), an account of 10 thousand cannot place 67% of the orders. A band of .01 stands in for that: -.15 (.14) / -.08 (.17). Harmless.

## 3. Dearer trading

| Return / worst fall | Costs x1 | x2 | x4 |
|---|---|---|---|
| E1, 2015 | 28.7 / 9.5 | 27.4 / 10.0 | 25.1 / 11.3 |
| X1 | 29.0 / 10.4 | 27.7 / 10.7 | 25.2 / 11.8 |
| X0 | 31.6 / 11.8 | 30.0 / 12.6 | 26.9 / 14.4 |
| E1, 2020 | 25.8 / 6.7 | 24.6 / 6.9 | 22.2 / 8.4 |
| X1 | 26.6 / 7.9 | 25.3 / 8.1 | 22.8 / 8.6 |
| X0 | 27.4 / 9.6 | 25.9 / 9.8 | 22.8 / 11.5 |

E1 loses 1.2 at double and 3.6 at four-fold costs, X1 1.3 and 3.8, X0 1.6 and 4.7. E1 stands costs a little better in spite of three times as many orders, since they are small and cancel each other. Bands begin to pay near double costs and pay clearly at four-fold (.02 to edge +.67 (.40) / +1.15 (.40)). So the band is a rule for a dear exchange, not for this one.

## 4. Where the dollars are (`daily_ledger.csv`, every day)

| % of the account since 2015, mean / lowest / highest | | Earns |
|---|---|---|
| Coins at exchanges | 24.9 / 16.9 / 34.6 | Bitcoin's move |
| Coins at keepers | 12.9 / 5.7 / 18.7 | Bitcoin's move less .25% |
| Dollars at the exchange above zero | .8 / 0 / 10.5 | nothing |
| Dollars owed at the exchange | -.9 / -9.8 / 0 | costs T-bills + 5% |
| Gold fund | 26.7 / 0 / 44.9 | gold less .10% |
| Crash dollars | 10.1 / 8.5 / 11.0 | modelled 4.3% / 7.7% on themselves |
| T-bills | 25.5 / 3.2 / 57.7 | 1.8% / 2.5% |
| Short contract (no dollars, a debt) | -24.2 / -44.6 / 0 | the opposite of Bitcoin, plus funding |
| *Real Bitcoin holding* | 13.8 / 0 / 45.1 | |
| *Bitcoin plus gold* | 40.5 / 0 / 85.1 | |
| *Money placed outside T-bills* | 75 / 42 / 101 | highest on 20 July 2017 |

Since 2020 it is the same within one point. The highest is then 97.

| Points a year, before compounding | 2015 | 2020 | Share |
|---|---|---|---|
| Bitcoin, coins less short | 21.7 | 17.4 | 83 / 73% |
| Gold | 3.8 (1.3) | 5.4 (2.0) | 15 / 23% |
| Funding (3% assumed) | .72 | .70 | 3% |
| Crash orders (modelled; no income before 2020) | .43 | .76 | 2 / 3% |
| T-bills | .41 | .55 | 2% |
| All costs and fees | -.94 | -.97 | |
| Interest owed | -.06 | -.06 | |
| Sum | 26.1 | 23.8 | |

**Three quarters or more comes from one seventh of the money.** The coins with their short cost much room and earn .7.

**Counted twice?** Almost not. T-bill cash was never under zero (least 3.2%). One day since 2015 the refill the exchange was owed was larger than the T-bills by .8 points, so .8 points of crash dollars had two jobs. Crash dollars were over a point short on 24 days. On the worst crash-order days the account held little or no Bitcoin and the T-bills were 6 to 52%. But the crash dollars' own low inside a day is -26% of them, 2.6 points of the account. Fall inside the day since 2020 is 9.4, not 6.7.

**Safety in the worst hour.** Collateral 44% of the short at the least (28 February 2022); the exchange closes at 1%. A rise to 1.96 times the price closes the short (June 2022), 2.2 on the tightest 1% of hours. The largest real rises were 28% in an hour, 44% in a day, 59% in three days. The crash dollars are not needed for this.

## 5. Better use of the money
Against E1 at equal swing, 3% funding.

| Change | 2015 | 2020 | Training stress / ordinary | Verdict |
|---|---|---|---|---|
| Crash share 0 | -.36 (.14) | -.73 (.24) | -.04 (.24) / -.46 (.27) | keep 10% |
| Crash share 5% | -.18 (.07) | -.37 (.12) | -.02 (.12) / -.23 (.14) | |
| Crash share 15% | +.17 (.07) | +.35 (.11) | +.06 (.10) / +.22 (.13) | refused, see below |
| Idle dollars out above 1% or 2% | .00 (.01) | .00 (.01) | .00 (.02) / .00 | nothing |
| Idle dollars out **and debts paid** from 2% | +.05 (.01) | +.05 (.01) | +.04 (.01) / +.04 (.002) | **real, tiny** |
| The same from 1% | +.06 (.01) | +.06 (.01) | | 44 transfers a year |
| Always 4% of dollars there | -.04 (.02) | -.08 (.04) | | refused |
| Gold contract + T-bills, financing T-bill +.25 / +.5 / +1.0 | -.22 / -.31 / -.48 | -.25 / -.33 / -.51 | at +.5: -.21 (.01) / -.25 (.01) | refused |
| Coins .25 | -.03 (.04) | +.06 (.06) | .00 (.11) / -.37 (.05) | |
| Coins .30 | -.01 (.03) | +.05 (.04) | .00 (.07) / -.21 (.03) | insurance only |
| Coins .45 | +.01 (.03) | -.03 (.04) | -.13 (.14) / +.20 (.03) | refused |

- **Idle money is not a source.** Dollars idle at the exchange lose .01 to .02 a year. The interest on crash dollars is .18 / .25, already less than the orders earn if the model is right.
- **Crash share 15%** buys more of a modelled income. The fall at closing gets smaller, but the fall inside the day grows (9.4 to 10.6 since 2020), free cash goes to -5.3%, and more money stands at exchanges (highest 48%).
- **Gold contract.** It frees 37 points of cash, but the cash only goes into T-bills, which pay less than the financing costs. It would pay only if financing were under the T-bill rate less .15. The financing figures are assumed.
- **Coin share** is only a bet on funding: at 0% funding .30 gives +.3 and .45 gives -.3; at actual funding -.6 / -.9 and +.6 / +.9. .45 needs borrowed money (free cash -10%) and the short closes at 1.52 times. .30 costs nothing at 3%, lifts that to 2.23 times and keeps free cash above 8.7%, but gives up .6 to .9 if funding stays as it was. AP's choice, not a refinement; the choice by funding stays closed.

## 6. What can go on
**Nothing here earns an examination as a gain in return.** One change of housekeeping is worth writing into the rules:

**K1, exchange dollars within 2%.** Each day at 00:00 UTC look at the dollars at the exchange that carries the short. If they are above +2% or under -2% of the account (now 5% both ways), order a transfer of the whole difference to zero, from or to T-bills. It arrives after 24 hours; at arrival move only if still outside 2%. T-bills first, crash dollars only if T-bills are gone. All else as E1. Transfers 21 a year instead of 5. At 5 dollars each it pays only above about 160 thousand dollars; below that leave 5%. The gain rests on the assumed charge of T-bill + 5% on dollars owed.

**Practice, no change to rules.** Send orders within the hour. If a decision is missed, still send it, up to the next one or two; after a day the delay costs up to a point a year if it happens always. No band, no edge, no waiting.

## Limits
- Spread, fees, the 3% funding and the charge on owed dollars are assumptions. The high-low of the minute after a decision was 5 to 17 bp since 2018, so 3 bp of spread is not too low.
- One price for coin and contract. Before August 2017 only hourly prices.
- Band rules in training markets use hourly made-up prices. Whether those carry the same follow-through as real ones is not known; the past says the same thing more weakly.
- Added after seeing results: smallest order, bands .005 and .01, falls inside the day by crash share, K1 in training markets. K1 was one of nine transfer rules tried on the past.
- One account at one main exchange; failure of the exchange is covered in FUNDING.md.
- Not rebuilt by a second person.

Files: `lib.py` ledger, `mins.py`, `d1.py` shortfall, `d3.py` rules and costs, `d4.py` order hours, `c1.py` places, `c4.py` changes, `worlds.py`, `d5.py` training, `extra.py`. Tables `out_*.csv`. The one-minute files (public, data.binance.vision) stay in /tmp/bn1m.
