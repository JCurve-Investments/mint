# RESURRECT-1 audit, part 3: power, ceilings, map of p-values. Written 23 Dec 2026 before any of these numbers were computed
**Nature.** Planning arithmetic on history already used. No new trading rule is tested. **Counted p-values: 0.** Tests of the p-value map are descriptions, not market evidence.
**Seen before writing:** INTEL-1's published ceilings (perfect.py), all holm.json files, and a listing of the file names and first p-value in every old JSON. No total, average or spread of the p-values was computed.
**System.** common.best (daily, Oct 2014 to June 2025). Bitcoin holdings are rebuilt from the project's own four-times-a-day simulator; a change is priced as (book with change) minus (book without) and added to common.best. Bitcoin 0.10% a side on every extra trade, gold 0.05%. Gold alone: the 50/200-day GLD book, 2005 to June 2025, on its own risk.
## 1 Power (power.py)
- 200 no-skill draws for each kind of change, in realistic sizes: trade size (spread .25, .5), daily overlay (5- and 21-day persistence), trade filter (skip 20%, 33%, 50%), early exit, late or early entry, income stream at 10, 15, 25% of risk, execution noise, own daily direction bet, rank links (daily, 5-day, per trade), variance loss, pooled links in many markets with random clues that share the markets' correlation.
- Error = median common.gain error (91-day blocks), checked against the spread of the draws themselves and the false-alarm rate at 5%. If the two errors differ by more than 25%, the larger is used. Detection = normal formula, checked once by planting +3 points.
- Holm levels: .05/20 and .05/300 (worst case). Forward error = error x sqrt(history/years).
- Forecast tests are compared with money tests through the link that is worth the same number of points in the ceiling curves.
- Best of N useless tries: draws of all kinds together, N = 1, 5, 20, 50, 100, 300; average best gain, share with best >= +1, any raw p < .05, any Holm pass, and best on the first half then p < .05 on the second.
- Effective samples: trade groups, trade groups weighted by profit, 91-day blocks, and (sum of eigenvalues) squared / sum of squares for markets.
## 2 Ceilings (ceiling.py)
Truth mixed with noise at link 0, .02, .05, .10, .20, .30, 1, or a two-class score at AUC .5, .52, .55, .60, .70, 1. 100 noise draws. The bet strength is the best on average for each level, so every figure is a CEILING. Zero is allowed ("do nothing"). Perfect foresight is always labelled impossible.
Families and definitions: direction (1 and 5 days; within the trend, and as an own long/short position); big winners (top 10% of trades in volatility units); losers (result below zero); volatility (link with the part of the next 5 days' volatility that today's estimate misses); crash (worst 5% of 5-day windows while holding); exit (link with the trade's remaining return); dips (5-session holds after a sharp fall in an up-trend, 11 funds and indexes); news (random 5, 10, 25% of days, link with the next day); execution (link with the next 6 hours at every order; and zero costs); income streams (Sharpe .2, .4, .7, 1.0; correlation -.2, 0, .2, .4; 10, 20% of risk and the best share).
Biggest-winner sensitivity: the same skill, but wrong on the 3 and 5 biggest winning trades. Worked example: skip/keep calls 55% right that lose, 45% right that win.
Compare with INTEL-1 on its own book (Bitcoin only, 2018 on) with my code.
## 3 Map (pmap.py)
- One row for each confirmatory/exam test that a study counted (its registered list or holm file). Practice, neighbour, robustness, review and rerun rows are left out of the main list; superseded first runs are left out. Two-sided p become one-sided by the sign of the effect; if the sign is not stored the row is flagged and left out of the direction tests. The same test in two files is counted once.
- Low p = the new idea helped (or predicted in the stated direction). Kinds: money, forecast; third label "other" for tests about recognition, speed or labels, not used in either.
- Statistics: mean and spread of z = normal score of 1-p; share below .05, above .95; Storey share of nulls on folded p (lambda .5), and one-sided. Error by resampling whole studies, and by simulating pure luck with correlation 0, .2, .5 inside studies.
- Average true effect = mean z x the typical error of that kind of test, with a 90% range by studies.
- Also: mean z without discrete/extreme p (z limited to 3), and by study.
## Amendments (23 Dec 2026, made while running; none changes a pass mark, there are none)
1. My first "random early exit" drew the exit as a share of the trade's final length, which uses the future: it showed +1.7 to +3.1 points for a useless rule. Replaced by exits at a constant random rate. The first many-tries table was contaminated by it and was rerun.
2. My first planting check gave every draw exactly +3 and so tested nothing. Now the average is +3 and draws keep their own luck.
3. Best-of-N: Holm uses normal p-values (2,000 resamples are too coarse). Skill curves: stronger bets and shading of size were added as choices, so ceilings are not too low.
4. Map: 31 p-values of four studies that score MINT's live messages of late 2026 (Trade gates, Unified weights, Reader 1, Reader 2) are left out, because this audit may not use days after June 2025. **I had already seen some of these old summary figures while listing files; they are used nowhere.**
5. Average gain by study leaves out EIGHT-1 D2 (fees only). The stored error of CLONES-V2 E2 is a daily figure and was converted.
6. Added: the same error and best-of-N tables for January 2021 to May 2025, the window of the +2.6 result.
