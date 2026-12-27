# Paid for supplying cash in forced selling? Yes in the past, small and shrinking for the frozen rule (lead)
Binance contracts, the 100 most traded of the month before (dead ones kept), 1-minute bars of contract and index, 65 months. "Points" are a year on the whole account, on top of T-bills. Errors by day.

## Registered test F: buy a coin that falls 5% in minutes while the whole market falls
Rule in FROZEN.md, committed before January 2024 to June 2025 was opened. Gate: a quarter of the 100 coins are down over 2% in 15 minutes. Buy one minute after the 5% level is hit, sell Bitcoin against it, leave at half the rebound or after 4 hours; .5% of the account a coin, 10% in all.

| | 2020-02 to 2022 | 2023 | **2024 to June 2025** |
|---|---|---|---|
| Points a year (t) | 4.0 (7.1) | 3.1 (3.1) | **1.2, error .5 (2.3), p .012; by month .025** |
| At double cost | 1.7 | 1.5 | **-.4** |
| Without the best 5 days | 3.3 | 1.5 | .3 |
| Worst day / worst fall on minute closes | -.3 / -2.4% | -.5 / -1.6% | -.2 / -1.9% |
| Same coins, random times | -2.1 | -1.6 | -1.7 |
| Bitcoin alone, same moments | -.3 | -.3 | .8 |
| Fill days / fills | 269 / 2,576 | 61 / 606 | 85 / 910 |

**Status: lead, not confirmed.** Two pass marks failed: double cost, and the margin over plain Bitcoin (+.3, error .6) proves nothing. It also has to pass the round's Holm correction, which it will not. By year: 2.2, 6.9, 2.6, 3.1, 1.9, first half of 2025 -.1.
Costs were set hard, .52% a round trip. In 170 fills checked trade by trade, the real price paid for $2,000 one second late, spread included, was 0 to .16% worse at entry and about .01% at exit. With .34% instead: 1.7 points (t 3.1).
Stresses in the final block: hedge 5 minutes late 1.6; entry 2 or 5 minutes later 1.2, 1.1; 30% of winners missed .5; no hedge 2.8; 5% cap .75.

## Causes
1. **What pays is a market-wide fall, not a contract thrown under its coin.** Orders tied to the index did no better (my first hypothesis failed). Hedged with its own index the trade earns nothing dependable (-.6, +.6, -.8): the coin itself comes back. Lone falls, often after a pump, earn little and lost 1.8 to 3.7 points in the final block. Open interest and taker share add nothing clear.
2. **The -70 to -99% fills** (LUNA) had already fallen over 40% that day. Not buying such coins removes them. FTT, outside the 100 and never used for the rule: +4% with the screen (sum of 6 fills), -84% without. The worst fill left is -42% (ANC, -.2% of the account).
3. **Selling squeezes** (the mirror) loses in every period.
4. **Speed.** In 2024-25 a large part of the rebound happens inside the minute of the fall. Resting orders get it (4.1 points, t 4.5, double cost 3.0) but 100 orders can fill together before they are cancelled: up to 48% of the account, worst day -1.7%.

## Remedy found after the final look (a clue, must be tested on new data)
Orders 8% below, so small (.1% of the account) that all 100 together are the 10% cap; nothing needs cancelling. 1.6 / 1.3 / 2.3 points in the three periods, all years positive, double cost 1.4 / 1.0 / 2.0, worst day -.2%, worst minute-level fall -2.1%. In all 86 checked fills of this depth at least $5,000 traded .1% beyond the order, two seconds or more into the minute. The 8% depth was second best in design, but I picked it after seeing the last block.

## Hedged pair (coin bought, contract sold): the audit's gap 4
- **S, stepping out in a crash** (second registered test). When the contract is 1% under its normal premium, close both legs, reopen at normal, usually within 10 minutes. No bet on direction, but the worst single event cost 8% of that pair (2021-22). After .34%: 23 (11), 6.3 (2.0) and **5.0 (2.0) points on the pair's money** in the three periods; p about .008; double cost 3.8. On a 40% reserve in 12 large coins about 2 points; Bitcoin and ether alone about .7, from 4 events. **Lead:** 17 event days in the last block, .8 without the best 5, and it is a race. With real trades of $5,000 on both legs an event day earns +.92% (.17) one second after the signal, +.57% (.20) after 20 seconds, nothing after 60. On minute bars a two-minute delay leaves -.2 points.
- **T, choosing the minute.** Waiting up to a day for a premium in the top or bottom 5% of the past week saves 5 to 6 bp a leg pair in 2021-22, 3 in 2023, **2 (open) and 3 (close) bp in 2024-25** (errors .1), half that with two minutes of delay. For 23 changes a year: .2 points on the pair's money, under .1 on the account. True and too small to matter.

## Fit with MINT
Correlation with MINT -.10 (final block 0). Adding F to MINT: 24.9 to 28.7% a year, worst fall 12.6 to 11.7%, but final block only 25.6 to 27.1%. It is not crash insurance: on the 26 days Bitcoin lost over 8% it made +1.2% in total while MINT lost 25.7%. One of 66 months idle; 10 negative. Median trading in the entry minute $2.4 million, lowest twentieth $230,000: 1% of that suggests accounts up to about $500,000.
It does not bring a fall below 1%: open positions fall 2% before they recover, at 10% exposure.

## Controls and faults
Planted 2% rebound found as 2.1; none planted: .1 (.08 by event). Fills unchanged when the future is scrambled. Faults: (1) the first run of the final report used only about the first six months, because the build was still running; it showed .74 points. Rerun on all 18 with nothing changed. (2) FROZEN.md says about 280 cells; it was about 540 plus 60 on sizing. (3) A download script waited for itself; restarted. (4) One table header printed three funding rates of January 2024 before freezing; not used.
**Untested:** exchange outages beyond the two stresses, real queue position, locked margin for 100 orders, other exchanges, coins in their first month, funding on the positions (small, mostly in our favour), whether AP may trade these contracts at all.
**Files:** `out/daily.csv` (F, after costs, 2020 to June 2025), `out/final_report.txt`, `out/daily_deep_resting_found_late.csv`, `out/burst_*.csv`, `out/pair_timing_*.csv`, `out/*_check.json`. Next step: a paper test of S and of the deep resting orders, with seconds recorded.
