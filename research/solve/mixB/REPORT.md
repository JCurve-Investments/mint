# The third-cycle mix, builder B (2 January 2027)
Paper only, nothing after June 2025 read. Own simulator; mixA and old simulator code not opened. Errors in brackets.

## Answer: the marks are NOT met. Partial: only if MINT is worth 10%
| Mark | Result | Met? |
|---|---|---|
| Fall -10% or losing years -3 points, both plans, both comparisons | 10%: met in both worlds. 14%: missed with past blocks, just met with slow good and bad times | **No** |
| Planned reward of payers together .35 | **.32** (.33 in world 2); .38 if rare losses are left out | **No** |
| Ten worst MINT months, real: lose at most .5 of a yearly swing | -.55% of the account = **.30** | Yes |

My sealed plan asked for both worlds.

## Main table
20,000 ten-year histories each. Change of the typical fall / of losing years against a smaller MINT, same histories.

| World, plan | Mix: return, fall, losing years | Same median | Same average growth |
|---|---|---|---|
| 1 past blocks, 14% | 9.7, 9.0, 10.3% | **+2.8% (.6) / -1.9 (.09)** | **+3.1 (.3) / -1.9 (.06)** |
| 1, 10% | 7.8, 10.1, 15.1 | -16.5 (.7) / -5.9 (.13) | -16.3 (.3) / -5.9 (.10) |
| 2 slow times, 14% | 9.7, 12.1, 16.4 | -11.7 (.7) / -3.1 (.08) | -12.0 (.5) / -3.1 (.08) |
| 2, 10% | 7.8, 12.6, 19.5 | -24.5 (.6) / -5.5 (.09) | -24.4 (.5) / -5.5 (.08) |

The smaller MINT is .59 to .60 of full size at 14%, .67 at 10%.

## Why it misses, and the break-even
- **Thin pay.** The payers bring .84 point a year with a swing of 2.6. At 14%, all three together must pay **1.22 times** the plan for the losing-year mark (world 1), 1.47 times for the fall. For reward .35: 1.09 times.
- **The storm.** Same pay without storms: -6.0% / -2.4. Leaving the disaster bonds out improves the fall (-3.9%).
- One payer alone closing the 14% gap: disaster bonds 2.5 points (not 1.2), or month end reward .42 (not .31).

## Shown, no verdict (same median; same average growth is alike, see ledger_cells.csv)
| Fall % / losing years | W1 14% | W1 10% | W2 14% | W2 10% |
|---|---|---|---|---|
| No disaster bonds | -3.9 / -1.9 | -19.8 / -5.5 | -13.4 / -2.8 | -24.9 / -5.1 |
| No pair | +4.5 / -1.5 | -14.2 / -5.2 | -9.6 / -2.7 | -22.3 / -5.0 |
| No month end | +5.7 / -.9 | -4.0 / -2.7 | -2.6 / -1.1 | -9.0 / -2.2 |
| Disaster bonds 2.0 | -1.3 / -2.6 | -21.4 / -7.0 | -15.1 / -3.7 | -28.6 / -6.4 |
| Month end .18 | +11.7 / -.5 | -5.3 / -3.6 | -4.4 / -1.7 | -15.4 / -3.6 |
| Payers pay nothing | +43 / +3.7 | +41 / +3.8 | +21 / +2.2 | +22 / +2.6 |
| Link .3 | +12.8 / +.1 | -7.1 / -3.5 | -4.6 / -1.6 | -17.7 / -3.8 |
| $1 an order, $10,000 | +39 / +3.2 | +34 / +2.8 | +18 / +1.7 | +17 / +1.8 |
| $1 an order, $50,000 | +8.8 / -1.0 | -9.1 / -4.3 | -6.7 / -2.1 | -18.5 / -4.2 |
| MINT .35 | +17.0 / -.5 | -12.1 / -5.7 | -8.1 / -3.4 | -26.3 / -6.7 |
| MINT .60 | -.9 / -2.2 | -16.7 / -5.4 | -11.6 / -2.6 | -21.9 / -4.6 |

**At $10,000 with $1 orders the mix is worse than a smaller MINT everywhere:** 80 orders eat almost all the pay.

My own choices hardly matter (ledger): 14% stays missed in world 1 or on the edge, 10% stays met.

## Real days October 2015 to June 2025 (known years)
16.7% a year, fall 5.1; MINT at .59 with the same return: 5.7. At the mix's swing +1.52 (.58) points. The payers earned over twice the plan; the pair has no record before December 2017. From 2018 on the ten worst months cost .55 of a swing: over the limit.

## Settings
Gold half 3.1 a year above T-bills at the 14% plan (7.1% with bills at 4%); at 10% both halves are cut by one factor. Plans are average growth before exchange failures. I did not find the "six/barrier rules": I took 1.9% a year, losing half the Bitcoin half's money. The link of .1 is between ordinary days; with storms the yearly links are .03 to .1. World 2: spells of good and bad last 2 years on average, apart for each half.

## What went wrong
- One run hit its time limit; its last lines were run apart. Two runs overlapped for some minutes.
- The word search showed me a few lines of an earlier review before sealing (PLAN.md).
- World 2's pass at 14% is assumption: nobody has measured such spells.
