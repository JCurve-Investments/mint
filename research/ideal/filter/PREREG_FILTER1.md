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
## Try 1 result and try 2 (written 23 Dec 2026, after try 1, before try 2 ran)
- Try 1: 0 of 4 filters pass. Blocked minus allowed fake rate in the exam: Bitcoin +0.8 and -1.6 points, gold -1.1 and -3.1. Two clues passed in practice (gold "since last exit", Bitcoin "signals in 120") and did not hold in the exam.
- Try 2: the same signals, split, filters and marks, with clues from OUTSIDE the price at the buy, each taken as last published: dollar 5- and 60-day change, 10-year yield 5- and 60-day change, real yield 60-day change,
  S&P 500 5- and 60-day change, VIX vs its last year, geopolitical risk index vs its last year, 7-day Bitcoin funding (Bitcoin, from 2020), futures traders' net position vs its last 3 years (gold), gold's 20-day change (Bitcoin).
  Trained on the outside clues plus try 1's 13. The exam period is used a second time, so M1 is judged with Holm over all 8 filter tests of both tries.
- Control, for both tries: a made-up clue that separates fake rates by about 10 or 15 points is added to the real signals (60 runs each, F1 only). It shows whether this test would see a filter that works.
## Outcome (23 Dec 2026)
- FILTER-1 FAILS: 0 of 8 (2 tries x 2 filters x 2 assets), all Holm 1.00. Upper 95% bounds on blocked minus allowed fake rate are 3.4 to 8.0 points, so a 10-point filter from these clues is ruled out on the pooled signals.
- Control: the made-up clues came out stronger than registered (about 16 and 24 points, not 10 and 15); the test saw them in 95-100% of runs. It was not checked at 10 points.
- Try 2 trees on MINT's own Bitcoin signals: +0.3 points a year, but it blocked 36% of the big winners in the pooled exam and fails M1 and M2. The other Bitcoin filters lowered it; no gold signal of MINT was blocked. M3 alone is met by three filters (Bitcoin try 2 F1 and F2, gold try 2 F2).
- Most signals come from 2h-8h charts. MINT's own daily rule has 139 Bitcoin and 14 gold signals, too few to judge alone. The exam years are now spent for this question.
