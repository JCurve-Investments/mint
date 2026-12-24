# Team slow: plan for 23 ideas (24 December 2026, before any outcome of the new tests)
**Seen before writing:** all RESOLVE-153 numbers and reviews; first and last dates and row counts of new downloads; the source code of the old clues. No result of a new test.
**Data incident, before this plan:** my first request for the monthly gold file fetched the whole file, whose last rows lie behind the lock (after 30 June 2025). It was cut on disk, no such row was looked at, both copies were deleted. The file was fetched again with a byte range that ends in February 2003. Only that part is used.

## How each idea is judged (fixed now)
- Unit: reward for risk of a separate book (SR), then points for MINT. `est` = points of a book at 20% of MINT's risk, from the pooled SR after costs and the book's measured link with MINT. `upper95` = points at the **best possible size** at the upper end of the one-sided 95% range of the pooled SR; stricter than the 20% size.
- `chance` = status.shrink. For books: on the SR scale with status.PRIOR_SR (any size may be chosen). For replacements of MINT's own rule: in points.
- **Fault corrected in pooling.** RESOLVE-153 gave every other market an assumed extra spread of .15 whatever the data said. I measure the true spread between markets from the markets themselves (spread of their SRs beyond what their length explains), never below .05, and use it for all ideas alike, up or down. The assumed .15 is shown beside it; a verdict that exists only under the measured spread is marked as less sure.
- Costs of other markets are replaced by the cost on the asset MINT would trade: pooled SR before costs less the book's own cost.
- Rejected needs: chance 5% or less, or upper95 at most +.10. Supported needs all of rule 1. Otherwise status.settle with 5 more years decides between awaiting (30% or more, one named piece of evidence) and exhausted.

## New tests (one confirmatory number each, opened once, p one-sided)
| Test | Ideas | Rule, unchanged from RESOLVE-153 | What is new | Primary number | Cost a side |
|---|---|---|---|---|---|
| G | GOLD-MACRO, TM-GOLDFAC, GOLD-G7, GOLD-MOM12 | Monthly versions of the same clues (3-month change of 10-year yield less 12-month inflation, 3-month dollar change, calm, stock-market calm, crowding from 1986, 1/3/12-month trend, 2 against 10 month average). Clue at the end of month t holds from the average price of month t+1 to that of t+2, so averaging cannot flatter it. Less T-bills. Clues absent in early years are left out of the average | Gold itself, 1973 to August 2000. Never used in MINT | SR after costs, one book per idea; GOLD-MOM12: SR of 12-month rule less SR of the average rule, long or flat | .02% (x2 also) |
| L | LIQUIDITY-BTC | 13-week growth, held 63 days, `res.book` | (a) US clue on Bitcoin 2011 to 2014; (b) euro area and Japan central-bank money, same clue settings as before, equal mix, on Bitcoin 2011 to 2025 and (c) on Ether from 2016 | SR after costs of the daily average of the three books, 182-day blocks | .10% |
| L2 | same, pooled only | 3-month growth of M1, held 3 months, one month skipped | 11 countries' M1 against their own shares, monthly, from about 1960. M1 is a stand-in for central-bank money | average SR of one country; not confirmatory | .05% |
| S | BTC-STOCKS | Own part of shares' last 5 days, held 5 days truly | Shares never used (HUT, HIVE, CLSK, BTBT, CAN, WULF from 2021-12, CIFR from 2021-08, IREN, BTDR, EBON, ARBK) and Bitcoin measured **at the New York close** from hourly prices. Old test compared shares to 16:00 with Bitcoin to midnight UTC and traded at midnight: a fault | SR after costs, trade in the hour after the close, new shares only. Secondary: the old four with the fault repaired; acting only beyond 1 unit | .10% |
| T | TRENDFUND-GOLD | Same copied trend fund, clue one session late, 5 days truly held | 1980 to 1998: eight currencies, S&P 500, Nikkei, FTSE, DAX, 10- and 30-year Treasuries, crude oil. All earlier evidence starts in 1999 | SR after costs of the equal-risk basket | .02% (x2 .04%) |
| T2 | same | same, on the 12 largest futures already seen, plus gold | The real cost: one half tick of the contract plus $2.50 fees a side, from published contract sizes; money beside MINT 2015 to 2025. This part is exploratory (seen after looking in RESOLVE-153) | points for MINT | measured, x2 |
| C | GOLD-COT | Against speculators beyond one unit of three years, held 20 days | 1986 to 1999: gold (monthly prices), franc, yen, pound, mark, Canadian and Australian dollar, 10- and 30-year Treasuries, crude oil, heating oil. Earlier evidence starts in 1997 to 2000 | SR after costs of the basket, gold counted as one market | .04%, gold .02% |

**What would settle.** Any test: after pooling, rule 1 with p passing Holm = supported; upper95 at most .10 or chance at most 5% = rejected; else open. If T passes but the gain at doubled measured cost is not above zero, the most it can be is "supported as a forecast".
A made-up check is run for G only: does monthly averaging plus the one-month skip see a true SR of .5, and does it stay quiet when there is none.

## No new test, and why
- GOLD-REV, GOLD-DIPS, GOLD-CALM: the monthly gold file cannot show 5- or 21-day patterns. Settled or not by proper pooling (hundreds of markets used already).
- MONTH-TURN: only years after 2013 matter now, and 22 countries plus earlier ones cover them; more countries share the same month-ends.
- HASH, ADDRESSES, GBTC-MOOD, BRK2-STABLE: every coin, chain or fund with free data was used.
- FG-DISP, SHARES-BTC, MARKETS1-COMPANY, REV2-FEAT: ten to 172 markets used; pooling decides.
- FG-GOLDPREM: all weeks of the only free premium record are used. VIEWS-BTC: daily page views come too late; hourly dumps are too large for this machine.
- GOLD-LEARN: 388 markets used; only new years add.

## Amendments
1. **Before any result of T or C.** FRED no longer serves the mark, French franc and lira. The Danish krone (tied to the mark) stands in for the mark; the franc and lira are dropped. Test T has six currencies, not eight.
2. **After seeing the first pooled table; every change makes "rejected" harder.** (a) My planned rule used the measured link between a book and MINT. For GOLD-MACRO, TM-GOLDFAC and GOLD-G7 the rejection then rested only on a small positive link (+.05 to +.13) that is itself uncertain. The best-size upper end now uses that link only when it is negative, otherwise zero. (b) A rejection must also hold for the idea's whole basket of other markets, traded as a separate book after costs. (c) status.settle shrinks the whole error with time; the spread between markets does not shrink. I now shrink only the sampling part.
3. **After looking:** the M1 result was checked with each market's own drift removed, by period and one quarter later. The spread of GOLD-CALM and GOLD-MOM12 was measured on 558 single markets instead of five classes. A combined LIQUIDITY-BTC account (US and foreign clue, equal parts) was made to have money on MINT's days.
