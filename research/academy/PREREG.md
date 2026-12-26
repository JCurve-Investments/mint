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
