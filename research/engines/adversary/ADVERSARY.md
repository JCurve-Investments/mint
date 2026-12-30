# Hostile markets against E1 (Bitcoin and gold)
Paper only. No price dated 1 July 2025 or later was read. Files: `adv6.py` (WORLDS, WHY, `make(world,h)`, .002 s a world, same h = same world), `run6.py` (E1 copy, equal to spec.py to the last digit, and the protections, written down before any result), `part1.py` to `part4.py` with their `.txt` output, `out_adv.csv` (one row per world and h).
All timing and sizes are drawn from h beforehand. Nothing in a world looks at the engine.

## 1. Results, h = 0 to 39, three counted years each
Return: % a year (average growth). Falls: % from the high, on daily closes, "typical" = median, "bad" = 90th percentile. "hold" is the always-long specialist of spec.py, sized by swing. "err" = error of E1's return. "behind" = share of worlds where E1 ended below T-bills.

| Bitcoin | cash | hold | E1 | err | half E1 | E1 typical / bad fall | half: typical / bad | hold: typical / bad | behind |
|---|---|---|---|---|---|---|---|---|---|
| false_ladder: growing false breakouts | 1.7 | 6.8 | 0.2 | 1.9 | 1.2 | 30 / 37 | 15 / 20 | 53 / 71 | 65% |
| slow_crash: slow rise, instant crash | 2.2 | 7.8 | -0.9 | 1.3 | 1.7 | 42 / 50 | 20 / 26 | 50 / 67 | 65% |
| no_trend: swings of 9 to 32 days | 2.0 | 6.8 | -8.5 | 0.7 | -3.3 | 35 / 43 | 17 / 23 | 52 / 66 | 98% |
| calm_shock_outage | 2.0 | -15.7 | -4.5 | 1.4 | -0.8 | 26 / 47 | 13 / 25 | 69 / 80 | 88% |
| sharp_rebounds: fall, then too fast back | 1.8 | -1.5 | 1.6 | 1.3 | 1.9 | 21 / 25 | 10 / 13 | 59 / 71 | 60% |
| bear_rallies | 2.1 | -34.4 | -2.6 | 0.8 | -0.1 | 20 / 27 | 10 / 15 | 81 / 91 | 85% |
| pinned_pockets: price held still, then drops | 2.0 | -30.9 | -8.1 | 0.6 | -3.0 | 27 / 38 | 13 / 20 | 71 / 81 | 100% |
| unseen_dollar_run (never seen) | 1.8 | -16.0 | -12.1 | 1.7 | -3.7 | 58 / 70 | 32 / 41 | 70 / 88 | 90% |

| Gold | cash | hold | E1 | err | half E1 | E1 typical / bad fall | half: typical / bad | hold: typical / bad | behind |
|---|---|---|---|---|---|---|---|---|---|
| false_ladder | 2.1 | 2.2 | -2.2 | 0.8 | 0.0 | 20 / 28 | 10 / 14 | 20 / 31 | 83% |
| slow_crash | 2.0 | 0.1 | -1.0 | 0.7 | 0.7 | 22 / 29 | 9 / 14 | 21 / 32 | 78% |
| no_trend: swings of 45 to 150 sessions | 2.1 | 1.8 | -1.3 | 0.6 | 0.4 | 15 / 20 | 7 / 10 | 19 / 25 | 83% |
| calm_shock_closed | 3.0 | -6.8 | -2.7 | 0.8 | 0.3 | 23 / 36 | 12 / 18 | 33 / 42 | 83% |
| sharp_rebounds | 2.4 | 1.8 | -1.0 | 0.7 | 0.7 | 17 / 23 | 8 / 11 | 23 / 36 | 85% |
| bear_rallies | 2.6 | -4.7 | -1.3 | 0.6 | 0.6 | 13 / 17 | 6 / 8 | 24 / 35 | 85% |
| policy_jumps | 2.5 | 0.7 | 0.0 | 0.6 | 1.3 | 15 / 20 | 7 / 10 | 22 / 33 | 75% |
| unseen_reset (never seen) | 5.8 | -6.2 | -5.4 | 0.8 | 0.6 | 37 / 44 | 19 / 24 | 39 / 48 | 100% |

- Clearly below T-bills (over two errors): 6 of 8 for Bitcoin, all 8 for gold. False breakouts and sharp rebounds do not clearly beat the Bitcoin engine.
- E1 still loses much less than holding in falling markets. Half size halves the fall and beats full size in all 16.
- These are markets built to hurt. The averages say nothing about how likely they are.

### Why each could happen (full text: WHY in adv6.py)
- Bitcoin: holders selling into rallies (2018, October 2019); hidden borrowing (March 2020, May 2022); no new money (mid 2018, 2024); a lender fails and exchanges stop (March 2020, FTX); rescue money (summer 2021, August 2024); short squeezes (2018, 2022); option sellers who must hedge (November 2018, August 2023).
- Bitcoin, unseen: the main stablecoin fails, money flees into Bitcoin so the price rises, then the exchange stops, keeps 30 to 90% of the balance and the price falls 50 to 78%, while T-bills pay nothing.
- Gold: selling into fear (2011-2013); margin rises (1980, April 2013); real rates without direction (2014-2018); an official price given up and the market shut (1968, but downward); dollar panic and rescue (2008, 2020); high real rates (1981-1985, 1996-1999); official statements (1999).
- Gold, unseen: states swap gold at a lower fixed price, the market shuts for 10 to 40 sessions, the custodian pays back part, cash rates jump.

## 2. Breaking point
Extra events were put at random moments into the real path (20 draws each). The table shows how many EXTRA events a year bring E1 down to T-bills, first with the whole past rise, then with half of it. Crashes are permanent, in one bar, with a day without orders (gold: a session).

| Bitcoin (real rise 60 log points a year) | whole rise | half the rise | really happened a year |
|---|---|---|---|
| false rises of 10% | 7.1 | 6.6 | 2.7 |
| of 20% | 6.4 | 5.7 | 1.1 |
| of 30% | 5.9 | 5.0 | 0.8 |
| of 45% | 5.7 | 4.8 | 0.2 |
| crashes of 20% or 35% | over 4 | over 4 | 1.5 and 0.1 |
| of 50% | 3.7 | 3.1 | 0.1 (12 March 2020) |
| of 70% | 2.4 | 2.0 | never |

| Gold (real rise 10 log points a year) | whole rise | half the rise | really happened a year |
|---|---|---|---|
| false rises of 5% | 1.3 | 0.7 | 1.05 |
| of 10% | 1.0 | 0.5 | 0.32 |
| of 15% | 0.9 | 0.5 | 0.16 |
| of 22% | 0.8 | 0.4 | 0.08 |
| crashes of 5% | over 2 | 0.9 | 0.65 |
| of 10% | 0.9 | 0.4 | 0.04 (April 2013) |
| of 15% | 0.65 | 0.3 | never |
| of 25% | 0.44 | 0.2 | never |

- False rise sizes are log moves; "really happened" = took at most 60 days (gold 130 sessions) and then lost 80% or more. Real crashes are counted from a price to the lowest price within the next day; added crashes are close to close, so the real count is on the generous side.
- Bitcoin has a wide margin: E1 made 38 log points a year above T-bills (25 with half the rise). Gold is thin: 5.3, and 1.7 with half the rise. With a quarter of the rise, one 10% crash in 7 years, or a 10% false rise every 4 years, is enough for gold.
- The length of swings matters more than their size. With no trend at all, Bitcoin E1 against T-bills: swings of 5 to 16 days -11.0, 9 to 32 days -10.8, 16 to 55 days +0.8, 30 to 100 days +17.7. Gold: 15 to 50 sessions -9.7, 45 to 150 -3.4, 90 to 300 +0.4.
- The past was kind on one point: on Bitcoin's five worst days E1 held 8% on average (usual 27%), because the price was mostly falling already. The worst day in slow_crash found it at 47%, in the stablecoin world at 50%. The past record therefore says little about a crash out of a rise.

## 3. Root causes
**Bitcoin**
1. Failure: loses in swings of one to four weeks and in crashes out of calm rises. Why: it needs a move to last longer than its 20 to 40 day look-back; it buys late and sells late.
2. Deeper why: size follows recent swing. Calm means a big position, and calm is also when hidden borrowing grows.
3. Information beforehand: none in the price about the day or direction (worlds: by construction; real: PREREG finds none for direction). Swing is predictable, borrowing and exchange health were not tested here.
4. Protection: neither test helped. Usual-swing sizing lost -.4 (.1) in my worlds and -2.4 (1.4) on the real past against a smaller E1. Half size without progress: -.7 (.1) and +1.5 (1.6).
5. An outage or a failed exchange cannot be sold out of. Only less money there helps; that costs return in proportion (half size = half the gain over T-bills, roughly).

**Gold**
1. Failure: small steady losses in all eight. Why: one single switch (50 over 200 days) turns months late, and false crosses cost 4% each on the real past, 6 to 15% here.
2. Deeper why: the pay for the risk is small, 5 points a year above T-bills, and rests on gold's past rise.
3. Information beforehand: none in the price; official decisions and closures come without a price signal.
4. Protection: five pairs instead of one cut the typical fall from 17 to 16 and helped in no_trend (+.7 (.2)), but over all worlds -.1 (.1), and the real past -.6 (.4) futures, -.9 (.4) GLD. Usual-swing sizing: +.03 (.04); +.2 (.4) and -.4 (.3).
5. A smaller position, and gold at more than one custodian, are the honest answers. The second was not tested.

### The protections against simply holding less (points a year at the same median fall, error in brackets)
| | hostile worlds | ordinary made-up (18 recipes, no shock, normal operation) | real past |
|---|---|---|---|
| Bitcoin A: size by the larger of 20-day swing and last year's usual swing | -.39 (.08) | -.60 (.50) | -2.40 (1.39) |
| Bitcoin B: half size while 90 days made no progress | -.69 (.13) | +.05 (.32) | +1.47 (1.63) |
| Gold A: as Bitcoin A | +.03 (.04) | +.13 (.11) | +.16 (.35) futures, -.37 (.34) GLD |
| Gold B: five pairs of averages | -.06 (.07) | +.35 (.25) | -.58 (.38) futures, -.85 (.41) GLD |

Cost in return on the real past against full E1: Bitcoin A 44.9 to 41.1, B 41.5; gold A 7.2 to 7.1, B 6.2. None passes. Holding less is as good or better.

## What failed or was changed, and limits
- Three families were rewritten after I saw E1's result, to make them hostile as asked: false_ladder (both) and sharp_rebounds (both) had an unplanned upward drift, 24 and 45 points a year for Bitcoin (E1 then made +7 in both); Bitcoin no_trend first had swings of 16 to 55 days, and E1 made 2.6 against 1.7 cash. The E1 losses in these families are therefore partly my choice.
- Pooled protection results move with that choice (Bitcoin B was -.58 before the last rewrite, -.69 after). The protections themselves were never changed.
- "Same median fall" on the real past uses overlapping three-year windows; Bitcoin has only 10 years.
- False rises were added as smooth moves with real noise on top; events are independent. Real ones cluster, which is worse.
