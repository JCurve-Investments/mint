# FILTER-1: can MINT tell a real rise from a fake one when it buys? (written 23 Dec 2026, before any result)
AP's go-ahead 23 Dec 2026 ("try this solution"). Bitcoin and gold only, paper only, free data, nothing on or after 2025-07-01. Only data checks (coverage, agreement with a second source) were done first.
## Data
- Bitcoin: hourly Coinbase 2015-07-20..2017-08-16, then Binance Vision BTCUSDT to 2025-06-30, made into 2h, 4h and 8h bars; daily = MINT's own Yahoo series from 2014-09-17.
- Gold: 4h bars 2004-06..2025-06 from a public Hugging Face copy (daily returns correlate 0.973 with MINT's futures series), also as 8h bars; daily = MINT's futures series from 2000-08.
## Buy signals
- Bitcoin rule: price above its level 30 bars ago (MINT's rule), on 1d, 8h, 4h, 2h bars; nearby versions on daily bars: 20 and 45.
- Gold rule: 50-bar mean above 200-bar mean (MINT's rule) on 1d, 8h, 4h; and price above its level 30 bars ago on 1d, 8h, 4h; nearby versions on daily bars: 20 and 45.
- A signal is the bar where the rule switches on; it ends where the rule switches off. Signals crossing a data gap over 7 days or a split date are dropped.
- KEPT GOING = the price at the end is above the price at the start (before costs); FADED = not. Result = log gain / (bar volatility over 60 bars at the start x sqrt(30)), clipped at 10.
- Independent count: (a) the largest set of signals that do not overlap in time, per asset; (b) effective number from month-clustered standard errors.
## Clues, all known at the buy
1 volatility 10 vs 60 bars; 2 volatility 60 bars vs its last 250; 3 straightness of the last 30 bars; 4 distance above the 150-bar mean; 5 distance below the 180-bar high; 6 bars since the previous exit;
7 result of the previous signal; 8 share of the largest bar in the last 30 bars' movement; 9 speed of the last 5 bars; 10 number of signals in the last 120 bars; 11 volume 10 vs 60 bars;
12 taker-buy share 10 vs 60 bars (Bitcoin from Aug 2017); 13 a US CPI, payroll or Fed release in the last 3 days. Free archives do not hold what the news said this far back, so 13 is the only news clue.
All standardised with practice data, within each rule; missing = 0.
## Practice and exam
- Practice: Bitcoin signals ended by 2021-12-31; gold by 2015-12-31. Exam, opened once: signals started after that.
- Single clues: 25 tests (13 + 12) of rank correlation with the result in practice, month-clustered, Holm 5%. Those that pass are checked for the same sign in the exam. Reported either way.
- Two filters per asset, trained only on practice to predict KEPT GOING: F1 logistic (ridge C = 0.1), F2 boosted trees (depth 2, 100 trees, rate 0.05, at least 40 signals a leaf). Each blocks a signal when its score is in
  the lowest third of practice scores (scores from leave-one-economy-out fits).
## Pass marks, per filter and asset, in the exam
- M1 fake rate among blocked at least 10 points above allowed, month-clustered one-sided p < 0.05 after Holm over the 4 filter tests.
- M2 keeps the big winners: of the best tenth of signals by result, at most 1 in 10 is blocked; and blocked signals have an average result <= 0.
- M3 holds across economies: blocked fake rate above allowed in at least 2 of 3 Bitcoin exam economies (2022 fall, 2023 recovery, 2024-25H1 rally) and 3 of 4 gold ones (2016-18, 2019-20, 2021-22, 2023-25H1).
- M4 on MINT's own daily signals in the exam years, version 1's yearly profit is not lower with the filter. Few signals, so this is a check, not proof.
All four needed. A pass would be a candidate for version 2, still to be proven on the locked data or forward.
Practice economies for the leave-one-out fits: Bitcoin 2014-16, 2017, 2018, 2019, 2020, 2021; gold 2000-07, 2008-09, 2010-11, 2012-15.
## How many signals are needed (80% power, two-sided 5%, 72% fakes, blocked third vs allowed two thirds)
Computed in filter1.py for a 10- and a 20-point difference.
