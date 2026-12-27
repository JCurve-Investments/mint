# Independent review B of ACADEMY-1, 26 December 2026
Paper only. Real data to 30 June 2025. Own scripts and outputs are in this folder.

## Claims
| Claim | Theirs | Mine | Verdict |
|---|---|---|---|
| Family means, versions 1 to 6 | no figure was given to me | training return 8.8/10.7/7.2/8.7/9.4/9.8, typical fall 16.8/15.2/7.5/12.4/13.9/14.0; hidden 6.0/7.3/5.4/6.1/6.5/6.8 and 15.4/14.4/7.6/12.1/13.6/13.7 | computed, by family in recompute.txt |
| Hidden gains (error over histories; over families) | N2 .44, T1 .16, E1 .12, EN .61, OP .15 | .44 (.05; .12), .16 (.03; .04), .12 (.04; .04), .61 (.06; .10), .15 (.02; .01) | arithmetic right |
| Evolved clones, hidden | GC .79, G1 1.41, G2 .23, G3 1.22 | .79 (.11; .42), 1.41 (.14; .55), .23 (.10; .22), 1.22 (.14; .54) | means right; GC and G2 not separable from zero over families |
| Level 2 | R2 .19, R3 .14, R4 .30, R6 .17 | .19 (.05), .14 (.05), .30 (.06), .17 (.04), over families; interactions 0, +.01, 0, -.01 | right; parts simply add |
| E1 is worth about .1 a year | +.12 | hidden 3 errors, but Level 2 on new seeds .015 to .029 (.02 to .05); past -.3 (.7 to 1.1) in version 6 | not reliably different from zero in MINT |
| OP is a gain | +.15 | training funding averages 2.6%, hidden 4.3%, real 2020-25 13.5%; with real funding OP is -.01 (.02) | consequence of the funding assumption |
| Clones do not transfer to real prices | GC -2.7 (3.1), -1.3 (2.4) | the past is about one error from the simulated +.8 as well as from zero | not shown to transfer; failure not proven either |

Errors by world (spread inside families, 30 worlds): N2 .20, T1 .09, E1 .08, EN .18, OP .03, GC .66, G1 .65, G2 .41, G3 .70. By this measure E1's +.12 is 1.5 errors: not distinguishable from zero. OP, EN and N2 are; T1 barely; G1 about 2.

## Faults, by severity
**High**
1. Training seeds leave out the world, so all 68 worlds of a history are the same raw path, reshaped (paths.txt; the same spikes on the same days). Averaging worlds within a history first, on 40 development histories, the error is about 4 times the one from independent worlds for N2 and GC (.19 against .05, .37 against .09), 2 to 3 times for T1, E1 and OP. At 120 histories: N2 .11, GC .22, T1 .04, E1 .035. The hidden bank seeds by world and is free of this.
2. The banks lean against the 200-day rule. Bitcoin's yearly pace while the 30-day signal is on, under / above the average: real 28 / 149 (difference -121, error 76); training 78 / 57; hidden 73 / 13. Neutral worlds have the real order (59 / 113; 85 / 96); the scripted rebounds reverse it. N2's gain is therefore largely built in. The real difference is itself only 1.6 errors.
3. Gold is set to earn exactly T-bills in 56 of 68 training worlds; really about 11% a year since October 2015. "No gold trend +.31" follows from that and says nothing about gold.

**Medium**
4. many_cycles (version 6: 35% a year) and v_shape are artificially smooth: 30-day variance ratio 2.4, real three-year spans .9 to 1.3. Without many_cycles version 6's extreme family falls from 11.2 to 7.2. The 20% in operations is not a stress result: the price is the unforced 2020-25 drift, as in neutral (21.7).
5. flash_crash also keeps that drift, and lifts the falling family (version 6: 5.5; without it 4.4).
6. brake_edge does not sit on the threshold: the book is braked 92% of days and crosses 2.4 times in three years, against 7.3 in neutral. Paths are one-way declines. Hidden brake_trap works (11.3).
7. Memory of volatility at 40 to 60 days is .01 in training and .04 hidden, real .09.

**Low:** worst day about -17% in neutral worlds (real -39.5%); stagnation fixes only the end point (paths from x.5 to x2.8); squeeze ends as high as x198.

Swing, daily tails, 30-day persistence (.10 against .09) and the weekly gold link (.14 to .16 against .15) are fair in neutral worlds. Hidden 30-day trend Sharpe is .7 to 1.2, real 1.4 (their table): cautious.

## Shared rebound legs
Test (legtest.py): same falls and rebounds, only the days per leg changed, on both simulators, 24 histories each. GC gain, training / hidden mechanisms, errors about .5:
| fall, rebound days | GC | GC with look-back 30 |
|---|---|---|
| none scripted | -1.6 / +.8 | +.2 / +.5 |
| 20, 20 | 12.6 / 15.4 | .7 / 1.2 |
| 45, 45 | 14.2 / 15.2 | 7.0 / 7.1 |
| 90, 90 | 3.6 / 5.5 | 4.1 / 4.4 |
| 150, 150 | .3 / .8 | 1.0 / .8 |
| 45, 200 | 2.2 / 4.1 | 2.2 / 2.3 |
| 200, 45 | 1.3 / 1.8 | .9 / 1.5 |

Supported for the simulators, with a correction: the fall must be quick too, not only the rebound. Over worlds, GC gains +5.3 where short legs are scripted and -.1 elsewhere in development; +1.9 (1.3) and +.7 (.3) in hidden, so there not all of it is legs. My sorting of worlds was by hand, after seeing the results.
Not supported as the full reason for the real failure: real 25% legs are short too (median 78 days up, 41 down; worlds 82 and 74). Regular repetition is a likelier difference; I did not test that.

## Coverage
By the code nearly every listed type has a world. Missing: storm to calm as a switch (only gradual calming), and a Bitcoin-gold link that changes sign or strength on purpose (hidden regime A varies it mildly). Nominal: brake threshold in training, stagnation, flash crash as a "falling" market. Funding reversals exist, from a level far under the real one.

## Not checked
Level 3 results, the engine and ledger code, crash-order income, transfer.csv's source data, learn/ and history/, whether the hidden bank was really unseen (its hashes match), most paths (24 worlds drawn, 3 histories each).
