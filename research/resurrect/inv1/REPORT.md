# Investigation 1: the +2.6 point big-winner sizing result (23 Dec 2026)
**Verdict: inconclusive. The number reproduces, but it is not shown to be skill.** All on used history up to 30 June 2025. Points = points a year at equal risk, error in brackets.
| Question AP asked | Answer |
|---|---|
| Does it reproduce? | Yes: +2.63 (published +2.61), and +2.63 again in the Devil's Advocate's own code |
| Is "21.8%" right? | It is 19.2% plus the 2.6 points at equal risk. The account itself made 20.3% |
| Daily worst fall | 10.6% before, 10.8% with it (2021-25). Month-end 8.45% and 8.0% |
| Skill or exposure? | It held 18% less Bitcoin on average. Holding 18% less every day gives +1.06; gold adds +0.08. Against its clue-free twin the daily gain is +1.20 (2.5) |
| One good year? | 2021 +2.7, 2022 +11.2, 2023 -9.2, 2024 -1.3, 2025 +0.5 |
| Years left out? | The table began in 2021; the sizes exist from 2019. January 2019 to June 2025: -0.43 (2.37), range -4.4 to +3.4; worst fall 16.7% against 10.6% |
| Why was 16% of the best months lost? | Small sizes in the 2023-24 rallies: September 2023 at .68, February 2024 at .78 |
| Large moves or good moves? | Good against bad trades .57, large move either way .48 (.50 = nothing) |
| Calibrated? | No. Trades won by third of the score: 41%, 42%, 32% |
| Double costs / one trade late | -1.2 against the twin / +1.3 (2.0) |
| Without best year / five best trades | +0.4 (2.4) / +2.4 (2.0) |
| Which clue? | Computing power. Without it the 2021-25 gain is -0.6 |
| Luck? | Shuffled sizes do as well in 11% of tries for 2021-25, 24% for 2019-25. The best of 20 useless sizings shows +2.2 there |
| How much evidence is needed? | About 34 years for an 80% chance. The published window had a 22% chance; one more year has 11% |
## Counted tests
| Test | Result | p |
|---|---|---|
| R1 against its twin, 2019-25 | -0.97 (2.34) | .66 |
| R2 same model on 2012-18, Bitcoin book | -12.8 (6.0); corrected -11.9 (6.2). Not valid evidence: 68% of trades lie outside the range the model was trained on. Without that clue +1.0 (3.0) | .98 |
| R3 core plus overlay against its twin, 2019-25 | -0.69 (1.6) | .68 |
| R4 core plus overlay, 2012-18, Bitcoin book | -0.69 (1.75); corrected -0.78 (1.75) | .67 |
## Corrections (AMENDMENT1.md, out/inv1_fixed.json)
- Sizes in the 2012-18 book began a day late. Fixed; no verdict changes.
- The candidate goes over version 1's exposure cap on 241 of 1,539 active days, up to 1.53 against .85 (from the book's real holdings; the reviewer's own estimate was 389 days and 1.70). With the cap kept: -0.19 (2.2) against MINT, -0.82 (2.1) against its twin, worst fall 14.2%.
- These rules were committed 49 seconds before the results, so git cannot prove their order. Treat all of it as exploratory.
## What would change the verdict
A clue that ranks trades on many markets, not on Bitcoin alone. A forward log of these frozen sizes costs nothing but gains only 11% power a year.
