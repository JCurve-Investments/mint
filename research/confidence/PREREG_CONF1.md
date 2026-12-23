# CONF-1 pre-registration: can news and volatility set MINT's confidence? (23 Dec 2026, before any result below)
AP's request of 23 Dec 2026, 11:14 UTC. Paper only, data before 2025-07-01 only (live records used for timing alone). Past prices have been used many times: a pass means "worth a forward test".
What earlier tests already settled and is not repeated: news at the moment of buying (NEWS-1, 0/4), news alone as a direction call (D1-D11), headline speed trading (D7-D9), volatility forecasts as a profit source (Haki sizing -0.1). New here: news **during** a held trend, at every decision, as a size change; news that disagrees with the trend; freshness, agreement between outlets, "already priced"; a text model trained only on the past; and one combined confidence score.
## News inputs, known before the decision
- **G (unselected, daily, 2017 to 14 Jun 2025):** GDELT tone and volume for Bitcoin, gold, central banks, war, inflation. Day d is used from 06:00 UTC on day d+1 (Bitcoin) or the next session's close (gold).
- **H (Bitcoin, to the second, Nov 2019 to Jan 2025):** the CoinDesk archive of 77 outlets. The pages already held were picked around buys. The rest are being downloaded so the choice does not bias the test. Used up to 2 hours before each decision (MINT's delay). Only days with full page coverage count.
- Word lists are NEWS-1's GOOD, BAD, TALK, unchanged. No language model reads old headlines, because it may remember what happened next.
## Part A: does news add anything beyond price? (Spearman link with the next 5 days' return / volatility on days the trend rule is invested; both sides first cleaned of 1, 7, 30 and 90-day returns and volatility; 60-day blocks; one-sided, sign fixed here)
- A1 GDELT tone (3-day mean against its past 90 days), Bitcoin: +. A2 same, gold: +.
- A3 headline balance (good minus bad share, last 24 h), Bitcoin: +.
- A4 **fresh, agreed, not priced**: balance counting only stories not seen in the 7 days before (word overlap under 0.6) and carried by 2+ outlets, times 1 if the price has moved less than half a normal day in the news direction, else 0: +.
- A5 stale balance (stories repeated from earlier days): -, reversal as in Tetlock (2011).
- A6 text model: ridge on word counts of the last 24 h, target = the cleaned 5-day outcome, trained on earlier years only (first test year 2021): +.
- A7 news volume (GDELT, against 90 days) and A8 uncertainty-word share: does it improve next-day variance beyond past volatility and option prices? QLIKE gain, Bitcoin, walk-forward.
Shown beside each: the plain link before cleaning, the yearly values, and the same with a 1-day outcome.
## Part B: the five versions AP asked for (Bitcoin and gold trend rules, same capital, costs, cap, band, brake)
Size multiplier m, cap 0.85 after it.
1. trend rule at a fixed size (average size of version 3, past data only)
2. 1 plus news: m = 1.25 when news supports the trend (z above +0.5), 0.75 when it contradicts it (z below -0.5). News = G tone for both; H balance as a second Bitcoin run
3. trend rule with volatility sizing (today's version 1)
4. 3 plus news
5. full confidence model: ridge on trend strength, volatility and its ratio to option prices, tone, balance, news volume, exchange flows, funding, VIX, days in trade; trained on earlier years only to predict the next 5 days' net result per unit of risk while the rule is in; m = clip(1 + prediction / its past spread x 0.25, 0.5, 1.5); 0 if the prediction is below costs for two decisions in a row
Neighbours for 2 and 4: thresholds 0 and 1; strengths 0.1 and 0.5. Judged on equal-risk gain against 3 (and 2 against 1), 91-day blocks, plus worst fall. Pass: Holm p < 0.05, positive in both halves and at the neighbours.
**Agreement table** (shown): average next-5-day result when trend is up and news is good, neutral or bad.
**Planted check:** a news series with a true link of 0.05, 0.10, 0.20 to outcomes; what share of planted series passes. This tells what size of news value the test could see.
## Part C: volatility for risk, not return
- C1 warning cut: half size while forecast variance (past volatility + option prices, from EIGHT-1) is in the top tenth of its past; against the same average exposure without timing. Measured on worst fall and on the average of the worst 5% of 10-day results.
- C2 half size from the last decision before CPI, jobs and Fed releases until the first decision after; equal-risk gain, Bitcoin and gold.
- C3 splitting the account between Bitcoin and gold by forecast risk each month, against 50/50; equal-risk gain.
## Part D: other income
- D1 **dip rule on data it has not seen**: O4's rule unchanged, (a) S&P 500, Nasdaq-100, FTSE, Nikkei, Hang Seng, Canada, Russell 2000 before 2002; (b) 2002-2025 on 10 country and sector funds with real opens (IWM, EFA, EEM, QQQ, EWG, EWU, EWJ, EWH, EWA, XLF, XLK), buying at the next open.
- D2 O2's rule unchanged on the 40 most traded coins other than Bitcoin (chosen each month by past turnover, dead ones included), 0.10% a side.
- D3 do dips help when the trend loses? Average dip result in months when the best system loses, and the equal-risk gain from adding 10% and 20% (O2) and 30% (O4).
- D4 **VIX roll:** short VIXY when VIX is below VIX3M at the previous close, otherwise cash; size for 10% volatility from the past 60 days, at most 0.3; 0.10% a side, 3% a year borrow. 2011-2025. New mechanism.
- D5 **turn of the month** on the S&P 500 fund: last session and first three; 2000-2025 (SPY), 0.03% a side; published before the test period.
Pass: Holm p < 0.05 within D, both halves positive, neighbours positive (hold 3 and 8 for dips; 0.95 and 1.05 VIX ratio; 1-5 sessions).
## Part E: speed prototype (measurement)
A small paper-only watcher: exchange stream plus all direct feeds read at once, fast rule-based sorting, price-jump alarm, and a record of how much move is left. Measured live today on delays, not on profit.
## Part F: combine
Start from the best system (version 1 + SPLIT-1). Add only parts that pass; then, marked as not validated, the best-looking failed parts, to show what a hopeful version would have done. Costs doubled, 6-hour delay, and each year shown.
## Counting
Tests with a p-value: A1-A8, B2, B4, B5 on Bitcoin and gold, B4 with H, C2 twice, C3, D1a, D1b, D2, D4, D5 = 24. Holm over all 24.

## Amendment 1 (23 Dec 2026, 11:35 UTC, after an independent review of parts A-D, before any headline result was seen)
- Headline z-scores use a time window (90 days, at least 30 days of data), not the last 90 covered rows, which could span over a year.
- Two titles tell the same story when they share at least 4 words and 60% of the shorter title's words. Very common words are left out by a fixed list. "Old" = an earlier title of the same story 24 hours to 7 days before.
- A4 is also reported on the decisions where its value is not zero, with their number.
- The planted check used raw p < 0.05 and 12 series a level, so it flatters the test's power.
- D1b is not unseen data as part D says: six of its 11 funds follow markets already used in THREE-1. The final rule is Holm over the full list, which has 23 entries by count, not 24; both are reported.
- Corrected in the results: fund-dip profit is marked to the day it happened; "dips without the trend condition" is really tested (the first run used a condition that is never true); random up-trend holds are shifted together; GDELT gaps are filled forward only; the gold model leaves 12 days between training and test years.
## Amendment 2 (23 Dec 2026, 11:36 UTC, before any headline result was seen)
The source allows about 20 pages a minute, so the last 829 pages (2024 to January 2025) need until about 12:35 UTC. The headline tests (A3-A6, A8, B4 with H, and A7 on the same days) are therefore judged on **3 Nov 2019 to 31 Dec 2023**, where coverage is complete. 2024 to January 2025 becomes a separate confirmation period, opened only for a test that passes or comes close (raw p < 0.05) on the first period.
