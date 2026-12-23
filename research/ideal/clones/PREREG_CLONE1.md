# CLONE-1: shadow-clone training of MINT's reaction rules (fixed before any training, 23 Dec 2026)
Asked for by AP ("run the clone plan"). Paper only. No price after 2025-06-30 is used for training or scoring (today's spot
price is used once, only to turn published targets into percentages). Question: can many copies of MINT, practising in
different made-up futures at once, learn reactions (enter, cut, hold, go to cash, come back) that beat MINT's own rule?
It cannot teach MINT which future is coming: the mix of futures is our choice.

**Old MINT** = CORE, the rule in the SIM-1 simulator (trend x volatility sizing x drawdown brake; skill gate closed), with HYB-1
costs and funding. The nominated HYBF/REGIME models need real news and macro inputs, so they cannot run in made-up futures.

## Futures (worlds.py)
SIM-1's resampled weeks with the average drift removed, 300 warm-up + 365 scored days. In the scored year each asset gets its own
future, independently: RISE, DROP, DROP-RISE, RISE-DROP (equal shares). Each leg is adjusted so it really ends where the future says;
the push is spread unevenly over weeks (random gamma weights) so legs are not smooth. Turning day uniform on 25-75% of the year.
Sizes (uniform in log), from published 2027 targets against spot on 23 Dec 2026 (Bitcoin 47,346; gold 3,610):
- Bitcoin: rise +25%..+250%, drop -25%..-75%. Reported targets run from $10,000 to $250,000. Two-leg years: down leg -20%..-60%, up leg +25%..+200%.
- Gold: rise +10%..+50% (targets 4,100-5,400), drop -10%..-35% (published bear cases stop near 3,500, so the lower end is
  history's own large falls). Two-leg years: down leg -8%..-30%, up leg +10%..+45%.
Targets were read from search summaries of secondary articles, not from bank research; they only set the range of sizes.
**Never trained on, extra exam:** SIDEWAYS (ends within +/-5%, one leg) and AS-HISTORY (drift kept).
Source weeks are split: training futures use the half-years 2020H1, 2021H1, ... ; test futures use 2020H2, 2021H2, ...

## Clones (train.py)
A clone is a copy of MINT with changed reaction settings. The family contains old MINT exactly. Settings: weight on two extra trend clocks
and their lengths; entry and exit levels; scaling in; trailing stop and wait before re-entry; reaction to a shock day (size, trigger, length);
brake level and strength. Never short, never above MINT's own volatility-based size, so it cannot win by using more leverage.
Search: cross-entropy method, starting from old MINT, separately for Bitcoin and gold. Score of a path = log growth - 0.5 x worst fall.
- **M1 specialists merged:** four populations, one per future; the merged MINT holds the average of the four specialists' positions.
- **M2 all at once:** one population lives in all four futures; score = average gain over old MINT across futures, with losses to old MINT in any future counted twice.
Of M1 and M2, the one with the better M2-style score on fresh validation futures (training weeks, new seed) is the single nominee, "trained MINT".

## Exam (each part looked at once, on the nominee; M1/M2 both reported)
Account = 50/50 Bitcoin and gold, 4,000 unseen test futures.
- **E1** average yearly return at least 1 point above old MINT, and average worst fall no worse.
- **E2** per asset, averaged: better than old MINT in at least 3 of the 4 futures, and in none worse by more than 2 points a year.
- **E3 real markets the clones never saw** (guards against learning our made-up game rather than markets): Bitcoin 2014-2019, gold 2001-2019, and
  the frozen Bitcoin rules on ETH LTC XRP BNB ADA DOGE SOL, the frozen gold rules on silver, platinum, copper, Brent, gas, corn, wheat, soybeans, coffee,
  cotton, sugar, S&P 500, Nikkei, DAX, EURUSD, GBPUSD, USDJPY, TLT, to 2025-06-30. Trained minus old, daily net return averaged across markets inside each
  group, two groups averaged 50/50: mean above zero, one-sided p < 0.05 (monthly block bootstrap), and average worst fall no more than 1 point worse.
**Keep trained MINT only if E1, E2 and E3 all pass.** E1+E2 without E3 = learned the game, not the market: not kept.
Reported without a mark: SIDEWAYS, AS-HISTORY, real Bitcoin/gold 2020-2025H1 (the worlds are built from it), days needed to leave after a top and to
return after a bottom, and which learned reactions appear in all futures.
