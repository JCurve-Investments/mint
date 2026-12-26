# SAFE2: one repair cycle on the safe form (plan, 25 December 2026; committed before any run of my own)
Paper only. Data end 30 June 2025. **What I already know** from review/c: with 24 points of coins its ledger shows a gain of +1.25, no closing on the terms it tried except 50% value, a worst one-exchange loss of 22.4 (15 on average) and about 28 moves a year. Marks 1 to 5 are therefore checks of a rule now written down, not discoveries. New here: the written refill rule, both delays at every hour, a dollar cushion for venues that convert coins, the stopped-withdrawal drill, low funding inside this ledger, gold-fund closes, guard version 2. One cycle; nothing is changed after the first results except faults of the program, which are named.

**Judge:** review/c/code/ledger.py, imported unchanged. What it cannot do (dollar cushion, pair off, fund hours) runs in code/ledger2.py, which must equal it to 1e-12 when the additions are off. Second opinion: safe/code/safelib.py.

## Version 2, fixed
1. Pair S = .375 E. Correction once a day at 00:00 UTC when off by more than 3.75 points. Coins are bought with the dollars standing at the exchanges; what those do not cover is bought in the coin funds (never on credit). Coins sold are sold at the exchange. No refill at a correction.
2. Coins at the exchanges C = .24 E, dollars there 0; amounts count over both exchanges together, half each.
3. Daily check at one fixed hour. If C is off by more than 30% (under .168 or over .312 E) or dollars are beyond +5 or -5 points: order a move that restores C = .24 E and dollars = 0. Refill: T-bill dollars go out, coins are bought on arrival and fund shares sold at the same moment (.15% together). Only one order may be open. It is sized on arrival.
4. **Planned terms:** coins count 95%, demand 1%, dollars may be owed at T-bills + 5%; money arrives after 24 h; the same with 72 h.
5. **Harsh terms:** 80%, 5%, losses settled at once by selling coins at .5%, 72 h late. Beside it 50% / 2%, and debt at 18%.
6. **Rule for converting venues:** hold +5 points of dollars there (moves when under 0 or over 10). Judged against rule 2 under harsh terms; whichever costs less goes into the specification for such venues.
7. **Low funding:** off by default. Option = final's sum rule (.5% of the pair, unchanged). While off: coins sold, trend in contracts, dollars at the exchanges = half the contracts, same daily check.
8. **An exchange stops withdrawals:** treated as failed, nothing back. The other exchange opens the whole short after 1 h (program) or 24 h (person); T-bill dollars bring it to .24 E after 24 or 72 h. If no second exchange stands within 30 days: pair off.
9. **Keepers:** two coin funds with different custodians, neither of them, nor an owner or affiliate, an exchange in use.

## Marks
| No. | Measured | Mark |
|---|---|---|
| 1 | Forced closings, 24 check hours, 21 July 2015 on, planned terms, delay 24 and 72 h, spliced and Coinbase highs | 0 |
| 2 | Harsh terms (5.), 24 hours | 0 closings, and the better of rules 2 and 6 costs at most .6 a year; 50% / 2% only reported |
| 3 | Worst loss from one exchange (its coins and dollars, plus a 25% fall on the bare half of the short), any check hour | at most 23; keepers, gold funds, shared causes and stuck money beside it |
| 4 | Cost a year against the same form at one exchange (no fund, no moves), since 2020 | at most .15 |
| 5 | Growth and worst fall, since 2020 and October 2015, 3% and real funding, gold future and gold-fund closes | gain over the record at least 1.0 and fall no larger than the record's, in all 8 cells |
| 6 | Ten years, chance of losing over 10, 20, 40 points; .5, 1, 3% a year; independent and half shared | under the record's at over 20 and over 40 in every row (over 10 will be higher: known) |
| 7 | Withdrawal stop on every past day, 8 check hours, real hourly path | no closing at the other exchange at 1 h / 24 h; total loss at most 25 |
| 8 | Second opinion: safelib with 24 points | 0 closings; gain within .15 |
Trade shown only: 16, 20, 24, 28 points. Low funding option: cost on real funding, saving on planted 12-month spells of 0, -5, -12% begun every quarter 2020 to 2024. No mark: it is insurance.
**Smallest account:** the one where fixed money costs stay under .5 points a year (that is the whole planned gain over the record): $5 a move automated plus $20 a month to run it, $15 a move by hand. By hand is also tested as one execution a day (all orders wait for one 6-hour mark). Labour is named in hours, not priced.

## Guard version 2 (guard/priceguard2.py; version 1 untouched)
Changes: (a) two sources that agree after a common jump over 5% while the third has not moved at least half as far: stop, alarm, and **stay** stopped until the third agrees or a person confirms, however long; (b) the same with the third silent: stop, believed only if both still agree 4 slots later; (c) no belief at a start without memory unless all three agree; (d) one judgment per slot, asking again changes no count; old slots refused; (e) time stamps checked inside; (f) a source is frozen if it moved under .01% in each of 3 slots; (g) gold: a source coming back is compared with its own last trusted price; (h) memory can be saved and loaded; (i) passive mode: returns nothing, writes one alarm line, never raises; (j) any number type.
**Marks:** 13 old tests pass unchanged; none of the reviewer's faults uses a price over 2% wrong, except the slow drift (.1% a slot: known hole) and at most 3 slots of the jittering freeze; gold deadlock at most 1 session; real marks since August 2018: at most 1 false stop a year. **Cost of a false stop:** gap in the account 90 days later for stops of 1, 4, 12, 28 slots at 400 random dates.

## Amendments
**A1 (after the program check, before any result).** The ledger opens the short on 21 July 2015 at once, while the first coins arrive 24 or 72 hours later: it books closings on days 1 to 4 because nothing stands there yet. That is a start fault, not the form's. Closings are counted from 26 July 2015, and the specification says: coins first, then the short. On arrival of a move, coins and dollars are each restored only if they are still out of range themselves.
**A2 (after the first run of s3, low funding option only; it has no mark).** My form for "pair off" was wrong: with dollars tied to the contracts held and checked once a day, every new trend order met an empty exchange (5,652 closings over 24 hours). Repair, found after looking: while the pair is off, .24 E of dollars stands where the coins stood. The switch then needs no wire (coins sold or bought on the spot), at the price of the interest on that money. The first numbers stay in LEDGER.csv. Also two program faults: contract dust under a billionth of the account counted as a position; the drill with 24 h / 24 h left out the bare part.
**A3 (guard).** Program fault: my test file points the module name of version 1 at version 2, so the first comparison of the two was version 2 against itself; version 1 is now loaded by path and all was rerun (version 2's numbers did not change). Marks of the plan that contradict each other: change (b), wait when two sources jump and the third is silent, must fail version 1's test `test_one_frozen`, whose made-up price truly moves 5.4% while one source is frozen. The rule stays; the mark "13 of 13" is missed. In my own new test of the gold hand-over the expectation was corrected for the same true move.
