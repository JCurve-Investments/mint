# Review of PAYER: my own rebuild. Written 2 January 2027, before any simulated result of mine
**Blind part.** Read so far: BRIEF3, CRITERIA, third/REPORT + PLAN, payer/PLAN.md + REPORT.md (text), six/years PLAN + REPORT (text), and the column names/links in payer/daily_parts.csv. No .py file of payer, third or six/years was opened. Payer's results are known to me, so this is blind to code, not to answers.
**My world (different on purpose).**
- MINT halves: e1 less tb of both halves, same day together, October 2015 to June 2025. Histories by *random-length* blocks (geometric), mean 45, 180, 400 days. 4,000 histories of 3,650 days, bills 4%, daily constant weights.
- Plans: fused grows 14% / 10% a year at bills of 2%; gold half 6%; Bitcoin half the rest. True level unsure per history (reward errors .31 and .17, stretched so fused error = 5.8 points; capped at 2.5 errors).
- Share bears by chance (one in 7 years, mean 400 days): Bitcoin half earns 0 there, its average recentred.
- On top, both sides: extra -35% Bitcoin day 5% a year on what is held; exchanges: half the Bitcoin half's money, 2% a year in total; gold keepers: half the gold half's money, .4% a year; one day in ten years MINT -10% (split by swing) and disaster bonds -4%.
- Disaster bonds, own law: ordinary storms .7 a year, exponential mean 2.8%; great storm 1 in 35 years, 20 to 52% even; 80% between 15 August and 31 October; noise 2%; fear drop 4%, .3 a year, regained in 60 days; mean = planned figure (2.0 / 1.2) after average losses, its error 1.5 points. A mild law (1 in 100) and a harsh law (1 in 20) as checks.
- Bond rule: blocks of 24 months of third/us_G_monthly.csv, reward .20, 10% swing unit.
**Designs.** D3b at the stated 10% sizes (.16/.50/.20). Others by own formula: inverse covariance (monthly record) times planned excess; disaster bonds at most .20; money at most 1; scaled to the growth of fused .52.
**Comparison.** Design fixed; size of fused MINT solved for same median ten-year return, and for same mean log return. Marks -10% fall, -3 points. Error: spread over 6 seeds x 3 blocks, plus redrawn records.
**Splits.** (a) halves free without bonds; (b) fused halves with bonds; (c) both. Fair rival = best smaller MINT with the SAME freedom, equal return.
**Halves with hindsight:** sizes from 2015-19 only, histories from 2020-25, and the reverse.
**14% plan:** grid of assumptions and sizes. **One own design**, described in a note below before it is run.

## Note 1, after my blind runs (t0_blind.py, t1.py, out_t1.txt), then the payer, third and six/years code was opened
My blind world gave far larger gains (10% plan, D3b: fall -35%, years -10) than the report (-13, -5.8). Cause found in the code: the files keep the halves' *total* return when bills go from 2 to 4%, so the gold half earns only about 2.4 points above bills; I had kept its *excess* (4.2). The written PLAN does not say this. Aligned world (sim2.py): files' convention as MAIN, mine as a sensitivity. Also: exchange failures .68% a year on the Bitcoin half only, keepers .18% on the gold half; link .45 of both halves with one common factor in bears; rest unchanged. Everything from here is no longer blind to code.
## Note 2, written before its run: my own single design (D4, unconfirmed)
D3 (disaster bonds 2.0, bond rule .20, free halves) plus three thin payers already in the files at shrunk rewards: 22-market trend .12, currency carry .17, hedged reinsurers .125 (half of measured). Bell-shaped, 10% swing, link .1 with fused MINT and with each other, level error .15 each; on the joint bad day carry and reinsurers lose a whole yearly swing (10%), trend nothing. Money .30 a unit. Same formula, both plans. Passes if both marks are met at both plans on both comparisons.
## Note 3: my own error, found after out_main.txt
My bond rule moved 10% a year per dollar; the real one moves 5% (so it pays 1 point, not 2, per dollar), and I had left out its link .15 with MINT. Every line of out_main.txt with an "r" (bond rule) is void and run again (out_main2.txt). Lines without it stand.
