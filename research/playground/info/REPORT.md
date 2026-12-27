# INFO: genuine and false breakouts, what can be known and when (27 December 2026)
Paper research; real prices end 30 June 2025 and are used up. Points = percent of the account per breakout (Bitcoin is half of it), above cash; errors in brackets. All worlds are made up unless "real" is said.

## Answer
1. **At the breakout nothing can be known.** 87,000 checks: every tested rule was bit-identical up to the split, whatever future followed.
2. **Afterwards it is learned slowly.** With trends in one breakout out of five, the best observer is 75% sure of a real trend after 5 to 23 days (median), and 90% sure after 16 days, 58 days, or in most cases never, depending on the world.
3. **In made-up worlds MINT is far from the best policy:** at 90% of the trend profit the best policy saves .57 to .89 of a false loss of .8 to 1.0. It does not need the world's numbers. It does need the world's **form**: a drift that stays for weeks. With short trends the saving falls to .17 (.05); with no drift it is zero.
4. **Real Bitcoin gives no sign that this saving is there.** The same filter gains nothing in histories cut from real days (-1.7 to -2.6 (.35) a year at equal swing). On the real path the error (2.7) is too large to tell.
5. **F1 is rejected by my mark.** It takes 31 to 48% of the possible saving in made-up worlds, but a plain wait of 7 days takes more and keeps more of the trends. F1 is a delay. Ordinary real blocks: -.29 (.12) a year, limit -.25. Real Bitcoin: -.35 (1.38) since 2015, +.69 (1.53) since 2020: inconclusive.

## 1. Same past, different futures (trend share 20%)
| World | Future | MINT earns | Days to 60 / 75 / 90% sure (median) | Never 75% sure | MINT's result by 75% |
|---|---|---|---|---|---|
| A: normal noise, exponential lengths | trend | +8.7 (.3) | 3 / 23 / never | 34% | +1.7 |
| | reversal / decline / sideways | -.7 / -1.2 / -.3 | 2 / 10 / never; 4 / 42 / never; 5 / never / never | 32 / 45 / 60% | -.6 / -.9 / -.2 |
| B: log-uniform lengths, fat days | trend | +10.6 (.3) | 3 / 11 / 58 | 20% | +1.3 |
| | reversal / decline / sideways | -.8 / -1.3 / -.5 | 2 / 6 / 49; 3 / 14 / never; 4 / 44 / never | 19 / 29 / 46% | -.6 / -.7 / -.3 |
| C: two-humped lengths, very fat tails | trend | +12.4 (.3) | 1 / 5 / 16 | 8% | +.7 |
| | reversal / decline / sideways | -.7 / -1.4 / -.3 | 1 / 2 / 5; 1 / 6 / 20; 2 / 13 / never | 6 / 10 / 31% | -.3 / -.5 / -.1 |

"Never" = more than half the cases had no such day before counting stopped (45 days after the move ended). Early calls are often wrong: at 60%, 23 to 50% first point the wrong way. Half the prefixes are real, half made up. Prefixes hold 6-hour bars with high and low, and funding; futures have closes only, which is all MINT reads.

## 2. Where the false loss comes from (trend share 20%, points per false breakout)
| | A | B | C |
|---|---|---|---|
| Before the observer is 75% sure: unavoidable at this size | .83 (.05) | .85 (.04) | .51 (.03) |
| After it: delay, mostly the 30-day exit | .28 (.04) | .45 (.05) | .74 (.05) |
| Costs | .21 | .23 | .20 |
| 200-day rule / brake / band | -.30 / -.24 / .00 | -.33 / -.29 / -.01 | -.34 / -.27 / -.01 |
| **Total** | **.78 (.04)** | **.89 (.04)** | **.83 (.04)** |

- With 90% as the border, only .07, .18 and .49 come after it. The two halvings **save** loss here; in the other order the brake gets more of the credit. Shares of 5, 10 and 40%: `out/loss_split.csv`. False loss grows with the share (.33-.47 at 5%, .82-1.05 at 40%) because a fair world then needs deeper false falls.
- "Unavoidable" means: if one insists on full size from day one. The best policy avoids much of it by coming later, not by knowing earlier.

## 3. Best achievable trade-off (trend share 20%)
The best policy is an exact Bayes filter with entry and exit zones, chosen on half the prefixes and measured on the other half, after costs. A cost-free upper bound lies within .05 of it.
| World | MINT's false loss | Shrunk to 90% | Best policy at 90% | Saved against shrunk MINT | Upper bound | F1 saved (trend profit kept) | 7-day wait saved (kept) |
|---|---|---|---|---|---|---|---|
| A | .78 | .70 | .13 | .57 (.03) | .60 | .26 (.02) (82%) | .38 (.02) (85%) |
| B | .89 | .80 | .05 | .75 (.04) | .77 | .30 (.02) (83%) | .42 (.03) (86%) |
| C | .83 | .75 | -.01 | .76 (.04) | .74 | .35 (.02) (86%) | .45 (.02) (90%) |
| D: A with trends of 20 days | .34 | .31 | .14 | .17 (.05) | .17 | .07 (.02) (72%) | .12 (.03) (68%) |
| E, H, K: fair on every single day | .89-.98 | .80-.89 | | .61-.89 (.04) | .66-.87 | .21-.31 (.02) (81-86%) | .29-.38 (.03) (86-89%) |
| N: no drift, before costs | | | | 0 by proof | 0 | .03 (.02) | .04 (.03) |

- **Price.** Points of false loss saved (per false breakout) for one point of trend profit given up (per trend): smaller size .07 to .09; F1 .25 to .27; best policy .68 to .79 at the 90% point. The best policy also saves .58 to .83 at 100% of the trend profit, so most of its gain costs no winners.
- **MINT at 30 to 100%** is a straight line through zero: at 30% it loses .23 to .27, the best policy about .01 (`out/frontier_curve.csv`).
- **Other shares.** Saved at 90%: 5% share .14 to .45 (.08); 10% .47 to .70; 40% .67 to .90.
- **Truth unknown.** Laws fitted to 129 breakouts, 20 draws: .40, .82, .67 saved in A, B, C (.08), against .40, .82, .63 for the true laws on the same breakouts. Laws of another world: .32 to .78. All these laws share the right form, and swing was read as MINT reads it.
- **F1 at equal swing:** +.26, +.33, +.40 per breakout in A, B, C, about +1.0 to +1.4 a year. In N +.11 (.03) per 90 days, which is saved cost. F1 keeps 85 to 89% of the top tenth of trades, **below the 90% mark of PREREG**.

| Ordinary conditions, points a year at equal swing | F1 | F1, half swing | 3-day wait | 7-day wait |
|---|---|---|---|---|
| Laboratory 1, real blocks | -.29 (.12) | -.30 (.08) | -2.07 (.12) | -1.98 (.17) |
| Laboratory 2, model | +.07 (.13) | -.11 (.08) | -.25 (.10) | -.45 (.14) |
| Same two, no edge | .00, -.03 (.10) | +.03, +.01 (.07) | +.22, +.24 (.08) | +.28, +.41 (.11) |
| Real since October 2015 | -.35 (1.38) | -.70 (.92) | -1.52 (1.18) | -1.87 (1.57) |

## 4. Breakdown formula
Chance p of a great trend with gain G, loss L otherwise. Value of a breakout = pG - (1-p)L.
- **Smaller size** pays only if p < L / (G + L). The size does not matter: if half size pays, zero pays more.
- **Hesitation** gives up g in trends and saves l in false starts. It pays only if p < l / (l + g).

| Real, 129 episodes | p | G | L | Smaller size pays below |
|---|---|---|---|---|
| All winners | .37 (48) | 5.7 (1.4) | .59 (.10) | p = .094 |
| Episodes of 5 points or more | .10 (13) | 18.6 (2.8) | .14 (.11) | p = .007 |
| Ten best | .08 | 21.9 (2.9) | none: the rest earned +.05 each | never |

| Hesitation pays below p = | F1 | 3 days | 7 days | 14 days | Actual p |
|---|---|---|---|---|---|
| Real, winners against losers | .23 | .17 | .21 | .20 | .37 |
| Worlds A, B, C | .20-.21 | .33-.37 | .27-.30 | .19-.21 | .20 |

So on the real record neither smaller size nor hesitation paid: F1 cost .19 (.11) per breakout at its own size.

## 5. Cycles
| Weakness | Why | Deeper why tested | Result | Status |
|---|---|---|---|---|
| 1 False starts cost .8 to 1.0 | Full size with no evidence | F1 lies nearer the frontier | Yes in A, B, C, over 14 errors | Not enough alone |
| 2 F1 helps, but so does any wait | F1 is a delay | A delay pays only if drift lasts | N: nothing but cost. D: a quarter of the gain. Ordinary: none | Cause held |
| 3 Filter and waits fail on real days | Real breakouts lack the worlds' form | First days pay most: +.10 (.05) day swings a day in real Bitcoin, +.10 (.01) in real blocks, -.09 to -.13 in A to C | Filter: real blocks -1.7 to -2.6 (.35); real path -.6 to -2.4 (2.7) | Cause held on real blocks, open on the real path |
| 4 A to C reward lateness | Quick false falls, long trends | Worlds fair on every day (E, H, K) | Headroom unchanged; F1's gain down 13 to 23% | **My prediction failed.** What creates the headroom is lasting drift, not the timing |

## 6. Verdicts
- Nobody can tell at the breakout: **proved by construction**, checked by machine.
- F1 as a profit correction: **rejected** by my registered mark (narrowly) and by PREREG mark 3; on real prices **inconclusive**.
- Smaller size everywhere: **risk improvement only**.
- Bayes filter: a measuring stick, not a proposal. Headroom on real prices **inconclusive**, not supported.

## Limits and own faults
- Whoever builds the world decides the headroom. Drift that is constant until it ends is the friendliest case for a filter. In C the observer also knows the exact tails, which flatters it.
- "Fair" holds at the breakout; later the drift can be learned, so MINT earns 1.1 to 1.8 per breakout in A to C.
- The fault of A to C (lateness rewarded) was found after the main table; the table stays, E, H, K stand beside it. A normal-noise filter broke on fat-tailed days and was mended (PLAN, amendment 2).
- Real blocks and real Bitcoin are the same used-up prices, one fact and not two. Real prefixes come from only 119 breakouts, so errors over prefixes are somewhat too small. The cycle 3 filter used one untuned setting.
- Not run: hourly futures, crash orders, gold, whole versions, a planner that includes the market's own reward, other shares for D to K.
