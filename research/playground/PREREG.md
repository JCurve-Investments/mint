# PLAYGROUND-1 plan, written 27 December 2026 before any new world or correction was run
**Nature:** fault finding and engineering. Nothing here can prove profit. Baseline reproduced first: false_breakouts world -10.4% a year, typical fall 32.5%, 80 histories (known result).
## Banks
| Bank | Mechanisms | Use |
|---|---|---|
| Training, seeds 11001+ | A blocks of real days with random lengths (days to months, 2015-2025, March 2020 included); B semi-Markov regimes with log-uniform lengths from 2 to 700 days, bursts of swing, fat days; C many-speed swing with drifts of four speeds and self-exciting jumps; D crowd model (trend followers, value buyers, borrowed longs that are force-sold) | build and practise |
| Development, seeds 12001+ | same mechanisms, wider ranges | choose between at most two forms |
| Hidden exam | another specialist's mechanisms, families not named to me, outside the repository until the freeze | one look |
| Adversary | after the freeze, attacks each frozen refinement | reported, never used to choose |
Then the used-up past and real markets where nothing was chosen (ten coins, 419 others).
## Playgrounds: A false breakouts, B recoveries, C crashes, D sideways, E learner (specialist), F combinations. Severity 1 to 3. "Fair" worlds: after a breakout the expected move is zero, so nothing can be learned from regularity. "Hostile": most breakouts fail.
## Corrections, one setting each, chosen for a mechanism
| Id | Family | Correction | Mechanism it answers |
|---|---|---|---|
| F1 | False breakouts | size in proportion to the 30-day move until it reaches one usual 30-day swing, full size beyond | at the crossing of zero the evidence for a trend is nil, yet the rule jumps to full size |
| F2 | False breakouts (memoriser, positive control) | half size after four signal flips in 90 days | should win only where false starts repeat regularly |
| R1 | Recovery | the brake's peak is the highest of the last 365 days, not of all time | an old peak keeps the size halved in a new market |
| R2 | Recovery | the brake reads a shadow book that is never braked | the halved book needs twice the rise to get out of its own brake |
| C1 | Crash | swing = the larger of the 20-day and a 5-day half-life reading | the size stays large for weeks after a storm begins |
| C2 | Crash | crash orders rest 5 days after a crash day that lost money | falls come in clusters |
| S1 | Sideways | no-flicker zone of half a day's swing (E1 of the academy) | known operational saving, for combination |
| K | Control | version 6 at a smaller size; random halving with the same average | what mere caution gives |
At most four cycles a weakness, each with a new cause, written here first.
## Marks (gain at equal swing against version 6, error over histories)
1. Target playground: +.3 a year or more and over 3 errors, same sign in all four mechanisms.
2. No playground worse than -.5; ordinary markets not worse than -.25.
3. Great winners (top tenth of baseline trades by profit): at least 90% of the profit kept, at the correction's own size.
4. The worst fall not deeper than that of version 6 scaled to the same return.
5. Hidden exam: marks 1 and 2 again.
6. Past since 2020 and since October 2015: not worse than one error. Ten coins and 419 other markets: not below zero by more than one error.
All six = "supported in simulation" and goes into the four versions. Fewer = kept in the ledger with the reason. Corrections = 7 plus later cycles; Holm over them is given beside any claim on real prices.
## Stop
No rule changes after the exam is opened. More histories only while the error is over a third of the effect in question.

## Cycle 1 read (05:53 UTC, training bank, 26 worlds x 160 histories, severity 1; 80 at severity 2) and cycle 2, written before its results
Autopsy first: the academy's false-breakout world was clockwork. The same falls and rises with irregular lengths cost 3.6% a year with a fall of 18%, not 11.0% and 33%. With regular cycles near 30 days the signal is simply upside down (Bitcoin -83 log points a year while on, +83 while off).
**F1** +.44 (.12) in A, +.56 in D, but -.39 in B, and keeps only 71 to 83% of the great winners. Why: it is a delay (specialist INFO: 3- and 7-day waits do the same) and true trends pay in their first days too. Rejected as registered. **F2** fails even in A: irregular false starts leave no count to recognise; confirms that the academy's clones learned a clock. **R2** 0. **R1** +.4 crashes, +.2 ordinary and combined, -.5 sideways: it is more size, not better timing (winners kept 115%, losers too). Fails mark 2 narrowly. **S1** -.2 in A and B, +.2 in D: the academy's "+.1 everywhere" does not hold here. **C1** is the surprise: +.46 (.07) A, +.43 (.08) ordinary, +.2 D and F, 0 in C, where it was meant to help. **C2** +.77 (.03) in C, 0 elsewhere.
A fault of the ruler: a calmer rule is lent money at 1.5% above T-bills to reach equal swing ("small" loses .5 by that alone), and crash dollars don't shrink with it ("small" -1.85 in C). From now on a second reading stands beside it: the wilder of the two is made smaller instead (no loan).
| Id | Correction | New cause it answers |
|---|---|---|
| C1P | placebo: the same cuts as C1, taken from 180 days earlier | is C1 information about now, or only less size? |
| C1S | size by the mean of the 20-day and the 5-day reading | does the gain need the asymmetry (quick to cut, slow to return)? |
| N | no crash orders at all | is C2 a cure, or are crash orders just bad in these worlds? |
| CR | C1 with C2 | they answer different losses (trend size, crash orders) |
| CRR | C1, C2 and R1 | C1 gives up some of the winners; R1 returns size when an old loss is forgotten |
| F1R | F1, C1 and R1 | F1's fault is lost winners; the other two may pay for it |
Choice for development: at most C1 or its better form, C2, CR, CRR, F1R. After development everything is frozen; F1, R1 and S1 go to the exam too, so that failures are measured.

## Development read (seeds 12001, severity 1.5, 160 histories) and freeze, 05:55 UTC, before the exam was opened
Placebo C1P: 0 where C1 gains, so C1 reads something about now. Size falls when a storm begins and stays down while it lasts. Development repeats training: C1 A +.30 (.08), ordinary +.48, D +.20, F +.23, C -.07; C2 +.63 in C; CR = their sum, winners kept 93 to 96%; CRR +.3 to +1.1 but -.13 sideways, deeper own falls; F1R +.2 to +.5, winners 84 to 91% (mark 3 missed).
**Frozen (rules.py of this commit): CR = C1 + C2 is the one candidate.** CRR is the reserve form. F1, R1, S1, C1, C2, C1S, F1R go to the exam only to measure. Expected by me: CR holds at about half (+.1 to +.3), C2 depends on whether crashes cluster and on the crash-order model, and on real prices C1 will be within the error (one path; noise in the swing reading alone moves it by .5).
Exam: 24 worlds x 200 histories, one look, version 6; judged by family and by the five mechanisms (h % 5).

## Exam, past and other markets read (05:58 UTC); cycle 3, written before its results
**CR failed the exam's mark 1:** false breakouts +.06 (.05); C1 alone -.09. C1's gain in my worlds came from storms that last; the exam's storms are shorter. On the past C1 -1.35 (.83) since 2020, +.6 (1.1) since 2015; ten coins and 419 others 0. Rejected.
**C2 passed in crashes** (+.41 (.02), all five mechanisms) and is silent on the past: the worst real crash-order day since 2020 lost .3% of the crash dollars, so the rule never acted. It is insurance against a loss that is only assumed.
**F1 surprised:** in the exam +2.0 (.1) in false breakouts and +1.5 sideways, all mechanisms, ordinary +.5; on the past the losing trades cost half as much (18.4 to 8.9 points since 2020), the worst fall 7.8 instead of 9.6, but only 88% of the great winners' profit is kept (73 to 84% in made-up markets) and 419 other markets say -.046 (.013) Sharpe. Fails marks 3 and 6. **R1** -.5 to -.8 in sideways and false breakouts: rejected.
**Why does F1 lose winners (why_f1.py)?** Two different losses: before the move first reached a usual swing (winners give up 13 to 26% of their profit, losers save 17 to 38), and in pauses later in the same trade (winners give up 6 to 10, losers save only 4 to 11; on the real past 7.3 against 1.4). Doubt is right for a start and wrong for a trend that has already proved itself.
| Id | Correction | New cause |
|---|---|---|
| F1L | F1 until the move has once reached a usual swing in this trade; from then on the unchanged rule until the exit | the doubt was never lifted |
| F1L2 | F1L with C2 | for the versions with crash orders |
No setting is new. Same marks. Training seeds 13001, development 14001. The exam is now development data; the final test is a new bank built by the adversary, who sees F1L's code, plus the old exam's unused histories (1000+) as a second reading. The real past was seen while finding the cause (the 7.3 against 1.4), so it can't confirm it. This is the last cycle for false breakouts: a further change of the start would be a trend speed or a wait, which are closed.

## Cycle 3 read (06:00 UTC), and the last runs, written before their results
**F1L rejected:** -.56 (.10) and -.41 (.12) in false breakouts, and winners are not better kept (76 to 85%). My diagnosis was half right: pauses cost winners, but a proven trend that weakens is also where failed trends are lost, and lifting the doubt puts full size on exactly at the top of short rises. False breakouts are closed: size at the start can only trade losers against winners.
Last runs: (1) brake and 200-day rule in a 2 x 2 square, with days on which both act, all banks (question of the brief, no candidate); (2) the ladder of plain size and F1 in the academy's 33% market, its irregular twin and all banks: what each point less of fall costs; (3) the four versions, each unchanged, with C2 where it has crash orders, and with F1 + C2 as a protective form ("shield"), in training, exam and past, Bitcoin only and gold only beside the whole.

## Closing, after the three reviews (27 December 2026)
No correction met all six marks. Changed after review: verdicts of F1 and C2 lowered, the regular beat's share stated as about half, errors read between worlds. The academy's reopening repair was run in versions 2, 4 and 6 (not registered before; an operational check): 1 of 26,880 histories changed. No further cycle: the remaining losses come before the outcome can be known.
