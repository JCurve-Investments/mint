# THREE-1 (23 Dec 2026): draft results for review
Rules: PREREG_THREE1.md with two amendments. Data to 30 June 2025. 21 tests with a p-value. Outputs in out/.
Claims to be checked:
1. Live bot: scan every 5.0 min (median), run 15 s, mean wait 2.6 min; news first seen after 7.8 min (Bitcoin) and 67 min (gold) since 17 Nov, 8 and 24 min since the 21 Dec fix (only 10 and 13 events).
2. Version 1 loses 0.8, 0.2, 0.1, 0.6, 0.9, 3.2 points a year if 1, 3, 6, 12, 24, 48 h late; only noise until about a day. Reacting every hour: -6 to -8 points a year.
3. Following a sudden Bitcoin move: +0.07% in the next hour if 5 min late, gone at 30 min, less than the 0.10% cost; 24 h result +0.13% net (p 0.16).
4. Big winners: chance can be ranked (AUC 0.584 within year; W1 p ~0) but the same score ranks big losses better (0.63-0.65); average result top minus bottom third +0.002 (se 0.025). On Bitcoin's own trades AUC 0.41; sizing -2.9 points a year, and Bitcoin's three best trades of 2020-24 scored "low".
5. Price-only model, corrected and valid: planted drift recovered (0.98), 52% in market, Sharpe 0.81 against 1.18 for the 30-day rule, 0.73 buy-and-hold.
6. Streams: O5 funding passes Holm over the eight but earned less than T-bills in 2022, 2023 and 2025 and does not beat Bitcoin-only funding since 2022. O2 Bitcoin dips and O4 share-index dips are leads. O2 does not clearly beat random entries in the same up-trend (79%). O8 loses heavily.
7. Engine: +1.5 points a year (se 2.0), not significant.
8. C1 parking the funding book in T-bills when funding pays less: +0.7 points a year (se 0.28, raw p 0.0055, Holm over 21 about 0.1), every year since 2022 better. C2 many coins: nothing extra.
