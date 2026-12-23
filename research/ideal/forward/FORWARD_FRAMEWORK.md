# How a MINT candidate is judged on new days
Written 23 Dec 2026, before any candidate ran. First use: FWD-V1 (`v14/`), started 23 Dec 2026 12:00 UTC at AP's request. `tracker.py` enforces the rules; `template/` shows the two logs; `luck_check.py` measures how often luck fools them.
## Records
- `decisions.csv`, one row per decision, written when it is made: decision and logging time, newest input time, rules hash, signal, step (0 to 3), price, implied volatility, entry price, both add levels, stop, target and held weight, action and reason, news publication and detection time, quote, fill price and fees. Decisions to do nothing are logged too, or skipped trades would vanish from the record.
- `daily.csv`, one row per finished UTC day: returns of champion, candidate and cash after costs, modelled and actual cost, trades, forecast and actual Bitcoin move.
- A decision is refused if its newest input is later than the decision, it is logged before the decision or more than 60 minutes after, or the rules changed. Refused decisions make the day missing and are never backfilled. The day's profit or loss still counts, so a gap can't hide a loss (changed 23 Dec 2026, before the first launch). Each row carries the hash of the row before it, so an edited, deleted or reordered row shows up. (Someone who rewrites the whole file can defeat this; the daily git push is the outside record.)
## Fixed at launch
Candidate, champion, rules hash, start date, maximum length (365 days), error level (5%, divided by the number of candidates running), and the champion's share for an equal-risk comparison, taken from past data.
## Measure
Daily gain = candidate - (share x champion + (1 - share) x cash). The range around its average is a confidence sequence, which may be read every day.
## Stopping rules, in this order
1. **Loss limit:** paper account 20% below its peak: stop, failed. At 15%: review, no change to the rules.
2. **Broken test:** log chain broken: invalid. More than 5% of days missing (and more than 3): invalid. Restart from zero with a new start date.
3. **Too early:** fewer than 60 days, or fewer than 20 days on which the two differ: no verdict.
4. **Pass:** the whole range is above zero, and the gain is still above zero without its three best days.
5. **Worse:** the whole range is below zero: stop.
6. **Time is up:** 365 days without 4 or 5: not proven. The candidate isn't adopted for profit reasons. The test isn't extended.
Rules never change during a test. A changed candidate is a new candidate, with a new start date and a new share of the error level.
## Checks beside the verdict
- Forecast ranges: share of days inside the 90% range, exact binomial test, from 60 days. This can settle within months.
- Costs: actual over modelled, from 30 trades; above 1.5 the profit figures are re-based on actual costs.
## What this can and cannot show
See `luck_check.json`. With no real gain, a plain test checked daily passes about one time in four within a year; these rules pass about one time in a hundred. The price is patience: a small change that truly adds 3 points a year passes within a year about one time in eight. New days are therefore good at catching errors, unexpected losses, wrong costs and bad risk forecasts, and slow at proving small profit gains.
