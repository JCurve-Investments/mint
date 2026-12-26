# C1, C2: a learner that notices when an income has died (24 December 2026)
32 intraday signals on about 100 contracts, both directions, after .03% a side. Sharpe after costs.
| Learner | Steady world | Empty world | Dying world | Reversing | Real 2023 | **Real Jan 2024 to June 2025** |
|---|---|---|---|---|---|---|
| Fixed weights | 3.0 | -.4 | -3.9 | -4.5 | 1.4 | **-1.8** |
| Refreshed daily, all history | 3.1 | -.2 | -2.2 | -4.0 | 1.5 | -1.6 |
| Last 180 days | 3.0 | -.5 | -.5 | 1.3 | 2.0 | -.4 |
| Multiplied weights | 2.9 | -2.1 | -2.1 | -.4 | 1.8 | -2.9 |
| Stop for good | 2.4 | -.3 | -.1 | 0 | 1.4 | 0 |
| **Belief above 95% (BAYES)** | **3.3** | **-.1** | **-.1** | **1.5** | **3.1** | **0.0** |
| Boosted trees, trade only above cost | | | | | .5 | .2 (exposure fell from 44% to 7%) |

**Registered test:** BAYES beats fixed weights by 16.8 points a year at a 10% swing (error 7.9, p .017); at double cost 24.8 (9.2). Itself it earned nothing in that block (0.0, error 2.9): there was nothing left to earn. **Lead**, since another rule had opened the block once.
**What this answers.** Round I found learners add nothing. The cause was too little information, not learning: with thousands of days times signals a learner that demands proof keeps the income while it lives and stops when it dies. It protects; it does not create.
**On MINT's own incomes** (since 2022, one record each): it would have kept .5 of .7 points in the funding book, 1.4 of 2.1 in crash buying, and wrongly stayed out of the regulated reserve (0 of 1.3), whose carry is known in advance from prices. So: use it for incomes that must be estimated, not for a carry one can read off the screen.
**Limits.** Experts are charged separately, no netting; costs are flat; the clone worlds test the tool only.
