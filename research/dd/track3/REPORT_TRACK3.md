# TRACK-3 results: the 200-day rule, and income that pays when MINT struggles (24 Dec 2026)
Rules written first in PREREG_TRACK3.md. Paper only, nothing after 30 June 2025 read, MINT unchanged. Holm over the three registered tests.

| Test | Result | p (after Holm) | Status |
|---|---|---|---|
| C1 200-day rule, 20 share indexes before 2005 | +.011 (.029) return per point of fall | .33 (.33) | no sign that it carries over; a gain near .06 can't be excluded |
| C2 funding gap, KuCoin and Hyperliquid | +.46% (.18) and +.66% (.28) a trade, T-bills given up on all the money | .004 (.011) | gap confirmed on two new exchanges; profit after realistic costs: cannot tell |
| C3 catastrophe insurance (SHRIX) | Sharpe above T-bills .70 (.50), +3.9% a year | .083 (.17) | lead (84% after shrinkage), not confirmed |

## 200-day rule on Bitcoin (used data: explains, can't confirm)
| Net of costs, before tax | Return a year | Worst fall | Longest time under a peak | Sharpe |
|---|---|---|---|---|
| Best MINT, Oct 2015-Jun 2025 | 29.1% | 16.3% | 512 days | 1.82 |
| With the rule | 29.6% | 11.1% | 646 days | 1.89 |
| Best MINT, 2020-26 Jun 2025 | 25.1% | 11.1% | 449 days | 1.65 |
| With the rule | 24.6% | 8.8% | 646 days | 1.69 |
| MINT, same average Bitcoin holding, 2015-2025 | 26.7% | 14.8% | | |
- Rebuilt by a reviewer from the written rule without our code: 29.2/16.3 and 29.6/11.1; 25.2/11.2 and 24.7/8.9.
- Uncertainty: gain in return above T-bills per point of fall, median of redrawn histories, +.24 with p .13 (on the one real path the reviewer finds +.82, error .34, same p). At equal volatility +1.1 points a year (1.0). Without 2018 and 2022: +.02, p .46. Typical ten-year fall 13.5 against 15.3 at equal volatility.
- Why: MINT's Bitcoin half earns 2.5 points per 100 held days below the average and 12.5 above. 28 spells below: +12.9 points in the good ones (three of them nearly all), -7.7 in the bad ones, -2.7 from path effects.
- Settings: 50 to 200 days with size 0 to .5 all gain +.18 to +.35; from 225 days on at most +.10. A broad area, with 200 at its edge. None was picked.
- Slow recovery: half size misses the first part of a rebound. The 8.3% fall of 2021 took 581 days to recover, MINT's 56. Four fixes: none keeps the gain and recovers faster (F1 and F3 510 days, but +.08 and +.12 only).
- Costs x2, x3, x5: +.25, +.22, +.19. Up to 24 hours late: +.16 to +.27.
- 15 coins before 2019: +.57 (.33), p .047, but .079 with compounded returns; 11 half-years, coins that move together, survivors. A clue at most.
- 2,400 made-up histories (12 worlds, seeds 9200000-9200199), against a smaller MINT at equal volatility: bear markets +1.6 points a year (better in 80%), sideways -2.5 (better in 8%), crashes -.2, crash and recovery +.3, all ten -.2 (.1). Return per point of fall .00 (.01).
- Verdict: cannot tell, probably close to holding less. The frozen paper test FWD-LONG200 runs from 24 Dec 2026 18:00 UTC.

## Catastrophe insurance and other places for idle money
- FAULT found by the reviewer: Yahoo's file lacks SHRIX's payouts before 2019 and all of SRRIX's. First result Sharpe .26, p .21 (out/c3_raw.json). Repaired with yearly returns shown by Zacks for 2015-18 and 2024 and by removing payout days for 2013-14. The repair was made after the first result was seen; 2013-14 rest on a guess from the price pattern.
- SHRIX: worst fall 13.7% (Hurricane Ian, Sep 2022: -12.6% in a month). Link with MINT .07. Above T-bills in 17 of MINT's 21 falls, +3.8 points in total: it seldom falls with MINT but doesn't offset its losses. Without 2023: Sharpe .52, 80% chance; without 2023 and 2024 .43, 75%. Prices are smoothed (63% of days unchanged). US fund: whether AP can buy one, or a European equivalent, is unknown.

| 60% MINT + 40% in | Return a year | Worst fall | Typical ten-year fall | Smaller MINT with the same return: worst / typical fall |
|---|---|---|---|---|
| T-bills | 17.8% | 9.5% | 9.0% | 9.5 / 9.0 |
| Catastrophe fund | 19.5% | 9.0% | 9.4% | 10.5 / 10.0 |
| Merger funds | 18.5% | 9.0% | 9.9% | 9.9 / 9.5 |
| Floating-rate credit | 18.3% | 9.6% | 10.1% | 9.8 / 9.3 |
| All three | 18.8% | 9.0% | 9.2% | 10.1 / 9.6 |
| Catastrophe fund, with the 200-day rule | 19.7% | 6.8% | 8.1% | 7.3 / 8.5 |

- With MINT at the cautious 14% a year: 9.2% with T-bills, 10.8% with the catastrophe fund, typical fall 16.0 and 15.5.
- Merger and floating-rate funds fall with shares (links .32 to .49) and make the typical fall slightly worse.
- Moving money costs nothing here and weights are kept daily; the reviewer found yearly rebalancing changes the ranking barely.

## Funding gap between exchanges (FG-XFUND)
- Rule unchanged from FINAL-109. A second program, by another reviewer, gives the same trades and averages from March 2022.
- KuCoin 3,929 trades from 2020, Hyperliquid 1,350 from May 2023. The two share the Binance side, so quarters of both are taken together: +.51% (.17), p .004.
- Costs decide. Registered .15% to open and again to close; doubled: +.16 (.18) and +.36 (.28). With a slippage guess by coin size (.02% a leg above $20m a day to .20% below $1m): +.06 (.17) and +.26 (.27). Coins under $1m lose or earn nothing; above $5m +.42 (.19), looked at afterwards.
- It fades and comes in bursts: 2021 H2 and 2024 H2 carry it; 2022 +.02, 2025 H1 0. So it doesn't pay in Bitcoin's bad years.
- Only 27 to 32% of trades win. In 158 (KuCoin) and 44 (Hyperliquid) coin-days a single leg moved more than 40%: at 2x leverage that is close to forced closure, which is not modelled.
- As 20% of the account: registered costs +1.0 (.4) and +2.0 (.6) points a year; size-based costs -.3 (.4) and +.7 (.7).
- A daily collection of funding rates is NOT worth running: both exchanges give their history free at any time. What is missing is the real spread and depth: a small daily snapshot for coins above $5m on Binance, KuCoin and Hyperliquid would settle the cost question.

## The target: 25% a year with a fall below 10%
Best mix tried (70% MINT with the 200-day rule, rest catastrophe fund): about 19% chance over ten years if the past repeats, about 0% if MINT earns 14% a year. Still not in reach. Nothing here is good enough to change MINT.

## Data used up
200-day rule: 20 indexes before 2005, 15 coins before 2019, seeds 9200000-9200199. Funding gap: KuCoin 2020-Jun 2025, Hyperliquid May 2023-Jun 2025. Income: SHRIX, SRRIX, CBYYX, MERFX, ARBFX, MNA, FLOT, JAAA to June 2025.
## Next, each for AP to decide
1. A paper record of spreads, then a frozen paper book of the funding gap for coins above $5m a day.
2. AP's country and account type decide whether catastrophe funds can be bought at all; then a paper book at 10 to 20% of MINT's risk.
