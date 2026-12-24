# Early information, market structure and anticipation: 39 entries

All results use old history up to June 2025, so they are estimates. "Points" are points a year at MINT's own risk, after costs, with the error in brackets.

## What was learned
- **Who has to trade, and when, is the useful question.** The two best leads are both forced or scheduled trades: funds rebalancing at month end, and investors paid to hold shares into a Fed decision. General clues about the state of the network, flows or mood gave nothing.
- **Most daily clues cannot pay as a size of Bitcoin.** We put made-up clues of known strength on the real history. A clue that knows nothing loses about 3 points through trading and random sizing. A 5-day link of about .10 is needed to break even, and .25 to be seen clearly. Our measured links are .00 to .07.
- **Many questions are now answered, not just open.** Moves after a release (21 markets, 11,700 cases), trading against the crowd in futures (21 markets), busy share moves (261 shares) and instant headline trading (2,595 headlines) all had enough data. They show no gain in the registered direction.

## Best leads
| Entry | Money | Forecast behind it |
|---|---|---|
| V2-MONTHEND: buy the month's loser of shares and bonds for the last 4 sessions | +1.15 (1.07); +.66 at double cost | .54% a month (.18). In 11 of 11 foreign share indexes the winner also fell back: .42% (.10), against .00% in mid-month. Half as large since 2014 |
| V2-PREFED: hold shares the night before Fed news | +.96 (.67); +.15 at double cost | .165% a night against .016%, 199 meetings, both halves. Needs futures of 1.8 times the account |
| FG-GOLDPREM, India's four-week change | +.26 (.24) | link .149 (.048), still .131 when used 14 days late. Picked after seeing four parts |
| FG-DISP: Bitcoin after coins move apart | -.21 (1.34) | link .064 (.033), same sign in the new years 2018-2022. A forecast without money so far |
| HYBD-CRASH: smaller when borrowing is crowded | +.27 (.15) | almost all from one year (+.02 without it); no skill at naming the coin that falls |
| TRENDFUND-BTC | +1.78 (1.31) | fragile: unused years -1.7 (2.7), three of four nearby settings lose |

CAUSES-COINS (+2.03, error 2.17) rests partly on a lean towards short coins. Its link on 20 new coins is .017, against .12 in the old study. ANT-GAP earned 10% a bet (error 10%) on 85 bets.

## Errors found
- Old LAT-1 passed a test that could hardly fail. Turned into a decision, speed is worth nothing to a daily system.
- Old ANT-TRADE used a limit that was never reached, so the rule had never been tried.
- Old HYB-D pooled inflation, jobs and Fed days. Only Fed days pay, and pooling hid it.
- Old FG-1 blend link of .065 becomes -.001 when 2020-2022 are added.
- `bench.py`, streams with few trades: size comes from the last 180 days, so ANT-GAP put 53% of the account into single bets. Its -8.7 points say little about the idea. **Leave its series out of a combined test, or cap it.**
- `bench.py`, laboratory: strengths count over all days. For a clue active 3% of days, "strong" (.15) means .87 on those days, which is not realistic.

## Failures and abandoned attempts
- Extra odds contracts: the service limited our requests. Order book depth: not available.
- The original news test is locked (after June 2025). A word list on older headlines is a stand-in for it. In CAUSES-COINS futures records stand in for spot minutes.
- A first many-coin crash test gave a false link of .107 through a ranking mistake. It was found, corrected and is noted in PLAN.md.

## What the methods showed
- **L** (enough information, or enough test?): the made-up clues above. It is the most useful method here, because it shows that waiting for more years will not save clues with links near .03.
- **Shadow Clone:** five uses learned on practice worlds, then sat an exam in other worlds. For a middling slow clue, a separate long and short book was best in both (+.9, then +1.2; sizing reached +1.1 in the exam). Cutting or boosting only at extremes earns less, but costs only .2 when the clue knows nothing, against 1.1 for sizing.
- **Return by Death:** before MINT's ten worst months, two or more of 13 clues warned 60% of the time, and 56% before other months. The warnings know nothing. Halving on two warnings gave +.1 (1.3) in the other months and was worse than its twin (-1.8, error .9).
- **Laboratory:** at our measured strength it expects +.85 for the Fed night and +1.3 for month end, close to the real +.96 and +1.15.

One time stamp of midnight, 1 July 2025 (the close of 30 June) stood at the end of a stored file. It was seen in a file check and not used in any result.
