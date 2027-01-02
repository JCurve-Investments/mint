# keeper, step 2: what to build (written after COST_SEALED.md, before any fall)
**Input.** solve/keeper/fund_daily.csv, 1 October 2015 to 29 June 2025, one row a calendar day: e1 (Bitcoin half, exchange form), fund (Bitcoin half, fund form), held (fund form), tb. Add `held` of bottle2/base_btc.csv (exchange form, hb) and from bottle2/base_gold.csv e1, tb, held (days without a row: excess return 0, held carried on). Excess: xb = e1 - tb, xf = fund - tb, xg = gold e1 - tb. n = 3,560 days.
**Life.** 3,652 days. MINT at size s: r = .04/365 + s(.5 yb + .5 yg) - cf/365 - losses. T-bills 4%. Halves put back daily.
**Level.** yg = xg - kg x held_gold, kg so that the mean of yg over the record is (ln 1.06 - .04)/365. yb = xb - kb x hb, kb so that the MIDDLE ten-year growth a year of full-size MINT in the exchange form, no failures, no extra cost, is the plan (14% or 10%), per world, solved on a separate set of 8,000 lives (seed 999). Fund form: yf = xf - kf x held, kf so that the record mean of yf is the record mean of yb less 2 cv/36500.
**World A (main).** Each life starts on a random day; each day it jumps to a random day with chance 1/60, else goes on, wrapping at the end. Level known.
**World B (harder).** Jumps with chance 1/182; each life's Bitcoin half gets its own level: kb hb is joined by z x .116 / mean(hb) / 365 x hb, z standard normal (5.8 points on the account); on 5% a year of days an extra fall of 35% on the Bitcoin held. The middle is still set to the plan (solved with both in).
**Failures, per day, independent, on top of the plan, same draws in all forms.** Share of the account lost at size s:
| Company | Rate a year | Form: one exchange | two exchanges | funds |
|---|---|---|---|---|
| Exchange 1 | 1.9% | .5 s f | .25 s f | - |
| Exchange 2 | 1.9% | - | .25 s f | - |
| Coin keepers 1, 2 | .5% each | - | - | .25 s x held each |
| Gold keepers 1, 2 | .5% each | .25 s x held_gold each | same | same |
| Broker | .1%, a tenth missing | of what is there: 1 - .5 s | 1 - .5 s | 1 |
f = 1 (everything there is lost) or .5 (half). f = .5 is also close to the form on file: a fused MINT at one exchange with its hedge holds 26% of the account there (next1/practical, 36 less 10 for crash orders). Third case "coins only": loss .5 s x hb (T-bills kept at the broker; 14% on average).
Harsher fund case: one shared failure takes ALL coins (.5 s x held) at 1% a year instead of two keepers; gold the same way at 1% in all forms; broker .5% a year and half of what is there missing.
Lower exchange rates shown: 1% and .5%. After a failure the life goes on at the same share of what is left.
**Costs.** cv grows with s, cf does not. One exchange 0, 0. Two exchanges .05, 0. Funds .17, .20 ($50,000); .17, 1.01 ($10,000, $1); .17, 0 (no commission); -.17, 0 (low); .88, .20 (high).
**Comparison.** Target = middle growth a year of the one-exchange form at s0 (1 or .5) with its failures. Every other form: s solved so that its middle growth is the same (same lives). Then: typical fall = middle of the deepest fall at daily closes from the start value or later high; 1-in-20 fall = 95% point; losing years = share of the ten 365-day years under 0. Report the change of the typical fall in %, of losing years in points.
**Break-even.** With cf = 0, the cv at which the typical fall is exactly 10% smaller.
**Lives and errors.** 8,000 lives x 4 seeds (1 to 4); figure = mean of seeds, error = spread of seeds / 2. Second error for the main cells: the record itself redrawn 20 times in 91-day blocks (same days for all series), everything solved again, 4,000 lives.
**Mark (main test, one).** World A, full size, rate 1.9%, f = 1, funds at the planned $50,000 cost: fall at least 10% smaller at BOTH plans. "Robust" only if also met at f = .5, in world B, and at the harsher fund case. Whatever comes out, the highest status is "partly solved" (six/STANDARDS: simulation alone).
