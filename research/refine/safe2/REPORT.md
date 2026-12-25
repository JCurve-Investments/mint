# SAFE2: version 2 of the safe form (25 December 2026)
Simulated, never traded; prices end 30 June 2025. Points = percent of the account; 91-day errors in brackets. Judge: the reviewer's ledger, unchanged. I knew its figures for 24 points before I set the marks, so marks 1 to 5 check a rule now written down; they discover nothing.

**Answer.** With 24 points of coins at the exchanges and the rules written out, no forced closing appears at any check hour, even with money 72 hours late. One failing exchange costs at most 22.6 (59 to 60 as recorded). All eight ledger marks are met. **One guard mark is missed**, and the second ledger puts the exchange loss at 24.4, so plan on 25.

| Mark | Result | |
|---|---|---|
| 1 Closings since 26 July 2015, 24 hours, money after 24 / 72 h | **0 / 0**; collateral never under .26 / .21 of the short | met |
| 2 Harsh: 80% value, 5% demand, losses settled at once, 72 h | 0 closings; costs .45 a year, **.21** with 5 points of dollars there (.73 and .30 since 2015). At 50% value: 1 closing | met |
| 3 Worst loss, one exchange | **22.6**, 14.7 on average. Gold fund 22.3, keeper 14.6. Both exchanges 45; an exchange that also guards both coin funds 40. After +40% with money stuck: 31 (22 if debts are netted) | met |
| 4 Cost against one exchange | **.05** (.01) a year; version 1 .11 | met |
| 5 Since 2020, 3% / real funding | **26.7 / 28.3** a year, fall 11.0 / 10.8; on gold-fund closes **26.6 / 28.1**, fall 11.9 / 11.7. Since October 2015: 31.1 / 32.0, 15.1; 31.0 / 31.8, 15.3. Gain over the record 1.26 to 1.47 (.15 to .18) | met |
| 6 Ten years, below | rarer than recorded over 20 and 40 | met |
| 7 One exchange stops, every past day | 0 closings at the other; loss at most 17.4. Another +40% before the money comes: .7% of days closed | met |
| 8 Second ledger | 0 closings, gain 1.29 | met |
| Guard | 12 of 13 old tests; the rest met | **missed** |

| Ten-year chance of losing, recorded → version 2 | Over 10 | Over 20 | Over 40 |
|---|---|---|---|
| Failure .5% a year (assumed) | 5 → **10** | 4.9 → .6 | 4.9 → 0 |
| 1% | 10 → **18** | 9.6 → 2.0 (5.4 if half are shared) | 9.6 → 0 (.3) |
| 3% | 26 → **45** | 26 → 13 (17) | 26 → .7 (2.7) |

So small losses become about twice as likely and ruinous ones rare. Version 2 is worse here than version 1 (over 20 at 1%: 1.3): that is the price of more collateral.

**Why version 1 closed.** It bought coins on the exchange's credit after a fall in price. Without credit even 16 points never closed at planned terms. The extra coins buy safety against bad terms:
| Coins there | Gain | Worst loss | Closings, 80/5 owed / 50/2, 72 h |
|---|---|---|---|
| 16 / 20 / **24** / 28 | 1.21 / 1.23 / **1.26** / 1.27 | 17.9 / 20.3 / **22.6** / 24.2 | 1, 0, **0**, 0 / 151, 4, **1**, 0 |

**Guard 2.** Two sources 20% low for 20 slots: never believed (before: 16 slots). Restart, same slot asked again and repair: closed. Gold deadlock: 1 session (was 49). 10,049 real marks: no false stop. A week of two false sources costs .63 on average, worst 5.4 (version 1: 3.1, 21.9). A false stop of 1 / 4 / 12 / 28 slots costs nothing on average; it moves the account by .01 / .04 / .15 / .35, at worst -.8 / -2.0 / -3.8 / -5.3. *Missed:* version 1's test with one frozen source fails, because the made-up price truly moves 5.4% and version 2 then waits up to a day. My rule and my mark contradicted each other. Holes: slow drift, three wrong alike. Use it as a passive alarm, not yet as a gate.

**Low funding option:** costs .26 (.13) a year on real funding; saves .2 / 2.0 / 4.6 over a planted year at 0 / -5 / -12%. Off by default.
**Smallest account:** $56,000 with a program; by hand $24,000 in money, but about 40 hours a year.

| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | More coins and written rules end closings | 24 hours, 7 sets of terms | 0 planned, 1 at 50% | Credit purchases, not size, closed version 1 | No credit | 0 even at 16 points |
| 1 | Pair off needs dollars for half the contracts | Real funding | 5,652 closings | New orders met an empty exchange | 24 points of dollars stand there (after looking) | 0 closings, -.26 |

**Limits.** One author, one price history, traded highs instead of mark prices, all terms assumed; the broker holds 77% and is assumed safe. GROWTH and CORE were not rerun. The first four days, before coins arrive, are not counted. Expect about 14.4% a year, not 27. Details: `SPEC_V2.md`, `LEDGER.csv`, `out/`.
