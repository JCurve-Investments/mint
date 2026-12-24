# GRAND-1: overnight programme towards Ideal MINT (24 December 2026)
AP's brief of 24 Dec 2026 13:14 UTC. Written before any number of this study was computed. Follows research/standards/TEST_STANDARD.md (branch claude/project-thread-sac4s0). Paper research only; nothing dated 1 July 2025 or later is read; no frozen test, portfolio or live file is changed.

Already done elsewhere and not repeated: the 25 faulty tests (track 1), the 29 small ideas (TRACK-2), the 200-day rule, catastrophe funds and the funding gap (TRACK-3). Their results are used when they arrive.

## Questions
- **P0 Requirements (descriptive).** What Sharpe is needed for each return and fall on AP's list, over 5.5 and 10 years? What would perfect knowledge of direction, bad trades, volatility or execution be worth? No pass mark.
- **P1 News.** Where does the step from headline to profit break, now that the 3.5 hour clock fault is known? Rules in news/PLAN.md.
- **P2/P3 Frontier.** What is the best return for each limit on the worst fall, chosen only from the past at every step? Rules below.
- **P4 Learning.** Is MINT learning the wrong target? Rules in learn/PLAN.md.
- **P5 Audit.** Are the running paper tests honest? Checklist in audit/PLAN.md.
- **P6** Independent rebuild of whatever looks strongest.

## P2/P3: fixed rules
Parts, all from existing daily records above T-bills after costs: MINT's Bitcoin trend, MINT's gold trend, the Bitcoin funding pair (three funding levels: 3% flat as recorded, 100% and 35% of Binance's), and share-index and bond trend books built with MINT's gold rule on funds, plus T-bills.
- **F1 (confirmatory).** A mix re-chosen each January from earlier years only (weights by shrunken reward for risk, half pull to the group average, no weight below zero) earns more above T-bills than Best MINT at the same risk, 2019 to June 2025. One-sided, 91-day blocks. A gain below 2 points can't be proven on this history, so a miss reads "cannot tell" unless the range excludes +1.
- **F2 (descriptive).** Highest past return with a fall below 1%, 3%, 5% and 10%. Shown twice: chosen with hindsight, and chosen each January from earlier years only, with the fall that then followed.
- **F3 (descriptive).** Chance of reaching each point on AP's list over 5.5 and 10 years, from 91-day blocks of the record, at the past level and at the 14% planning level.
Falls use daily closes, with open positions, funding and costs inside.

## Reading
Confirmed / lead / cannot tell / no, as in the standard. Holm over every confirmatory test of this study: F1, the ones in news/PLAN.md and those in learn/PLAN.md.

## Added before the frontier was run (24 December, about 13:40 UTC)
- The news, learning and audit teams had already reported; none of their results enters the frontier. Track 1 reported too (no idea adopted). Its funding result on 30 coins (CARRY-K6) is why the income book below is worth showing. The data are used, so everything about it is descriptive.
- **Income book (one rule).** Each day, the 30 coins with the largest 30-day median contract volume that have both a spot and a contract price (contract within 5% of spot). Enter when the last 7 days' funding, as a yearly rate, is above 10%; leave below the T-bill rate or when the coin drops out of the first 45. Hold coin and short contract, 75% of the money in the coin and 25% as margin, equal amounts per coin, at most 10% of the book a coin, the rest in T-bills. Decided on yesterday's data. Cost .15% of the amount at each change, both legs together, doubled beside it. Daily value uses both closing prices. Neighbours: enter at 5% and 15%, 10 and 50 coins, Bitcoin and Ethereum only, half the funding.
- **Share and bond trend books.** MINT's gold rule on SPY, IEF and TLT and on an equal mix of the 22 funds in the stored list, above T-bills.
- **Oracles** change only Bitcoin's four books: skip every trade that will lose; the same with a reader right 60, 70, 80 and 90% of the time; leave at each trade's best price; future 20-day volatility known; no costs. Same account and costs as MINT.

## Amendment 1 (before any F1 number was seen; the first run stopped with an error)
A flat 3% funding pair has almost no measured swing, so weights by risk would borrow without limit. In F1 the funding pair therefore stays inside MINT's Bitcoin part, and the income book is limited to 40% of the account's money. The oracle reader now makes one judgement per 10-day window for all four Bitcoin books (it made four separate ones, which flattered it).

## Amendment 2 (after the independent review, 24 December)
- Fault: contract prices of 49 coins are missing on 1 April 2022, and the book counted the coins' rise without the shorts' loss (+1.65%). Repair: when either price is missing, both legs are valued at their last common prices.
- The cost of keeping amounts equal every day was left out. Remedy aimed at that cost, one setting: a pair is brought back to its amount only when it has drifted by more than a quarter, and each such trade is charged. The daily-reset version with its full cost is shown beside it.
- Margin: a second line refills each coin's margin only at the daily close and closes a pair at a loss when its day's high uses the margin up.
- P6 candidate, fixed now: 60% of the account in MINT with the 200-day rule (half size below the 200-day average), 40% in the repaired income book. Compared with MINT, MINT with the 200-day rule, 60% MINT + 40% T-bills, the plain Bitcoin trend rule with the plain gold rule at constant size, holding half Bitcoin and half gold, and T-bills. Descriptive: every part has been seen.

## Amendment 3 (24 December, about 14:15 UTC, before any number below was computed)
Why: the second review rebuilt the candidate (19.2% / 5.5%) and named exchange failure as the risk outside every figure. Two remedies aimed at that cause.
- **G1 (confirmatory, eighth test of this study, Holm over eight). A reserve on the regulated US futures market.** Hold Bitcoin outside any crypto exchange (own custody or a US fund, fee .25% a year) and sell the same amount of the nearest CME monthly future. 70% of the money in the coin, 30% as margin in T-bills. Basis = future / spot at the same time - 1, made yearly by days to the last Friday of the month. Decision on yesterday's median of the last 5 sessions with at least 5 days to expiry: enter above 10% a year, leave below the T-bill rate (the income book's marks). At expiry the future settles at spot and the next one is sold. Cost .15% of the amount to open or close both legs, .05% each roll. Spot hour: the hour at which the day-to-day change of the basis is smallest over all days (a clock calibration, no return involved). Main number: extra a year over T-bills, December 2017 to June 2025, 91-day blocks, one-sided. Neighbours: enter at 5% and 15%, always in, double costs, 50% margin, days since 2022 and since 2020; Ethereum's CME future from February 2021 as the second market.
  Pass: corrected p below .05 and above zero since 2022. If the effect is there but small: clue.
- **G2 (descriptive). What exchange failure costs.** For MINT, 60% MINT + T-bills and the candidate: daily money held on an exchange (coins, margin, contracts), then the yearly cost and the ten-year picture at a yearly failure chance of .5, 1 and 2%, everything lost, for (a) one exchange, (b) three exchanges with equal shares, (c) coins held outside, only the margin on the exchange. 4,000 made-up ten-year histories from 91-day blocks of 2020 to 2025 and of 2022 to 2025.
- The candidate's numbers to quote become the lower rebuilt ones of review2.

## Amendment 4 (after G1's first numbers were seen)
Fault in G1: the file's close on the expiry day belongs to a contract that stopped trading hours before (or already to the next one), so it is no price for the pair. The false price came in on that day and went out on the next, so the total stayed right (+2.68 a year before and after), but gains landed in the wrong year: 31 December 2021 was an expiry day, and +2.36 since 2022 becomes +1.45. Found because 2022 made 5.2% while the basis was below zero. Repair: on the expiry day the pair earns the rest of the last real basis, and the next contract is sold at the following close. Nothing else changes.

## Outcome of G1, and amendment 5 (24 December, after the third review)
- G1 passes the mark written above (Bitcoin +2.7, corrected p far below .05, +1.45 since 2022). A third reviewer rebuilt it with its own engine: reproduced, with correction. Quote the corrected figure, not the first one: dollar prices instead of USDT, half the money as margin, margin refilled: **+1.4 a year (.4), +.8 (.3) since 2022, worst fall 1.2%**; at double costs +.41 (.27) since 2022, not clear of zero. Ethereum the same way +1.2 (.35) and +.9 (.3). It rests on past data only.
- The candidate with this reserve instead of the exchange book, and G2, are in frontier/failure.json; that file still uses the 70/30 version, so its regulated reserve is about .8 points a year too good (.3 on the whole account).
- New paper test, frozen before its first day: forward_regulated/ (FWD-REGULATED).
