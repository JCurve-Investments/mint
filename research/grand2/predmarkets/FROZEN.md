# Frozen rules (24 December 2026, committed before any later-block outcome was joined with a price)
**Amendment 2, seen on design data.** The mean of single-bet returns was ruled by a few entries where the price had fallen from 70 to 2 cents within the hour: T looked like +1.5% (t 2). Corrected: profit of all bets over stake of all bets, and entry only if the next price is within 3 cents of the signal. T over all categories then gives .0 to +.25% (.2 to .3). The control was also rebuilt (one random number a contract, chance = traded price); fair outcomes give 0, a planted 2 cents is found at t 9 and 7.
**Seen in design (after fee, % of stake):** resting sellers of long shots lose on strict fills (-3.8% at 10 cents, t -10); touch fills about -1%; takers earn their fee and little more.

| Name | Rule | Design |
|---|---|---|
| T | taker favourite, signal at 65 cents or more, any time to close, categories Transportation and Health (highest lower end among those with 300 events) | +2.8 (1.7), 750 events |
| M | resting seller of long shots at 5 cents or less, categories Health and Economics, strict fill for the verdict, touch beside it | +.2 (.7); touch +1.3 (.4) |
| B | Bitcoin contracts (BTC, BTCD), taker, gap to fair value above fee + 4 cents, next price within 3 cents, first signal a contract-hour | see out/btc_design.csv |
| S | brackets: sum of bids hit within one minute less fees above 100 cents; counted again only if the next minute still pays | upper bound, no fitted number |
| R1 | aimed remedy 1 (people overpay for YES): taker buys NO at 50 to 64 cents, all categories, once a contract-day | +4.9 (2.0), chosen from 24 cells |
| R2 | aimed remedy 2 (fast news kills resting orders): M in all categories, only more than 24 hours before close, touch and strict | touch +.9 (.6), strict -1.5 (.5) |

Holm over T, M strict, B, R1, R2 touch and S (6). Account: T + M strict first, then all with touch fills as the hopeful case.
**Later block, limits of the tape.** The tape is 5 to 20 times larger than before (sport, election). Fetched whole from 1 July to 24 November 2024, then every second week (18 Nov, 2 Dec, ... 2025); if time ends first, the weeks present at the stop are used, chosen by the clock and not by results. Outcomes are fetched for a fixed hash share of events in the other categories if needed, all events in Health, Transportation, Economics and Crypto.

## Amendment 3 (same day, before the later block is opened): third and last aimed remedy, R3
**Cause it aims at.** The design map showed the opposite of the plan's hope: the first time a favourite is paid 96 to 99 cents in a contract, it is overpaid (won 94.7%, price 97.3, t -16), but almost only in small orders. Looking inside: somebody's market order runs through a thin book (price 3 to 60 before, 99 for one moment, back at once).
**Rule.** In every contract outside Financials and Crypto, from one minute after its first trade, a bid for each side rests at 2 cents until close. Filled once a side, only if a taker pays 99 or more for the other side (that is, more than our 98); size half of what traded above in that minute, at most 1,000 contracts. Held to settlement. Later block: sport included, since it is outside the two classes.
**Design:** 8,700 fills on 4,034 events, 4.67% won at a cost of 2 cents, +2.67 cents a contract (.25) counted equally, +1.09 (.42) by size; $8,461 in three years at full size, $1,464 with at most 20 contracts a fill. Level chosen from 7, classes from about 8: the design figure is flattered.
Holm now over 7 tests. R3's verdict uses the equal count and must also be positive by size.

## Note before the look (18:01 UTC)
What the clock allowed, decided without joining any later outcome to a price: tape whole from 1 July 2024 to 19 January 2025, then every second week (27 January to 30 June 2025, 12 weeks). Outcomes for every contract dated by its name, except: Financials a fixed 10% hash share of events, Crypto Bitcoin only. Contracts named by year only for 2025 or later are left out (mostly season-long sport and politics). So R1, R2 and S see a tenth of Financials; T, M, B and R3 are not affected.
