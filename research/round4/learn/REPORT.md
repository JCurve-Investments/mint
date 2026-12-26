# What intelligence would be enough, and can learning pay? (ROUND4 learn, 25 December 2026)

> **Corrected after review (25 December 2026).** "With a fall of 1, even a perfect 5-day forecast is not enough" (answer 2) holds only for the simple rule used here. A perfect forecast renewed every six hours would be enough. What stands: no accuracy ever measured here comes close.
Simulated on past prices, never traded; nothing after 30 June 2025. Points = percent of the account a year; errors in brackets (91-day blocks). Earlier rounds registered 218 tests, about 616 on real markets. MINT is planned here at 12% a year with a typical worst fall of 21 in 5.5 years.

## Answer
1. **Direction is worth most, and nobody here has enough of it.** MINT needs a 5-day Bitcoin forecast that is right 52.7% of the time (link .12) for +5 points. The best link on unused markets is .024 (.009), and on Bitcoin nothing above zero has been shown.
2. **The goals ask for far more.** 30% a year at today's fall needs a link of .22; with a fall of 10, .37; with 5, .55. With a fall of 1, even a perfect 5-day forecast is not enough; a daily one needs .58.
3. **Better beats earlier, unless the news is over within hours.** One day late on a 5-day clue costs as much as a fifth of its accuracy.
4. **None of the learners is usable.** Three of four tests failed. The fourth passed its written mark, but one signal in one half of the coins made the result, and it fails on real contracts.
5. **Root cause: too few independent bets.** 195 coins count like 5 bets, 117 other markets like 6.
6. Two things can be learned now: trading costs, and the death of an income whose cause can be read directly.

## 1. The map (kind: arithmetic by simulation)
Truth was mixed with noise and used by a user who knows how good the clue is. Gains are over MINT at the same typical fall. Link = correlation with the outcome; AUC .5 = chance.

| Kind | Needed for +1 / +2 / +5 | +5 as AUC, hit rate | 30% at own fall / 10 / 5 | Years to prove +5 | Perfect, same swing | Best measured on unused markets |
|---|---|---|---|---|---|---|
| Next day, Bitcoin | .02* / .06 / .08 | .53, 51.7% | .13 / .19 / .28 | 26 | +128 | about 0 |
| Next 5 days | .06 / .08 / .12 | .55, 52.7% | .22 / .37 / .55 | 50 | +63 | 0 on Bitcoin; .024 (.009) on 79 funds and futures, .009 (.012) on coins |
| Next 20 days | .09 / .13 / .22 | .60, 54.9% | .41 / .65 / .92 | 38 | +34 | .025 on 381 markets, with hindsight |
| Gold, 7 days, fund cost / futures cost | .43 / .48 / .59; .13 / .17 / .28 | .77; .63 | .91; .61 | 7; 9 | +11; +16 | not above 0 |
| Will the trend last | .12 / .16 / .25 | .61, 55.7% | .50 / .77 / never | 31 | +24 | not above 0 |
| Which new trends fail | .16 / .19 / .27 | .62 | .52 / never / never | 20 | +14 | AUC .527, no gain |
| Volatility | perfect sight gives -2 to -4 | | never | | below 0 | link .4 to .8, worth 0 to .6 |
| Trading cost | free trading +2.5; half cost +1.1 | | never | weeks of fills | +2.5 | patient orders +.1 |

*Not reliable: the curve is flat there. With a fall of 1, a next-day link of .58 is needed; the others never reach it. Keeping 12% with a fall of 10 needs a 5-day link of .17, with 5 .31, with 1 .74.

- **A warning of falls has the greatest value per correct call.** Bitcoin fell 10% within five days about 13 times a year. Catching a quarter of these with 6 false alarms a year (35% right) gives +4.1; half, with 24 false alarms (21% right), +5.8. For a 20% fall, a quarter caught with 6 false alarms gives +2.6. But today's best alarm, MINT's own volatility, is right on 40% of its days (17% caught) and gains only .3, because wild days also hold the big rises. It must tell falls from rises, which is direction again.
- **Early or late.** For +5 the link needed is .11 on time, .12 at 6 hours late, .14 at 1 day, .19 at 2, .30 at 3. If news enters the price with a half-life of 6 hours, a day's delay needs 16 times the accuracy. Earlier rounds found headlines arriving after most of the move, and releases priced in seconds. MINT's own orders filled 1 hour earlier would add 1.0, 6 hours earlier 8.3: that is foresight, not speed. MINT 6 hours or a day late loses about 0, three days 2.0.
- **False confidence is dear.** Three times too sure turns +.7 into -1.6 at link .05. Believing .1 when the truth is 0 costs 4.2. A user who skips every trend "more likely to fail" loses 12, because most trends fail and few pay.
- **Death of an income.** At a chance of 5% a year, knowing at once is worth .2 if the dead income then earns nothing, 1.8 if it keeps losing (Sharpe -.5); a year late .15 and 1.5. One false year out per decade costs about .7.
- **Made-up Bitcoins,** with and without trends, need links for +5 that lie within about a third of these.
- **Published work.** Returns of 97 published share anomalies were 26% lower out of sample and 58% lower after publication (McLean and Pontiff 2016). Industries up 100% in two years crashed in 54% of cases, against 19% after 50% (Greenwood, Shleifer and You, working paper). Both come from search extracts: the papers' sites were refused here. I quote no published link, because I could not check one.

**Conclusion.** Most value per unit of accuracy: direction over one to five days. Data in hand can't support it. The only kind they support is cost, worth tenths.

## 2. Learning where decisions are many
Settings were chosen on half the markets, then one look at the other half. Points at a 10% swing.

| Question | Learner less frozen twin | Holm p | Other comparisons | Word |
|---|---|---|---|---|
| Q1 Pulled estimates as weights: 228 coins, 79 others | **-1.2 (.8)**; coins -1.6 (1.4), others -.9 (.5); 130 shares +.2 (.3) | 1 | wrong markets' beliefs did better than its own (coins +.3, others -.1) | no |
| Q2 Memory per coin for deep falls, 5,258 fills | **+.1 (.5)** | 1 | less volume weights -.5 (1.0) | no |
| Q3 Fixed-share weights with cash, ten signals | **+23 (3.7)** | <.001 | less cash +6.5 (2.9): coins +14.4 (5.1), others -1.4 (2.7), shares -.5 (2.6) | passes its mark, fails the attacks |
| Q5 Trade only when calibrated confidence is high | **-.1 (.1)** | 1 | model from the other family: coins -24 (13), others +1.5 (3.2) | no |

- **Q3 is not a success of learning.** The frozen mix pays for daily reversal that never covers its costs, so standing still already wins. The coin gain comes from one signal, buying little-traded coins and selling heavily traded ones. The other half of the coins, same years: -2.5 (4.6) against cash. All coins on real contracts with funding: **+1.9 (5.4)**. Without that signal: -8.9 (5.3). Coin betting and Thompson sampling behave alike.
- **Q5.** A 90% calibrated range never excluded zero, not once. An honest machine would never trade on these signals.
- **Q4 Causes (description).** When funding on 156 occasions fell below T-bills for half a year, the funding rate itself caught 96%, typically 2 months after the start; the pair's returns caught 54%, chance 52%. Lead 2.7 (.4) months, at alarms on a tenth of living days. The death is defined by funding, which favours the cause; defined by returns the lead is 2.4 (.4). Leaving by the rate added 1.9 (1.4) on the pair's money: cannot tell. In worlds, a cause that explains 60% notices death in 2 months, against 21 for returns of Sharpe 1. For trend incomes no cause worked: speculators' crowding on 26 futures has link .02 (.04), funding, volume and trend share on coins nothing.

**The limit as a formula.** Years to prove a skill = 6.2 / (bets a year x link squared). A learned income apart from MINT needs a Sharpe of .32 for +1 and .78 for +5. So bets a year x link squared must reach .10 or .61:

| Link per bet | Independent bets a year for +1 / +5 |
|---|---|
| .02 | 260 / 1,525 |
| .05 | 41 / 244 |
| .10 | 10 / 61 |

MINT's Bitcoin half makes 13 trades a year. Proof would still take 60 and 10 years. Choosing among rules is harder: lasting Sharpe differences of .3 that halve in a year need about 20 independent rules for +1 and 118 for +5, before costs. Measured differences between markets are about .35 over neighbouring half-years and fade within one to two years. The formula matches simulation (link .998). **Learning would pay with several hundred unlinked bets a year at a link of .05 after costs. MINT's Bitcoin half has 13.** Event bids and crash orders have the counts, but their fills fall together or are capped in dollars.

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | Small links already pay | Map, first run | +2.3 at link .02 | a wider band and simply holding more were paid as information | take both off | nothing below about .05 |
| 2 | Earlier is worth more | Overlapping clues, late | delay cost nothing | such a stream can't be late | separate 5-day windows | table above |
| 3 | Pooling shows the better markets | Q1 | -1.2 (.8) | remembers for ever, but differences fade in a year | remember a year, take the best third | -1.3 to +.3 on six sets; stopped, 174 fresh shares left closed |
| 4 | Learners with guarantees beat a fixed mix | Q3 | +23 (3.7) | rival pays useless costs; one signal | other half, contracts, funding | +1.9 (5.4) |
| 5 | Causes speak earlier | Q4, first judge | open interest "won" | an alarm that always rings counted as early | alarms on at most a tenth of living days | funding 2.7 (.4) months earlier |

## Limits
- "Same typical fall" adds borrowing when a clue is good, so large gains are theory. Trading at any size is assumed. The map rests on one Bitcoin history; the level of 12% is an assumption.
- Q1 could see about 1.5 points, Q3 about 7 to 10. Q2 is a daily stand-in for the crash orders. Coins were judged on 3.5 to 7 years; most other names are survivors. Spot shorts in Q3 are not tradable as computed.
- The shuffled-days control for Q1 broke the listing dates and is not used. The attacks on Q3 and cycle 3 came after the look.
- **Untested:** fill rates per coin (no fills exist), depth and fees as causes (no history), exact published links. Later prices changed, earlier decisions did not move; my engine equals the bench exactly. One author, no rebuild.

**Recommendation:** close learning on prices for MINT. Record real fills; read the cause (rate on the screen) for funding incomes; spend research only on information that separates falls from rises, or on many unlinked bets.
