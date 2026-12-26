# Audit team, Round III: plan (25 December 2026)
Written after reading Round II's plans, reports and ledgers, and **before** opening `grand2/learning/learn.py`, `trees.py` or `grand2/validation/v.py`, and before any number of tasks 2 and 3 was computed. Known beforehand: every figure in the Round II reports, so the direction of the learner result is known. Nothing here can confirm anything on fresh data; the block January 2024 to June 2025 has been opened at least twice. This is an attack on claims, not a new claim.

## Task 1
Read promises, compare with code and outputs on disk, classify. No outcomes computed.

## Task 2: own learner, from the words of learning/PLAN.md
**Data.** `data/r2/intraday/feat/YYYY-MM.npz`: hourly ranks X (known at the decision), `ret` (next hour from one bar later, funding included). July 2020 to June 2025. First check that `ret` starts after the decision, against the 5-minute panel, for sampled cells.
**Experts.** 32 signals. Each hour, for contracts that can be traded, target = rank less its mean; position = mean of the last 8 hourly targets, scaled to $1 gross (half long, half short). A day's gross return = sum of hourly positions x `ret`. Cost = .03% x dollars traded (double: .06%). The expert in the other direction = -gross - cost. 64 experts. Positions carry across month ends for contracts in both months; the rest is closed and paid.
**Equal swing.** Each expert divided by its daily standard deviation from July 2020 to December 2022.
**BAYES (mine).** Per expert, daily: mean m follows a random walk, starts at N(0, p0), step variance q, observation variance 1. p0 = (3/sqrt(365))^2, a prior yearly Sharpe spread of 3; q so that the mean's yearly Sharpe can drift by 2 (one standard deviation) in a year: q = (2/sqrt(365))^2/365. Trade when m/sd > 1.645, weight = m. Weight for day t uses days to t-1.
**FROZEN (mine).** Weight = the same formula's shrunken mean at the end of 2022 with q = 0, experts with positive mean only; never changed.
**Swing.** Three ways, all shown: (a) no future: book divided by its own weights' forecast risk, from the covariance of the last 90 days of experts to yesterday; (b) one constant per learner from 2023's book; (c) one constant per learner from the test block itself, which reads the future. Days without a position earn 0.
**Statistic.** Mean yearly difference BAYES less FROZEN, 30-day blocks, one-sided (normal and bootstrap).
**Attacks, fixed now**
1. *Trivial opponents on the same test:* cash; half of FROZEN; the opposite of FROZEN. If cash passes as BAYES does, the test does not show a skill of the learner.
2. Belief .5, .8, .9, .95, .99; prior spread 1, 3, 6; drift 0, .5, 1, 2, 4; costs .03 and .06%; extra delay of a day; same-day update (cheating) as a scale for lookahead.
3. Start of the frozen weights and of the test moved: freeze at each half-year from June 2021 to December 2023 and follow 18 months.
4. Drop one signal family at a time; only the premium family; without it.
5. Simple rules on the FROZEN book and per expert: average of the last 90 and 180 days above 0; stop after a fall of X (X = 5, 10, 15% at 10% swing; re-entry never, or when the paper book makes a new 90-day gain); CUSUM (stop set for one false stop in five years).
6. *Placebos.* (P1) 30-day blocks of the real expert days shuffled over 2020-07 to 2025-06, 500 times. (P2) incomes that never die: real days, means removed, constant mean put back so that the frozen book has a true Sharpe of .5, 1, 2, 3: income lost by BAYES and by each simple rule. (P3) mean zero everywhere: loss by false starts. (P4) incomes that die on day 1 of the test: loss avoided. From P2 and P4: how likely must death be for the protection to pay.
7. Was it one fair look: order of commits and file times, what was known before.
**MINT's own incomes.** After reading learn.py for the file names only: own BAYES with one expert on the funding book, crash buying and the regulated reserve, with the same sensitivities.
**Verdict words.** *Survives* if own rebuild gives a difference with the same sign and p < .05 without future volatility AND it beats cash or the simple rules somewhere by more than one error; *weakened* if only the first; *falls* if not the first.

## Task 3
Own arithmetic from the series that v.py used: years = ((1.645 + .842) x yearly error / effect)^2; paired error^2 = s1^2 + s2^2 - 2 r s1 s2. Show the years as r goes .99, .95, .9, .8, .7, .5; unequal swings; block errors against daily errors; t with 5 degrees of freedom and bursts of volatility by simulation; months for the running paper tests at 1, 2, 3 points; three looks (O'Brien-Fleming) by simulation, with false alarms checked.

## Amendment (25 December, after the first runs)
Added: single-income histories, per-signal 90-day rule, switch against choice, averages removed per half-year in the placebos (with one average for all years the real rises and deaths stayed inside the blocks and the first run showed no cost of protection), fund reserve, crash orders and catastrophe fund among the incomes. The placebos and attacks use the team's formulas, retyped after reading learn.py; the main rebuild (own.py) was run before that. The verdict words were kept; the report says why the mark was too easy.
