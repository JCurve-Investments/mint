# Plan: how much do the project's conclusions rest on statistical assumptions? (24 December 2026)
Written before any number of my own was computed. **Not blind:** I had read the brief, SPEC, the two rebuild reports (with their growth, falls, errors and their verdict on neighbouring settings), REPORT_GRAND1 and ROOT_CAUSES, and the two published idea lists. I have not opened `grand2/feasibility` or `grand2/validation` and will do so only after `results.json` of part 1 to 6 is committed.
Data: `/tmp/ext/series_daily.csv`, prices cached by `rebuild_mint/engine.py`, reserve prices cached by `rebuild_reserves/reserves.py`. Everything is cut before 1 July 2025 and asserted. Nothing here is a profit test.
Main windows: long = 1 October 2015 to 30 June 2025; short = 1 January 2020 to 26 June 2025. Error rate one-sided 5%, power target 80%.

## Validation first (each must pass on made-up data before the real run)
Drawdown maths: zero-drift closed series, closed mean waiting time, and a plain simulation. Deflated Sharpe, overfitting chance, reality check: pure noise (overfitting chance near 50%, false alarms near 5%) and one planted good rule. Bootstrap and HAC errors: known autocorrelated series. Break test: size on stationary series, a planted break. Empirical Bayes: known spread of true effects, with and without selection of winners.

## 1. The need for a Sharpe near 8
Continuous marking: Laplace transform of the first time a drifted Brownian motion falls d below its peak, inverted numerically. Daily, monthly, quarterly marking: transfer matrix of the distance below the peak. Ranges: worst fall 1% (also 2, 5, 10%); 1, 3, 5.5, 10 years; chance 50% and 90%; growth 30%; cash rate 0 and 4%; normal days and fat-tailed days (Student t, 4 degrees). Serial links: AR(1) of daily returns -0.2 to +0.3. Best possible sizing instead of constant size: the known growth limit under a drawdown floor, with cash. Lopsided payoffs: small steady loss and rare gains, 1 to 24 gains a year. Marking: MINT's own fall marked daily, weekly, monthly, quarterly at every possible starting day; valuation smoothing 0, 0.3, 0.6, 0.9 a month.
Data check: public funds with very high Sharpe; predicted against actual worst fall; reported records of secretive firms, marked as reported.

## 2. Trials
Grid for the Bitcoin half: trend 10, 20, 30, 45, 60, 90 days; half life 10, 20, 40; target .30, .40, .50; band .10, .20, .30; cap .70, .85, 1.00; brake none, .85. 972 rules, gold half as written, all costs. Overfitting chance: 8, 12, 16 blocks. Reality check (White, and Hansen's studentised form): block mean 30, 91, 182 days; against T-bills and against constant size. Deflated Sharpe: effective trials 10, 30, 100, 338, 1,000; spread of trial Sharpes .2, .4, .6 a year, and the spread measured on the grid. Applied to MINT above T-bills and to MINT above constant size. Forward estimate = several separate discounts shown side by side, never the best one alone.

## 3. Error bars
Claims: MINT over T-bills; MINT over constant size; 200-day rule over MINT at equal risk; regulated and crypto reserve over T-bills (all, and since 2022). Circular blocks 7, 14, 30, 91, 182, 365 days; stationary bootstrap with the same means; studentised at 91; leave-one-year-out jackknife; Newey-West with 7, 30, 91, 182 lags.

## 4. Stationarity and Bitcoin's rise
Rolling two-year Sharpe. Largest-Wald break test in mean, trimmed 15%, chance from block bootstrap; same for volatility. Bitcoin's average daily return moved to 20, 10, 0% a year (and -20%), path otherwise kept, rules recomputed. Bitcoin's swings halved, once with the same drift and once with half the drift. Shuffled Bitcoin days, 200 orders, same drift: what remains for a rule when there are no trends.

## 5. Power
Smallest gain found 80% of the time by each claim's test; power for true gains of .5, 1, 2, 3, 5 points; years to a decision for the 200-day rule and both reserves with gains at the past value, half of it, and the project's cautious value.

## 6. Many tests
Lists of 29 and 25 ideas. Holm, Benjamini-Hochberg at 10 and 20%, Storey. Empirical Bayes with normal spread, by maximum likelihood, with and without a correction for having listed only positive past gains; leave-one-idea-out. Equal-weight basket of all, of positives, of top 10 and top 5: raw gain, corrected gain, chance above zero, for links between ideas of 0, .1, .3.

## 7. Verdict rule for the assumption map, set now
**Solid:** the sign and usefulness survive the whole range, and the figure moves less than a third. **Fragile:** the sign survives in most of the range but the figure moves by more than a third, or its error covers zero in some reasonable setting. **Rests on assumption:** the conclusion changes sign or loses its meaning inside the range, or no data test it.
