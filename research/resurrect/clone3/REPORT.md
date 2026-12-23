# clone3: Shadow Clone V3 (23 Dec 2026)
**A clone that learns honestly in the simulator now exists and passed its exam on foreign worlds. On MINT's real clues it found nothing strong enough and placed no bets. The map shows why: MINT has too few independent markets for clues this weak.** Simulations show that a method can learn; they never prove a real edge. Paper only, no data from July 2025 on. Rules, 3 amendments: PREREG.md.
## Worlds against reality (out/realism.csv; 18 facts x Bitcoin, gold, 19 futures; fitted before 2021)
| Generator | Inside its 5-95% range before 2021 | Unseen 2021 to June 2025 | Wrong |
|---|---|---|---|
| Real blocks | 43 of 54 | 37 | long memory of volatility, gold's drift |
| Regimes | 44 | 33 | memory of volatility; too short under water |
| Random volatility | 46 | 35 | futures tails |
| Trend followers and value buyers | 39 | 29 | futures too calm and too trending; last week's move predicts (.06) |

Bitcoin became milder after 2020 (volatility .61 against .78, Sharpe .48 against 1.05); every generator is too wild for it.
## Exam: 1,000 unseen worlds from the other two generators (points a year above the trend rule at equal risk)
| Clone | Gain (error) | Useful clues found | Useless used | Strength: correlation, share of true size | Dying clue noticed (median) | No clue / too weak | Winners kept |
|---|---|---|---|---|---|---|---|
| **Bayes, frozen** | +1.34 (.08) | 41% | 3.4% | .71, 36% | 45 weeks, never 4% | -.15 / -.12 | 96% |
| Forgetting | +1.41 (.08) | 49% | 5.6% | .69, 45% | 27 weeks, never 1% | -.15 / -.18 | 97% |
| False-discovery screen | +1.30 (.08) | 46% | 5.1% | .73, 74% | 50 weeks, never 4% | -.22 / -.18 | 94% |
| Naive (t above 2) | +.83 (.08) | 57% | 10.7% | .48, 47% | never 52% | -.76 / -.67 | 93% |

Ridge +.92, slow online +.91 (uses 38% of useless clues), trees +.36, risk-only -.07 (flags 99.8% of risk clues, but sizing by them earns nothing), random -3.9. Risk clue mistaken for direction: Bayes 2%, naive 8%. Bayes beats naive by .51 (.03). Roles swapped: +1.21 (.07). No loss between development (+1.34) and foreign exam: these clones did not learn their generator. Gains exist because useful clues were planted.
## The map (out/MAP.csv): chance that Bayes finds one lasting clue among 15 / points a year with the trend rule
| Strength | 1 market, 10 y | 5 markets, 3 y | 5, 10 y | 20 markets, 1 y | 20, 3 y | 20, 10 y |
|---|---|---|---|---|---|---|
| .02 | 0% / 0 | 3% / -.3 | 2% / -.1 | 7% / -.4 | 11% / -.2 | 11% / -.1 |
| .03 | 0% / 0 | 4% / -.2 | 8% / -.1 | 7% / -.3 | 16% / 0 | 36% / +.2 |
| .05 | 0% / 0 | 10% / -.1 | 25% / 0 | 18% / +.4 | 56% / +1.4 | 89% / +2.0 |
| .10 | 7% / +.1 | 45% / +1.2 | 86% / +2.3 | 72% / +6.4 | 98% / +8.1 | 100% / +8.8 |
| .20 | 47% / +1.8 | 95% / +7.9 | 100% / +8.9 | 100% / +20 | 100% / +21 | 100% / +21 |

False alarm (any useless clue in use): 0-2% on 1 market, 3-19% on 5, 2-27% on 20; naive 34-55%. A test told which clue is real finds .05 on one market in 26% of cases after 10 years, .10 in 63%. **Rule of thumb: strength x root(52 x years x independent markets) must be about 4.** Weekly decisions; errors of points .01-.3.
## Real data (4 p-values, used history, exploratory)
21 markets +.004 points, p .18; 22 new markets, gold, Bitcoin: no bet at all. Holm .71, 1, 1, 1. Naive: -.07 (.04). Best links 2013-25: speculators .018 (.009), yields .021 (.023), VIX .017 (.021), Bitcoin's value ratio .046 (.050).
**Clues common to all markets count as few markets:** by their errors VIX and yields give about 3 independent markets out of 21, dollar and oil 7-8, speculators 19.
Clue hidden in real prices (200 draws), found after 10 years: 21 markets .02 10%, .03 34%, .05 92%, .10 100%; gold and Bitcoin .05 6%, .10 32%, .20 89%; Bitcoin alone .10 7%, .20 46%.
Gates: A no, B no, C no. Class: **inconclusive below about .03** for market-specific clues, and for all Bitcoin-only, gold-only and common clues; a lasting market-specific link of .05 or more is unlikely.
## Best system by era, 2015 to June 2025 (out/eras.csv; return and error in points a year, Sharpe, deepest daily fall inside the era)
| Bull | Bear | Sideways | Crash, recovery | Tightening | Easing | High inflation | Together | Apart |
|---|---|---|---|---|---|---|---|---|
| 33 (8), 2.0, 12% | 3 (5), .4, 10% | 28 (11), 2.2, 6% | 20 (6), 1.9, 13% | 26 (7), 1.8, 16% | 23 (9), 1.7, 8% | 3 (8), .3, 11% | 41 (10), 2.6, 9% | 14 (10), 1.2, 10% |

All: 25 (5), 1.8, 16%. The weak eras are Bitcoin's bear markets and April 2021 to May 2023, which overlap. The system was built on this history. Separate days are joined in the "inside" falls.
## Limits
Bayes was tuned for five markets and is too cautious for one. Clues have one sign in all markets. Hidden clues were market-specific. In the first map echo clues were real information in one generator (amendment 2); the exam still contains them. New markets lack speculator data. Seeds 3000000-3600000, 3900001, 3990000s.
