# Architecture team: can better decisions replace better prediction? (24 Dec 2026)
**Answer: not with today's information.** None of the three registered tests passed. No design beats MINT in a way that other markets support. The real limit is the number of different things MINT bets on.

"Points" are percentage points a year at MINT's risk, after costs. The error is in brackets. MINT's own history is used history. The rebuilt MINT matches the original (25.1% against 25.7% a year since 2020, link .997).

## Registered tests: old design against new, on 372 other markets (1928 to June 2025)
| Test | Difference in Sharpe | p | About, for MINT | On MINT itself |
|---|---|---|---|---|
| C1 Size in proportion to trend strength, not on/off | -.013 (.021) | .73 | -0.3 (range -1.0 to +0.4) | -5.0 (2.4) |
| C2 Stay out when the trend is weak | -.015 (.015) | .84 | -0.3 (-0.8 to +0.2) | -1.2 (1.7) |
| C3 Put all risk in the strongest third of trends | -.071 (.054) | .91 | -1.0 (-2.2 to +0.3) | needs many markets |

- Doubled costs give the same answer. No neighbouring setting is significantly positive. Staying out more (thresholds 1 and 1.5) is significantly worse.
- Averaged over the panel, a gain of half a point is ruled out. For coins alone it is not: C1 is +.02 (.08) there.
- **Controls.** With no trends planted, false alarms were 0 to 1%, so the tests are slightly strict. With strong planted trends they were found 50%, 27% and 83% of the time. Weak ones were almost never found.
- **The control shows the ceiling.** Even when strong trends are planted, C1 adds only .05 Sharpe, under one point for MINT.

## What earns MINT's money (one part switched off at a time, July 2015 to June 2025)
| Part removed | Points | Part removed | Points |
|---|---|---|---|
| Bitcoin trend signal | -5.4 (2.8) | Four decision times | -0.5 |
| Gold trend signal | **+0.3 (1.0)** | T-bills on idle money | -0.35 (.08) |
| Volatility sizing | -2.1 (1.6); since 2020 +0.9 | No-trade band | -0.3 (.5) |
| Gold half | -2.7 (1.4) | Brake | -0.2 (1.0) |
| Funding pair | -0.6 (.1) | Cap of .85 raised to 1 | **+0.6 (.4)** |

- MINT is one Bitcoin trend decision, plus gold as a spreader of risk. Holding gold all the time does as well as gold's signal. The brake cuts the worst fall (22% without it, 16% with it) but adds no income.
- **The cap is the only positive change** (+0.7 (.3) on Bitcoin alone, similar at doubled costs). It is not a lead: a cap of .7 loses 1.2, the same change is worth .000 (.003) Sharpe on the other markets, and it uses the money that backs the funding pair.

## The other designs
- **Several speeds (B).** The vote is a repeat: -2.5 (2.2) on MINT, +.017 (.014) on the panel. Proportional sizing over several speeds: -5.6 (2.6).
- **Events or a clock (C).** Looking every 2 days costs 0.7 (.8), every 5 days 4.2 (1.9). Acting only when the signal flips costs 1.2 (1.1), and it is also worse on the panel (-.041 (.013)). Earlier work found hourly checks cost 6.1 (2.9). Once a day is about right.
- **Splitting the money (E).** Inverse volatility (repeat) -2.3 (2.4), equal risk -2.1 (2.1), shrunken mean-variance -1.7 (1.6), performance gate 0.0 (.8). On 200 other pairs, equal risk is slightly better (+.018 Sharpe) and the gate slightly worse (-.028).
- **Using idle risk budget (H).** -0.9 (.9) on MINT, -.031 Sharpe on the pairs. One half being out does not make the other half a better bet.
- **Resetting the halves.** Monthly or quarterly is no different from daily (-0.2, -0.4). Never resetting costs 3.8 (1.4), because Bitcoin takes over.
- **Separate engines (A).** A 67-market trend engine at 20% of risk: -0.2 (1.2). Index dips (near-repeat): +0.5 (1.0). Everything at equal risk: -4 to -6 (3.6 to 3.8).
- **Expected-return model (F).** -.26 (.10) Sharpe against on/off. It links to the next 20 days in bonds and currencies (.07) and points the wrong way in coins (-.08). Costs explain the currency loss, not the others. Seeing a link of .05 needs about 2,500 independent bets, or 154 years at MINT's 16 a year.
- **Honest yearly pick** among 37 designs using earlier years only: -1.2 (.9) since 2018. The best in hindsight shows +1.5. That gap is selection luck.

## Abstention (G): what skipping MINT's Bitcoin trades is worth (88 trades)
| Clue's link with the trade result | Skip 10% | Skip 30% | Skip 50% |
|---|---|---|---|
| 0 (useless) | -1.1 | -3.6 | -6.2 |
| .1 | -0.4 | -1.9 | -3.8 |
| .2 | +0.1 | -0.5 | -1.8 |
| .3 | +0.7 | +0.7 | -0.2 |
| .5 | +1.7 | +3.0 | +2.9 |

A clue must reach a link of about .2 to break even. The clues measured so far are at .00 to .07.

## Made-up worlds
The best design depends on the world. With strong trends, several speeds in proportion earn +2.9 and an equal-risk split +2.2. With real Bitcoin and gold blocks they lose 1.8 and 4.2. With no trends all are within about 1 point of zero, and simply holding wins when there is only drift. No design wins everywhere. What did help in every world with something to earn was more **independent** markets: Sharpe .36 with one, 1.6 with 24.

## The ceiling (skill x square root of independent bets)
- Real markets are not independent. The 67 markets since 2000 count as about **8 separate bets**. Their equal-risk trend Sharpe is .72, and endless more markets like them would only reach .76. Since 2015 it was .20.
- Added to MINT, .72 is worth about +2.0 points if MINT's Sharpe is 1.7, or +3.2 if its lasting Sharpe is nearer 1. At the .20 seen since 2015 it is worth +0.2.
- **+5 points** needs extra income with Sharpe 1.16, unrelated to MINT: 34 independent bets at Sharpe .2, or 5 at .5. **+10 points** needs 1.71: 73 bets at .2, or 12 at .5. More trend markets cannot supply that. It takes different kinds of income.

## Which prediction problems can decisions replace?
- **Yes, and MINT already does:** how much to hold (volatility), when trading is worth its cost (band), limiting falls (brake, reset), and spreading risk over gold and time of day.
- **No:** which trades will win, when to stay out, which market is best now, and which half deserves the money. Each needs a forecast. Without one, the clever decision only adds cost or drops winners.

## Faults and limits
- **Own faults, all fixed:** a units error (16 times too large, before any real result); bond costs too high for short bonds (before any real result); an "act on events only" setting that could never buy (after the panel results; C1 to C3 not affected).
- Free futures from the 1980s do not exist for us. Treasury yields, Fed exchange rates, spot oil and share indexes stand in. Futures rolls are unadjusted, currencies leave out interest, and shares get a flat 3% dividend.
- "New" means new for this question. Many of these prices were used for other questions before.
- The errors for the 200 pairs are too small, because pairs share markets. The made-up markets are independent of each other, unlike real ones.
- Not done: options, hourly events and the news side of event-driven trading; a planted clue inside the panel worlds (the abstention table covers it).
