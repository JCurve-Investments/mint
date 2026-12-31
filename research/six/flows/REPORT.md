# Forced flows with a known clock (divisions A and C, part 1)
31 December 2026. Data to 30 June 2025. bp = hundredth of a per cent; errors in brackets, months as blocks. Plan written first (PLAN.md), every run in LEDGER.csv.

**Answer: the forced flow is visible in Bitcoin and I found where it sits, but it is too small to pay the fees. No income. Gold shows nothing. MINT's order times should stay as they are.**

## 1. Bitcoin, design one: follow the day's move from 15:01 to 16:00 New York
| | Days | Gain before costs, bp a day |
|---|---|---|
| **Main: odd weeks since 27 June 2023** | 251 | **+1.1 (4.2)**; needs 6 (resting) or 12 (taking) |
| Placebo, 2017 to June 2023 | 1,465 | +.8 (2.4) |
| Placebo, 2015 to 2017, hourly | 521 | +.2 (3.9) |
| Placebo, weekends | 104 | -4.2 (4.9) |

16:00 ranks 12th of 24 clocks. The even weeks, seen later, gave +8.3 (3.5); all weeks +4.7 (2.9), still under cost. 16:00 London: -7.5 (6.1). Deribit expiry 08:00 UTC: +.5 (1.8). Funding stamps, hour before or after: at most +2.1 (1.4). Coins without Bitcoin's move: +.1 (.7).

**Why it failed: wrong minutes, not absence of flow.** On odd weeks the push came only from 15:55 to 16:00, +3.2 (1.3), and was then given back by 17:00. Volume in the minute 15:59 is 2.7 times normal on weekdays and .8 at weekends.

## 2. Bitcoin, design two: be paid for taking the other side
At 16:01 go against the day's move, out at 17:00. Frozen in Amendment 1, opened once on the untouched even weeks.

| | bp a day |
|---|---|
| **Main: even weeks, 252 days, before costs** | **+7.4 (3.6)**: just above two errors |
| Net, both orders resting | +1.4 (3.6): 3.5 points a year on the money used, Sharpe .38 |
| Net, taking | -4.6 (3.6): -11.6 points a year |
| Only days over one swing | +8.5 (7.2) |
| Weekends | +.1 (3.1) |
| Ether contract | +4.9 (3.7); on odd weeks -4.1 (5.1) |

By period, before costs (description, both sets of weeks):

| | Push 15:55-16:00 | Given back 16:01-17:00 |
|---|---|---|
| 2017-20 | -1.0 (.7) | +3.1 (3.3) |
| 2021 to June 2023 | +2.0 (1.2) | .0 (3.3) |
| BITX only, to 10 Jan 2024 | +.2 (1.1) | +3.2 (4.5) |
| 2024, US funds | +4.5 (1.7) | +10.2 (2.4) |
| First half of 2025 | +2.9 (2.1) | +8.9 (2.8) |

It appears when the US funds start, as the mechanism says. All weeks: +8.0 (2.1), but half of that set chose the hour. 16-17 ranked second of 24 clocks on the even weeks; 17-18 ranked first, so the hour is not unique.

**Root of the second failure: price of trading.** Break-even is 8 bp for a round trip, and 3 bp if the low end of the error is true; MINT pays 6 to 12. All weeks after resting fees: 5 points a year, Sharpe .59, within error of zero. On sideways days net +6.5 (4.1) bp, 128 days: under two errors. Link with MINT's Bitcoin half -.07.

## 3. Gold
- **Main, COMEX settlement 13:30 (PAXG minutes, odd weeks, 588 days): -.1 (.8) bp.** Cost 2 to 4. Fund close -.4 (.8), London 10:30 -.7 (.9), London 15:00 -1.0 (.8). No clock of 24 is above two errors on the momentum side.
- **Main, GLD since 2004, night against the day before: +.6 (1.1) bp**, cost 4. Next day +1.4 (1.0). Overnight gap kept to the close +1.9 (1.0). Big days: nothing.
- **18 markets with leveraged funds since 2009** (at a 1% daily swing): night +.2 (.5), next day +1.3 (.6). Ten without: +.7 (.7) and -.1 (.6).
- **Eight reserve funds, opened once:** night -.6 (.6), next day +1.3 (.6). The next-day pullback repeats at the same size, but is a third of the 4 bp cost.
- **One lead: gold-mine shares (GDX).** Against yesterday's move, open to close: +9.2 (2.7) bp since 2009. Net of .04% that is 13 points a year, Sharpe .41, worst fall 56%; since 2016 net +1.8 (3.4). It was the best of about 24 cells, and 2006-10, before its leveraged funds, was just as strong. So the forced flow is not its cause.

**Why gold failed.** At the hours I could see, no push of 2 bp or more. Either gold's market is too deep for these flows, or a token hides the last minutes.
**What I could not see:** gold futures by the minute, the true 13:30 settlement minutes, the final half hour of any US fund, and the size of the hedgers' books. PAXG follows GLD day by day with a link of .88 to .98, yet it had no trade in 14 to 30% of minutes in 2021-24.

## 4. MINT's own orders (Bitcoin half, points a year on that half)
| Wait | Gain |
|---|---|
| **1 hour, all orders (main)** | **-.12 (.22)** |
| 5 minutes | -.16 (.06) |
| 3 hours | +.15 (.34) |
| 18 UTC orders until 17:00 New York, even weeks | +.35 (.30) |
| the same, odd weeks | -.32 (.47) |

None of the twelve cells (four clocks, 1 to 3 hours) reaches two errors. The ceiling is small: 18 UTC orders turn over about 4 times a year, so 8 bp is worth about .3 at best. Keep trading at once; the 5-minute cell is one of about 25 looks.
**One harmless habit:** a hand-placed Bitcoin order that follows the day's move is better not sent from 15:55 to 16:00 New York.

## 5. Status against STANDARDS.md
- Problem 1, prediction: **Partly solved** at most. A clue known beforehand, in the direction the mechanism says, held on unopened weeks before costs, but only just (2.05 errors). It adds nothing measurable net; the minimum of .5 point is not reached.
- Problem 3, sideways: **Unsolved.**
- Improvement for fused MINT: **none.**

## 6. Literature
Baltussen, Da, Lammers, Martens (2021): over 60 futures, 1974 to 2020; the last 30 minutes follow the rest of the day and this reverts over the next days; linked to option hedgers and leveraged funds ([Erasmus](https://pure.eur.nl/en/publications/hedging-demand-and-market-intraday-momentum/)). Gao, Han, Li, Zhou (2018): S&P fund 1993 to 2013 ([RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414)). I read only summaries; the full papers were not reachable. Funds' 16:00 reference rate: [SEC filing](https://www.sec.gov/files/rules/sro/nysearca/2024/34-99294.pdf).

## 7. What would change the answer
A round trip in Bitcoin under about 3 bp with certain fills. No new data are left before July 2025: both sets of weeks and the reserve funds are now used.

## 8. Weak points
No second rebuild. Bitcoin prices are Binance spot; costs are those of the contract, and unfilled resting orders are not modelled. The hour 16-17 was picked from 24 on odd weeks. Shortened US sessions are counted as normal days. The size of the fund resets in dollars was not measured, so the link to the funds rests on timing alone.
