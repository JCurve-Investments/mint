# INSTITUTE-1 plan, written 29 December 2026 before any candidate was scored
Baseline E1, rules in fusion/REPORT.md section 8. Three rivals: E1 with everything smaller (k), E1 with only Bitcoin smaller (kb), X1.
**Candidates, one published method each, constants as published or stated by the literature teams, none tuned:**
| Name | Method (source) | Weakness aimed at |
|---|---|---|
| own | each day's move divided by the swing known the day before (CFM) | old swings distort strength |
| corr | half size when the 20 to 40 day trend is down but the year is up (Goulding, Harvey, Mazzoleni) | missed recoveries |
| macd | three crossover speeds 8/24, 16/48, 32/96 in place of five lengths (Man AHL, Baz and others) | one kind of trend measure |
| wide | lengths 10,20,40,80,160 (spread of speeds, common practice) | one speed |
| ggent | gentler start for gold | weak gold trends |
| floor | swing never under its own 5% point of 500 days (Carver) | too large when calm |
| hump | smaller when the move is over 1.4 swings (Man AHL response) | late, stretched trends |
| att | smaller when swing is high against its long past (Carver) | storms |
| gb | brake line in units of swing, gold 4.5% (CFM fall formula) | gold brake never acts |
| clip | daily moves cut at 3 swings in the signal (own idea on jump-robust estimates) | one jump holds the signal up |
| sets | average over 9 settings of half-life 10/20/40, average length 150/200/250, brake 10/15/20% (forecast combination) | settings picked by the past |
| setsg | the same, gold too (9 pairs of half-life and brake) | same |
| port | whole-account swing target with the link between both halves, .75 to 1.25 (Harvey and others) | both halves fall together |
From the other teams: K1 (transfer zone 2%) as housekeeping; "believed ratio" guard, own examination with ten-year worlds.
**Development:** three banks made by three different builders: fusion/scen.py (28 worlds, new seed) and the two spent banks exam3 and exam4 (development only, never evidence again). 14 histories a world and bank.
**Goes on if:** gain against the smaller E1 at the same typical fall over two errors (between worlds) on the hard worlds of all banks together, above zero in each of the three banks, ordinary worlds not below zero by over one error, and past (mean of six order hours, equal swing) not below zero by over one error. 13 tries: a chance pass is likely for about one in five studies without the "each bank" rule.
**Cycle 2:** causes of failure, then combinations of those that pass. **Freeze at most three. Exam5** (new builder, new mechanisms, sealed): one look, one main question, Holm over the frozen ones. Mark as in fusion: two errors in hard worlds against BOTH rivals (k and kb), not below one error in ordinary ones; past must not contradict.
Expected: gains of 0 to .5 a year; most candidates fail.
