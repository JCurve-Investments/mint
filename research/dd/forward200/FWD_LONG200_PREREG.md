# FWD-LONG200: the original 200-day rule against frozen Best MINT, on new days
Registered 24 Dec 2026, before the first decision (18:00 UTC the same day). AP asked for it at 12:31 UTC. Paper only: no exchange account, key or order exists in this code. Best MINT's own test (FWD-V1) and its page are not touched and don't depend on this one.
## What runs
Two pretend accounts, half Bitcoin and half gold, both starting in cash, decided by the same program at the same moments on the same prices.
- **Best MINT (champion):** version 1 exactly as FWD-V1 runs it (four Bitcoin books at 00, 06, 12, 18 UTC, 30-day trend, 40% risk, cap .85, band .2, brake at 15%, hedged funding book .75; gold 50/200 calendar days).
- **200-day rule (challenger):** the same, except that a Bitcoin book's wished size is multiplied by one half when its price is below the average of its own last 200 daily prices (that day included). The halving comes before the .85 cap, as the brake does. A change of this state trades at once while the trend is up, whatever the band. Gold and the funding book's rule are the same. This is LONGSTATE of DRAWDOWN-1, unchanged; no other length or size is run.
- Prices, costs, gold steps, funding, T-bill income, the 60-minute limit and the record chain come from unchanged copies of FWD-V1's live.py and tracker.py.
- Not counted in either account: daily resets of sizes and of the 50/50 split, and gold's fund fee (about .5 points a year together). They hit both nearly alike.
## Measure
- Gain = challenger - (.969 x champion + .031 x T-bills). .969 makes the risk equal on Oct 2015 to June 2025.
- Beside it, without a verdict of their own: both accounts from $10,000, worst fall of each, days with different positions.
- Verdict rules as in tracker.py: 1,095 days at most, 5% error, one candidate, loss limit 20%, review at 15%, no verdict before 60 days and 20 days with different positions, more than 5% of days missing makes it invalid.
## What it can and cannot show (worked out before the start)
- The two accounts differed on 31% of past days, from 0% in 2016 and 2017 to 59% in 2019. A year without any difference is possible.
- If the rule has no benefit it passes in 2% of three-year periods. If the whole past benefit is real it passes in only 7%. So "not proven" is the expected end and says little either way.
- With the past repeated, the rule has the smaller worst fall in 78% of three-year periods. One smaller fall is therefore not evidence.
- What it is good for: proving that the rule runs as designed, showing its real costs and slow recoveries, and catching harm early.
- The rule was chosen on 2015 to 2025, and most of its gain came from 2018 and 2022. Other lengths or sizes studied later never replace this test's rule; a changed rule needs its own test.
- Prices from July 2025 on enter only as warm-up for the averages. Nothing in that period is scored.
## Checks before the start (check.py, only days before July 2025)
27,472 past decisions match the research engine within .0009 of a holding. 120 days of the whole program match a separate recount of daily profit to 1e-10. Tripling all later prices changes no earlier decision.
