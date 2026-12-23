# EDGE-1 inv4, cheaper execution: report (23 Dec 2026)
**Resting orders save about 1 hundredth of a percent (hp) an order on Deribit, about 0.12 points a year for the system. It is all fee: waiting loses 0.8-1.2 hp of the 1.9 hp fee saving. No method beat the frozen test's simple patient order, so no new live test was written. No exam test passed. Cheaper trading rescues no known signal.**
Paper only. Binance ticks, 168 days read (162 usable), 2023-05-17 to 2024-03-30; 596 decisions with the day's move (H), 301 random times, both sides (R). 0.1 Bitcoin, Deribit fees 1.5/3.5 hp. Errors by day. Rules and 2 amendments: PREREG.md. Numbers: out/.
| Exam half, H (76 days) | Filled resting | Saving (error) | Fee / price part | Worst 5% cost | Points a year | R saving | Exam p (Holm) |
|---|---|---|---|---|---|---|---|
| 1 immediate | 0 | 0 (cost 3.55) | - | 6 | 0 | 0 | - |
| 2 simple patient, 30 min | 96% | +0.99 (.42) | +1.93 / -0.94 | 33 | .11 | +0.23 (.82) | E1 .011 (.063), and below the 1.0 mark: FAIL |
| 3 follow (>5 hp, every 5 s, cap 15) | 97% | +0.89 (.23) | +1.95 / -1.06 | 17 | .10 | +1.02 (.18) | E2 against 2: .61 FAIL |
| 4 split, 4 patient parts in 30 min | 92% | +0.07 (1.07) | +1.85 / -1.78 | 58 | .01 | +0.74 (.27) | E3 against 2: .81 FAIL |
| 5 liquidity-aware (queue < 10x last minute) | 96% | +0.98 (.42) | +1.92 / -0.94 | 33 | .10 | +0.23 (.82) | E4 against 2: .84 FAIL (same orders) |
| 6 wait 5 min, then patient (finalist) | 98% | +0.59 (1.16) | +1.97 / -1.38 | 45 | .06 | +1.31 (.42) | E5 against 2: .64; E6 against 1: .31 FAIL |
- Whole sample, H: patient +1.16 (.30), follow +1.18 (.13). Kraken or Binance fees (2/5): +2.12 and +2.17, about .23 points a year; Coinbase introductory (0/3): patient +2.12. Size 0.02 to 1 Bitcoin changes the saving by 0.1.
- 4% of patient orders are left behind and lose 27 hp each. Half the gap is only 0.015 hp, so there is no gap to earn.
- Book's own trades: 19 cases, too few (patient -4.8, error 6.9: one bad miss; follow +2.0, error .2).
- By hour (H, patient): 00 +1.3, 06 +0.3, 12 +2.0, 18 +0.9; errors .2-1.0. No case for another hour.
- **Longer check, trades only, 126 days 2020-25, H: patient -0.08 (.81); 2020, 2021 and 2025 negative.** Follow +0.59 (.20), worst 5% 19 against 57; added after the result, no verdict.
- Lead only: following halves the bad tail at the same average saving. Difference in average +0.03 (.28).
- For FWD-ORDERS: with a true saving near 1.2, its pass mark is roughly a coin toss (one decision varies by about 8 hp, so 120 runs carry an error near .7).
## Map
Link needed for Bitcoin direction (own position in the simple book) to break even / +1 / +3 points: at 10 hp a side (today's assumption) .051 / .070 / .103; Deribit immediate 3.5: .043 / .059 / .083; Deribit patient 2.4: .039 / .057 / .080; Kraken patient 2.9: .041 / .058 / .082; free: .034 / .053 / .074. Going from immediate to patient lowers the bar by .002-.007; the simple book's assumed 10 hp is too high by 5-6.5 hp for these venues (accounting, not a gain).
21 futures, formula: link .014 breaks even at 3.3 hp; .017 at 4.0. Futures costs were not measured here.
## Nearly-profitable signals (saved results, nothing re-tuned; out/near.json)
| Signal | Break-even, hp a side | Realistic? |
|---|---|---|
| Weekly votes, 21 futures (.014) | 9.4 in its backtest (3.3 by formula) | already above cost at 4 hp (+2.1 a year); Sharpe .35 even when free: proof is missing, not cost |
| Trend votes, 21 futures | 4.8 | same; Sharpe .18 free |
| Gold miners' clue | 24% of the cost assumed (about 34 hp spot gold), so about 8 | gold perpetual could reach it; at most +0.96 a year (error .80) when free, before funding |
| Bitcoin dips | 167 | cost is irrelevant |
| Sudden Bitcoin moves, 5 min late | 1 h 3.4, 4 h 5.7, 24 h 11.4 | 24 h: +.16% a trade at 3.5 hp (error .13), unproven; CLONE-5's rebuild breaks even at 0.8 |
| Coins lagging Bitcoin | 4.3 | immediate order on a 3.5 hp venue at best +.02% (error .05); resting misses the winners (+.86% each) |
| One-day options, Bitcoin / Ethereum | whole trade 17 / 34 against 24 / 32 assumed | Bitcoin needs 28% lower cost: not measured, not shown |
| Order flow, against it, 1 h / 4 h | 2.7 / 5.1 (rough, from the link) | only one near the line; whole-period link, no exam, fat tails flatter it: lead |
| After high funding | 0.9 | no |
| Trend-fund clue, 22 funds | 23% of assumed cost | no |
| Month-end shares against bonds | 11 | cost is not the problem; 1970-2002 p .69 |
## Limits
Fills are Binance's, fees are other venues'. Queue: nobody ahead cancels. Left out: 84 cases where the archive has holes above a minute, many in busy February 2024, which flatters the result. The longer check has no queue or sizes. Exchange fee pages could not be opened from here; Deribit and Kraken fees come from their public data feeds, Binance and Coinbase from search results.
Tries: 45 settings in the first half, 6 exam p-values.
