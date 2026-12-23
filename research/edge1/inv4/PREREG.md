# EDGE-1 inv4, cheaper execution: rules (23 Dec 2026, before any outcome)
Seen before writing: file sizes, three header lines, dates and sides of the simple book's trades, the 25/50/75% points of the 5-minute range in Jan-May 2023 (8/14/22 hundredths of a percent, "hp"), earlier reports, two pilot sessions of FWD-ORDERS.
**Mechanism.** Resting orders pay a lower fee (Deribit 1.5 against 3.5 hp, Kraken and Binance 2 against 5; Coinbase introductory 0 against 3). The bill for it: they fill mostly when the price moves against them, and the ones left behind buy later at a worse price. The gap itself is about 0.03 hp on Binance, so nearly all of the saving must be fee. Expectation written down now: patient saves less than the fee difference; imbalance rules add little because they predict moves of a tick.
**New.** Best bid/ask with sizes at every change; earlier work had one-minute bars and no queue.
## Data
Binance BTCUSDT perpetual bookTicker and aggTrades. Days: every second day from 2023-05-17 to 2024-03-30 (first pass: every fourth; second pass: the rest), plus the days of the simple book's own trades. Missing days stay missing. Book kept as last state in each 100 ms, all trades kept. First half: days up to 2023-10-22. Second half (exam): later days. If time runs out, only completed passes count.
## Decisions, same for every method
- H (main, harder): 00:01, 06:01, 12:01, 18:01 UTC, side of the last 24 hours' move.
- R: two random starts a day (one in 00:15-11:45, one in 12:00-22:00, seed 401), buy and sell averaged.
- B: simple Bitcoin book's own trades, 00:01 UTC (about 21 trades: shown only).
Cost = signed fill price against the middle price at the decision, plus fee, in hp. Saving = immediate cost less method's cost. Every method always completes the trade; missed profit is inside the cost.
## Simulation
Orders arrive 1 s after the decision (immediate ones too). Resting: joins the back of the queue; nobody ahead is assumed to cancel; filled by opposite trades at the price after the queue is served, or by a trade through the price. If the price has crossed by arrival, the order is placed again at the new best. Sizes 0.02, 0.1 (main), 1 Bitcoin; an immediate order larger than the displayed size pays one tick or more extra on the excess. Moving an order cancels at once and arrives 1 s later. Left-over is bought immediately at the end.
Fees above are applied to the same fills. Main: Deribit fees. Limit: fills are Binance's; Deribit's and Kraken's queues differ.
## Methods and settings
1 immediate. 2 simple patient, 30 min (5, 15, 60 shown). 3 follow: re-place when best price is more than {0.5, 2, 5} hp away, at most every {5, 60} s, go immediate once {5, 15, never} hp away from the start. 4 split {4, 6} parts over {30, 60} min, {immediate, patient}. 5 liquidity: patient only if own side's share of displayed size (10 s average) below {.3, .5, .7}; or only if own queue is less than {1, 3, 10} times the last minute's opposite trades; or start patient and go immediate once own share passes {.8, .9, .95}. 6 timing: wait {5, 15, 30, 60} min, or until the last 5 minutes' range is below 10 hp (at most 30 or 60 min), then patient. Savings by hour shown.
Choice: for each family the setting with the largest average of the H and R savings in the first half, 0.1 Bitcoin, Deribit fees; the finalist is the best of families 3-6 on the same number.
## Exam (second half, H, 0.1 Bitcoin, Deribit fees; one-sided t on day averages)
E1 simple patient against immediate. E2-E5 chosen setting of families 3, 4, 5, 6 against simple patient. E6 finalist against immediate. Holm within the six; E1 also needs the saving to be at least 1 hp and positive in R.
**Clearly better than the frozen test's method**: chosen setting beats simple patient by at least 0.3 hp in the exam half with Holm p < .05, and beats it in R too. Only then is a new forward paper test written.
Fee part = fee difference x share filled resting. Price part = the rest. An E1 pass that is all fee is reported as such.
Shown: worst 5% (average of the worst twentieth of costs), move 5 min after a fill, sizes, venues.
Points a year = saving x 21.4 trades of the book x half / 100.
## Longer check, no exam p
aggTrades only, every 16th day from 2020-01-01 to 2025-06-30, same H decisions: best price = last trade on each side, resting order filled only by a trade through the price (lost: queue, sizes, imbalance). Methods 1 and 2 and the finalist if it can be run.
## Map
profit.py's formula and perfect.py's Bitcoin book recomputed at the measured costs. Nearly-profitable signals: break-even cost a side = saved result before cost / turnover, from saved files only, nothing re-optimised.
## Amendment 1 (23 Dec 2026, before any result was looked at)
- The archive's files start at midnight, so 00:01 decisions have one minute of history instead of ten: the calm rule sees only that minute there. 2023-05-17's file starts at 08:46; its earlier cases are missing.
- Fees: the exchanges' web pages cannot be opened from here. Deribit's and Kraken's fees were read from their public data feeds today (get_instrument: 0.00015 / 0.00035; feeschedules, first tier: 0.02 / 0.05%). Binance and Coinbase come from search results only.
- Longer check also shows the orders against the day's move.
- Before exam, day's own-trade dates outside the every-second-day list count only in sample B.
## Amendment 2 (23 Dec 2026, after the exam and the longer check were seen; description only, no p-value, cannot change a verdict)
The longer check showed the simple patient order saving nothing over 2020-25. The chosen follow setting is therefore also shown there, because its losses when left behind are capped. No live test is written whatever it shows: the rule for that (clearly better in the exam) was not met.
