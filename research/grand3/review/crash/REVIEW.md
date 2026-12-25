# Review of the crash orders (Round III, Devil's Advocate), 25 December 2026
Points = percent a year on the whole account, error in brackets. Paper only, nothing after 30 June 2025 in parts B to D. Code: `engine.py` (own rebuild), `attack.py`, `attack2.py`, `coinbase100.py`, `usdt.py`, `compare.py`; outputs `*.txt`, `attack.json`.

## A. The record program: do not freeze `live/record.py`; freeze `record_fixed.py`
Order timing, fill rule, money limit and fees are right. On 3 February 2025, 00:56 to 03:16, the old and the mended program gave the same 120 fills and 65 exits (two prices differ, edit 5). **Must be mended before freezing** (all done in `record_fixed.py`; `test_record.py` passes 17 tests on an invented exchange):
1. **A coin that stops trading was booked out at our own buying price, a loss of zero.** Now at its last trade.
2. **Coins or trade pages that cannot be read (up to 10% of coins) were skipped for good and the run called good;** a failed hourly request switched the 40% screen off. Now the block is refused and repeated; after 24 hours it is accepted and the coins are named.
3. **Books later than the order could be used for the queue** (minutes before the last run). Now only a book from before the order, at most 60 minutes old.
4. **At one run every four hours the rotation of books reaches only 50 of the 100 coins.** Now all 100 each run, in one line.
5. An order that got its slot between two renewals was given the time of the renewal; trades up to 5 minutes after the fill counted, though the order is replaced sooner. Now its true time, until the next renewal; if the market is already below, a taker at the open.
6. **Month change:** old minutes were judged with the list made after them. A list now holds only for later minutes; the first run starts the record and looks at no past.
7. Broken runs left lines that a different second reading could contradict. Now each hour is one write, valid only with its run line; leftovers are declared void.
8. An altered or removed line is refused (nothing written). The chain alone cannot show a file rewritten or shortened at its end: **commit and push the log after every run**; never start two containers at once (the lock works on one machine only).
9. Time comes from the exchange's clock; another program hash or a replay log is refused.
10. **The verdict was words, not code, and could be looked at every day.** With no effect at all it would pass 22% of the time after 48 crash episodes. Its summary also grouped by the day of sale. Now `--verdict`: fill days under 3 days apart are one episode; looks only at 20 and 40 episodes, 1% each (together about 6%, since results are skewed); an order counts with the share really tradable.
11. Fees .60 / 1.20% added: a [press report of March 2026](https://stocktwits.com/news-articles/markets/cryptocurrency/coinbase-faces-criticism-for-fee-structure-again-nansen-ceo-calls-it-insane/cmUY2VlR49B) shows this as a lowest tier; the pass rule now needs a gain at those fees too.

**Every 4 hours:** gives exactly the same fills, exits and fees as hourly (tested). Lost: a fresh book for about three quarters of the fills, so no queue figure and hardly any book inside a crash. The verdict does not use books, so it holds. Allow each run 15 minutes (a crash hour took 4.4). **It will be slow:** on Coinbase's 100 busiest days C had 13 fill days since 2022; 20 episodes may take over two years, and "no verdict" at 24 months is likely.

## B. Rebuild: stands
All but 1 of their 3,603 base fills and 987 of their 1,047 C fills appear in mine with the same prices; their lists give 1.65, 2.88 and +1.24 again. Mine finds more fills, because a coin already held took a rank in theirs: **base 1.96 (.41), C 3.44 (.70), difference 1.48 (.36)**. In 34 cases theirs bought a coin twice in one leg.

## C. Attacks
| Question | Finding |
|---|---|
| Frozen first? | **Stands.** Forms committed 05:02:23, first fresh fills 05:03, test code unchanged since. Bars were fetched before (allowed, declared) |
| Really fresh? | **Falls.** 87% of C's fills on the coin contracts and 50% on the pairs are the same coin within 10 minutes of an order in the spent sets; 92 to 100% of the crash days are the same. Advantage by episode is linked .78 with the spent data; what is left beyond it is .2 (t .7). It is a check of coding and coins, not independent evidence. Only on unseen fills: C 1.09 (.29), difference .53 (.19) |
| Later information? | None. With everything one more minute old: 3.71 |
| 10% strict? | Holds in every minute |
| Exit reachable? | At the lowest price of the exit minute 2.65 (pairs), 3.52 (contracts), from 3.11 and 3.77 |
| Episodes | 106, C up in 75%; difference t 4.4, sign-flip p under .0001. Without the best 1, 3, 5: 1.26, 1.02, .86. Positive in all six years |
| **More money or better placing?** | Same worst minute fall: +1.31 (.34) over base. **But base at 1% an order, nothing else changed, earns 3.19; C adds .25 (.33), not proven.** At equal worst fall C adds .85 (.33). Most of the raw gain is larger orders; the deep half lowers the risk |
| Size | Taking 10% of what traded below our price: pairs 3.11, 2.86, 1.78 at $10,000, $100,000, $1 million; contracts 3.77, 3.72, 3.23. Large coins earn more than small ones |
| Dead coins, errors, USDT | Dead coins 4.1% a fill, others 3.9%; fills 25% through the order give .2% of income; in USDC or BUSD the profit is the same |
| 250 cells | Best of 7 forms on half of the episodes keeps 98% on the other half: selection costs little. Allow 0 to 20% |
| Empty book as the cause | **Falls to a lead.** The size of the fall explains as much (2.6 to 3.5 against 2.2). Low volume alone .9 (.7); with six other measures the effect is .9 (.6). It explains 3% of the spread between fills |

**Planning figure.** .9 rests on fees of .10 / .25% and mostly on spent pairs. C on pairs since 2022 (2.35), halved, less idle interest (.27), at .40 / .60% fees: **.5 (range 0 to 1)**; at .60 / 1.20% about .1. Coinbase itself gave .9 a year before halving on its busiest 100 days since 2022 (a floor, other days not counted). The failure of an exchange is not in any figure.

## D. MINT, August 2020 to June 2025, 10% in dollars without interest
| | Return | Worst fall | Sharpe | At MINT's daily risk |
|---|---|---|---|---|
| MINT | 23.9% | 12.6% | 1.56 | 23.9% |
| + base, fresh pairs | 25.5% | 11.7% | 1.66 | 25.6% |
| + C, fresh pairs, full effect | 27.4% | 11.6% | 1.77 | 27.6% |
| + C, half effect | 25.5% | 11.8% | 1.66 | 25.6% |
| **+ C, my planning level** | **24.5%** | **12.3%** | **1.60** | **24.6%** |

A small, useful addition; it does not move MINT toward the 30% and 1% goal.
