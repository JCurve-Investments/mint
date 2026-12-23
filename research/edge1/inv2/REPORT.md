# EDGE-1 investigation 2: big winners against big losers (23 Dec 2026)
**Nothing passed. No clue known at entry told future big winners from future big losers.** Data end 30 June 2025. Rules: PREREG.md (one amendment). Numbers: out/. Not yet independently reviewed.
| Test | Sample | p | Effect after costs (error) | Big-winner profit kept (1 = fair share) | Verdict and cause |
|---|---|---|---|---|---|
| W1 funds, futures: winner against loser | 1,448 of 7,237 trades, 2015 on, unseen markets | .65 | AUC .491 (.027) | - | fails: practice weights came from a few liquidity episodes |
| W2 money, same trades | 7,237 | .84 | reward per risk -.08 (.08) | .99 | fails |
| W3 coins: winner against loser | 808 of 4,039, 2022 on | .39 | AUC .516 (.055) | - | fails: only 14 independent quarters |
| W4 money, same trades | 4,039 | .26 | +.15 (.28) | 1.07 | fails; the average trade still loses |
| W5 Bitcoin book | 94 trades, 2019 on | .56 | -0.9 points a year (5.9) | 1.37, from one trade (March 2019) | fails |
| W6 gold 50/200-day book | 12 trades, 2008 on | .21 | +0.15 points a year (0.20) | 1.18 | fails: too few cases |
| L1 early ownership on 17 new futures (no verdict) | 5,285 long, 5,282 short | - | AUC .451 (.017), .506 (.023) | .95, .97 | lead refuted |
## By third of the score, funds and futures 2015 on (low / middle / high)
Chance of a top-tenth result 10.9 / 9.5 / 9.9%; bottom-tenth 10.1 / 10.1 / 9.9%; upside .20 / .19 / .19, downside .19 / .21 / .20 usual sizes; lasting over 30 days 19 / 17 / 17%; net +.009 / -.018 / -.012. Skipping the lowest third gives up 19% of big-winner profit for 18% fewer trades, the same as chance.
## Diagnosis of the matched events
| Correlation of endings (error) | 5 days | 10 | 21 | 63 |
|---|---|---|---|---|
| As before (55% of pairs mixed groups) | .013 (.007) | .004 (.008) | -.007 (.009) | -.004 (.007) |
| Same group | .003 (.008) | -.002 (.008) | -.010 (.008) | -.004 (.007) |
| Same group, eight more clues | .011 (.010) | .004 (.011) | -.012 (.012) | -.012 (.009) |
| Same group, SAME DAY | .70 | .69 | .69 | .65 |
Repairing the groups, the horizon and adding eight clues changed nothing visible. Lookalikes at different times end independently; two markets on the same day end alike, which fits later shared moves deciding the ending. Size is slightly alike (.03). The highest link these clues could give at 10 days is about .10 (95% bound, same group; .15 with more clues), assuming lookalikes are truly close. That does NOT rule out the small links (.05-.10) that would already pay: a link of .07 makes endings only .005 alike, less than one error.
## What survived scrutiny, and what did not
- Price-only model on the same trades: AUC .551 (.022), but it keeps only 87% of big-winner profit and gains -.03 (.14). It ranks losers better while cutting winners: the old trap again.
- Early ownership had the expected sign in practice and exam (link +.02), then failed on new futures.
- Clue signs flip in time: Fed liquidity .405 before 2015, .538 after; computing power .363 before 2022, .554 after.
- A planted true link of .05 was found in 4 of 5 funds runs; on coins even .10 was found in only 3 of 5. The coin result is weak evidence of absence.
## Faults and disclosures
- Tries: 6 exam p-values; 12 single clues; 31 robustness rows; 6 lead tables; 6 ceiling runs on trades; 12 matching runs. Two further p-values were printed for the price-only model (.0095, .54) and are not exams.
- Market-wide clues moved outside their practice range: 57% of fund trades fell in the top third, 84% of coin trades in the bottom third. Costs of futures rolls are not included.
- Network data and Fed figures are the current or June 2025 vintage, not first prints. Own network data exists for 30% of coin trades. Carry is missing for grains, softs and cattle: eia.gov was refused.
- The funds pool overlaps earlier studies; "unseen" means unseen by the model.
