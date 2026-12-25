# REVIEW-C of REFINE-1: the safe form (25 December 2026)
Simulated, never traded; prices end 30 June 2025. Points = percent of the account; 91-day errors in brackets. My hourly ledger came from REFINED_SPEC.md alone; its numbers were committed (6f3e193bbc) before I opened safe/REPORT.md or safe/code. I knew the claims from my task.

**Verdict.** The idea is right: coins are better margin than cash, and splitting them cuts one exchange failure from about 50 points to 8. "No forced closing" is **not** true of the specification as written; it depends on a step that is only in the code. With 24 points of coins at the exchanges instead of 16, no closing appeared under any terms I think realistic.

| Claim | My number | Verdict |
|---|---|---|
| +1.26 (.16) since 2020 | blind +1.20 (.15); since 2022 +1.18 (.14); real funding +1.26 / +1.21 | holds |
| 26.7% growth, fall 11.0 | 26.6; 11.0 | holds |
| Largest one-exchange loss 17 against 58 | 16.6 blind at one check hour, 18.4 at the worst of 24; record 59 to 60 | about right; plan on 18, or 21 after a 50% fall with money stuck |
| Average 8 against 50 | 8.0 standing there; **11** with the 25% fall their worst case includes (record 55) | holds, but the two figures use different rules |
| No forced closing, 24 check hours | **3 closings at 2 of 24 hours** (21 and 22 July 2017); none since 2020 | **fails as written**; holds with their unwritten step |
| Safety costs .02 a year | **.11** (.01) as written, .02 with their conventions | small, but five times larger |
| About 16 moves a year | 24 at midnight checks, 32 on average over check hours | too low |

**Gaps, traced.** With three unwritten conventions of theirs I get +1.25, no closing, and .04 a year from their own series. (1) When the pair is corrected, their code refills coins at the exchange **at once, free and uncounted**; the specification says only at the daily check, "no other move". (2) They correct coins at every 6-hour mark; the specification gives no time. (3) They charge .05% for coins bought at the exchange, where the specification lists .10%.
**Also ambiguous:** whether 5 points and .16 E count per exchange or together; how fund shares become coins at an exchange (sell, wire, buy: two fees and days); what pays for coins when no dollars stand there.

## Attack
**(a) Terms** (search extracts; Kraken, Binance and Bybit pages would not open). Bitcoin counts 95 to 100% for small sums. Losses fall due in dollars. Kraken converts coins for a fee; Binance sells them past about -$5,000; Deribit charges .05% a day. Harshest set I tried (80% value, 5% demand, losses settled at once at .5%): **no closing, but .6 a year lost.** The dangerous set is low value *without* conversion:
| Check hours with a closing, of 24 | 16 points | 18.75 | 24 |
|---|---|---|---|
| 95% value, 1% demand | 2 | 0 | 0 |
| 80%, 5% | 3 | 1 | 0 |
| 80%, 5%, money 72 hours late | 8 | 0 | 0 |
| 50%, 2% | 24 | 21 | 8 |

A US client may not be able to post Bitcoin at all yet; then this form does not exist.
**(b) Blocked moves.** The report's "survives a 65% rise" is for a fresh account. In a state the rules allow (coins 30% low, dollars -5) a **19%** rise closes it; in the worst past state 28%. A 40% rise in 24 hours with nothing moved closes 1.5% of past short days (21% at the 80/5 terms), 72 hours or a week .8 and .7%. With 24 points: none, and .2% at 80/5. A 50% fall closes none, but winnings pile up: one failure then costs up to 21.
**(c) Shared cause.** Two exchanges together: 22 on average, **33** at worst. Both coin funds at one custodian: 22, at most **29**; Coinbase keeps 80 to 84% of these funds' assets. If that company is also one of the exchanges: 33, at most **39**. Fund assets are held separately, so a total loss there is unlikely, but 17 is true only for unrelated companies.
**(d) Funding** at 0 / -5 / -12% costs .6 / 1.6 / 3.0 points over a year against 3% (three months .15 / .4 / .8). It causes no closing. The short part then trails coins plus T-bills by .7 / 1.7 / 3.2 a year.
**(e) Small accounts.** About 90 days a year with orders, four decision times a day, over 300 tickets, 24 to 32 moves.
| Account | Median order per exchange | Moves at $5 / $15, points a year | Can a person do it? |
|---|---|---|---|
| $10,000 | $270 | 1.2 / 3.6 | No: eats the gain |
| $25,000 | $680 | .5 / 1.4 | No |
| $50,000 | $1,370 | .24 / .7 | Only with a program |
| $100,000 | $2,730 | .12 / .4 | With a program, yes |

**(f) Ten years, nothing recovered, 25% fall while bare** (assumed chances, independent).
| Chance a year | Expected loss, recorded / safe | Over 10 | Over 20 | Over 40 |
|---|---|---|---|---|
| .5% | 2.7 / 1.3 | 5 / **8%** | 5 / .4% | 5 / 0% |
| 1% | 5.4 / 2.4 | 10 / **14%** | 10 / 1.3% | 10 / 0% |
| 3% | 15.4 / 6.6 | 26 / **35%** | 26 / 9% | 26 / .1% |

Safe means **more frequent small losses** and almost no ruinous ones. If half of failures are shared, "over 20" at 1% rises from 1.3 to 3.8%.

## Guard
Its 13 tests pass. My faults:
- Two sources wrong alike: stopped for 4 slots, **then believed** (16 of 20 slots used a price 20% low). The author built in the wait but does not report this result.
- Asked again within one slot, as the specification orders, it believes the wrong pair on the fifth try.
- Gold: one source returns as another dies, and it **never trades again** (49 of 49 sessions), though two sources are right.
- History repaired after four missed slots accepts a wrong pair it refuses otherwise.
- A restart has no memory and accepts two wrong sources, with an alarm.
- A true 20% crash with one slow source: a day without trading.
- Prices typed as numpy float32 or text: always held. All sources wrong alike: no alarm.

**As a passive alarm beside the paper tests: yes.** It opens no file or connection. Run it as its own process with its own quotes and log, never feeding prices back. **As a gate on trades: not yet.**

## What to plan on
About **+.4 a year** over the record (my judgment: REVIEW-A's +.5 less .1 for safety), range -.3 to +1.2; so 14 becomes about 14.4, not 15. Largest loss 18 to 21 for one unrelated company, 30 to 40 for a shared cause. Ordinary falls do not change.

## What must change in the specification
1. Coins at exchanges **.24 E**, not .16. Gain unchanged (+.05); one-exchange loss rises to 22 at worst, 15 on average.
2. Write down the refill at corrections, its time, fee and delay, or drop it and rerun.
3. Two keepers with **different custodians, neither of them an exchange used**.
4. A rule for venues that convert coins, and "no dollars there: buy in the funds".
5. A rule for funding below T-bills for months: the short part is then a cost.
6. Smallest account $100,000, or $50,000 fully automated.
7. Guard: no belief after 4 slots without a person; one judgment per slot; saved memory; gold restart rule.

**Limits.** Spot highs, not mark prices; one price history; blocked moves are planted paths; failure chances are assumptions. My first run of the instant-settlement terms bought coins with dollars that were not there and spiralled; mended. Code `code/`, numbers `out/`, pages `SOURCES.md`.
