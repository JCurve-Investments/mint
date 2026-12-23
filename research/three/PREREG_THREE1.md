# THREE-1 pre-registration: speed, big winners, more bets (23 Dec 2026, before any result below)
AP's request of 23 Dec 2026, 10:39 UTC. Paper research on data before 2025-07-01 only; new files are downloaded only to June 2025. Nothing live changes.
All of this history has been used by earlier studies, so a pass is "worth a forward test", never "proven".
AP's 10:39 brief names funding, mean reversion, relative value and other markets, so past-data tests of those are read as allowed again (AP paused them at 10:12).

## 1. Speed
Measurement (no pass mark): live stage times (latency.py: published -> first seen, wait for next scan, run time); LAT-1 decay curves are reused.
- **S1 version 1, slower or faster.** The Bitcoin rule's four books traded 0, 1, 3, 6, 12, 24 hours late. Shows what a delay costs the system that earns the money. Measurement.
- **S2 react the moment the rule changes.** One book that checks the 30-day rule every hour (24 h x 30 = 720-hour look-back) and trades at the next hourly price, against the four-book version. Same costs. Neighbours: 660 and 780 hours.
- **S3 trade sudden moves, not headlines.** Trigger: 15-minute Bitcoin move larger than 5 times its usual size (past 7 days). Follow the move, enter 5 minutes later, hold 24 h, one position at a time, 0.10% round trip. 2019-10 to 2025-06 (2020 on). Also reported at 0, 1, 30, 137 minutes and thresholds 4 and 6. New against D7-D9: trigger is the price itself, not a headline or a scheduled release.
## 2. Big winners
Pool: every up-turn of the 30-day rule (daily close above the close 30 days before, first day), from the coin archive (all listed coins, dead ones included, at least 200 days of history, 30-day median turnover over $5m) and 22 ETFs + 20 futures/index files (126 sessions replaced by 30 calendar days too). Outcome: trade result until the rule turns off, divided by 30-day volatility at entry x sqrt(30). **Big winner** = top 10% within crypto and within non-crypto, cut taken from training years only.
Clues known at the close of entry (12): volatility now and against its year, 7/30/90/200-day returns in volatility units, distance from 200-day average and from the 1-year high, volume against its 90 days, days since the last trade, result of the last trade, Bitcoin's (or S&P's) own 90-day trend, share of the group in an up-trend.
- **W1** chance of a big winner: logistic and boosted trees averaged, trained on past years only (yearly refits, trades closed by then), Bitcoin and gold never in training. Score = AUC on 2020-2025H1 coins and 2012-2025H1 others, resampled by month. Primary: the pooled AUC > 0.5.
- **W2** same frozen models on Bitcoin and gold's own trades (few trades; reported with its range).
- **W3** expected result (whole distribution): boosted-tree 10/50/90% quantiles; does the predicted 90% point rank results? AUC-type rank correlation.
- **W4 money:** Bitcoin (four books) and gold: size 1.5x when W1's chance is in its past top third, 0.75x in the bottom third, never skip; equal-risk gain against the unchanged rule. On other coins the same sizing pooled.
- **Planted check:** the same pipeline when one real clue is given a true effect; how strong must it be to be found.
- **W5 price-only model, corrected** (BOTTLENECK-1's N10/N10b were invalid): hidden slow drift (Kalman filter): daily return / volatility, clipped at 4 = drift + noise; drift = a x drift + shock. The two numbers (a, signal size) are fitted by likelihood on past years only, from all coins pooled (excluding Bitcoin) and Bitcoin's past; long when expected drift is above the cost-aware zero. Against the 30-day rule on Bitcoin, 2018-2025H1. Valid only if a planted drift is recovered (corr > 0.5 with the optimal filter) and time in market is between 20% and 80%.
## 3. More bets
Eight streams, one fixed rule each, net of costs, in excess of T-bills, scaled to 10% volatility with past data only for the combination.
- **O1 gold dips:** GLD above its 200-day average and 5-day return below -1 normal 5-day move: buy next open, hold 5 sessions. 0.05% a side.
- **O2 Bitcoin dips:** same rule on Bitcoin days (200-day, 5-day, hold 5). 0.05% a side.
- **O3 gold against silver:** log ratio's 250-day z-score, position -z/2 (limit 1), weekly, 0.05% a side per leg, 0.5% a year borrow.
- **O4 share-index dips:** O1's rule on ES, NQ futures and FTSE, DAX, Nikkei, Hang Seng, ASX, S&P index levels (equal parts). 0.03% a side.
- **O5 funding on many coins:** weekly, up to 10 coins (spot turnover over $20m) with the highest last-7-day funding, only if above 10% a year; hold coin and short its perpetual; costs 0.30% per coin opened and closed (both legs); idle money in T-bills.
- **O6 strong against weak coins:** weekly, 50 most traded coins with a perpetual; long top fifth, short bottom fifth by 28-day return, equal weights, 0.10% a side, real funding paid or received.
- **O7 strong against weak funds:** 22 ETFs, 12-month return skipping the last month, over volatility; monthly, long top third, short bottom third, 0.05% a side, 0.5% a year borrow.
- **O8 one-day losers bounce:** daily, 50 most traded perpetual coins, long yesterday's bottom tenth against short top tenth, 0.10% a side.
Judged by: average excess return, Sharpe, 91-day block bootstrap p, Holm over the 8; correlation with the best system; worst fall; each year; two neighbour settings each.
**Pass:** Holm p < 0.05, positive in both halves and at both neighbours. **Lead:** raw p < 0.05 and positive at both neighbours.
- **Engine E1:** each January, weights from past data only (each stream's past Sharpe shrunk by n/(n+5 years), negatives dropped, equal risk otherwise) against plain equal risk of all eight. Reported whatever the streams do.
## 4. Combine
Best system = version 1 + SPLIT-1 (25.6%/yr in-sample). Add each stream alone, then the engine, at 20% of total risk; equal-risk gain, block bootstrap. Any passing speed or winner part is added in the same way. Everything that fails is still shown, as a failed part.
## 5. Counting
Tests with a p-value: S2, S3, W1, W2, W3, W4 (Bitcoin, gold, coins), W5, O1-O8, E1, combined = 19. Holm is applied over all 19 as well as over the eight streams.

## Amendment 1 (23 Dec 2026, after W1, W3, W5, S1-S3 and O1-O8 were seen; before W4, the engine and the combination)
- **W1's measure was faulty.** With no planted effect it still scored 0.52-0.54, because it compared trades from different years. It is replaced by the AUC inside each year and kind. The first output is kept as w1_first.json and w_planted_first.json. Added: average result of the top third minus the bottom third, resampled by month, because a higher chance of a big win is worth nothing if the average result is the same.
- **D1 dip check** (for O1, O2, O4, descriptive): is the profit from the dip, or from simply being invested in an up-trend? The rule is compared with holding on *all* up-trend days, per day invested, and with 2,000 random sets of the same number of 5-day holds inside up-trends.
- **D2 funding check** (for O5): against Bitcoin-only funding with the same costs and T-bill charge; and since January 2022, because AP's mark for steady income is 2 points a year over T-bills in each recent year.
Tests with a p-value stay at 19.

## Amendment 2 (23 Dec 2026, after all of the above; written before the two tests below ran)
Replacing the best system's Bitcoin funding book by O5 looked good (+4.5 points a year, raw p 0.017), but that comparison is not like for like: the best system cuts funding by a safety factor and never moves to T-bills, while O5 has no safety factor and waits in T-bills. Two tests separate the causes. Both use the same safety factor and costs, June 2020 to June 2025.
- **C1 park in T-bills:** Bitcoin-only funding, held only while 0.75 x the last 7 days' funding (after the safety factor) beats T-bills, checked weekly; otherwise T-bills. Against always holding it, inside the best system at real size. Neighbours: needs to beat T-bills by 2 points; last 14 days.
- **C2 many coins:** O5 with the same safety factor, against C1, inside the best system. Neighbours as in O5.
Counted: 21 tests with a p-value.
