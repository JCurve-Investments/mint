# REVIEW-A of ROUND4: plan (25 December 2026), written before any of my own numbers and before opening the teams' code
Read so far: PREREG, BRIEF, the reports and plans of partials, plan, fulltrend and v2, the external SPEC, SPEC_V2, refine/final and refine/review/b, the bench dd.py, falls/code/base.py, and Round III's one line on rule D2 = PF2. **Teams' code in round4 stays closed until my first numbers are committed** (out/*.json of the first run). All data cut at 30 June 2025 and asserted.
**Engine.** Own, from hourly Coinbase/Binance closes, gold future and gold fund closes, T-bills: MINT and MINT + 200-day in 6-hour steps with SPEC costs. Check: 25.1 / 11.1 (gold future, 2020 to 26 June 2025).
**Taken as recorded** (cannot be rebuilt here in the time): crash orders, fund reserve and insurance fund, daily. CORE's trend is my exchange form, an approximation.
## Claim 1
Simulator: ten years in 6-hour steps, 91-day blocks, starts half since 2015 and half since 2020, compound level of full MINT ~ normal(14, 4.6) and again (12, 4.7), the lower income taken by risk held. Rule: k = min(1, m x (W - (1 - L) x high)/W), checked every 6 hours, in force 6 hours later, traded when off by .02, costs by the holdings of the moment, both legs of the pair included. L 5, 7.5, 10, 15%; m = planned income over T-bills / variance (Kelly) and half and double of it. Portfolios: MINT, MINT + 200-day, GROWTH, CORE, full trend + crash orders.
Rival: a constant size with the same (a) 95% fall, (b) middle fall, (c) 99% fall, (d) average fall below the high, (e) average size, (f) middle return. Shown: mean, middle, 5% end wealth, chance to be poorer than the rival, time with size under .1.
Attacks: independent 6-hour steps and 7-day blocks; Brownian theory (Grossman-Zhou closed form: high = Y*^(L), growth L x theta^2 / 2); 1% a year Bitcoin -50% in one step; hourly gaps; trend that dies at 5% a year to zero, or to a loss; level 0 from the start; T-bills 0 or 4.3; checks daily and weekly; double costs; PF2's own rule (size 2(8% - fall)/8%, 180-day high, on GROWTH) in the same simulator.
Real days: every weekly start since October 2015, to June 2025 and over three years, the rival's size fixed beforehand by the simulator.
**Holds** if the gain at the same bad fall is over 1 point in the honest form (costs, halving day, 12% level) and not negative under the other measures.
## Claim 2
Own Sharpe of both halves with 91-day errors; own coin panel (all Binance coins, dead ones in); the link between the errors of Bitcoin and coins; a two-level normal model solved in one step instead of successive cuts; sensitivity to what is subtracted once or twice. Then level in points at the T-bill rate and funding of 2020 to 2025 and at 4.3%. Then the frontier for falls of 1 to 10%, constant and floor.
**Holds** if 12 lies within 1.5 of my middle and the 90% range agrees within 4 at each end.
## Claim 3
Documents quoted by the team read again; EVENT and FIRST against the original on the team's 90 coins (their downloaded prices, my program) and on the Binance panel; brake on real against shuffled days (blocks of 1 and 21 days), at the same average size.
## Claim 4
Own hourly ledger of SPEC_V2 with 10 points of crash dollars apart: free cash = T-bills + crash dollars - dollars owed. Fall with and without the two episodes, averages of 150, 200, 250 days; daily difference at equal swing with 91-day errors.
## Kinds and power
Claims 1 and 4 (cash) are arithmetic; 2 is a judgement; 3 and the 200-day rule are paired choices with errors near .05 Sharpe and 1.5 points: no profit can be confirmed here. No new skill test is registered.
## Amendments
**A1.** The first ledger of claim 4 booked gold's return a day late (link with the saved series .85). Corrected before use: link .9997.
**A2.** After the first floor run: weekly checks with a 5-point trading band added, because 6-hourly trading costs .5 a year. This form was chosen after looking.
**A3.** The team's code was opened after commit 49b27da1ad. Run later: e1 (planning figures, frontier), a4 (six seeds) and a check of the brake's pooled cost. The frontier for "trend dies" ran out of time and is missing; a2 and a4 cover that case for floors.
**A4.** Not done: hourly gaps enter only as lows inside the 6-hour step, not as separate jumps; the 11.2 inside the day of claim 4 was not rebuilt.
