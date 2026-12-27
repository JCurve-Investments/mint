> **After review, 25 December 2026:** plan on .5 point a year (0 to 1), not .9; "independent" is too strong for fills that repeat old crash moments; most of the gain of form C is larger orders. See ../review/crash/REVIEW.md. The text below is the team's own and was not changed.

# Crash orders: real, fillable, and better when the money goes to the nearest orders
**Status: supported by independent historical evidence** (three changes registered in advance passed on markets never opened before). Not "validated on new data": the crash days are the same as in the old studies. "Points" are a year on the whole account; errors in brackets. All to 30 June 2025; paper only.

## Answer in short
1. **The fills are real.** Out of 8,040 orders checked trade by trade, 96 to 100% of a $1,000 order would have been filled under the exchange's own price rule, at the same profit as on minute bars.
2. **What pays is an empty order book, not the size of the forced selling.**
3. **The old 1.57 points broke its own 10% money limit.** With open positions and resting orders together held to 10% it is **1.41** (pairs 1-100, bar costs).
4. **Remedy.** The same 10% behind only the orders nearest to their price, half of it 16% deep: **2.88 (.50)** against 1.65 on fresh markets.
5. **Planning figure: about .9 point a year (.7 on the fresh pairs alone); the old rule about .3, not .5 to 1.**

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | Fills are an illusion of minute bars | All public trades around every order; displayed book 2023 on | $1,000 filled 96% (pairs), 100% (contracts); 1.59 against 1.57 | Before 2021 a quarter of pair fills had under $1,000 behind them | Judge by trades, small sizes | Holds from 2021 |
| 2 | Money lies behind orders that never fill | Give it to the nearest orders | 3.5 points at 1% an order | **Mine:** every fifth minute all orders tied and rounding chose | Distance in units of the coin's movement, ties against us | 2.2 at .5%, 2.9 at 1% |
| 3 | Profit can be predicted order by order | 16 measures, walk-forward, chance, expected net, downside | Expected net beats chance: +.2 (.2) and +.1 (.2) at equal money | Gain vanishes once money sits at the nearest orders | Dropped | +.05 to -.2 |
| 4 | We sell too early and too shallow | 12 exits, depths 6 to 16% | Rebound runs 4 hours; 16% orders won in 98% of cases | About 250 cells looked at on spent data | Three forms fixed, fresh markets | Table below |

## Registered test (committed first; same strict 10% for all)
| Fresh sets, August 2020 on | Base 8% | A: .5% each, nearest | B: 12% deep, 1% each | **C: half at 8%, half at 16%, out at full regain** |
|---|---|---|---|---|
| Pairs ranked 101-250 | 1.32 (.24) | 2.02 (.35) | 1.97 (.41) | 2.43 (.45) |
| Coin-margined contracts | 1.97 (.35) | 2.17 (.37) | 2.38 (.50) | 3.34 (.62) |
| **Both, equal money** | 1.65 (.29) | 2.10 (.33) | 2.18 (.44) | **2.88 (.50)** |
| More than base | | .45 (.12) | .53 (.21) | **1.24 (.26)** |
| Holm p over three | | .0003 | .007 | .0002 |
| Double cost / worst day | 1.51 / -.3% | 1.88 / -.3% | 2.07 / -.1% | 2.72 / -.1% |

All six years are positive for each form. On the pairs, slots given at random instead of to the nearest earn 1.36. On trades one by one form C earned 2.43 on the pairs, the same as on bars. **Coinbase, 60 days not used before:** every form gains (t about 3; C 6.8% a fill), but the advantage over base is not proven there (t .5 to 1.6; about 50 coins).

## Fills
- **Time:** the price stayed at or below our level 11 to 14 seconds in the first minute (median). Median sold below our price: $90,000 (pairs), $650,000 (contracts 1-100).
- **Queue.** A trade below our price can only happen after our order is filled, so the queue models are harsher than the rules of the exchange. Share of income kept behind one, two and five times all displayed bids: contracts 1-100 92, 63 and 21%; contracts 101-250 73, 36 and 15%.
- **Adverse selection is real.** Bare touches earn 3.5 to 4.1%, orders run through by over 4% earn 2 to 2.8%. Orders missed behind two books would have earned 3.8 to 4.3%, those filled 2.5 to 3.1%.
- **Delay** of 1 or 5 seconds costs nothing; 60 seconds cost 3 to 10% (old rule), 6 to 12% (C).
- **Refused.** Without any fill in minutes with 20 or more fills the old rule keeps .90 of 1.59 (pairs) but .56 of 2.61 (contracts). C without minutes with five or more fills: 1.84 of 2.43.
- **30, 50, 70% of winners missed.** Old rule, pairs: 1.01, .66, .28. C on the fresh pairs: 1.27, .63, **-.23**; B 1.25, .86, .35. B is the sturdier form.
- **Spread** in 18 sampled crash minutes: 5 hundredths of a percent before, 9 during, 3 at the exit; for moments nearly 2%.

## Why it pays
| Explanation | What it predicts | Found |
|---|---|---|
| Forced selling | More profit after contract discounts, liquidations, falling open interest | **No.** Discount -.2 (.5), real liquidations .8 (.8). Large taker sales mean *less* profit: -1.6 (.6) |
| **Buyers withdraw** | More profit when price falls far on little selling, and with a thin book | **Yes.** +2.2 (.6) and -2.9 (1.3); fresh pairs +2.2 (.9), registered as secondary. Bids within 1% shrink to a third in the minute |
| Bitcoin rebound | Nothing left after Bitcoin | Partly: .5 per unit of Bitcoin, 2.7% (.3) a fill remains |
| Survivorship | Dead coins lose | No: coins later delisted earned 2.9%, others 3.3% |

Figures: change in net % a fill from the lowest to the highest value, pairs 1-100. Forced selling starts the fall; the pay is for standing there when others have left. The effects are moderate and overlap.
**What to predict (C3):** whether an order will soon be hit, and the state of the whole market. Not direction, not chance of profit (87% of orders win anyway). Hold up to four hours. Stay out when the fall is not market-wide. Waiting 15 minutes after the gate opens throws away three quarters of the income: 61% of fills come within five minutes, so the money cannot be fetched from T-bills in time.

## Danger
- **Minute marks:** C fell at worst 2.3% (pairs 1-100), 1.6% (101-250) and 2.6% (coin contracts); the worst days were 12 March 2020 (-2.0%, ended +.2) and 19 May 2021 (-1.8%, ended +1.9). 5 August 2024 and 3 February 2025: under -.7%, both ended positive. LUNA week: gains, but partly luck in LUNA and UST themselves; single fills lost up to 28% there and 37% elsewhere (.2% of the account each).
- **Long declines:** 2018 .4, December 2021 to June 2022 positive in every form. Few fills, no bleeding.
- **Fills come together:** 100 fills on one day count like four or five separate ones. A full book that halves without rebound costs 5%.
- **Exchange or dollar token fails:** up to the whole 10%. A chance of 5% a year would cost .5 point and eat most of the planning figure. This is the largest risk and no test here covers it.

## MINT (January 2020 to June 2025, 10% in dollars without interest)
| | Return | Worst fall | Sharpe |
|---|---|---|---|
| Best MINT | 24.9% | 12.6% | 1.45 |
| + old rule, strict, fresh pairs | 26.0% | 12.0% | 1.52 |
| + form C, fresh pairs | 27.3% | 11.6% | 1.59 |
| + form C at half effect | 25.9% | 12.2% | 1.51 |

In MINT's five worst falls C added 1.5, .4, .2, 2.3 and 0 points. **Planning:** average since 2022 of C on pairs 1-100 (2.8) and 101-250 (1.9), halved for missed fills and fading, less .27 idle interest = .9; old rule the same way .3. On average only .02% of the account is at work; if the venue pays T-bill interest on ready dollars, .27 comes back (untested). Contracts need less cash but bring margin risk. The first half of 2025 gave only .1 to .6.

## Live record
`FORWARD_DESIGN.md`, `live/record.py`: Coinbase, form C main, others beside it. Tested on 3 February 2025: 66 of 66 fills equal my study engine at the same price; a broken-off run was rebuilt without a double line. KuCoin, OKX and Bitstamp are refused here.

## Faults made and mended
(1) Ties in the first ranking (cycle 2). (2) First strict-money run let 17% be used in one minute, same cause. (3) On the old sets my trade files end before some late exits of form C (2.51 instead of 3.02); on the fresh pairs they reach the exit. (4) The recorder first flagged every line after one altered line; now only that one. (5) To stay near the disk limit the raw trades of the contracts were deleted after use; `ticks.py o` and `ticks.py a` fetch them again.
**Untested:** real refusals and cancels, our own price effect, queue on coin pairs (no archive), tax and current fee tiers, days after June 2025.
