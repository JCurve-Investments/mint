# Review a: timing, profit maths, costs, risk comparison
Own code (`own.py`, `r1` to `r19`), from saved raw prices, trades, funding and headlines to June 2025. Points a year at equal risk, error in brackets, 90% range in square brackets.

| Entry or claim | Theirs | Mine | Result | Why |
|---|---|---|---|---|
| "Consistent funding lowers MINT by .57" (CARRY-K8) | -.57 (.23) | **+.05 (.21) [-.32, +.37]** | **wrong** | MINT's saved carry part earns an assumed 8% until 30 April 2021; real funding averaged 36.6% from July 2020 to then. The team charged the trend part the real rate but left the carry part on 8% |
| Real funding 17.8% on days held, 13.3% on all days | July 2020 to June 2025 | 17.8, 13.3 | holds | 33.7 to end 2021, 11.0 since 2022. Applies only if the trend part uses perpetuals. Held as spot it pays none |
| FUNDING-PARK | +.76 (.28) | **+.44 (.23) [+.07, +.81]** | corrected | Parked money earns T-bills on the whole half; MINT's carry uses 75% and its idle 25% earns nothing. That interest alone is +.36. Doubled costs +.07, late +.39, without 2023 +.20. On funding as paid **-.29 (.14) [-.51, -.06]** |
| CARRY-K1K4 | +.27; -.05 at 2x | +.25; -.08 | holds | |
| HYBD-CRASH | +.27 [+.01, +.52] | +.27 [-.01, +.54] | number holds, label does not | No lookahead: the odds dated d react to the return of d-1. Lower end is below 0 with blocks of 30, 60, 120 and 180 days (-.02) |
| V2-MONTHEND | +1.15 (1.07) | +1.19 (1.08) | holds | Signal one session earlier: +1.99 |
| V2-PREFED | +.96; +.15 at 2x | +.96; +.15 | holds | 1.8 times the account on event nights |
| MI1-D1 | +1.48 (.88) | +1.62 (.84) | holds | 2023 on: .10% a cycle. "One day late" only moves the finished results by a day, so it tests nothing |
| MI1-D2 | +1.08 (.68) | +1.10 (1.25) | holds, error larger in my build | 22 trades, one since 2023 |
| DEAR-OPTIONS | +.80; -1.26 at 2x | +.80; -1.82 | holds | At 1.5x cost -.51 |
| TRENDFUND-BTC | +1.78 (1.31) | +1.78 (1.25) | holds | My own extra setting: -1.51 |
| NEWS-BURST | +1.75; +.06 at 2x | +2.02; +.33 | holds | |
| BRK-MONTH | +1.14 (.85) | +.82 (.88) on GLD | holds | Bitcoin pays no financing in the stream; real funding would cost .14. Over holding all month +.08 |
| Q8-CARRY | +.84 (1.04) | +.84 (1.06) | holds | Without INR, KRW, BRL +.45 |
| INDEX-DIPS | +.83 (1.00) | +.79 (1.01) | holds, fragile | At the next close instead of stale index opens: +.26 (.91) |
| SPLIT1 | +.53 (.11) | +.53 (.11) | holds | MINT's Bitcoin part reproduced exactly. Any four hours give .47 to .63: arithmetic, and already inside |
| TM-LEARN | +.71 (.64) | +.55 (.63) | holds | With real funding on its long Bitcoin +.28; a constant holding +.93 |
| CAUSES-COINS | +2.03 (2.17) | +2.03 (2.07) | holds | With real coin funding +2.37 |
| ANT-GAP, size correction | +.88 (.74); 2x +.89 | **+.75 (1.18) [-1.16, +2.72]; 2x +.38** | corrected | Shrinking a series whose weights were already distorted gives too small an error, and doubled costs that "help" |

## The yardstick
- **Gold weekend fault (bench.py).** `multiply` and `_direction` move gold clues by calendar days. A clue known on Friday or Saturday changes Monday's session, though its order fills only at Monday's close. A test clue that knows Monday on Friday evening earns +4.5; with the right lag, -.4. "One day late" does not catch it. In 17 gold-only entries whose size I could recover the fix moves results by -.06 to +.18 and no zone changes.
- Gold booking (session booked next day), equal-risk formula, twin: correct. My circular bootstrap gives the same errors (ratio .98).
- **T-bills.** MINT is neither above nor including T-bills: Bitcoin is charged 3%, gold and carry are not charged, idle cash earns nothing. Adding streams measured above T-bills is therefore slightly cautious and acceptable. Crediting T-bills only to the new version is not (FUNDING-PARK).
- **Sizing.** Streams idle for long get large sizes on return. The correction in verdict.py is sound for ordinary streams. It cuts only above 25% (cutting all above 20% changes one zone, MI1-D1, whose lower end sits at 0), and scaling the doubled-cost and late figures in a straight line fails when the first size was far off (ANT-GAP).
- 222 of 223 stored numbers match their saved series (GBTC-MOOD differs by .03).
- Zones affected: 3 of 226 by the changes below; about 6 more sit so close to a border that another bootstrap moves them.

## Changes that must be made
1. CARRY-K8: replace -.57 by **+.05 (.21) [-.32, +.37]**, zone 7 to 5. Delete "MINT's history is a little too good". Both parts on funding fully paid: +1.23 (.56), not +.61. Carry above T-bills: +.19 (.53), not -.44; on paid funding +3.38 (1.28), not +2.72.
2. State that MINT's saved carry part uses an assumed 8% before May 2021.
3. FUNDING-PARK: +.44 (.23) [+.07, +.81], doubled costs +.07, and zone 2 to 5 by override: the script would keep it in 2, but the sign depends on the assumed funding cut (-.29 on paid funding).
4. HYBD-CRASH: zone 2 to 3.
5. SPLIT1: do not count it as a promising improvement; list it as already inside. With 3 and 4, no new idea is left in zone 2.
6. ANT-GAP: +.75 (1.18) [-1.16, +2.72], doubled costs +.38, zone 3 stays. Replace "2% a bet is about +.5" (it gives -.13 (3.66) and 75% of MINT's risk). Exactly 20% of risk is .5% a bet. Bets are placed about 37 hours before the release, not 24.
7. Describe the gold weekend fault, and shift gold by sessions in any rerun. Rerun final/combine.py after 3, 4 and 6; the saved FUNDING-PARK and ANT-GAP series carry the old numbers.
8. MI1-D1: remove the "one day late" figure.

## Not checked
TM-LEARN's weights and ANT-GAP's events come from the original code. Option spreads before November 2024 are assumed from later trades; no free data can test them. Gold entries whose size could not be recovered were not rerun with the right lag. Laboratory, power and overfitting were outside my part.
