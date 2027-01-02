# Builder A, fourth-cycle mix. Written 2 January 2027 before the first number of this mix
Spec: solve/MIX_SPEC2.md, unchanged. I do not open solve/mixB or solve/mix2B. Simulation is no evidence of profit. Nothing from July 2025 on.
**Known before writing:** my own first mix, where the line "without disaster bonds" gave -7.9 / -1.8 (14%) and -16.7 / -3.5 (10%). So pair + month end is not new; only the crash orders are. By hand I expect the planned reward near .43. I have read grand3/crash, grand3/review/crash and the round4 reports on the .30.

## Same as solve/mixA/PLAN.md, points 1 to 3, 5, 6, 8, 9, 10, 11, 13, 15, 16, 17, 18
World, 6 seeds of 8,000 histories (fresh: 11 to 16), calibration, links, shared day on top (MINT 3% at full size, pair and month end a third of their yearly swing), pair, month end, comparison, marks, errors, redraws (seeds 11 to 16). Same program (solve/mixA/simA.py), extended.

## Settled for the crash orders
1. **Shape:** grand3/crash/out/daily_bo.csv, form C on coin pairs 1 to 100 (b_C), January 2020 on (the spec's start). Each simulated day that comes from 2020 or later takes the crash result of the SAME real day, so the link with MINT is the measured one. Days from before 2020 take 91-day pieces of the record drawn at random. Scaled by one factor; zero days stay zero, clusters stay.
2. **Plan:** net .30 a year on the account. The crash without rebound (3% of the account on the shared bad day, chance 1 in 3,650 a day) costs .30 a year, so the other days must earn **.60**. The spec says "lower the other days"; from the record (about 2 for 6%) they are lowered, but to .60, not to .30. The third-of-a-swing rule is not applied to crash orders on top.
3. **Doubt of the true level:** .18 a year on the account (round4: .3 for 10%).
4. **Exchanges:** MINT's failure as in mixA (1.9% a year in all, 17% of a full-size account, Bitcoin money only). On that same day the first crash exchange takes 2% of the account. Two others fail apart, 1.9% a year each, 2% each. All on top of the plan. Crash money is put back at once.
5. **Idle money** for the month end: 1 - .5 x held - 6% - 25% when the pair is in, at most 40%.
6. **Planned reward together:** planned points (.53 x .25 + month end + .30) over the yearly swing of the sum, all rare losses in the swing. Costs on top (shared day, failures) taken off in a second figure.
7. **Ten worst months (mark):** since October 2015 as before, crash orders from January 2020 at plan (.30 a year). Shown: window January 2020 on, at plan and as recorded (6% of the b_C record).
8. **Orders:** month end 24, pair 54 + 5.3 switches; none for crash orders.

## Attempts to break it, fixed now, one change at a time
a. the crash without rebound comes on top of the plan; b. it takes all crash dollars, not half (inside); c. once in five years instead of ten (extra one on top); d. crash orders also lose half on the extra 35% Bitcoin crashes that MINT's world already holds (5% a year); e. one dollar token: all three crash exchanges fail together; f. failures twice as frequent; g. crash plan .06 (dear fees) and 0; h. month end .18, .26 and 0; i. link .2, .3; j. $1 orders at $10,000 and $50,000; k. six redrawn pasts; l. shared day costs pair and month end half a swing. m. mean lowered by a constant each day instead of by a factor. A mark "breaks" if it is missed in either comparison.
One try. No size changes.
