# Review of rule N (bid for NO 40 cents under fair, hourly, Kalshi)
**Verdict: survives, weakened as money.** I could not break the count, the timing or the part fills. But every dollar comes from snap-back trades that the exchange may cancel or reprice, and on the new weeks it takes about 60% of them to wipe it out. **Plan on $3,000 to $4,000 a year, not $5,000.** No real order has met this book.

1. **Rebuild.** Own engine, written before reading theirs: 603 fills, +16.0 cents (2.5), by size +7.4 (3.1), $1,994. The gap is only the order of prints inside one instant, which the tape files at random; with their order all 608 fills and bids are identical. Seen blocks also match (+18.3, +30.3, +24.9 cents).
2. **Leaks: none found.** Every price used is from before the hour; no fill falls after the recorded close. Only 6 fills in the 12 weeks lack an outcome; all lost would cost $36. Names without a day are outside the rule, not a hidden filter. 18:00 UTC is 10:00 to 14:00 in the US, so some contracts are nearly decided, and there it hardly pays: the last six hours before the end gave 281 of 603 fills and $472. Other end hours (06:00 to 06:00 next day) and distances of 30 to 50 cents all stay positive.
3. **Part fills: the flaw of the sister rule is present but does not kill.** N counts one minute. Losers do trade on (median 247 contracts beyond us in the hour, winners 54), but the hourly reset and the cap of 100 limit it.

| Bid stands the full hour, cap 100 | By size, cents | $ in 12 weeks | $ Jan to June 2025 |
|---|---|---|---|
| Team: half, first minute | +7.4 (3.1) | 1,994 | 5,787 |
| **Half of the hour** | **+6.1 (3.0)** | **2,039** | **5,832** |
| All of the hour | +9.5 (2.9) | 3,837 | 9,450 |
| Half, cap 300 / 1,000 | +.6 / -3.8 | 413 / -4,509 | 4,604 / -4,763 |

   One cent worse and full fee: +5.0 (3.0). Errors by series instead of event: 3.1, so by size p is only about .025. The $50,000 and $250,000 lines of their report should not be used.

4. **Cancellation (Rule 5.11; full hour, half).** 70% of fills are more than 20 cents from the last print, not all: the rest crept up. Snap-backs (20 cents back within 60 minutes): 339 of 603 fills; they earn $3,439, **the rest loses $1,400**.

| Share hit | 25% | 50% | 75% | 100% | Break-even |
|---|---|---|---|---|---|
| Cancelled, 12 weeks | 1,179 | 319 | -540 | -1,400 | **59%** |
| Repriced to 20 off, 12 weeks | 1,214 | 389 | -436 | -1,261 | 62% |
| Cancelled, July 2024 to June 2025 | 8,664 | 5,299 | 1,934 | -1,432 | 89% |

   Counting only the first minute, break-even is 69% on the 12 weeks. The R3 review found one reported use of the rule by August 2025.

5. **Dependence.** The 12 weeks lean on June: $1,300 of $2,039 came in the last two; the first ten run at $3,800 a year. Without the best 5 days $699, best 10 days -$86. Over the whole year it is broad: all 12 months up, $8,294 left without the best 10 days, but weather is two thirds. 46 of 72 series up; worst: Trump speech words (-$502). Snap-backs within one minute earn 152% of the profit, so the bid must already be waiting; nobody can come afterwards. **Rivals:** 41 to 43% of orders that reach 31 cents off stop before 41, steady since mid 2024 (29 to 49% in earlier half-years). No crowding seen to June 2025; later is unknown.
6. **Cash.** 100 on every live contract in 2025: $5,300 on average, $9,400 in the busiest 1% of hours, $15,900 at most, plus $250 to $740 in held positions. A $10,000 account falls short at peaks. Kalshi's collateral return (help page, read in search extracts) is opt-in and concerns positions; I found nothing saying it frees cash for waiting bids, so count none. If it did: $1,800 on average, $5,000 at most. Orders: 28 new or changed an hour, 140 at most, about 14 seconds at 10 writes a second (third-party guides). Fills in the first minute lose (26, -$320), so speed is not needed.
7. **With R3.** 94% of N's fills are in events R3 also fills, 43% in the same contract, 56 in the same minute. Counting shared volume once: $4,538 in the 12 weeks, $8,763 in January to June 2025 (N alone 5,832, R3 alone 3,803). Daily correlation .2, worst fall $580. Not two independent sources: one cancellation policy or one change to market orders ends both. Plan on $6,000 to $7,000 for the pair.
8. **M and R2.** R2 selects on hours to the recorded close and leaks; M's rule does not use it.
   Both were already called "cannot tell"; no positive claim rested on it, and R3 does not use it.

**Corrected, cap 100, bid stands the hour, half share**

| Basis | $ a year | 90% range | Worst fall |
|---|---|---|---|
| 12 weeks | 8,800 | 2,800 to 15,200 | $311 |
| July 2024 to June 2025 (mostly seen) | 12,000 | 9,100 to 15,300 | $315 |
| 12 weeks, all snap-backs cancelled | -6,100 | | |

**Plan $3,000 to $4,000** (my judgement: the first line cut for rivals, missed minutes and a quarter to half of snap-backs repriced; it is also the rate of the ten weeks before 9 June). Honest range: -$6,000 to $15,000. It does not grow with the account.

**Limits.** The 12 weeks had been opened by the team and by the R3 review; mine is an audit, not a fresh test. The outcome of cancellations and our place in the book need a live paper record: the one in the R3 review, with the hourly 40 cent bid added, serves both. Code: engine.py, attack.py, cash.py, vary.py; output in out/.
