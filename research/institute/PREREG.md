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

## Read of cycle 1 (80 histories a world, 78 hard and 6 ordinary world-banks) and plan of cycle 2, before the past was looked at
Against a smaller E1 at the same typical fall, hard worlds: gold brake at 4.5% **+.25 (.07)**, average of settings with gold +.11 (.03), gentler gold +.11 (.05), clip +.03 (.03), floor 0, wide -.17, hump -.19, own -.24, att -.44, port -.74, corr -1.67, macd -2.66.
Causes and corrections to test:
- **macd**: its strength is 1.2 to 1.75 swings wide, so it is at full size sooner, and 32/96 stays in after the turn. Test: divided by 1.5 (macdD); and faster speeds 4/12, 8/24, 16/48 as well (macdF).
- **corr**: "year still up" is also true at the start of every bear market after a rise. Test: only above the 200-day average and a quarter size (corr200).
- **port**: adds up to a quarter in calm markets, just before crashes. Test: only downward (portD).
- **gold brake**: works because 15% never acts on a book with a 12% swing target. But this may only be "less gold". New rival: only gold smaller (g). Neighbours 3% and 6%, and the average of 3/4.5/6 with three half-lives (gsets45).
- Joined: J1 = settings averaged for both; J2 = J1 + clip; J3 = J2 + gentler gold; J4 = gold brake + clip.
New histories (80 to 159). Same rule to go on, now with three rivals.

## Read of cycle 2 and of the past; plan of cycle 3
- Gold brake 4.5% again +.27 (.07); J1 +.37 (.08), J2 +.39 (.08), also against the rivals with only Bitcoin (+.25, +.27) and only gold smaller (+.29, +.30); above zero in each bank; ordinary +.70. **At equal swing only +.05 to +.11, so the gain is in the shape of falls.** On the past: J1 -.06 / -.35, J2 -.13 / -.54 at equal swing (error .6 to .8), worse at the same worst fall. Meets the rule to go on, but the past gives no support.
- macdF -.77: a third of the first loss remains. Shorter speeds and the right scale repair two thirds. The rest: crossovers turn later than plain lengths after a sharp top. Closed. corr200 -.43, past -1.6 since 2020: closed. Pullbacks above the 200-day average are not worth holding.
- **portD** (cut the whole account when its expected swing is above its past mean) is the opposite case: past +.8 / +.7 (.7, .5) at equal swing, made-up -.15. hump and att: good since 2015 only, bad in made-up markets.
Cycle 3 asks why portD differs: too slow (pFast, half-life 10), too noisy (pSlow, 40), or cutting ordinary days (pHigh: only above 1.25 times the mean, down to half). And joined with J1 (J1D, J1H) and the averaged settings (setsH). New histories 160 to 239.

## Read of cycle 3 and FREEZE (written before bank 5 was opened by anyone but its builder)
- **portD**: -.12 (.07) hard, -.34 (.13) ordinary. Speed (10, 20, 40 days) makes no difference; cutting only high swings is worse. So neither delay nor noise is the cause. On real prices the reward per unit of swing was lower in wild times even after sizing; made-up markets do not have this, and in funding, exchange and crash markets the cut comes after the loss. On the past +.8/+.7 (.7/.5) at equal swing but -1.5 since 2020 at the same worst fall. **Inconclusive; preserved, not frozen as candidate**; beside for description.
- Third fresh set of histories for J1 +.28 (.07), J2 +.34 (.08).
**Frozen:** J1 = E1 with every setting averaged: Bitcoin 9 settings (half-life of swing 10/20/40 days, long average 150/200/250 days, brake 10/15/20%, arranged so that each pair meets once), gold 9 settings (half-life 10/20/40 x brake 3/4.5/6%). J2 = J1 + daily moves cut at 3 swings in the signal. gb = E1 with only gold's brake at 4.5%.
**Main question:** J1 against a smaller E1 at the same typical fall in bank 5, hard worlds: two errors, against each of three rivals (all, only Bitcoin, only gold smaller); ordinary not below one error. Holm over J1, J2, gb. 150 histories a world, one look, exam5 sha256 28a494cf5d0d2753.
Expected: +.2 to +.4. Even if passed, the class can only be "promising risk improvement", because the past at equal swing is -.1/-.35 (.6/.8).
**Second examination:** the guard "shrink to the believed ratio" in exam5long (sha256 7473a470baa90aa8), 60 histories in each of L1 to L6, rules as in learn_predict/REPORT.md. Mark, as its builder proposed before: above two errors over all six together at equal swing, and no more than .3 lost in L1 and L6.

## Read of the hidden examination (one look, 150 histories a world)
- **J1 fails:** hard +.12 (.10) against a smaller E1, -.09 (.11) against only Bitcoin smaller, -.03 (.03) against only gold smaller; ordinary +.35 (.02). J2 +.19 (.11), fails. gb -.04 (.09), fails. portD (description) +.14 (.09) at the same fall, +.21 (.08) at equal swing.
- **The guard fails:** -.41 (.015) at equal swing over six kinds of ten-year markets, negative in every one, also where the premium dies (-.39). More than .3 is lost in L1 and L6.
- **E1 stays the strongest form.** Nothing is adopted. No more forms go to bank 5; it is spent.
Description planned now: J1 by family and part; the ceiling (what if the best of 13 forms were known for each kind of market, chosen on half of the histories, scored on the other half); E1's place among its nine neighbouring settings on the past; the fusion adversary's 12 hostile worlds; why the guard loses where the premium dies.

## Corrections after the independent review
- Guard: my measure matched swing inside each history, which punishes any rule that cuts after losses. Pooled as its builder did: **-.13 (.03)**, L1 -.22, L6 -.11, and -.49 (.13) at the same typical fall. It still fails (mark: above zero by two errors). At "strength 0" E1 still earns a ratio of .68 to .78 in these worlds, so real decay is **not tested**. Status: not passed, inconclusive.
- "CFM fall formula" for gold's 4.5% brake is wrong: it is our own scaling of E1's 15%/40% to gold. CFM's formula gives 18%.
- Goulding and others report worse returns after corrections; our test agrees with them.
- port/portD saw later decisions of the same day, up to 18 hours early. Removing it slightly helps portD; it stays inconclusive.
- macd was also run by the reviewer with Man's published size curve: -1.16 (.42).
- All three rivals must be quoted; "all smaller" alone flatters.
- After the exam, description: average of nine Bitcoin settings alone ("sets") +.15 (.04) / +.10 (.04) / +.12 (.06) against the three rivals in bank 5, +.08/+.02 and +.07/+.03 before, past +.14/-.16. Seen after opening: a hint of about .1 a year, no candidate.
