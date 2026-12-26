# Is MINT learning the wrong thing?

**Short answer.** Probably not mainly. Six different learning targets give nearly the same book, and letting the learner adapt adds nothing. The best supported cause is **weak information**: past prices say very little about the next month, too little for any learner here to use reliably. None of the three confirmatory tests passed.

"Sharpe" is reward for risk per year after costs. Errors are in brackets.

## The three tests (381 markets; learned on half, judged on the other half, 2005 to June 2025, shared market move removed)

| Test | Result | p (corrected for 3) | Reading |
|---|---|---|---|
| L1 Does another target beat today's "chance the trade pays"? | Best: scaled return, +0.13 (0.12) | 0.32 (0.64) | cannot tell; a gap above about 0.3 is unlikely |
| L2 Do the six books together earn anything? | Sharpe 0.23 (0.24) | 0.17 (0.50) | cannot tell |
| L3 Does the adaptive learner beat its frozen copy? | -0.03 (0.09), at most +0.11 | 0.64 (0.64) | no gain of 0.2 or more |

- **Targets.** Sharpe: direction 0.20, scaled return 0.27, net return 0.20, chance the trade pays 0.14, upside minus downside 0.21, trend continuation 0.20. Their books move together (correlations 0.77 to 0.88). "Chance the trade pays" is last in the main run, but not when the halves are swapped, with futures, or with trees.
- **With the market move left in**, the learned book makes 0.49 and simply being long 0.54. The gap is -0.06 (0.07): the learner mostly rediscovers being long. The plain 21-session trend loses (-0.29).
- **Neighbours of L2** (market move removed) run from 0.04 (doubled costs) to 0.47 (boosted trees, p 0.03 before any correction). All of the gain came after 2015 (-0.03 before, 0.44 after). That makes the trees a clue to note, not a result.
- **Adaptive learners.** In the main run all five end at or below their stopped copies. Across eight settings the chosen learner's gap ran from -0.31 to +0.01.

## What an adaptive learner can survive (made-up markets)

Net Sharpe at a daily link of 0.03, 40 markets, after the correction below:

| Change | Frozen | Refit on all | Last 5 years | Forgetting | Mixture | Change detector | Knowing the truth |
|---|---|---|---|---|---|---|---|
| Constant | 1.07 | 1.11 | 0.83 | 0.99 | 1.09 | 1.08 | 1.15 |
| Fades | 0.13 | 0.19 | 0.18 | 0.25 | 0.20 | 0.25 | 0.46 |
| Reverses | -0.42 | 0.13 | 0.69 | 0.65 | 0.58 | 0.57 | 1.19 |
| On and off | 0.19 | 0.34 | 0.24 | 0.31 | 0.35 | 0.32 | 0.83 |
| Costs double, markets move together | 0.83 | 0.81 | 0.50 | 0.63 | 0.79 | 0.80 | 0.90 |

- Adapting pays only when a clue **reverses**. It helps a little when a clue fades or switches, and short memory costs money when nothing changes.
- **Every learner first failed the noise check**, holding 39% to 66% of its normal size with no signal at all. A "do nothing" expert did not cure this. Shrinking each weight by how well it is proven did: 2% to 11%. Three learners still lost slightly too much in noise and were not eligible.
- **Need.** To keep half of the possible Sharpe at a daily link of 0.02, refitting needs about 100 to 200 market-years and a five-year memory about 1,600. At 0.05, 25 are enough. This grid is coarse, and years count more than markets: 80 markets with only 5 years still fell short for the change detector at 0.02.
- **The real clue is weaker than all of these.** The best link found in the real panel equals about 0.006 a day. In worlds that weak, with 190 markets, knowing the truth earns 0.24 and every learner earned about zero or less.

## Which cause?

| Cause | Evidence | Verdict |
|---|---|---|
| Weak information | Best monthly link possible with hindsight: 0.025, beyond chance (z 2.2). It explains 0.06% of the outcome's variance. | **Best supported** |
| Plain uncertainty | The other 99.94% is not explained by these inputs. The books keep 1.9% of the perfect-foresight Sharpe. | Same fact from the other side |
| Weak learning | A planted monthly link of 0.03 was found 10 times in 10, and about 60% of its Sharpe was kept. A planted reversal of 0.03 was caught by the L3 comparison 8 times in 10 (before correction). | Not the main cause; at 0.006 a day the learners do fail |
| Wrong objective | Gaps of 0.06 to 0.13, all within error | Not shown, not excluded |

A second limit is breadth. Trend bets on about 190 markets paid like only 30 independent ones. With two markets, a link of 0.025 is worth a Sharpe of about 0.12, which would take roughly 400 years to prove. MINT can't learn this from Bitcoin and gold alone.

**Next step I would support:** stop changing targets and learners on price history. Test new kinds of information, on many markets, and drop any whose monthly link is below about 0.03.

## Limits and faults
- These markets and years were used in earlier studies, and the shares are today's survivors. Even a pass would only have been a lead.
- **Order of work:** the first commit of the plan failed unnoticed, so the first made-up-world run came before the plan was committed. The plan's text was not changed and no real outcome had been seen.
- In 40 runs on pure noise, L1 gave 6 false alarms (15%, not 5%), because targets that trade less lose less. It leans towards passing, and still missed.
- In L3 the change detector never switched a clue off, so it behaved exactly like a refit on all past data.
- The planted clue is more independent across markets than real trends, so the pipeline check is somewhat generous.
- The 0.025 ceiling covers straight-line use of eight price inputs. It says nothing about other data.
- Not done: Bitcoin and gold themselves, daily or weekly decisions, borrowing costs for short positions, trees in the adaptive test, an independent rebuild.
