# Are our methods to blame? (method team, 24 December 2026)
**Short answer: partly.** Our tests could not see improvements of the size we look for, and the usual way of using a clue (resizing MINT) destroys it. But better statistics on the same history do not rescue any old idea. The pile of 215 ideas as a whole shows no profit after costs.

Points = percentage points a year at MINT's risk. Brackets = error. Everything is on used history or made-up markets, so nothing here is proof of profit.

## 1. Can our tests see a real improvement? Rarely
We planted improvements of known size into MINT's real ten-year history (500 tries each).

| True gain | Separate stream: found at p<.05 | after correcting for 226 ideas | Resizing MINT: found at p<.05 | after correcting for 226 |
|---|---:|---:|---:|---:|
| 0 | 5% | 0% | 4% | 0% |
| +0.5 | 16% | 0% | 6% | 0% |
| +1 | 35% | 2% | 13% | 0% |
| +2 | 75% | 18% | 32% | 1% |
| +4 | 100% | 83% | 78% | 10% |

- Useless ideas rarely pass, so the tests are not too lenient. They are blind.
- To see a true +1 four times in five takes about 44 years for a stream and 183 to 224 years for resizing or filtering.
- RESOLVE-153's "promising" rule finds a true +1 in 28% of streams, but only 1 to 2% of resizing ideas.

**Do corrected methods help? Compared at the same 5% false alarms, true gain +1:**

| Test | Stream | Resizing | Filter |
|---|---:|---:|---:|
| Our present test | 36% | 18% | 15% |
| Regression with controls | 33% | 11% | 12% |
| Clue itself, on all days | 37% | 22% | 24% |
| Same clue on ten other markets | 82% | 51% | 60% |
| Ten markets, half as strong elsewhere | 41% | 23% | 28% |

A cleverer formula on the same data gains almost nothing. Regression looks better at first, but only because it asks an easier question. The only large gain is **more independent markets**, and only if the clue works there too.

## 2. The formula destroys the clue
A clue with a link of .07 to the next five days is good by our standards. As its own small book it is worth +0.7. As our standard resizing rule it *loses* 1.3, is found 1% of the time and is wrongly "rejected" 17% of the time. A test of the clue itself finds it 50% of the time. Resizing needs a link of about .11 just to break even. A useless clue costs 3.5 points through resizing and 0.8 as its own book.

The real studies agree. Among 21 ideas with a significant forecast, the average strength (t) falls from 2.7 in the forecast to 1.0 in the account before costs and 0.2 after. For resizing ideas there is no link at all between forecast and profit; for streams about half survives. (Some resizing clues forecast volatility, not direction, so part of this is expected.) Rebuilding 76 ideas as separate books in RESOLVE-153 improved them by 1.1 points (0.2) on average, but they still average -0.3 before costs. **A better formula stops the loss; it does not create a profit.**

## 3. Is there hidden value in the pile? Not after costs
Confirmatory test C1, 215 ideas (worth about 35 independent ones): before costs, 25 have t above 1.645, against 13 expected from luck (range 5 to 23), **p = .040**. This will not survive correction across teams. Without the carry and cheaper-order ideas it is 19 against 12 (p = .14).

- **After costs: 14 against 13 (p = .45).** The average idea earns +0.2 before costs, pays 1.0 and loses 0.8.
- Ideas do differ by more than luck. Before costs, leaving out carry, about 18% may have a reward for risk above .3 and 6% above .5. These shares depend on the assumed curve.
- **Limit:** if 10% of ideas were truly good (reward for risk .5), this test would notice only 26% of the time; at 20%, 67%. So "many good ideas" is unlikely, "a few" cannot be excluded.
- RESOLVE-153's 157 after-cost results on other markets lean the same way: 25 clearly positive, 41 clearly negative.

## 4. Past conclusions re-judged
- **Wrongly buried:** 24 candidates by a rule written first. **None passes** after the corrected test (best TRENDFUND-BTC +1.8 (0.75), corrected p .23, and its neighbours were negative).
- **Wrongly praised:** 24 of 31 "small potential" or "promising" labels fall below an 80% chance of being positive. Seven stay, but CARRY-K1K4 (+0.27 (0.06)) is the only idea of the 215 that survives correction after costs. It is cheaper order handling, not a forecast, and goes to -0.05 at doubled costs. MI1-D1 (selling options, +2.45 (0.80)) rests on assumed option costs and earned about nothing since 2023. PLANNER-GOLD and TM-LEARN were explained earlier as simply holding more.

## 5. Is best MINT itself lucky?
All figures here are above T-bills, 2020 to June 2025. MINT's Sharpe of 1.73 becomes **1.54 (0.47)**.
- **Choice of settings:** 720 neighbouring versions are all positive, middle one 1.27. Picking the best in one half gives 1.76 there and 1.18 in the other half, no better than the middle version (1.24). So about 0.2 to 0.3 of the 1.54 is choice of settings.
- **Choice of markets matters more.** The same Bitcoin rule has a middle Sharpe of .52 on 340 other coins (Bitcoin 1.22). The gold rule has .00 on 157 other markets (gold .43): it has no general skill. If Bitcoin and gold are treated as ordinary members of those groups, MINT's 1.54 shrinks to about **0.9**. That is a deliberately harsh reading.
- **Being invested matters.** With the days shuffled, so that no trend exists, the middle version still scores .79. About half of the result came from owning two assets that rose.

Plan on a Sharpe of about 0.9 to 1.3 above T-bills, not 1.5.

## 6. What should a learner be trained on?
Planted worlds, one market, reward for risk on 20 fresh years:

| Data | Weak clue: direction | raw return | return / volatility | same, then smoothed | net profit |
|---|---:|---:|---:|---:|---:|
| 5 years | .00 | -.37 | .05 | .21 | .15 |
| 10 years | .14 | -.28 | .09 | .30 | .23 |
| 50 years | .29 | -.11 | .28 | .49 | .41 |

Best possible is about .74. Training on raw returns is worst. Forecast return divided by volatility, then trade slowly, is best; training directly on net profit is close. Even so, one market with ten years recovers under half. With no clue present, every learner loses money. The made-up clue acts in proportion to volatility, which favours the volatility-scaled learners.

## What should change
1. Judge the clue first, on all days and on at least ten markets where it was never tried. Use the MINT account only to size it.
2. Stop using full-size resizing and filters. Use a separate book at 10 to 20% of risk, or a quarter-size overlay.
3. Replace pass/fail with small, shrunken weights. With no good ideas in the pile this costs 0.06 points, against 1.5 for "p below .05". It is not always best: with few but strong ideas, "p below .05" earned 3.0 against 1.6.
4. Do not run another money test on ten years of Bitcoin and gold for anything expected to add less than 2 points. It cannot answer.

## Faults and limits
Own faults, fixed: too few redraws for the strict correction; 805 of 430,000 redraws with a zero error. RESOLVE-153's daily accounts are gone from this machine, so only its stored numbers were used. No old idea was rebuilt from raw prices. Costs before and after rest on each entry's doubled-cost figure, which 15 entries report with the wrong sign (treated as zero cost). The ten-market row is a calculation with assumed links between markets. Coins and markets are those stored here; the 157 markets may lack dead ones. Numbers: `results.json`; order of running: m1, m3a, m2, m3c, m4, m1d, m3b, m1e.
