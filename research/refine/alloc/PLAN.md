# ALLOC: is the money placed as well as it can be? Plan (25 December 2026, before any outcome below was computed)
**Already known to me:** cost/, falls/, decide/, Round III portfolio and smallbook reports, so MINT's record since 2015 is not unseen. Checked first: falls/code rebuilds CORE and GROWTH to the eighth decimal.
**Accident, declared:** the end of a downloaded monthly gold file showed me averages for April to November 2026. The file was cut at June 2025 at once, the original deleted, and no rule below uses them.
**Data** cut at 30 June 2025. New: monthly gold averages since 1968 (public GitHub copy of the World Bank series), T-bills since 1954 (FRED). Daily LBMA and Stooq prices are refused by the network rules.

## Part 1. Bitcoin against gold (choice under uncertainty)
x = share of money in the Bitcoin half; b, g = return above T-bills of each half on its own money, from the bench's own parts (all costs). Account = T-bills + k(x b + (1-x) g). k above 1 is financed at T-bills + .5% (gold through futures), + 1.5% shown.
**Beliefs, fixed now.** Sharpe above T-bills of each half, normal and independent.
- *Outside view:* Bitcoin trend N(.50, .35): decide/ gives .29 for ordinary coins and .99 for a Bitcoin-like one. Gold trend N(.30, .20) updated with the monthly gold rule January 1975 to September 2015.
- *Record* since October 2015 enters with DOUBLE its error variance, because the rules were chosen on these years.
- *Middle belief* = both combined. *Planning belief* = middle belief with both Sharpes cut by one factor so that equal money gives 14% a year. *Sceptic* = .3 and .3. *Record taken at its word* = no shrinkage.
**Decision number:** expected points a year lost at MINT's swing against the best split under each drawn pair (regret), and Sharpe at the middle belief. Robust split = smallest worst regret over the 80% belief region. **Cannot be told apart** = splits whose expected loss against the best is under .5 point, and splits that beat equal money with a chance between 10 and 90%.
**Schemes compared on the record** (risk only, no past returns): equal money; equal risk (static, set once on data to the end of 2019, and moving, last 365 days, monthly); link-aware (best reward for risk at the middle Sharpes with the measured link); downside deviation; 95% expected shortfall; robust split; each at equal swing and at equal worst fall, 91-day paired blocks, January 2020 on and October 2016 on. Holm over the schemes. **Power:** the error of such a difference is 3 to 4 points a year, so the record can only refute a very bad split. Exploratory by the standard. The choice rests on beliefs.
**Other markets (question never asked of them):** MINT's rules on the bench panel (coins and 150 others). For every pair with at least twice the swing: Sharpe of equal money minus Sharpe of equal risk; errors by dates redrawn together. This says whether risk is paid alike in wild and calm markets.
**Rule for changing 50/50:** a new split needs (a) at least .5 point expected gain under BOTH middle and planning beliefs, (b) smaller worst regret, (c) the same sign on the other markets. Else keep 50/50.
Rebalancing between the halves is closed by cost/ part 2 (zone of 2%, all calendars within luck). Not repeated.

## Part 2. Stacked capital
First the map: which dollar may do two jobs at which venue, from public pages (extracts marked). Then three designs on MINT + 200-day bets at full size, "best" costs, fixed now. The futures price of gold contains T-bills + .3% a year (range 0 to .8, my assumption); CME Bitcoin at its measured gap; so money freed by a future earns only what its new job pays above T-bills, minus that spread.
| | Bitcoin | Gold | Freed money |
|---|---|---|---|
| **S-A** no insurance fund | coins and pair on the exchange, coins as collateral (.40) | micro futures, .15 margin and buffer in T-bills | .10 crash-order dollars on the exchange, .35 two-fund reserve |
| **S-B** with insurance fund | same | same | .10 crash, .20 SHRIX or class M, .15 reserve |
| **S-C** no trend on an exchange | CME futures, gold futures, .45 margin and buffer in T-bills | | .10 crash, .20 SHRIX, .25 reserve |
Income levels: crash +.5 (0 to 1), reserve +.5 on its money (0 to 1), SHRIX +3.0 on its money (0 to 6), event bids 0 ($2,000 a year as a labelled scenario), thin pairs 0.
**Main number:** points a year against MINT + 200-day at the SAME costs ("best"), at equal swing, 91-day blocks; then at equal fall; also against the version as recorded. Holm over three. Because income levels are assumptions, a gain is *arithmetic given the income level*; the design is judged by what remains if each income is at the low end, and by the scenarios of falls/out/scenarios.csv (margin left at each company at every step; does anything close by force?).
**Pass:** gain above 0 at equal swing with all incomes at their low end or one of them at zero, no forced sale in any scenario short of company failure, and no larger loss in the exchange scenario than MINT + 200-day.

## Part 3. Frontier
Parts: trend = MINT + 200-day (split from part 1), crash dollars 0 or .10, reserve, SHRIX 0 to .20, T-bills; stacked only if part 2 passes. Grid in steps of 1% of trend. For targets 1, 2, 3, 5, 7.5, 10: (i) best past return with past worst fall under target, January 2020 on; (ii) planning mix = highest middle return with a middle worst fall over 5.5 years at the target; (iii) careful mix = fall kept with 80% chance over 5.5 years. 4,000 histories of 91-day blocks; the trend's level drawn from N(14, 4.6) at full size (90% range about 7 to 22), side incomes uniform over their ranges, 5.5 and 10 years. Exchange failure is not in the falls; its cost of 1% a year is shown apart. Missing: points to 30%, and the Sharpe an unlinked income must have to reach 30% with a middle fall of 1%, and 30% at the target's own fall.

## Part 4. Candidates
Refined Best MINT = costlib "best", "best_outside"; Refined CORE and GROWTH = same holdings as recorded, cheap gold fund, 2% reset zone, real pair costs, coins as collateral where an exchange is used; new placement only from parts 1 and 2 if passed. CORE with and without SHRIX. Original and refined side by side, 1 January 2020 to 30 June 2025, and since October 2015 where the parts exist. Falls inside the day by the method of falls/code/c4_inside.py.
**Checks.** Planted difference found, none on empty data; changing later prices moves no earlier weight; parts add up to the account; margin arithmetic redone by a plain loop.
**Cycles:** up to three, each only after a cause is named.

## Amendments
**1 (after the first table of part 2).** S-C fails: -.1 points at 3% funding, -1.6 at real funding, against the same bets at "best" costs. Cause: the CME price contains 7 to 19% a year exactly while the trend holds Bitcoin; freed money cannot earn that. Correction cycle 2 replaces S-C by **S-C2**: Bitcoin as coins at a US coin broker (costlib "broker" costs, no pair, no future), gold by micro futures with .15 buffer, freed money: .10 crash dollars, .20 SHRIX, the rest T-bills (the coins need .425 at the limit). No fourth design.
**2.** The p values of part 2 say only that the trend part does not move against the design. The income levels are assumed, so the designs are judged by the "points if" table, not by p.
**3 (part 1, added after the first run).** Best split when the book is shrunk (no borrowing), and the Sharpe ratio needed under other links.
**4 (cycle 3).** S-C2 equals plain "best" at 3% funding and is 1.3 lower at real funding: leaving the pair costs what the new jobs earn. Splitting S-A into its jobs shows why stacking is small: gold futures free a quarter of the money, but after the futures spread it earns .1. The only double job that matters is the coins as collateral, which free .10 for the crash dollars. So the simplest form (**S-lite**: full trend at "best" costs + crash dollars from the freed collateral, gold in a fund) is carried into parts 3 and 4 beside S-A. No new test: it is a subset of S-A.
**5 (part 3, before its first run).** Crash dollars in the grid are 0, .04, .08, .10, because the filled orders alone once stood 23% under their cost at a low inside the day (2.3% at .10): for a target F at most F/.23 dollars. The planned trend level is N(14, 4.6) at recorded costs; a second column adds the arithmetic saving of "best" (1.1).
