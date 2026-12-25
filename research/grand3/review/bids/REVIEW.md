# Review of the patient bids (Round III, 25 December 2026)
Paper only; no research number uses a price after June 2025. "Fresh" and "held" are explained in part A. Errors in brackets, the larger of clusters by event and by day.

## Verdicts
| Claim | Verdict | My figure |
|---|---|---|
| Rule N holds on Polymarket | **stands** | Half A +22.4 cents by count (1.9), +9.7 by size (2.4), 722 fills. Both halves +19.6 (1.4) and +7.6 (1.7), 1,435 fills, 732 events |
| B2, withdraw after the first order, cap 1,000 | **stands, but not at the size they plan with** | Half B +11.5 by size (5.2). In dollars at cap 100 it adds nothing: -$146 (437) on half B, -$274 (587) on Kalshi's year; at 1,000 it adds $10,600 (3,600) and $13,500 (4,800) |
| Later buyers in the hour are informed | **stands** | Kalshi -21.1 cents (6.4), Polymarket -12.7 (7.4). Ten hours hold 43% of that Kalshi volume |
| "Supported by independent historical evidence" | **stands, smaller** | Subjects that Kalshi does not list: +17.2 (2.5) by count, +6.2 (3.0) by size, 539 fills |
| Ranking: $10,200 against $5,900 | **stands smaller** | The fair rival spreads the same $2,000 over all bids: $7,700. Volume divided by bid, one line, gives $9,400. The model's own part is about $800 |
| Record program | **falls until mended** | `record_fixed.py`, tested |
| $4,000 Kalshi, $6,000 both | **smaller** | $2,000 and $2,500 if access is lawful; zero for a resident of India until then |

## A. The record program
I found no lookahead: bars end before the bid is written, and fills need a print through our price. Faults, shown by `unit.py` unless marked:
1. **It stops on 1 March 2027**, week 10 of 16. Now: bids end 18 April, program ends 10 May.
2. **Results are lost for good** if time runs out while settling: 100 were struck off the open list, none written.
3. **False cancellations.** A contract with over 30,000 prints in the window reads old trades as "gone", which can trigger the early stop or the fail mark.
4. **The chain does not protect enough.** A changed file, window or "void" mark goes unnoticed; a torn last line stops the program for ever.
5. **The state file is not "only a cache".** Without it, open fills are never settled. Now rebuilt from the log (test: identical).
6. (Read in code.) After a four hour gap the first-come order disappears: the same contracts would always be left unpriced. Jumps in hours without a bid were hidden. Sibling moves were stale. A failed contract list stopped scoring too.
7. The machine's clock was never checked. Now a gap over 5 seconds to the exchange's clock voids the bids.

**Every four hours.** Prices and scoring survive the gap, but only 18% to 36% of the fills remain (349 to 702 of 1,968 in the year to June 2025, depending on the start). **Remedy, tested on the old tape: let each list of bids stand four hours.** Slot 0 is rule N ("fresh"); hours 2 to 4 are a separate line ("held"). With first windows at 01, 05, 09, 13, 17, 21 UTC:

| | Fills a year | By count | By size |
|---|---|---|---|
| Fresh hour | 781 | +16.9 (1.7) | +8.4 (2.3) |
| Hours 2 to 4 | 1,742 | +16.3 (1.5) | +6.6 (1.9) |
| All, second quarter of 2025 only | 798 in the quarter | +12.2 (2.4) | +5.3 (2.5) |

**Sample.** Sport is 75% of today's bids, has the deepest books and gave 14% of the old dollars. I take all events outside sport and an eighth of sport.

**Verdict rules to change.** (a) Run at about minute 35 of 00, 04, 08, 12, 16, 20 UTC with `--budget 1100`, in the background; commit the bids before the hour. (b) End after 16 weeks (672 runs), or after 8 weeks once 250 fills are in; "80% of hours" becomes 80% of runs. (c) Test fresh and held together by count at p < .01, needing 128 fills for +16.5 cents and 243 for +12; show each alone. (d) By size stays a sign only. (e) Replace "under 100 fills means gone" by dollars: under $1,000 a year for the whole exchange at 100 contracts means too small, whatever a fill earns. (f) My guess is 300 to 450 fills; the unmended program at six hours a day would give about 20 to 40. Both scale the old fill rate by today's volume in thin books and are rough.

## B and C. The rebuild and the attacks
Own date parser, own word list, own engine: 1,434 of their 1,438 fills are the same.
- **Tape.** Each row is one resting order hit; the taker's own summary row is left out, so nothing is counted twice. Within a buying transaction prices fall in 0.2% of steps, so sweeps run in book order. One transaction instead of one block: +12.0 (3.6) at cap 1,000. Prices 15 minutes old: +17.8 (1.4).
- **Would we have been hit?** Yes, if our bid was there: the buyer paid more than our price.
- **Leaks.** All fills came before settlement. Markets open on 30 June 2025 are missing; for "by date" questions that leaves out No results, which works against the rule.
- **Wash trades.** No wallet on both sides. Without pairs that also traded the other way: +22.6 (1.5).
- **One fill an event:** +18.0 (1.7). **Prints over 50 cents away void:** +20.9 (1.8). **New York temperature out:** +17.5 (1.6).
- **Weak spots.** What people say: -2.1 (5.6) by size. Without the hours that snapped back: -13.2 (2.0) by size, so a venue that cancels such trades ends the income.
- **Leaving slowly** matters only for large bids: at cap 1,000 the gain falls from 11.2 to 4.9 cents if we leave after a minute; at 100 from 13.2 to 10.1.

## D. What I would plan on
The old fills came through empty books: the median runaway met **no** contracts before our price, 1% met over 1,500. Today only 17% of bids have under 1,500 ahead, 10% under 500. But volume in those thin contracts is not small: 218,000 contracts a day (111,000 under 500), against 324,000 in all of rule N's contracts in the old year. That scales $11,800 to about $4,000 to $7,900. I halve the low end for rivals, missed time and cancelled trades: **$2,000 a year on Kalshi, range 0 to $5,000.** For Polymarket I add only $500, because nobody has seen its present books. This rests on one book snapshot on Christmas night. Temperature contracts gave 63% of the old dollars, so one better forecaster could end most of it. Size does not help: at 1,000 contracts the second quarter of 2025 earned +3.4 cents (3.3). **In AP's plan it should stand at zero until a lawyer clears access.**

## Limits
The tests of the program used live prices only to see that it works; no result was read into a number above. API limits were tight: a cold run took 385 seconds and left 1,020 contracts unpriced, a run after four hours took 607 seconds. Not tested: a full sport Sunday, unattended weeks. My faults, mended: my first clock check mistook a slow answer for a wrong clock.
