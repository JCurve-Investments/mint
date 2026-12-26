# FWD-RISK: the improved risk measure in paper risk reports only
Written 24 Dec 2026, before the first logged day. AP approved it the same day: "Introduce the improved risk measure into paper risk reports only. Compare it against the simpler three-day risk estimator [...] Preserve all existing strategies and portfolios, and do not let the new measure influence trading decisions until its economic benefit is independently demonstrated."
## The ban on trading use
- This folder reads the FWD-V1 paper log through git and never writes to it. No trading, sizing or paper-portfolio code may read this folder's output. `check.py` searches every branch for such use.
- The ban ends only after (1) a separate test, registered beforehand, shows an economic gain on evidence not used to choose the measure, (2) an independent review repeats it, and (3) AP approves the change in writing. A win in this comparison is about accuracy. It does not lift the ban. Past evidence points the other way: sizing by the improved measure cost 3.7 to 5.1 points a year on nine coins.
## What is reported each day, just after 00:00 UTC
For both FWD-V1 accounts (version 1, today's rules): expected size of a normal day's move, the loss passed on 1 day in 20 and on 1 day in 100. Three measures side by side:
| Name | Definition, for each asset |
|---|---|
| MINT today | the volatility in FWD-V1's own log: daily closes, 20-day half-life |
| three-day | fading average of daily variance, half-life 3 days |
| improved | log regression on daily variance of the last 1, 5 and 22 days; weights fitted once on data to 30 June 2025 and frozen |
- Daily variance: Bitcoin = sum of squared hourly moves (Coinbase); gold = GLD's overnight move squared plus its high-low range (Yahoo), because free hourly gold history is too short.
- All three get the same level correction: the mean of truth / forecast over the last 250 scored days. Loss limits use the last 500 past days' own shape, Bitcoin and gold paired by day, not a bell curve.
- Both windows start from the 2024-25 days that end on 30 June 2025 and then take in new days one by one. The locked days after 30 June 2025 are skipped, except about 40 days of prices needed to start the averages. Nothing in the locked period is scored or printed.
- The hedged funding book carries no price risk here. An exchange failure is not in any number.
- On Saturdays and Sundays gold has no session, so its part is zero.
## Comparison
- Daily score for each asset: r - log(r) - 1 with r = true variance / forecast (0 is perfect). Primary: Bitcoin, three-day minus improved.
- One verdict, at 365 scored Bitcoin days: improved is called better only if the gain is above zero at 5% one-sided (20-day blocks). If not, the simpler three-day measure becomes the one shown first. Gold, the monthly miss and limit breaches are shown, not judged.
- Chance to see the past gain (.032) again in 365 days: about 60%. For gold it is 9%, so no answer is expected there.
- A missed day is never filled in later. Running scores are shown from day 30 and change nothing.
## Seen before writing
out/history.json: on Bitcoin and nine coins the improved measure scores better each day (.032 and .038) but is equal by month; on gold the three-day measure is better by month (.075 against .119) and equal by day.
## Amendment 1 (24 Dec 2026, 04:00 UTC, first day, before any day was scored)
Wording of REPORT.md only: no table while both accounts are in cash, no "-0.00%", and a note that MINT today carries the level correction. The first launch (rules 0d76401e860b7c6a) was replaced the same hour; its numbers were the same. The first day was logged at about 04:00 UTC instead of just after 00:00. Its inputs end at 00:00.
