# Prediction markets as income: Kalshi, July 2021 to June 2025
**Answer.** The idea we came for, selling long shots, is not income here. A rule found on the way is: small standing bids at 2 cents that catch other people's runaway orders. It was frozen on data to June 2024 and passed one look at the next year. It suits a $10,000 account, not a large one, and no real order has tested its fills.

**Data.** The public record of every trade with the side that took: 3.7 million trades on 54,363 contracts to June 2024 (design), then 6.8 million on 63,142 contracts to June 2025 (one look). From 20 January 2025 only every second week was fetched, for lack of time. In the later block Financials is a tenth of events, coins are Bitcoin only. Settlements match the final values in 99.8% of 3,818 brackets.

## Results (after fees; errors by closing day)
| Test | Design | Later year | Word |
|---|---|---|---|
| T: buy favourites as a taker, two best groups | +2.8% of stake (1.7) | -3.7% (5.3), 28 events | cannot tell |
| T, all groups at 65 cents or more | +.1% (.3) | -2.9% (.5), seen after the look | no |
| M: standing offers of long shots, 5 cents or less, Economics and Health | +.2% (.7) | +2.8% (.3), but one bet a contract: +.8 cents (1.0) | cannot tell |
| S: bracket sets whose bids add to more than 100 | $3,417 at most in 3 years | $3,681 at most in the year | no: about $300 a year if one minute late |
| B: Bitcoin contracts against a fair value | +.9 cents (2.4) | -.6 cents (.6) | no edge shown |
| R1: buy NO at 50 to 64 cents | +4.9% (2.0) | -3.6% (2.1) | no |
| R2: M in all groups, over 24 hours before close, touch fill | one bet a contract: -2.1 cents (.4) | +.2 cents (.4) | cannot tell |
| **R3: standing 2 cent bids** | **+2.67 cents a contract (.25)** | **+2.34 cents (.24)**, by size +1.16 (.33) | **confirmed on later data**, fills unproven |

Seven tests, corrected together: R3 p below .001, equally weighted or by size. The weather model was not run: both free forecast archives are blocked here. Checks: fair random outcomes give 0; a planted 2 cent effect is found at t 9 (M) and 7 (T).

## R3
In every contract outside Financials and coins, from a minute after its first trade, a bid for each side waits at 2 cents. It counts as filled only if somebody pays 99 cents or more for the other side, and for half of that size.
**Why it pays.** Someone sends an order through a thin book: the price jumps from, say, 30 to 99 and is back a moment later. In the later year about 1 fill in 9 was of this kind and made all the profit. The bought side was worth 3.7 cents (.2) above cost at the next trade a minute later, so the result does not hang on lucky settlements. Paying 2 cents as a taker in the same groups lost .5 cents (.2).

| At most 100 contracts a fill | Design | Later year |
|---|---|---|
| Fills, events | 8,076, about 3,900 | 12,362, about 3,550 |
| Profit a year (by days covered) | $870 | $12,400 |
| Same without the best 5 days | $506 | $9,200 |
| Same, paying 1 cent more and double fee | -$437 | $3,900 |
| $10,000 account: worst fall, worst day | -3.7%, -.5% | -1.9%, -2.2% |

Every later month was positive, but the average fill made 3.6 cents in 2024 and 1.4 in 2025. Bids of 100 on both sides of all live contracts tie up about $2,400, at most $4,800. With 1,000 a fill the later year gives $29,700, but needs up to $48,000 waiting and falls to $2,400 if fills cost a cent more. **Working figure: half the later year, about $6,000 a year; the design years warn it can be under $1,000.** No interest is counted (it is for US residents).

**Beside MINT** (regulated version, later year only: 16.7%, worst fall 6.7%), halved edge: 10% of a $50,000 account there gives 26.5% and -5.8%; 10% of $100,000 gives 20.6% and -5.9%; 40% of $100,000 gives 15.3% and -3.9%. The profit is a sum of dollars, so its share fades as the account grows.

## Why the others failed
- **Selling long shots:** to mid 2024 the people taking prices were the informed ones. Contracts at 1 to 5 cents won 4.2% of the time against a price of 3.0, and standing sellers lost 3.8% on strict fills. The published bias (Bürgi, Deng, Whelan) is not in my design sample. From late 2024 it turned, as Becker also reports: takers lost about 4 cents a contract at 36 to 99 cents. That points to earning the spread in thin contracts. I saw it only after the look: a **lead**.
- **Repeated bets:** hourly orders on one long-lived contract are one bet. M and R2 looked certain (t 9 and 37) because of this; one bet a contract removes it.
- **Bitcoin:** only 24% (5) of the gap between price and fair value came true; fee and spread took the rest.
- **Spread:** 4 cents in the middle, 7.7 on average, on 127 sampled quotes; a minute later the price was 2 cents worse on average. Taker results are therefore flattered.

## Faults
Fixed before the look: averaging prices inside a band looked ahead; averaging single returns let a few 2 cent entries rule; the first control was not a fair game. One address ignored my date limit and sent 2,000 later contracts; only their number was shown, nothing kept. Contract lists and trades dated later were dropped unread. Becker's published summary covers months after June 2025; it set no rule.

## Not settled
1. **Fills.** Would our bid be in the book at that moment? Rule 5.11 lets the exchange cancel trades far from fair value, though it says it generally will not. The size waiting in the book is not recorded.
2. Eleven weeks of 2025 (from 20 January, every second week) are unopened: use them for an independent check.
3. Maker fees by group and date are not in a source I could reach; I charge .0175 x p x (1-p) from April 2025.
4. The spread lead needs new data.
5. Whether a person outside the US may use the venue is unknown. Nothing was opened or registered.

`out/daily.csv`: R3 at 100 contracts a fill, dollars a day on $10,000, with a flag for days the tape covers.
