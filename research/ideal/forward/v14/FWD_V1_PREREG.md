# FWD-V1: version 1 against today's rules, on new days
Registered 23 Dec 2026, before the first decision (12:00 UTC the same day). AP asked for it at 10:00 UTC. Paper only: no exchange account, key or order exists anywhere in this code.
## What runs
One pretend account each, half Bitcoin and half gold, both starting in cash.
- **Version 1 (candidate)** = Stage 2 try 3 plus SPLIT-1 (try 4 in PREREG_STAGE2.md), the same as EIGHT-1's "combined system".
  - Bitcoin: four equal books deciding at 00, 06, 12 and 18 UTC. In when the price is above its price 30 days earlier at the same hour. Size = 40% / yearly volatility (20-day half-life), at most 0.85, halved while the book is 15% below its peak. Traded only when the size is off by more than 0.2, or to leave. Hedged funding book of 0.75 beside it: income -(size - 0.75) x funding, less 1% a year.
  - Gold: in when the 50-day average is above the 200-day average, counted in calendar days as in every past test. Size = 12% / yearly volatility, same cap, brake and band. Decided at 06 UTC on the newest finished session, filled at the next session's close. T-bill income (13-week rate less 0.25%) on idle gold money.
- **Today's rules (champion)**: same signals, targets and brake, one Bitcoin decision at 00 UTC, band 0.1, no cap, no funding book. Bought outright, with T-bill income on all idle money. That is kinder to it than the past tests were, so version 1 gets no credit for interest anyone could earn.
- This is the rule-based part both share. It isn't the live MINT learner, which keeps its own paper record on main.
- Costs: Bitcoin 0.05% fee plus the live Coinbase bid or ask against the slot price (modelled: 0.03% + 0.02 x daily volatility); gold 0.25% + 0.07% + 0.02 x daily volatility.
- Sources: Coinbase 6-hour candles and quote, Yahoo GC=F and ^IRX, Kraken Futures hourly funding. The first value seen is kept; later revisions are printed, not used.
## Measure and verdict
As in ../FORWARD_FRAMEWORK.md, enforced by ../tracker.py: gain = version 1 - (0.966 x today's rules + 0.034 x T-bills). 0.966 makes the risk equal on Oct 2015 to June 2025. 365 days at most, 5% error, one candidate. Loss limit 20%, review at 15%. No verdict before 60 days and 20 days with different positions.
- A decision not logged within 60 minutes of its hour is missed for good. The position is held, the day is marked missing, and its profit or loss still counts. More than 5% of days missing (and more than 3) makes the test invalid.
- The first day counts from 12:00 UTC. Gold's first decision is 24 Dec, 06:00 UTC.
- Cost check covers Bitcoin trades only; gold has no free live quote here, so its cost is modelled.
- No profit statistics are reported before the program gives a verdict, other than running totals.
## Known limits
- Version 1 has not passed all its past-data marks (three trades make most of the profit, flat years, cash days). This test does not open the locked data.
- Prices from July 2025 on enter as warm-up for the first signals. Nothing in that period is scored.
- Gold is the front futures contract, unadjusted for rolls, as in the past tests.
- A true gain of 3 points a year would pass within a year only about one time in ten. The test is quick at finding mistakes, wrong costs, bad risk forecasts and unexpected losses.
## Checks before launch (check_live.py, all on days before July 2025)
Weights replayed on 16,567 Bitcoin and 4,764 gold decisions match the research engine within 0.0004. A 100-day run of the whole program matches an independent recount of daily profit to 1e-10. Tripling all future prices changes no earlier decision. This comparison caught one mistake before launch: the live code first averaged gold over sessions instead of calendar days.
