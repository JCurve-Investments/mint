# News team report (36 entries)
**In one line:** with 5 years instead of 5.5 weeks, no news idea earns money for MINT; 35 of 36 were measured in money, one is above zero, and its error is as large as its gain.

## What was learned
- **MINT sorts news but does not know the side.** We ran MINT's own code on 8,573 news events (Nov 2019 to Feb 2025). Its calls were right 50.2% of the time (error 0.6); 49.9% is what the same mix of ups and downs gets by chance.
- **Every trade style loses for the same reason.** Ride, confirm, fade, adaptive and six follow rules lose 2 to 8 points a year at equal risk. Before costs a trade makes about zero (+0.01% to -0.17%). With a perfect side most of the same exits would add 9 to 29 points: the exits are not the problem.
- **Prices use public surprises at once.** Gold moves with US interest-rate surprises on the same day (link .41). The next day and the next five days show nothing. The five-day test now covers 751 release days and 37 markets (link -.002, error .013), so a drift large enough to matter is ruled out.
- **Claude reads news better than word lists** (link with the same-day move .164 against .062; .171 on events it did not recognise). That is reading, not forecasting: the next-day link is .044 (error .035), and trading it lost 2.0 points (error 1.3).
- **News counts, tone, war risk and Wikipedia readers follow the price.** They improved no volatility forecast (-0.5%, error 0.9) and no holding.
- **The stated probability is empty over all calls** (ranking .491, error .010).

## Best leads
| Lead | Points a year (error) | Caution |
|---|---|---|
| NEWS-BURST: follow big coin moves that come with many headlines, against Bitcoin, 5 days | +1.75 (1.49) | +0.06 at doubled costs; new months of 2024 on: +0.04% a move (error .78) against +1.15% before |
| Same, rises only | +2.65 (1.54), +1.6 at doubled costs | Chosen after looking; new months +0.39% a move (error 1.5) |
| C65: only alerts with stated probability .65 or more | +4.1 (1.0) better than taking all alerts | Still loses 1.9: useful only to cut a losing book |

None is ready to use. NEWS-BURST on rises deserves a frozen forward log.

## Errors found in old work
- "FOLLOW-R4, reversal" never tested a changed mind. In the code it means a call against the last 24 hours. On gold it lost 0.14% a trade (856 trades since 2005).
- S2's plus sign (+.024), DIR-H2's +1.6 points and C65's profit did not repeat on more data.
- In STALE-NEWS the effect changed sign: repeats continued to 2023 and reversed from 2024.
- `bench.add_stream` adds empty days after a clue ends, which dilutes the result. We cut them off in our own code and left bench.py unchanged.

## What the methods showed
- **Return by Death:** 150 worst losses replayed. The rule learned on the first half (skip calls whose forecast is smaller than one normal swing) cut the loss in the second half from 0.24% to 0.15% a trade (error .14). Not proven, and still a loss.
- **Shikamaru and Poker:** of ride, confirm, fade, switch, hold, wait and skip, skipping had the best expected value.
- **Shadow Clone:** of five ways to use a weak daily clue, the winner on practice worlds (only add on the best days) also lost least in the exam (-0.2 against -1.7 points for sizing up and down).
- **L:** costs are most of the loss, but removing them still leaves every style at or below zero.

## Limits, stand-ins and failures
- The order-book and AI votes of MINT could not be rebuilt and are missing from the replay.
- Gold calls use dated headlines to 2019 with daily bars, not minutes.
- Release surprises are the 2-year yield's move, except in S5-KALSHI. MAG-NEWS uses the number of outlets instead of the reader's grade. Option prices are worked out from quoted volatility.
- Claude may remember some events in its readings. Only a forward log is clean.
- Headlines after 1 February 2025 were not available. A few archive pages could not be read.
- Two slips, nothing used: a connection test asked Yahoo for the latest five gold days, and one listing showed two Fed rows of 2026. The first was deleted unread except for its header.
- All results are estimated, on used history.
