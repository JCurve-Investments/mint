# Slow information and what to predict: plan (25 December 2026, before any outcome)
MAP.md holds the hypotheses. Data to 30 June 2025. Code asserts it.
**Seen before.** The market prices (Yahoo panel) were used in Rounds I and II with price clues. The macro clues below were never paired with them, except on gold and Bitcoin (inconclusive). Years are opened in two steps, so "unopened" means: this clue, these years.

## Part A: clues
**Markets (about 66).** US Treasuries 2, 5, 10, 30 years (returns built from constant-maturity yields: duration, plus yield less bill); 25 share indexes (price, +2.5% dividends, less the local three-month rate); 15 currencies against the dollar (FRED noon rates, plus rate gap where known); 22 raw materials (front futures, daily moves capped at 25%).
**Book.** Clue in [-1, 1] x 10% / own past swing (40-day half-life). Mean over a class, class brought to 10% swing by its own past (250-day half-life), mean over classes. Sizes reset weekly (Friday). A clue public by 16:00 New York on day t trades at the close of t+1. Cost a side: notes 1bp, long bonds 2, currencies 2, shares 3, raw materials 5. Clues are divided by their own past-only spread (at least 3 years) and capped at 2, halved.
**Signs are fixed by economics now.** G growth, I inflation, B bill rate; + is stronger, higher.

| Test | Clue | Bonds | Shares | Foreign currency | Energy, base metals, platinum, palladium | Gold, silver | Farm goods | First look | One final look |
|---|---|---|---|---|---|---|---|---|---|
| A1 | Survey revisions: forecast for the same quarters now less last time | -(G+I)/2 | (G-I)/2 | -(G+I)/2 | (G+I)/2 | (I-B)/2 | 0 | to 2007 | 2008 to June 2025 |
| A2 | Change over 12 months of the local three-month rate (month m used from the end of m+1); 2-year Treasury for US bonds, gold | -US | -local | local less US | 0 | -US | 0 | to 2007 | 2008 on |
| A3 | First prints less an expectation made at home (first-order autoregression on what was known), divided by past misses, added up with a 30-day half-life, growth and inflation apart | -(G+I)/2 | (G-I)/2 | -(G+I)/2 | (G+I)/2 | -G | 0 | to 2007 | 2008 on |
| A5 | 13-week change of net dollar liquidity | 0 | + | + | + | + | 0 | to 2016 | 2017 on |

- **A4 spillover.** For each foreign index, day t+1's close to t+2's close, from the S&P 500 move and the 10-year yield move of day t (both known when the next foreign day opens) and the index's own move of t+1. One shrunken line for all indexes, refitted each year on the past only. Trade the forecast's sign and size, 3bp a side. First look to 2007, final 2008 on. The same day's open to close is shown as an upper bound only: index opens are stale.
- **A6 risk.** 150 markets, each Friday, next week's swing. Base: own swing of 1 week, 1, 3 and 12 months. Added: VIX (level against its year, 1-week change), number of CPI, payrolls and Fed days in the week. Refit yearly, past only. *A6f*: lower forecast error (QLIKE) from 2008 on, errors by month. *A6m*: Sharpe of a plain trend book (mean sign of 1, 3, 12 months) sized by the new forecast less the same sized by the base forecast, 2008 on, after costs.
- **Gate.** A1 to A5 go to the final look only if the first look's net Sharpe has t of 1 or more. A closed gate counts as a failed test. If two or more pass, their equal mix is one more test.
- **Pass** in the final look: one-sided p below its Holm mark. **Fail:** upper 95% limit of the Sharpe below .3, or wrong sign. Otherwise cannot tell. Errors: blocks of 3 months, 4,000 draws.
- **Value for MINT** only after a pass or a lead: Bitcoin takes the sign of foreign currencies (A5: +), gold its own. MINT's size times (1 + clue/2), same average size.
- **Power** (one-sided 5%, 17.5 years): true Sharpe .5: 66%; .7: 90%. First look plus final together: .5: 80%.
- **Controls.** Planted clue (true Sharpe 1 before costs) must be found; the real clues moved in time by random years (200 times) must give nothing.

## Part C3: what to predict
**Trades.** MINT's kind of rule on all non-share markets of the panel (about 150, long side; currencies both sides), 21-session rule: in when the close is above that of 21 sessions before, out when not, filled next close, cost as above. Separate check: 261 shares (today's survivors). One trade = one row; result in units of the swing expected at entry over 21 sessions (R).
**Clues at entry, the same for all targets.** Swing, swing ratio, 5-, 63-, 126-, 252-day moves, distance from the year's high, time since the last trade, last result, share of markets in an up trend, VIX, VIX change, and the macro clues of A1, A2, A3, A5 with their sign for that market.
**Model, the same for all.** Ridge line, clues as past ranks, penalty by past years only, refit each January on trades closed before it, first forecast 2000.
**Targets.** 1 direction of the next 21 sessions; 2 chance of a profitable trade; 3 net profit in R; 4 best less worst point in the trade; 5 trend goes on (one swing up before one down); 6 length; 7 result above .5 R (reward exceeds cost and risk); 8 risk: largest loss inside the trade and swing in the trade.
**Decision.** Each target's forecast is turned into its rank against past forecasts. Abstain on the lowest third, size 1 on the middle, 1.5 on the top; risk target the other way round. Compared with taking all at the same past-measured risk. Value = difference in points a year at a 10% swing, from daily books, out of time.
**Oracle table first**: perfect knowledge of each target with the same decision rule; then knowledge mixed with noise to find the accuracy needed for 1 point a year, for many markets and for MINT's own Bitcoin and gold trades.
**Calibration**: forecast fifths against what happened, for each target.
**C3a (registered).** The profit-type target (1 to 7) that did best on 2000 to 2007 against taking all, 2008 to June 2025. **C3b (registered).** Risk target against taking all, same years.

## Count
Registered: A1, A2, A3, A4, A5, A6f, A6m, C3a, C3b = 9, plus a mix or a remedy test only if named in an amendment before its look. Holm over all of them; Round II's 38 stand beside.
**Remedies.** After a failure: find the cause on first-look years only, change one thing aimed at it, write the amendment, then look once.

## Amendment 1 (after the first look, before any final look)
First look, net Sharpe (error): A1 .46 (.31), A2 .55 (.27), A3 .67 (.39): gates open. A5 .11 (.34): closed. A4 as written .99 (.29), but all of it comes from each index's own move of the day before: indexes hold stale prices (link .05), while the same countries' funds in New York have a link of -.06. The part that comes from US moves makes -.03 before costs. A4 is therefore closed as failed; the profit is not tradable.
**Final look, one time:** A1, A2, A3 and MIX3 = the mean of the three books (each as built). Same settings, 2008 to June 2025. Registered tests are now 10. Beside the block error, a placebo p: the clue moved by random years (200 times).

## Amendment 2 (after the final look at A1, A2, A3, MIX3; before opening the old years)
**Seen, 2008 to June 2025, net Sharpe:** A1 .28 (.29), A2 .39 (.26), A3 .26 (.25), MIX3 .47 (.28, p .046; moved clues p .02). All positive in both halves, none passes ten tests. The cause to attack is proof, not the rule: 17 years cannot show a Sharpe of .4. Remedy: years this project never opened.
**OLD (registered, one look).** The same three clues with the same signs on 1965 to the month before each clue's first look began (A1 to April 1993, A2 to April 1988, A3 to May 1998). Monthly, because old share data are monthly averages.
- *Markets:* Treasuries 1 (2 from June 1976), 5, 10, 30 years; dollar rates from April 1973 of pound, Canada, Australia, New Zealand, yen, Danish krone (stands for the mark, German rates), franc, Swedish and Norwegian krone, rand; 20 OECD share indexes. No raw materials (no free series).
- *Timing:* clue known at the end of month t. Treasuries and currencies earn month t+1 from month-end prices. Shares earn from the average of month t+1 to the average of month t+2, plus 4% dividends less the local short rate.
- *Clues:* A1 from the Philadelphia Fed's survey file from 1968, treated as known at the end of the survey's quarter (true dates unknown); price index of GDP before the CPI question starts in 1981. A2 local short rates (Japan, Italy: central bank discount rate). A3 from the Philadelphia Fed's monthly vintages: payrolls, industrial production, housing starts (growth) and consumer prices not adjusted (12-month rate, never revised), each less a first-order autoregression on that vintage; usable from the end of the vintage month, consumer prices one month after their month.
- *Costs a side, higher then:* Treasuries 3bp, currencies 5bp, shares 25bp.
- *Statistic:* MIX3 as the mean of the books that exist in that month, each class at 10% swing; blocks of 12 months; one-sided p below .05 passes alone, Holm over all registered (now 12) decides. Power for a true Sharpe of .4: about 60%.
**NEWB (registered, one look).** A2 on markets never used: ten-year government bonds of 17 countries outside the US, 1965 to June 2025, from OECD monthly average yields (average t+1 to average t+2, duration of a par bond, yield less short rate), clue minus the 12-month change of the local three-month rate, 3bp a side.

## Amendment 3 (after OLD and NEWB; before any 2008-2025 number of parts C3 and A6)
**Seen.** OLD: .25 (.24), p .14, cannot tell. NEWB: .54 (.17), p .0006, passes; since 1988 .28, and half of it is price trend. C3 first look, 2000 to 2007: no target beats taking all; the least bad is *direction* (-.4 points). Length, largest loss and swing are predictable (links .19, .11, .11), profit is not (-.03).
**Choices for the one final look, 2008 to June 2025:** C3a = target *direction*. C3b = the two risk targets together (mean of both sizes).
**C3c (registered; row 7 of the map, no fitting).** A trend trade that starts when the mean of A1, A2, A3 for that market is above zero earns more (net R) than one that starts below zero in the same quarter. First look +.080 (.047). Statistic: mean over quarters, one-sided. Money line beside it: size 1.5 against .5.
Registered tests are now 13. Shares (261, today's survivors) are a side check, not registered.

## Amendment 4 (after the C3 and A6 final looks; before the numbers below)
**Seen, 2008 to June 2025.** C3a +2.5 points (1.4), p .033. C3b -1.6 (.9). A6f passes (.0407, error .0112), A6m -.2 (.4). C3c +.058 R (.033), p .038; moved clues p .005; money +2.4 (1.0); shares since 2008 +2.0 (.8), but shares 2000 to 2007 -1.0 (.9).
- **C3d (registered, one look).** C3c on trades that start 1988 to 1999, which no C3 run has opened (first look began in 2000), the 182 markets and the 261 shares together; same statistic, clues that did not exist yet count as zero. Power about 40% for the effect seen: a miss proves nothing, a clear minus would count.
- **Remedy A5.** Cause suspected: the Treasury account moves the sum but is a tax calendar, not money. Only Fed assets, same years to 2016; opened later only if t is 1 or more.
- **Remedy A6m.** Cause suspected: a better swing forecast changes the shape of losses, not the mean. Judge falls at the same swing, same books. For MINT: Bitcoin's size times (its present 20-day swing / forecast swing with VIX), limits .6 and 1.5, same average size.
- **Descriptive only, no test counted:** Fed statement words (hard words added less removed, less the same for soft words) against the next 20 sessions; crypto rules in the Federal Register against Bitcoin's next-week swing.
