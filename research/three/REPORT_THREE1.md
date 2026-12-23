# THREE-1 result (23 Dec 2026): speed, big winners, more bets
Rules: PREREG_THREE1.md with two amendments. Data to 30 June 2025. 21 tests with a p-value, Holm over all. Independently reviewed; the review's corrections are in. Outputs in out/ (`*_first.json` = before a correction).
**Nothing is ready to change MINT. No tested change raised the best system's profit by an amount that survives correction for the number of tests.**
| Test | Result | Verdict |
|---|---|---|
| Live timing | scan every 5.0 min, run 15 s, mean wait 2.6 min; first seen (median) Bitcoin 7.8 min, gold 67 min since 17 Nov, 24 min since the 21 Dec fix (13 events); p90 370 / 895 min | measured (scan log from 2 Dec) |
| S1 version 1 late by 1/3/6/12/24/48 h | -0.8 (se 0.4) / -0.2 / -0.1 / -0.6 / -0.9 / -3.2 pts/yr | speed worth at most ~1 pt within a day |
| S2 check the rule every hour | -6.1 (se 2.9), neighbours -7.0, -7.6; about -5.3 with equal lateness | fails |
| S3 follow sudden moves, 5 min late | +0.07% first hour, +0.13% net at 24 h, p 0.16; gone at 30 min | fails |
| W1 chance of a big win | AUC 0.584 within year, Holm ~0 | forecast passes, no money: big losses rank at 0.63-0.65; top minus bottom third +0.002 (se 0.025) |
| W2 on Bitcoin / gold trades | AUC 0.41 (15 of 79) / 0.60 (21 of 208); rank link with results negative on both | fails |
| W3 predicted top end | rank link -0.077 | fails |
| W4 sizing by the chance | Bitcoin -2.9 (se 1.8); gold +0.4 (p 0.08, 2 of 14 years); coins about 0 | fails |
| W5 price-only model, corrected | Sharpe 0.92 v 1.18 for the 30-day rule, 0.73 holding; link with next day 0.018 | valid test, fails |
| O1 gold dips | Sharpe 0.29, p 0.09, one neighbour negative | fails |
| O2 Bitcoin dips | Sharpe 0.67, p 0.012, Holm 0.22; +1.1 pts/yr added at 20% of risk (se 0.6); beats 79% of random up-trend entries | lead |
| O3 gold v silver | 0.01 | fails |
| O4 share-index dips | 0.45, p 0.026; 0.37 with entry at the next close | borderline lead |
| O5 funding, many coins | 4.1, Holm 0.024, but p 0.16 without two same-asset filters not in the prereg; below T-bills in 2022, 2023, 2025 | formal pass, not useful now |
| O6 strong v weak coins | 0.65, p 0.029, 56-day neighbour negative | fails |
| O7 strong v weak funds | 0.20 | fails |
| O8 one-day losers | -1.5 | fails |
| E1 engine / all equal | Sharpe 0.66 / 0.80 since mid-2020; 0.33 / 0.34 since 2010 | not significant |
| Combined: engine at 20% of risk | +0.4 (se 1.6) | fails |
| C1 park funding money in T-bills | +0.7 (se 0.3, Holm 0.10) if MINT earns 35% of past funding; -0.2 on funding actually paid | protective rule, not a gain |
| C2 many coins v C1 | +0.1 (se 0.25) | fails |
## Faults and disclosures
- O2's profit was first dated a day late, which flattered every combination (+2.7 became +1.1; engine +1.5 became +0.4). Found by the reviewer.
- O5's code has two filters (perpetual within 5% of spot; 30-day correlation above 0.9) that were not pre-registered.
- W1's first measure was biased by comparing years; replaced (amendment 1). W5's 2018-19 fits first used a mean reaching to 2020; fixed (Sharpe 0.81 became 0.92). Its coins are chosen by full history length.
- O4 uses index levels without dividends; FTSE opens equal the previous close; ES and the S&P index overlap.
- C1 and C2 were designed after weak funding since 2022 had been seen.
- d4's "many-coin funding instead of Bitcoin funding" (+4.5) is not like for like; C1 and C2 replace it.
- Adding O5 "at 20% of risk" (+10.4, p 0.06) needs roughly seven times borrowing: not usable.
- The best system books an assumed flat funding rate for part of 2020.
- Shared loaders open whole files, locked months included, and then cut them. No locked price is in a result.
