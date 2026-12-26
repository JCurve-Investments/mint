# SAFE: removing MINT's largest single losses (25 December 2026)
Simulated, never traded; data to 30 June 2025. Points = percent of the account; incomes are points a year against MINT as recorded, 91-day errors in brackets. Failure chances are my assumptions, not estimates. Plan on 14% a year for MINT (7 to 22), not on past figures.

## Answer
1. **The loss from one failing company can be cut from 50 on average (58 at the worst past moment) to about 8 (16), at a price of .02 a year** against the cheapest form at one exchange. The form: the pair stays; coins worth 16 points stand at two exchanges as margin, the rest with two keepers.
2. **The reason it is nearly free:** coins are better margin than cash. A rising price that hurts the short lifts the coins too, and they belong to the pair anyway. Cash margin with own custody, the obvious repair, fails: at a third of the contracts it was closed by force 2.2 times since 2015 on average (4 at the worst check hour).
3. **Not repaired:** the trend's own loss in a 50% crash (21, or 24 at the largest drifted size) and the 9 to 11 lost if the exchanges close the short while the trend is out. Avoiding the latter by holding the pair only in a trend costs 1.1 a year. If both exchanges fail together up to 32 is lost (recorded: 58).
4. **Refined costs plus this form earn +1.26 (.16) since 2020;** MINT's past 25.2% becomes 26.7%, fall 11.2 to 11.0. Expect about 15% a year. Ordinary falls do not change.

## 1. Designs (104 rows in `out/designs.csv`; picture `out/frontier.svg`)
Score fixed beforehand: income - failure cost (exchange 1% a year, own wallet .5%, funds and broker .1%, nothing back) - .01 x largest single loss beyond the trend's own.
| Design | Income, mean / worst cell | Failure cost at .5 / 1 / 3% (1%, half back) | Largest loss | of which: failure in FTX week / on a -50% day / short closed / +50% day / keeper | Forced closings, mean / most | Actions a week | Score |
|---|---|---|---|---|---|---|---|
| As recorded | 0 / 0 | .25 / .50 / 1.51 (.25) | 58 | 58 / 58 / 11 / 0 / 0 | 0 | 3.2 | -1.13 |
| Coins and short, one exchange | 1.24 / 1.16 | .20 / .40 / 1.21 (.20) | 48 | 48 / 48 / 11 / 0 / 0 | 0 | 3.2 | .29 |
| The same at three exchanges | 1.24 / 1.16 | as above | 16 | 16 / 16 / 11 / 0 / 0 | 0 | 3.2* | .61 |
| Own custody, cash margin 1/3, one exchange | 1.10 / 1.00 | .05 / .09 / .28 (.06) | 45 | 37 / 45 / 11 / 15 / 23 | 2.2 / 4 | 4.5 | out |
| CME short, coins in funds | .55 / -.03 | 0 | 23 | 0 / 0 / 0 / 0 / 23 | 0 | 2.6 | .22 |
| No pair, own coins (.40% fee: -1.98) | .57 / -.29 | 0 | 24 | keeper | 0 | 2.7 | .16 |
| No pair, US coin funds, New York hours | .30 (1.2) / -.56 | 0 | 24 | keeper | 0 | 1.3 | -.04 |
| No pair, contracts at three exchanges | -.12 / -2.79 | .03 / .06 / .18 (.03) | 15 | 7 / 15 / 0 / 0 / 0 | .3 / 1 | 6.7 | out |
| **Chosen: 16 points of coins at two exchanges, rest in two funds** | **1.22 / 1.16** | **.09 / .18 / .53 (.09)** | **17** | 16 / 16 / 11 / 17 / 15 | **0** | **3.5** | **.79** |
| Chosen, two own wallets (.40% coin fee: 1.05) | 1.27 / 1.22 | the same | 17 | the same | 0 | 3.5 | .76 |

*Moves of dollars are not counted for this form, which flatters it. Cells: 3% and real funding, since 2020 and since 2022.
- **How firm is the choice?** Firm on "coins as margin, several keepers"; loose on the numbers. Amounts of 12.5 to 19 points, two or three exchanges, and moves at 3 to 6 points lie within .05. By the letter the rule prefers one check a *week* (score .003 lower, .1 fewer actions); I kept a daily look because under stress the weekly one closed at 2 of 24 check hours. The chosen form stays within .13 of the best in 15 pairs of price and chance. With 3% funding only, half a pair wins by up to .31. The form at three exchanges has the same largest loss; it loses only because 40 points, not 17, are exposed.
- **Coins left bare.** After one of two failures 5 points are bare on average, 15 at most. The one-in-1,000 fall is 8% within an hour, 26% in a day, 36% in three days: at most 1.1, 3.8 and 5.3 points. Hedge again at the other exchange within the day.
- **Short closed by the exchanges.** On the five days Bitcoin fell 25%, the bare coins ended higher after 4 hours; over 24 hours the worst cost 1.6. On 41 days of -15% the worst was 4.7, or 2.5 if the coins at the exchange are sold at once.
- **Margin.** Coins worth 16 points survive a rise of 65% in one go, 41% if collateral counts 80% and 5% is demanded; the largest past rise in a day was 44%. No closing at any of 24 check hours, nor on the highest price of three venues (run with 19 points).

## 2. Where should crash dollars stand?
| GROWTH | At exchanges | Largest loss | Score | | CORE | Largest loss |
|---|---|---|---|---|---|---|
| Recorded | 55 | 62 | | | One keeper each | 38 (one Bitcoin custodian) |
| Separate dollars, one / two exchanges | 25 | 39 / 22 | .73 / .90 | | Two keepers each | **25** (one short fund) |
| **Separate dollars, three exchanges** | 25 | **17** | **.96** | | Bitcoin custodian, then | 19 |
| Same dollars also back the short, two | 16 | 21 | .98, **broken** | | Crash dollars, one / two exchanges | 10 / 6 |
| No crash orders | 15 | 15 | .75 | | | |

**Never let the crash dollars back the short.** They are spent in the crash, and the rebound then asks for margin: 5 forced closings on average (10 at most). Crash orders earn .50 a year over T-bills since 2020 and .14 since 2022 at the cautious level. Equal income at every venue is assumed. CORE's short fund stays at 25: I know of no second one of the same kind.

## 3. Data guard (`guard/priceguard.py`, 13 tests pass)
| Eleven planted faults, 400 dates, gap after 90 days | Mean | Worst |
|---|---|---|
| No guard / healed after a day | .64 / .16 | -13.1 / -8.1 |
| **Guard, one source wrong** | **.03** (under .005 without the clock fault) | -3.3 (-1.0) |
| Guard, two sources wrong / healed after a day | .21 / .12 | -4.8 / -5.5 |
| All sources wrong alike | .63 | -10.0 |
| Gold false by 10% or tenfold: no guard / guard | .74 to 1.37 / .07 | -6.0 / -.7 |

On 10,049 real marks since August 2018 it never stopped falsely and gave 24 alarms a year, mostly a token drifting from the dollar. MINT on the guarded price: -.79 (.81) since September 2018, +.24 (.23) since 2020: cannot tell. **My pass mark is met for one source only if the caller checks time stamps. It is not met for two sources:** a small equal error (3%) or an equally late clock in two sources passes.

## 4. Specification and test length
`out/REFINED_SPEC.md`; `out/proto.py` gives the same MINT figures (26.7 / 11.0), CORE within .01 a year and GROWTH within .15. **"Quick" is only partly true.** The gap to FWD-V1's version 1 is .8 to .9, since that test omits resets and the gold fund's fee. It passes twice its error after 14 to 47 weeks, with 80% certainty after 28 to 95. If one side uses a gold fund's closes and the other the future, it takes 2 to 10 years. A twin with the record's own costs needs 7 to 21 weeks (14 to 42).

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | Own custody with cash margin is safe | 35 designs, 24 check hours | Nearly all closed by force; three exchanges win | Cash can't follow the price; 40 points stay unsecured claims | Coins as margin | Score .61 to .80, 17 points exposed |
| 2 | That form survives bad terms | Late dollars, 80% value, 5% demand; pair only in a trend | Closings appear; conditional pair costs 1.1 | Margin sized for good terms; every trend then buys and sells the coins | More coins, wider trigger; pair kept | 0 closings |
| 3 | It suits a small account | Moves at $2 to $5; joint failure; bare coins | 44 moves cost .9 to 2.2 at $10,000 | One correction paid as two moves | Settle inside the exchange, move at 5 points | 16 moves, .3 to .8 at $10,000, .1 to .2 at $50,000 |
| 4 | Crash dollars can do two jobs | Dollars gone for 48 hours after a 10% fall | 5 closings | Spent exactly when needed | Keep apart, three exchanges | 0 closings, largest loss 17 |
| 5 | The middle of three catches every fault | Two sources wrong | Outvoted: 1.5 lost on a halved price | A vote can't see a shared fault | Stop on split plus jump; it then stood still 51 marks in November 2018, so compare each source with itself | .03 lost, no false stop |

## Kinds, faults, limits
- **Kinds:** incomes, losses and margin are *arithmetic* at assumed events; the guard is *supported by independent historical evidence* for single faults. No new skill.
- **My faults:** event (b) first covered rises too; a program line set wrong margins in round 1; new coins were not left at the exchange (167 false closings). All rerun. Every repair was found after looking and tested on the same history.
- **Untested:** real collateral terms (95% and 1% assumed), a negative dollar balance, real closings of short legs, failure of both exchanges as a likelihood, own-wallet losses, US coin funds before 2024 (priced as coins less .25%), whether AP may use these roles, tax. Fees rest on COST's extracts. One author wrote both ledgers; no independent rebuild.

Code: `code/` (`safelib.py`, `c0` to `c9`, `g_guard.py`), numbers in `out/`, 287 lines in `LEDGER.csv`.
