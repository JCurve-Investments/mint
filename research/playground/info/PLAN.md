# INFO: plan, written 27 December 2026 05:26 UTC, before any result
**Question.** How much of MINT's false-breakout loss could anybody avoid who sees only the past, and does any rule made of existing parts (F1 above all) get closer to that limit than MINT?
**Unit.** One breakout = the first of the four daily books whose 30-day signal switches on while all four were off. Points = percent of the account (Bitcoin is half of it), summed without compounding, above T-bills, funding taken equal to T-bills. Cost of a trade = .08% + 2% of the day swing (as in base.py).
**Prefixes.** Half real (hourly Bitcoin before July 2025 gathered to 6-hour bars with high, low, funding), half made up (wandering swing, fat days, irregular drift regimes of 2 to 300 days). Cut at the switch-on. Each prefix gets four futures: trend, immediate reversal, gradual decline, sideways, with independent noise and a label drawn after the prefix.
**Worlds after the breakout** (drift in units of the day swing; three trend strengths .10 .18 .30; phase lasts at most 300 days, then no drift; counted until 45 days after the phase):
- A: normal noise, constant swing, lengths exponential (means 80 / 10 / 70 days).
- B: lengths log-uniform (trend 15-300, reversal 3-30, decline 20-250), swing wanders, noise t with 5 degrees, a trend ends in a slump of about 10 days.
- C: lengths two-humped lognormal, noise t with 2.7 degrees (very fat tails), swing wanders.
- N: no drift at all; "great trend" is named afterwards (top tenth of 90-day moves). Nothing can be learned.
Share of trends p = .05, .10, .20, .40. The falls of the false futures are scaled so that the expected move after the breakout is zero.
**Best observer.** Exact Bayes filter, truth known (strengths, length laws, swing, tails), not the label. Evidence confidence = posterior with 50/50 start, so the base rate does not pass for knowledge.
**Best policy.** Maximise w x trend profit - (1-w) x false loss with size between 0 and MINT's own size by swing. Without costs holding exactly when the weighted expected drift is above zero is optimal (position does not change information): this is an upper bound. With costs: an entry and exit zone chosen on one half of the prefixes, measured on the other: an achievable value. The truth lies between.
**Truth unknown.** (a) filter of another world; (b) filter fitted by likelihood to 129 breakouts, 20 draws.
**Rivals.** MINT at 30..100%; F1 = size x min(1, 30-day move / (swing x root 30)); F1 with half and double that swing (sensitivity only, never chosen).
**Main numbers.** False loss saved against MINT shrunk to the same trend profit; the same at 90% of MINT's trend profit; gain at equal swing. Errors: over prefixes (paired).
**Mark for F1 "closer to the frontier":** better than shrunk MINT by over 3 errors in A, B and C at p = .20, no loss in N beyond 2 errors, ordinary markets (generators 1 and 2 of the laboratory) not worse than -.25 a year at equal swing.
**Loss split.** Signal x size-by-swing alone, before / after the observer's 90% (and 75%) call; then brake, 200-day rule, band one by one (two orders); costs. Sums exactly.
**Formula.** Break-even share for size and for waiting d days; real p, G, L from episodes_v6.csv (describes, proves nothing).
At most 4 cycles; each new cause is written below first.

## Amendment 1, 27 December 2026 05:33 UTC, after the first frontier table (worlds A, B, C), before anything below was run
Seen: large headroom, F1 saves .26 to .35 points a breakout at p = .20. But plain waiting of 3 or 7 days saves as much or more, and waiting is a closed failure on real prices. The added rivals wait3, wait7, wait14 were in the code before the run, for the formula.
**Cycle 2, new cause to test:** F1 is a delay. A delay pays only because my worlds keep drifting for months after the breakout; it is not a property of breakouts. Predictions: (1) N: F1 and waiting gain nothing beyond costs; (2) with trends of a quarter of the length F1's gain shrinks or turns (world D = A with trend mean 20 days, same mean strength); (3) with laboratory generators 1 and 2 and on real Bitcoin the gain is within error of zero, and waiting is no better than F1.
If (3) shows a clear gain for F1 the cause is wrong.
**Unknown truth, details:** swing read as MINT reads it (20-day half-life), 54 candidate laws x 3 shares, all exponential in length, fitted to 129 breakouts.

## Amendment 2, 27 December 2026 05:40 UTC, after F1, waiting, world N, world D, ordinary histories and unknown truth
Seen: prediction 1 and 2 of cycle 2 held; F1 is within error of zero on real Bitcoin and slightly negative (-.29 (.12)) on real blocks; waiting is clearly negative there. The filter with fitted laws saves as much as the one with true laws, so the headroom does not need the numbers of the world, only its FORM (a drift that stays for weeks).
**Cycle 3, new cause to test:** real breakouts do not have that form; their first days pay at least as much as later ones, so slow learners arrive late. Test: (1) average move by days after the switch-on, real, laboratory 1, worlds A-C; (2) the filter with laws A, B, C, trend weight .2 and zone .02 (fixed now, not tuned) run from switch-on to switch-on in laboratory 1 and in real Bitcoin, against MINT at equal swing. If the filter wins there by over 2 errors the cause is wrong.
**Program fault mended:** a filter with normal noise broke down on fat-tailed days (all weights zero); shocks are now read as at most 8 swings by normal-noise filters. World A unchanged; only "unknown truth" for law A in B changed (.819 to .783); C could not run before.

## Amendment 3, 27 December 2026 05:40 UTC, after cycle 3
Seen: cycle 3's cause held. Worse, it uncovers a fault in my own worlds A to C: they are fair over the whole move but not day by day. False falls are quick and trends long, so the average move is -.09 to -.13 day swings a day in the first three days and above zero after day 30. Real breakouts show +.10 (.05), real blocks +.10 (.01). In A to C mere lateness is rewarded.
**Cycle 4 (last), new cause to test:** most of the headroom and of F1's gain is this timing gift, not information. New worlds fair on EVERY day: false falls last as long as trends (same length law), so the average drift is zero at every age. E = A's noise and exponential lengths (mean 80); H = B's log-uniform lengths, wandering swing, t with 5 degrees; K = C's lengths and t with 2.7. No slump. p = .20. Predictions: waiting and F1 lose most of their gain at equal swing; the frontier's saving at 90% shrinks but stays above zero because the drift can be learned.
