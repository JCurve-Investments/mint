# Independent review A, 26 December 2026
Own code: `mysim.py` (6-hour ledger and books), `past1.py`, `op.py`, `attack.py` (real past), `synth.py` (made-up markets). Nothing imported from base.py or eng.py. Prices cut at 30 June 2025. Paper only; the past is used up and proves nothing. Points a year; errors in brackets.

| Claim | Mine | Theirs | Verdict |
|---|---|---|---|
| Version 6, 2020 to 26 June 2025, funding 3%: return / worst fall at closes | 27.3 / 9.6 | 27.4 / 9.6 | confirmed |
| Version 2, same | 26.4 / 11.9 | 26.6 / 11.9 | confirmed |
| E1 adds no signal | costs off: -.4 (1.1) past; -.10 to -.28 (.03) in 6 made-up markets | 0 | confirmed; the signal is if anything slightly worse |
| E1 worth about +.1 at equal swing | cost saved .29; net past -.2 (1.1), since 2015 -.2 (.7); made-up -.07 to +.13 (.03), mean +.05 | +.1; past -.3 (1.1) | corrected: 0 to +.1; past sign is minus and tells nothing |
| OP +.1 to +.15 | past, 3% flat: +.07 (.06); past, real funding: +.12 (.07), but only +.015 of it is funding saved, the rest is rebalancing chance. Made-up: +.06 to +.18 | 3% flat +.09 (.03); **real funding -.01 (.02)**; hidden bank +.15 | corrected: true only if funding is often under T-bills. About 0 at real 2020-25 funding |
| N2 gains in made-up markets | -.31 to +.11 (.05) in 6 markets, mean -.11; recovery market -.06; worst fall .9 to 2.0 points deeper in all six | +.44 hidden, +.6 development | **refuted as a general statement**: it depends on how the market is made |
| N2 loses about 1 on the past | -1.0 (1.6); since 2015 -1.1 (1.0) | -.8 (1.6); -1.0 (1.0) | confirmed |
| N2 cannot be told | same | same | confirmed; keep the 200-day rule |

## My made-up markets
Random-length blocks of real days since 2016, sign of a block flipped at random, plus up / flat / down spells; six kinds, 1,500 histories each, 3 counted years. 30-day trend Sharpe .2 to 1.7 (real 1.4 to 1.5). Funding fitted to real 2020-25 funding.
**My own error, corrected after seeing results:** the first version removed each block's own mean, which plants reversals (Sharpe -1.9 with no edge). There E1 gave +.1 to +.6 and N2 -.8 to +.8. Spell strength was raised by 40% in the same step. Old output: `synth_v1_bridge.csv.gz`, not used.

## Faults
Serious: none found. No look-ahead, no double-counted funding, equal-swing arithmetic right.
Medium
1. **OP is presented on assumed funding.** Under the real rate past.csv shows no gain. Quote that beside +.1 to +.15.
2. **Crash income is an assumption, not a measurement.** Its level since 2020 is set to T-bills + 5% a year on the crash dollars. It gives version 6 about .7 points, and version 2 has none: about half of the 1.4 to 1.6 gap between them. Without it the gap is .8, under one error (1.5).
3. **The brake's state in January 2020 comes from 2015-19.** All four Bitcoin books were 19 to 22% down that day, so they start at half size. Started fresh: 29.0 / 9.6. It understates the return and shows the figure depends on the start date.
4. **The corrected brake is unproven:** against the old one +.1 (.5) since 2020, -.7 (.5) since 2015. No brake at all is +1.5 (1.1) and +.8 (1.0) better on the past.
Small
5. Reserve and crash income are zero before 2020, not even T-bills. "Since 2015" figures for CORE are too low by about .1 a year from the reserve. This goes against CORE, it does not flatter it.
6. In OP the reopening half does nothing on the past and almost nothing in the hidden bank (.02 closings a history). OP is in effect the coin rule.
7. Orders fill at the price that gave the signal. Harmless: all Bitcoin orders 6 hours late gives 27.2 / 9.6.
8. The E1 width .5 is not special: .25 to 1.5 gives -.5 to +.1 since 2020 and -.3 to +1.1 since 2015.

## Not checked
CORE (version 3) was read, not rebuilt: the reserve's +.5 and New York fills rest on their files. Versions 1, 4 and 5 beyond the brake comparison; evolution, the 419 markets, ten coins, Level 2 combinations, Level 3 futures; the source of the crash record; falls inside the day. My squeeze closing is coarse and never fired, so the reopening rule was not tested. I did not run base.py or its tests. I read their results before building, so I was independent in code, not blind.
