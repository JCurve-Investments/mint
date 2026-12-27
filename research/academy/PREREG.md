# ACADEMY-1 plan, written 26 December 2026, 18:2x UTC, before any new world or correction was run
**Kind of work:** fault finding and engineering on finished rules. Nothing here can prove profit. Only new days can.

## Three banks that never mix
| Bank | Made by | Use |
|---|---|---|
| Training | coordinator, `worlds.py`, generators 1 (91-day blocks of real days) and 2 (fitted model), seeds 7001+ | see weaknesses, build corrections, evolve clones |
| Development | same worlds, new seeds 8001+, segment lengths and sizes redrawn from wider ranges | choose between at most two forms of a correction |
| Hidden evaluation | independent specialist, other mechanisms, kept outside the repository; only its hash is known to me until the corrections are frozen | one look. After it, it is development data |
Then: real history (used up, label "past"), other real markets, the paper tests (untouched).

## Worlds
Every family of AP's section 3 gets at least one world: rising 8, falling 8, sideways 8, recovery 7, regimes 8, Bitcoin with gold 8, extreme futures 7, operations 5, adversarial with feedback 7 (the market looks at MINT's own books and strikes). The list with its numbers is `worlds.py`; it is an assumption, and an average over worlds is **no** forecast.

## Level 1: parts
For each world: what a part adds (whole less whole-without-the-part, at equal swing, loan at T-bills + 1.5%). Parts: Bitcoin trend, gold trend, 200-day rule, brake, corrected brake, size by swing, funding pair, crash orders, reserve (CORE), entry and exit delay, costs, 50/50 split. Forecasts and learning: separate specialist.

## Corrections, one setting each, chosen now for a mechanism found earlier; baseline = version 6 unless said
| Id | Clone family | Correction | Mechanism it answers |
|---|---|---|---|
| P1 | Profitability | coins .375 while the last 30 days' funding is above the T-bill rate, else .30 | the coins are bought for an income that may be gone |
| D1 | Drawdown | brake in proportion: full size down to a 10% loss, falling evenly to half at 20% | a cliff at 15% is crossed again and again |
| D2 | Drawdown | brake released only when the loss is back under 10% | same cliff, other cure |
| T1 | Trend | 200-day rule in proportion: full at the average, half at 20% under it | the rule halves size in the best part of a recovery |
| E1 | Execution | a signal changes only when the 30-day move is beyond half a normal day's swing | flicker trades around zero |
| C1 | Capital | crash dollars .05 while the Bitcoin trend holds more than half size | crash orders and trend are the same bet at that moment |
| C2 | Capital | coins .30 (known, for comparison) | cash cushion |
| I1 | Intelligence | swing measured from hourly moves instead of one close a day | the best forecast MINT has is of swing |
| L1 | Learning | half size while the book's own last 365 days are a loss | notice a dead trend |
| L2 | Learning | half size for an entry after two losing trades in a row that each lasted under 15 days | recurring mistake in choppy markets |
| S1 | Survival | a closed short is reopened only after the refill (known) | reopening loop |
| S2 | Survival | account floor 15% under the highest value of the last 365 days, so that it restarts by itself | the known floor needs a person to restart it |
| G | Evolved clone | the few numbers of the existing rules chosen by evolution over all training worlds | what training alone can reach |
Closed and not repeated: other trend speeds and votes, exits, moving weights, tight bands, resting orders, profit taking, news and chart filters.

## Judging a correction (same seeds, equal swing, error over histories)
**Helps in its target worlds:** +.3 a year or more and over 3 errors, in both generators. **Does no harm:** not worse than -.25 in neutral and sober, no world family worse than -.5. **Transfers:** same two marks in the hidden bank. **Past:** not worse than one error at equal swing, since 2020 and since October 2015. **Other real markets** where the rule can be run on them. All five = "independently supported in simulation", and only then into the portfolios (Level 2). Fewer = rejected, or kept in the ledger with the reason.
The fall is judged beside the return: a smaller fall counts only if the return at equal swing is not lower.
A second or third cycle needs a new cause. At most four cycles a weakness.

## Level 2
Supported corrections one by one and together in versions 2, 3, 4 and 6; Best MINT beside them. Interaction = together less the sum. AP's ten measures.
## Level 3
Ten-year futures made of random sequences of the market families, under several beliefs about how often each comes; all originals and refined versions. Reported as ranges per kind of future, never as one forecast.
## Stops
No rule is changed after the hidden bank is opened, except as a new cycle marked "development data".

## Cycle 1 read (training bank, 68 worlds x 2 generators x 60 histories) and cycle 2, written before its results
Rejected already: D1 (0), D2 (-.2), C1 (0), L1 (-.5), L2 (-.3), S2 (-1.0), I1 (+.1, and the learning specialist shows that meaningless noise earns +.55 since 2020). E1 +.1, not in its target worlds. P1 and C2 +.1 to +.2 everywhere (arithmetic: funding in my worlds is on average under the T-bill rate). S1 silent except in squeezes. T1 +.3 (recoveries +.8, both generators) but -1.0 (.7) on the past since 2015.
**Strongest finding:** the 200-day rule costs +.7 at equal swing over all families and 2.0 in recoveries. Why? A purchase after a deep fall is by definition under the 200-day average, so the rule halves exactly the recoveries. Why does it not notice? It asks only where the price stands, never whether the rise has proved itself. T1 does not answer that (deep under the average it still halves).
| Id | Correction, one setting | Mechanism |
|---|---|---|
| T2 | the halving ends once the 30-day signal has stayed on for 30 days in a row | the rule doubts a start; a rise that has lasted is no longer a start |
| OP | P1 and S1 together | operational package |
| G | evolution over the training worlds: look-back 15 to 60 days, slow average 100 to 300, swing target .2 to .8, brake .08 to .40, no-flicker zone 0 to 2, crash dollars 0 to .15, 200-day rule on/off/T1/T2; mark = mean over the ten families of the gain at equal swing; three independent runs | what training alone reaches, and whether it transfers |

## Cycle 2 read and the development run (written before it)
T2: about 0 everywhere, because a rise that has lasted 30 days is mostly above the average already. Rejected. T1 and dropping the rule: 0 to +.02 (.05) Sharpe on ten coins, +.007 to +.010 on 419 other markets, -1.0 (.7 to 1.0) on the past.
**E1 is the surprise:** no gain in its target worlds, but +.037 (.004) Sharpe on 419 other markets and +.049 (.049) on ten coins; past -.3 (.7 to 1.1). It goes on.
Evolution: all three runs switched the 200-day rule off, wanted a zone of .25 to .5 and two of three the shortest look-back allowed (15 days). Training gain 2 to 4. Suspicion: the worlds' own leg lengths. GC = the mean of the three (look-back 19, no 200-day rule, target .42, brake .17, zone .38, crash .10).
Development bank (seeds 8001+, wider ranges): 6, 2, no 200-day rule (N2), T1, E1, E1 with N2 (EN), OP, G1, G2, G3, GC. **Then frozen for the hidden bank: whatever passes here, and in any case N2, T1, E1, EN, OP and GC**, so that failures are measured too. No number changes after this.

## Freeze, 26 December 2026, before the hidden bank was opened
Development bank repeats training: N2 +.6, T1 +.2, E1 +.1, EN +.7, OP +.2, GC +.8, G1 to G3 +.8 to +1.3 (mean over families). Frozen and sent to the hidden bank, 48 histories a world, one look: job `hidden` in run.py (code hash = this commit). Expected by me: OP holds (arithmetic), N2 holds partly, evolution fails outside worlds with short legs.

## Hidden bank read (one look, 30 worlds, 48 histories; now development data) and Level 2, written before Level 2 was run
Mean gain over families: N2 +.44, T1 +.16, E1 +.12, EN +.61, OP +.15, GC +.79, G1 +1.41, G2 +.23, G3 +1.22. So training transfers between simulators. **It does not transfer to real prices:** GC -2.7 (3.1) and -1.3 (2.4) on the past, -.17 to +.05 (.2) Sharpe on ten coins, +.01 to +.02 (.02) on 419 markets. Two simulators can share one mistake: both draw rebounds as legs of one to two months. Evolved clones rejected. N2 cannot be told: both banks for it, past against it (-1.1 (1.0 to 1.6)), other markets 0 to +.01.
E1 on 419 markets, costs switched off: .132 against .134, so all of its gain is saved cost and none is signal. Kept as an operational improvement, size about .1 a year. OP is arithmetic: kept as operational. No correction met all five marks as a profit improvement.
**Level 2:** for versions 2, 3, 4 and 6: corrected brake (B), E1, OP one by one and together (R = all three; CORE has no OP), new seeds 8501, and the past. **Level 3:** versions 1 to 6 and R2, R3, R4, R6, ten years, seeds 9001.

## Three independent reviews, and the repair run (written before it)
Review A (own engine): versions 6 and 2 rebuilt at 27.3/9.6 and 26.4/11.9. OP is worth about 0 at real past funding; E1 0 to +.1; the gain of dropping the 200-day rule depends on how a market is made (-.1 in A's own markets). Review B: tables right; training seeds leave out the world (errors 2 to 4 times too small); both banks lean against the 200-day rule; gold paid T-bills in 56 of 68 worlds; many_cycles and v_shape too smooth; operations kept the kind 2020-25 drift; two world types missing. Review C: history rebuilt; the brake costs .6 (.7) and the 200-day rule earned .8 (.8) a year at equal swing on the past, so "both cost" is withdrawn.
**Repair:** worlds2.py lists the changes. 69 worlds x 2 generators x 40 histories, seeds 7501 with the world in the seed: versions, all parts, T1, E1, OP, I1, D1, S2, GC. Ten-year futures again (seeds 9501+). These replace the first Level 1 and Level 3 tables in the report. No rule changes. Errors are given over worlds. The lean against the 200-day rule cannot be repaired without choosing the answer, so nothing about that rule is concluded from made-up markets.
