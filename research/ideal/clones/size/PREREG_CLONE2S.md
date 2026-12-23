# CLONE-2S: bet-size clones (fixed before any training, 23 Dec 2026)
AP: "start." Bitcoin and gold only, paper only, no price after 2025-06-30. The locked period is NOT used; AP sees the comparison first.
One half of the merged plan: final bet = trend signal x news choice (full/half/skip, only if the news test passes) x bet size. This file covers bet size.
**What failed before and what changes.** CLONE-1 learned entries and exits in remade futures of a few weeks' prices, and its gain vanished on other weeks. Here the trend signal is
left untouched, clones practise on real history only (Bitcoin 2015-2025H1, gold 2001-07 to 2025-06), and every score comes from a period the clone never saw.
V2-P2 found a better volatility forecast alone did not raise profit; here clones may also change how strongly size reacts, and how it grows as a trend ages.
All this history has been looked at by earlier studies, so a pass is a hint that earns a place in the merge, not proof.

## Set-up
- Signal: today's (Bitcoin 30-day momentum; gold 50/200-day average). Today's size: target / 20-day EWMA volatility, at most 1, halved when 15% below the peak.
- Same costs for both sides (version 1's: gold bought outright, trade band 0.2, cap 0.85; Bitcoin funding scaled to 3% a year on average). Returns are in excess of T-bills, without the
  carry book, so holding less is neither rewarded nor punished by itself.
- Clone settings (10): volatility half-life 5-60 days; weight on 120-day volatility 0-1; weight on high-low range volatility 0-1; how strongly size reacts to volatility, power 0-2; cut on a
  volatility spike (trigger 1.2-3, share kept 0-1); size on day one of a trend 0.2-1 and days to reach full size 2-40; brake level 4-30% and share kept 0-1. Today's sizing is inside the family.
- Every clone is levelled to today's volatility on its training periods, so it cannot win by betting more or less.
## Training
Eras: Bitcoin 7 of 18 months; gold 8 of 3 years. For each era, a team of 5 clones (independent cross-entropy searches, 96 copies x 30 rounds) trains on the other eras. Score = average over training eras of the
equal-risk gain, (Sharpe of clone - Sharpe of today) x today's volatility, with losing eras counted twice, minus 1 point x mean squared distance from today's settings (each scaled 0-1). The team's size is the average of its five
sizes. The hidden eras are joined into one unseen record per asset. Later eras help judge earlier ones, so this tests whether lessons hold across periods; it is not a replay of what MINT would have known.
## Marks (looked at once; two chances, so 2.5% each)
- **Profit:** equal-risk gain on the unseen record, average of the two assets, above zero with one-sided p < 0.025 (3-month block bootstrap).
- **Safety:** at equal volatility, the average worst fall within calendar years is at least 10% smaller (relative), better in at least 97.5% of year-resamples, and the equal-risk gain is not negative.
- **Steady (needed with either):** gain positive in at least 5 of 7 Bitcoin eras or 5 of 8 gold eras, and neither asset worse than -0.5 points a year.
Bet size joins the merge if Steady and at least one of Profit or Safety pass. If neither passes, today's sizing stays in the merge.
Reported without a mark: raw return and worst fall; the smallest gain this test could reliably see; doubled costs; what the clones changed in most eras; SIM-1's economies (years within the 20% limit).
## Amendment 1 (before any training or result)
A plumbing check showed that merely passing today's sizing through the team machinery (trade band applied once to the average, brake inside each clone) lifts its Sharpe slightly
(Bitcoin 1.49 -> 1.53, gold 0.58 -> 0.60). That is not a clone's skill. All marks therefore compare with today's sizing run through the same machinery; the comparison with today's exact rule is reported too.
## Outcome of try 1 (23 Dec 2026): FAILED
Unseen-period gain -0.7 points a year (Bitcoin -1.5, gold +0.1), p 0.73; worst yearly fall 5% larger, not smaller. Bitcoin clones gained 5-14 points on eras they trained on and lost on hidden ones.
Check after the exam (check.py): the accounting recounts exactly. But with a real sizing lesson planted in Bitcoin's prices, worth about 9 points to a rule told the lesson, the clones recovered only 0.2-1.3.
So ten settings are too many for the number of real trends available: try 1 could not have found even a good lesson reliably.
## Amendment 2: try 2, one lesson at a time (written before it is run)
Clones may change ONE thing only: after a volatility spike (5-day volatility above k times 60-day), keep share m of the bet until it passes. k from 1.2, 1.4, 1.6, 1.8, 2.0, 2.5; m from 0, 0.25, 0.5, 0.75, 1 (1 = today).
Everything else stays today's. For each hidden era the clones are scored on the other eras exactly as in try 1 (no distance penalty) and the best one is used.
**Not a clean test, and stated as such:** the planted check also printed this family's best Bitcoin result on unaltered prices (+5.7 points, best of 6 settings, chosen with hindsight). That is why this family is tried, so
Bitcoin's result is flattered. Gold has not been looked at for this family. Marks as before but halved error for the second try: p < 0.0125 and 98.75% of year-resamples; Steady additionally requires gold's gain
to be positive, because gold is the part not yet seen. If it passes, it joins the merge as a candidate only.
