# Final independent review of CORE and GROWTH (24 December 2026)
Own code (`code/`, all output in `results.txt`, daily series in `daily.csv`). The rebuild was written before I read `challenger/mix.py`; the stress tests came after. I had read the teams' code for the parts first, so close agreement shows the sums are right, not that a second reader would choose the same rules. January 2020 to June 2025. Falls are at daily closes unless said. Brackets: standard error, 91-day blocks. "Corrected" = reserve at its since-2022 level (+.7), SHRIX at +2.5 over bills, crash orders at half.

**In one line:** the arithmetic is right and I found no lookahead. The claimed gain is not established: after correction it is +2.4 (2.5), and nearly all of it is the crash orders.

| | Claimed | My rebuild | Corrected | Worst fall inside the day | Planning, mine |
|---|---|---|---|---|---|
| CORE | 18.5 / 4.9, Sharpe 1.79 | 18.5 / 4.8, 1.81 | **16.8 / 5.4, 1.62**; since 2022 12.9 | **6.0** | **10.3 / 11.7** (claimed 10.9 / 10.5) |
| GROWTH | 24.4 / 7.9, 1.64 | 24.3 / 7.9, 1.64 | **23.0 / 8.3, 1.55**; since 2022 19.9 | **8.5** (8.9 with crash orders at half) | **12.9 / 18.5** (claimed 13.0 / 18.2) |

Planning, reshuffled blocks: worst fall mid 9.2, one in ten above 13.4 (CORE); 14.9 and 22.2 (GROWTH). Mine uses crash orders at .77 a year, reserve +.34, SHRIX +1.7, and 1% a year exchange failure on the crash dollars, which `mix.py` leaves out although the plan promises it (.1 point).

## Verdicts
1. **CORE's past record: survives as arithmetic, weakened as evidence.** Regulated MINT from raw prices: 24.3 / 10.2, daily link with theirs above .9999. Real IBIT closes: 24.2 / 10.3. Early share-market closes: no change. A signal one day old: 20.5; double cost: 22.6; other fill hours 22.2 to 25.3, falls to 13.1. Both US funds have existed together only since January 2024; before that CORE could not have been held as described.
2. **"+4.9 points, p .026": falls as a finding.** I get +5.2 (2.6). Reserve corrected: 4.8. SHRIX corrected: 4.7. Crash orders at half: 3.3. **All three: +2.4 (2.5), p .16.** Without crash orders: +.5 (2.4). Since 2022: +2.8 (2.6), corrected +.6 (2.6). Also, "at MINT's swing" means 1.75 times CORE, which needs borrowing. Without borrowing the gain is +3.0 (1.5), corrected **+1.4 (1.4)**, against MINT with T-bills at CORE's own swing.
3. **CORE above Round I's candidate: weakened.** Against the regulated version, both corrected: +.9, all from crash orders; without them -.2. The small error (.3) covers price luck only, not whether the crash orders fill. **Round I's version with exchange funding (19.5 / 5.5, Sharpe 1.91) beats CORE by .8 (1.1)** and is missing from the comparison. It carries exchange risk and fading funding, but must be named.
4. **GROWTH: past record survives, gain weakened.** +2.8 (1.5); with crash orders at half +1.5 (1.4). Its real danger is the exchange, see below.
5. **Low-fall mixes: "about 2.5%" survives at closes only; "8.1% with a fall under 1%" falls.** At minute marks that mix fell **2.2%** on 19 May 2021, because crash orders are open at once while the daily file books only finished trades. Corrected, 10% trend gives 6.5 / 2.6 and 30% gives 10.7 / 3.5. In a -19% SHRIX season on top of August 2024: 4.1 and 5.2.

## Parts without an earlier outside review
- **Reserve: survives, tiny and fragile.** Mine: +1.65 (.38) on the sleeve, since 2022 +.9 (.3); theirs 1.5 and .7. Interest is counted once, the rule uses yesterday's data, drift between resets is left out. Model against real BITI: .06 points a year apart, daily noise .21%. At double cost since 2022: +.6. Weak point: if coin and futures are compared an hour apart, the entry signal is spoilt (since 2022 +.1 at 15:00, -.2 at 17:00). In CORE it is worth about .15 to .3 points.
- **SHRIX:** outside 2023-24 its income in this window was only +1.1. In CORE: .3 to .4 points.

## Crash orders
CORE with dollars idle and no orders: 16.1 / 5.7; the same money in bills: 16.4 / 5.6. So the orders add **2.1 against bills** (2.5 against idle dollars): true to the record. Half effect: +.9. Double cost: +1.9. Without the best five days: +1.5. Thin fills out, gains cut at 6%, prices .5% worse: +1.6; also missing 30% of winners: +.9. **Quote .5 to 1.** All fills are simulated.
- **Account size.** Orders are $10 at $10,000 and $50 at $50,000. At $10,000 with the old $10 minimum, 9% of buys end too small to sell; at $5,000 61% of orders are refused. $20,000 and more is fine.
- **On bad days they deepen the hole first:** 7 September 2021, CORE's low from the last close is -4.2% with them and -3.2% without. Over the whole record they reduce the intraday fall (6.9 to 6.0).
- **GROWTH's cash.** MINT's coin half uses up to 85% of itself. Idle money on the exchange is at least 7.5% of the account and under 10% on 15% of days, but the hedged pair is written on that idle money. Taking the orders' dollars from the pair and keeping 100% MINT gives 26.6 / 8.9 (half effect 25.3 / 9.3). So yes, it could run beside full MINT; more return, more fall. Seen after the fact: a lead, not a result.

## Timing and hidden exposure
Clocks hide nothing: Sharpe from 1-, 2-, 3- and 5-day sums is 1.80, 1.83, 1.82, 1.79 (monthly sums 1.58; MINT falls likewise, 1.44 to 1.27). All on a 16:00 clock: fall still 4.8. Worst 2-day loss 3.3%.

| Points in the window | Mar 2020 | May 2021 | June 2022 | FTX | Ian | Aug 2024 |
|---|---|---|---|---|---|---|
| CORE | -1.6 | +1.4 | -.2 | -1.6 | -1.7 | -3.2 |
| GROWTH | -3.1 | +1.4 | -.7 | -2.0 | -.2 | -5.6 |

**Exchange fails (all money there lost):** CORE loses 10%; its worst fall becomes 13 to 14%. **GROWTH loses about 55%** (45% MINT's coin half with its pair, 10% dollars); its return over the period drops to 7.5%. The 1%-a-year charge hides the size of this. **SHRIX -19% in August 2024:** CORE's fall is 6.6%; at -55% it is 10.1%. Both on one day: 16%.

## Limits
MINT's own selection on these years is not corrected, so it flatters every line. The gold low, coin low and crash low are taken in the same hour where possible, so inside-the-day falls lean high. Crash fills come from the team's fill files; I rebuilt the sums and minute marks, not the fill search. Not checked: whether one person can hold US funds, SHRIX (its entry minimum may be high) and coin-pair orders on Binance together. **Settle that before CORE is called usable for a small account.**
