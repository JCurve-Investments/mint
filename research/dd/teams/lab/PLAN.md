# Team lab: plan, written before any clone was scored (24 Dec 2026)
Purpose: a laboratory of made-up markets that can show weakness of a protection. It can never prove an edge.
## Seen before writing
PREREG.md, BRIEF.md (including the no-brake result there: worse fall on real history), and statistics of real prices and of plain MINT on real history. No clone was scored.
## Markets
Objects of dd.make, 260 days warm-up plus 4 years, first counted day 2015-10-01 (dates are labels only). Bitcoin on 6-hour marks, gold on weekday sessions. Base world: slow and fast volatility waves, fat-tailed 6-hour steps, up, down and flat stretches inside longer bull and bear phases, gold with its own slow phases, T-bill rate wandering between 0 and 5.3%, funding that rises after gains. Only the match with real prices and with plain MINT is used to set it (calibration seeds 1000000+). Aim: medians of MINT over 4-year windows (yearly return 26%, Sharpe 1.75, worst fall 10.7%, volatility 13.8%) within one real-window spread, never easier than reality by more than 10% in Sharpe.
Conditions: 0 base; 1 real blocks redrawn (mean 120 days, both markets, T-bills and funding together); 2 bull; 3 bear; 4 sideways with false breakouts; 5 sudden crashes; 6 crash and rapid recovery; 7 Bitcoin and gold fall together; 8 extreme volatility; 9 liquidity shortage; 10 adverse funding; 11 no predictive advantage. Exact numbers stand in lab.py (WORLDS). They are fixed after looking at plain MINT only.
## Score
60 paths a condition, seeds 5000000 to 5000059, the same for every candidate. Against MINT and against MINT resized to the candidate's volatility: yearly return, median and 95% worst fall, rpf change with its error over paths, share better, best months kept, worst path. In world 11 the test is money above T-bills: no rule may earn more than nothing; also run at zero cost with 300 paths (seeds 6000000+).
"Harmful in the laboratory", fixed now: rpf change below 0 by more than 2 errors on the average of the ten conditions with an edge (1 to 10), or below 0 by more than 3 errors in any single one. Weak spots are named even without that. Where MINT itself loses money rpf rewards nonsense (a smaller loss with a smaller fall can look worse), so there the change in yearly return at equal volatility decides.
## Clones (8, settings from first principles, no search)
1. SIZE70: 70% of every holding. Check of the ruler: must show about 0.
2. NOBRAKE: books without the half-size brake.
3. DDCTL: whole account multiplied by 1 - fall/20%, at least .25; fall measured from the highest value of the last 365 days of the controlled account itself; daily.
4. VOLTGT: whole account sized to 12% a year by the covariance of the two markets (20-day half-life); multiplier at most 1.25.
5. CATSTOP: leave Bitcoin at any 6-hour mark after a 24-hour loss of 12% or more; return when the price is back above the exit price or after 10 days, if the trend is still up.
6. ENSEMBLE: average of 20, 30 and 45-day trends for Bitcoin and of 40/160, 50/200, 60/240-day averages for gold. (Votes of four speeds were tested before on return; here on rpf.)
7. STRETCH: Bitcoin holding falls in a straight line from full to half as the 30-day gain goes from 1.5 to 3 times its normal size (volatility x square root of 30).
8. PLACEBO: random trimmer with the average cut and spell length of STRETCH, measured on calibration seeds. Must show about 0; its spread shows what luck gives.
Primary tests on real history: NOBRAKE (already seen), DDCTL, VOLTGT, CATSTOP, ENSEMBLE, STRETCH, LEARNED: seven. SIZE70 and PLACEBO are checks, not ideas.
## Learned clone
LEARNED: five numbers (brake depth .05 to .30, brake size 0 to 1, Bitcoin risk .25 to .60, spread of lookbacks 0 to 1, stretch trim 0 to .8). 160 random vectors (plus today's MINT) on 8 paths of nine invented conditions (0, 2 to 8, 11; seeds 2000000+), best 10 again on 40 paths, best one frozen. Goal: average rpf change, each path's change clipped to -5 to 5, conditions weighted equally. Exam once: seeds 5000000+ and real history. The gap between practice and exam is reported.
## What would make me believe a clone
Better rpf than MINT by more than 2 errors on the average of conditions 1 to 10, no money in world 11, a gain on real history in both halves and on the panel, and more than PLACEBO.
## Amendment 1 (24 Dec 2026, before any clone was scored)
World numbers fixed from plain MINT only (lab.py). Details left open above: DDCTL and VOLTGT change their multiplier only when it moves by .10 or more (gold costs .3% a trade); PLACEBO is a random on/off chain with the measured share, length and depth of STRETCH's cuts (placebo.json). Condition 10 needs a note: MINT is usually a net SELLER of futures (hedge .75 against trend holding of about .33), so high funding normally pays it. The condition therefore charges sellers 40% a year in long spells and buyers 60% only when MINT could be a net buyer.
