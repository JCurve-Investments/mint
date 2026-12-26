# Review of R3 (standing 2 cent bids on Kalshi)
**Verdict: survives weakened.** I could not kill it. On 12 weeks nobody had opened it passes the mark I committed beforehand. But all the profit comes from about 650 snap-back trades a year that the exchange is allowed to cancel, and it does not scale. No real order has met this book.

## 1. Rebuild
Own engine from the raw tape: 12,848 of the team's 12,887 later-year fills are the same, +2.36 cents a contract (.24) against their +2.34. Ten contracts pulled again from the exchange match trade for trade (12,542 trades).
**One departure from the frozen text.** Their code skips a side for good if somebody paid 99 in the contract's first minute. The frozen text does not say so. Read as written: +2.01 (.22), by size +1.01 (.32).

## 2. The unopened weeks (one look)
| Fills in the 12 weeks | Cents a contract | Mark |
|---|---|---|
| Equal weight, 6,705 fills on 2,080 events | **+1.47 (.21)**, p about 1e-12 | pass |
| By size, at most 1,000 | +.77 (.36) | pass |
| Paying 3 cents for the same fills | +.46 (.21) | pass |

All January to June 2025: +1.28 (.17; clustered by series .24), by size only +.46 (.25). Paying 3 cents: +.27 (.17), by size -.55 (.25). The margin is under one cent.

## 3. Would the exchange take the fills back?
- **Rule 5.11** (rulebook 1.18, mid 2025): a trade within 20 cents of fair value stands. Outside it Kalshi may, but need not, cancel or adjust; a request must come within 15 minutes; "generally no cancellation" except in extraordinary circumstances. An amendment of August 2025 says a trader's own mistake is not such a circumstance, which helps us.
- **Use.** Press (InGame), citing Kalshi's notice log, counts one use ever by August 2025: a large trader's run of 99 cent baseball trades, repriced to 20 cents above market. That is exactly our winning trade. Read in search extracts, not in the log.
- **Exposure is total.** Fills more than 20 cents from the last price made 119% of the later year's profit at 100 contracts, those over 50 cents 79%. The rest loses: -.27 cents (.13).
- **How much cancelling kills it?** In early 2025, 322 fills on 255 events jumped and then fell back 20 cents or more. Cancelling 48% to 69% of these takes the profit to zero; so does repricing all of them. Losing only those with 1,000 or more contracts at 99 leaves 64% to 79%.

## 4. Attacks on the logic
| Attack | Finding |
|---|---|
| Not order-book trades? | No block trades among the fills. Quote-request trades also meet better resting orders first (Rule 5.10) |
| Taker flag wrong? | No. In 70 sampled runaways the favourite's bid stood below 98 a minute before in 99%; the ask went to 99 or more within the minute |
| Does a trade at 99 prove our fill? | Yes, by price then time (Rule 5.9), if the taker acts the same with our bid there |
| Hits at exactly 98 harm us? | No, they earned more |
| Rivals? | Yes. Others' bids already stopped 24% of runaways at 98 in July 2024 and about 35% in 2025 |
| **Bid stays after a part fill?** | **The team counts the first minute only.** Losers go on trading at 99 and fill us fully; winners snap back. Left to close, early 2025 falls from $5,500 to $3,700 at 100 a fill, and at 1,000 from +$11,700 to **-$12,600**. The "$29,700 at 1,000" is not to be used |
| Cash | Right for contracts tested: $2,300 on average, $4,500 at most. But 39% of traded names could not be tested (no usable date), so "every contract" needs more and is unproven there |
| Work | About 190 new contracts a day, 522 on the busiest, two orders each: small for a program |

Maker fees touch about a tenth of fills by today's list; the team charges all. Order limits (10 writes a second, 200,000 open, from a copy of the documents) do not bind. I found no date for any price protection on market orders; if added since, it could end the effect.

## 5. Statistics
Every month from July 2024 to June 2025 is positive (bid stays, half size). Early 2025 without its best five days keeps 70% (first-minute rule). Clustering by day, event, series or week leaves t above 5. The choice of level and classes cannot explain the fresh weeks. But **the source moves**: weather made $4,200 of late 2024's $6,000 and lost $600 in early 2025, when sport ($3,400) and speech words ($950) paid. Only 87 of 277 series were up. The edge halved from 2024 to 2025.

## 6. Corrected figure, 100 contracts a fill, January to June 2025, as a yearly rate
| Bid stays until close | $ a year | 90% range | Worst fall |
|---|---|---|---|
| Half of what trades at 99+ | **7,500** | 3,300 to 12,000 | $400 |
| All of it | 13,100 | 8,100 to 18,600 | $430 |
| Half, all snap-back fills cancelled | -8,100 | | |

**Plan on $3,000 to $4,000 a year** (my judgement: the first line halved for rivals, missed minutes and some cancellations). Honest range: below zero to $13,000. Cash $2,300 to $4,500, more if undated contracts are quoted. It does not grow with the account.

## 7. What only a live record can settle, and the cheapest one
Open: the queue at 1 to 3 cents at that moment; whether such trades are later removed; whether the effect still exists; whether takers act the same with our bid there (only a real order shows that).
**Record, public data, no account:** (1) read the public tape every 5 seconds; (2) each minute read order books of live contracts in turn; when a trade prints at 98 or more after a jump over 20, read that book at once; (3) at first trade plus one minute write down an imaginary bid of 100 a side behind the queue then seen, and fill it only with volume beyond that queue; (4) read the same trade numbers again after one day and seven days, with the exchange's notices, and count removed or repriced trades. Eight weeks give about 4,000 fills and 100 snap-backs. Pass: above zero equally and by size, at p < .01 for the first; fewer than 20% of snap-backs removed. Unchecked: whether the book address answers without a login (I read no live data).

## Limits and faults
Sections 3, 4 and 6 were designed after seeing the later year; only section 2 is a registered test. My first class list missed old index names (fixed before the look). cftc.gov refused my direct download; two filings came through the ordinary page reader, requested before I had read the refusal, and I asked it for nothing more. Whether a person outside the US may use the venue is unknown. Raw tape for others: /home/user/w/data/r2/review_r3 (see DONE.txt).
