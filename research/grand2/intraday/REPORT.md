# Intraday market-neutral income in crypto contracts (part B1). Answer: no
**Question.** Do 5-minute to 8-hour price differences between the 100 most traded Binance USDT contracts pay after real fees and spreads? 65 months, 371 contracts including dead ones, universe set by the previous month's volume.

## Registered test
Rule frozen in FROZEN.md (commit dd726a268), one look at January 2024 to June 2025. After entry fees (2 bp, resting orders): **-11.5% a year (standard error 8.8), Sharpe -1.2, worst fall 26.7%, one-sided p .90. Status: no.** 2024: -10%, first half of 2025: -14%. All pass marks failed.

| Same rule, % a year on capital (Sharpe) | 2021 | 2022 | 2023 | 2024 to June 2025 |
|---|---|---|---|---|
| Resting orders, 2 bp fee | 128 (9.5) | 51 (6.1) | 24 (3.6) | -11.5 (-1.2) |
| Double cost | 115 (8.5) | 34 (4.1) | 2 (.3) | -32 (-3.2) |
| Taking, 5 bp + half spread | 124 (9.1) | 36 (4.3) | -3 (-.4) | -28 (-2.8) |
| Maker fee 0, not available to a small account | 137 (10.1) | 62 (7.3) | 39 (5.8) | 2 (.2) |
| Skill-free copy | -31 | -14 | -13 | -27 (-3.6) |
| Cost per side at which taking breaks even, bp | 33.8 | 12.9 | 6.5 | 2.6 in 2024, .2 in 2025 |

Capital basis: target 1 dollar of positions per dollar, .65 held on average. The early columns are design and choice years: they flatter the rule. In the final block MINT made 23.9% a year (Sharpe 1.54) and 60% MINT + T-bills 16.1% (1.73); adding a fifth of this rule to MINT lowers it to 21.6% (1.37).

## Information against cost
A round trip costs about 11 to 12 bp taking, 4 bp plus being picked off when resting. Gross bp per unit held, best tenth against worst tenth, entry one bar late:

| Signal | hold | 2020-22 | 2023 | 2024-25 |
|---|---|---|---|---|
| Reversal of the last hour | 30 min | 1.8 | 1.0 | .3 |
| | 8 h | 2.2 | 1.0 | 1.0 |
| Catch-up with similar contracts | 30 min | 1.8 | 1.1 | .4 |
| Taker flow (15 min, sign: reverses) | 30 min | 1.0 | .6 | .1 |
| Lagged response to Bitcoin | 30 min | .4 | .3 | .2 |
| Same time of day, 20 days | 30 min | .3 | .2 | .1 |
| Premium over index, last 8 h | 30 min | 1.3 | .7 | 0 |
| | 8 h | 16.5 | 6.5 | -1.9 |
| All 32 signals combined, slopes learnt on the past year | 8 h | 22.6 / 22.6 / 10.1 by year | 6.9 (2.2) | 3.9 (1.4), then -.2 (2.2) |

Decay: reversal of the last 5 minutes held for 30 minutes drops from 3.2 to 1.6 bp with one bar of delay (bounce and speed). All cells, delays 0, 1, 2, 6 bars, errors and size groups: `out/map.csv.gz`. Short reversals are strongest right after the full hour (at most 8.3 bp in 2021, under 3 now), still below cost: `out/clock_phase.csv`.
**Resting orders on fast signals** at half a spread from the last price fill 90% or more of the time but are picked off: 1 to 3 bp of loss at once, still -.3 to -2.5 bp after four hours in 2024-25, before any fee.
**Around the funding stamp** a position long low-premium and short high-premium contracts loses 2 to 4 bp of price in the first five minutes and collects 2 to 6 bp of funding. Net: under 1 bp in each year since 2021, about -1 in 2024-25.

## Causes and remedies tried
1. *Fast signals:* true but tiny (1 to 3 bp). Remedies (bands, extremes only, resting orders, combination) cannot bridge a gap of 4 to 10 times. This is a limit of information, not of sample: errors at 30 minutes are .1 to .3 bp.
2. *Premium:* slow enough to pay for itself until June 2023. From 2020 to June 2023 the next day returned 2.6 to 5.8 bp per bp of premium, then 1.2, and from 2024 the sign flips from half year to half year. Premiums stayed about as spread out as in 2022 (3 to 4 bp), so the prize was not smaller, it stopped being paid. Crowding is the likely reason; I cannot prove it from this data.
3. Three rounds: resting orders (rescued 2023), slopes relearnt monthly (best in 2023), diagnosis. The second half of 2023 already lost 3%; this was written down before the final look. A pause rule (trade only after three good months) would have lost 3.5% in the final block.

## Other facts about the rule
By size group in the final block: -3.2, -6.9, -.5, -.8 points (largest to smallest contracts). Correlation with Bitcoin .18, with MINT .08. Dropping the best 5 days: -16%; the best 3 contracts: -16%. Square-root impact would add 2, 6 and 18 points of cost a year for $10k, $100k and $1m at the final block's turnover of 1.9 times capital a day. This impact figure is a formula, not measured against order-book depth as planned.

## Controls and faults
Planted 3 bp found as 2.9; planted effect through the portfolio engine found at 61.4 against 61.6 expected; shuffled signals: 4% of cells beyond 2 errors; 94 signals unchanged when the future is scrambled. Cash ledgers in units, read straight from the panel, match both engines within .02 points a month.
Faults fixed: (1) the first engine kept positions at constant dollars for free between trades; caught by a second bookkeeping, corrected before the choice, small effect. (2) The resting-order engine did not mark down a position when price ran through its limit; found after the final look, fixed, all figures rerun with the rule unchanged (final result -11.50% before, -11.48% after). (3) The map samples one bar in three, so one clock phase; checked on all phases afterwards. (4) FROZEN.md says about 260 variants; the count is nearer 340.
Limits: spreads come from a model fitted on 44 quiet contract-days of 2023 and extended to other years; no order queue; funding missing for three contracts in parts of 2021-22; one exchange; nothing under 5 minutes; contracts outside the top 100 untested.

## For the learning team
`/home/user/w/data/r2/intraday/README.txt` documents the panel (5m close, volume, taker-buy share, premium, universe rank), the hourly table of 32 signals, funding and costs. Any learner must find about 12 bp per round trip where the linear mix finds 0 to 4. Daily after-cost series: `out/daily_frozen_rule_net.csv`.
