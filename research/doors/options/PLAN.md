# OPT-DOORS: limited-loss shares beside MINT, and where the option surface pays. Written 2 January 2027 before any result of this folder

## What was done before, what is new
| Earlier | What it was | New here |
|---|---|---|
| barrier/optq, barrier/review | SPY, QQQ, IWM at real bid and ask, 20 to 45 days only: a strip with wings (+.02 (.08)) and a condor (+.04 (.21)), 2017 on OPENED | single parts of the surface by distance, length (7 to 365 days) and side; buying as well as selling; packages with shares |
| barrier/third, SECOND.md | plain shares F1 beside MINT: misses both marks; break-even in a joint disaster | the disaster cut off by options at real prices. Never tested |
| round4/income_trad T1 | put spreads priced by a formula from indexes: share-free -.04 (.17); "only real option prices can settle its level" | real bid and ask |
| p226 MI1-D2, x VO-SELL, VO-DVOL | sell or buy when options look dear or cheap against a forecast; Bitcoin and index prices | real bid and ask on shares |
| six/options | calls for MINT's own trend, gold at assumed volatility (.95 of the index, 1 point cost) | only its assumptions are checked against real share quotes |
| grand3/portfolio PF6 | puts on the coin paid back .63 per dollar | not repeated |
| six/third, six/years | shares engine, seven incomes, no protection | see above |
Not reopened: dealer positions (x OPT-DIR, OPT-GEXVOL, OPT-PIN: need signed trades), income_crypto T3 and gold (no real old quotes for coins or gold; the gold collection is not touched), grand2 V1 (bids, nothing to do with this).
**What was already seen:** everyone knows that index puts look dear and that protection costs; 2008 and 2020 are famous. 30-day parts of 2017 on lie inside the strip already opened. So "promising" is the best word possible.

## Data
Same public copy as optq, now all lengths 0 to 430 days, strikes .5 to 1.5 of the close (get.sh, /tmp/optfull), cut at 30 June 2025 on arrival. SPY, IWM 2008 on, QQQ 2011 on. End-of-day picture; sale and purchase at that bid and ask, $.65 a contract on every leg. Forward from put-call parity at the strike nearest the price. Dead quotes (ask not above bid) are not traded. Long share history 1928 on: third/data.py.
Choosing uses only entries whose end is by 31 December 2016. 2017 to June 2025 is opened once per question.

## Question M (main): shares with a limited loss
**Package per share held,** laid in daily slices so that one share is always covered, each slice held to its end. Distance z = ln(strike/forward) in swings of its own length.
1. PUT0: put at the price (by parity the same as long calls plus T-bills). 2. PUT1: put at -1. 3. PS: put -.5 bought, put -2 sold. 4. COL1: put -1 bought, call +1 sold. 5. COLH: put -.5 bought, call +.5 sold. 6. PSC: put spread -.5/-2 bought, call +1 sold.
Each at 30, 91 and 365 days: 18 settings. All sized like F1 (10% / own recent swing, at most 1, changed when off by a fifth; a change also trades the options at half the spread).
**Step 1, prices.** A price surface fitted to SPY mid quotes of 2008-16: volatility at the price from past swings (half-lives 10, 60, 250 days) and the last 20 days' move, by length; slope and bend by distance and length; half spread by distance and length. All inputs known at the close. Check before use: the modelled package must cost the same as the real one on 2008-16.
**Step 2, long histories.** third's joint histories unchanged (MINT worth 10% and 14%, links .45 in share falls, company failures). Shares of 1928 to June 2025 with the drift moved so that plain F1 has its plan reward .26; the packages are priced on those same paths by the surface, so their reward is .26 less what the options cost.
**Disaster priced in (main setting):** once in ten years, one day: full MINT loses 10% and shares fall 20%. F1 loses 20% times its size that day, the package what its options leave (no rise of volatility credited). Also without, and at 35%.
**Judge** against fused MINT at .52 with the same return, and against plain F1 treated the same way; every engine gets its best size from .05, .1, .2, .3, .45 (kind to all). Marks: typical ten-year fall 10% smaller AND losing year 3 points lower.
**Choice:** the one form with the best average over both worlds of min(fall gain/10, year gain/3), disaster in, 4,000 histories, 2008-16 prices.
**Step 3, opened once: 2017 to June 2025.** (a) main number of the real quotes: reward of the chosen package less reward of plain F1, SPY, equal swing, errors by 63-day blocks; QQQ, IWM beside it; loss 20 Feb to 23 Mar 2020, in 2022, worst day, each against fewer plain shares of the same swing and of the same fall. (b) the surface refitted on 2017 on, and the chosen form judged again with 8,000 histories: this is the verdict.
**Pass:** both marks in both worlds with the disaster in, AND better than F1, AND (a) not worse than the modelled cost by two errors. Only in the 10% world: "cannot tell". Also shown: the reward shares would need for a pass, and the reward left per unit of swing (wanted .35 to .4).
**Power:** (a) paired error guessed .15, sees a cost of .3 reward. The simulation has little noise (same draws), its errors are its assumptions.

## Question S: which part of the surface is overpaid or underpaid
Cells: length nearest 7, 30, 91, 182, 365 days x distance put -2, -1, -.5, straddle at the price, call +.5, +1, +2 = 35 cells, two sides = 70 looks on the early part. One option (or straddle) each session, sold at the bid or bought at the ask, held to the end, shares against it changed daily at the close (1 basis point), hedge volatility = the day's volatility at the price for the time left times the contract's first ratio. Result in points of volatility (profit / entry vega), three markets equal.
Error: blocks of 63 (7, 30 days), 126, 252, 378 sessions common to the markets. Choice 2008-16: the best sold cell and the best bought cell by mean/error, if positive. **Opened once 2017 on: those two (2 tests).** Pass: over two errors after Holm. The rest of the 2017 map is shown afterwards as description.
Power: 30-day error guessed .5 point, sees 1.2; a year's length sees only 3 or more.

## Question O: old studies
- O1 (round4 T1): 30-day put -.5 sold at bid, -2 bought at ask, daily slices, return on the summed largest loss, share part removed (own asset today and yesterday). Main: pooled three markets 2017 on. Pass over two errors.
- O2 (MI1-D2, VO-SELL): optq's strip A sold only when the volatility at the price / recent swing (half-life 20) is above its own past median (known the day before, 252 days at least). Main: pooled 2017 on, points a year at the 2% cap.
- O3 (six/options, gold): real volatility at the price / index, and half spread in points, by market. A measurement, no test.

**Tests in all: 6** (M, S-sell, S-buy, O1, O2, second design); Holm over 6. Costs doubled for everything that is positive: half spreads x2.
**If M fails:** cause, root, ONE second design, kind fixed now: no shares at all, or protection paid by the part of the surface that question S finds overpaid on 2008-16; written in SECOND.md before its result.
MINT, paper tests, gold collection unchanged.
## After the seal
1. (before 2017 was opened) Choice by the written rule: PUT0 at 365 days = yearly calls at the price plus T-bills (score -.15; plain F1 -.35; nobody positive). Early map of S: every bought cell loses, so the bought test falls away; sold cell with the best mean/error: 365 days, put -1. Tests are now 5; Holm still over 6.
2. Real packages of 2017 on use slices opened in 2016, so the cover is complete on the first day.
3. Second design: choice by the written score: A (-.122; C -.135, B -.227; the first design on the same 2,000 histories also -.122). Opened on 2017 on after this line.
4. Added after results, as description only: rewards .32, .37, .42, .5; MINT worth 12%; link .6; neighbours of the chosen form on 2017 on; whole record 2009-2025; 7-day +2 calls in money. Files olib.py (was lib.py, name clash with six/years) and pack.py (width column for O1) changed after the seal; no rule changed.
5. Plan called PUT0 "the same as yearly calls plus bills". At real quotes calls plus bills earned 1.1 points a year less than shares plus puts on SPY, .2 more on IWM. All results are shares plus puts.
