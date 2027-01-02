# Options: can the disaster be cut off the second payer? (2 January 2027)
Paper only, nothing from July 2025 on. Errors in brackets. "Reward" = return above T-bills per unit of yearly swing. Not rebuilt by anyone. Plan sealed first.

## Answer
| Question | Verdict |
|---|---|
| Can real options cut the disaster off shares? | **Yes, and cheaply.** Shares plus a yearly put at the price |
| Does that solve problems 5 and 6? | **Rejected** at the plan reward .26. The pay is too thin |
| When would it work? | Only if MINT is worth 10% AND the package keeps about .39: **cannot tell** |
| Is a part of the option surface reliably mispriced? | **No usable one** |

MINT unchanged. Nothing is independently supported.

## 1. Shares with a limited loss
New: all lengths to 430 days at real bid and ask. 18 packages (6 shapes, 3 lengths), chosen with 2008-16 prices only. Before 2008 a price surface fitted to real quotes stands in; it follows the real packages day by day (link .90 to .98).

**Chosen:** shares always covered by yearly puts at the price, bought in daily slices. Both sized to 10% swing, like plain shares.

**Real quotes, 2017 to June 2025 (opened once), plain shares at the same swing:**
| | SPY | QQQ | IWM |
|---|---|---|---|
| Reward, package / plain | .76 / .69 | .93 / .88 | .12 / .11 |
| Gap | +.08 (.11) | +.06 (.09) | .00 (.15) |
| 20 Feb to 23 Mar 2020 | -8.6 / -13.3% | -10.8 / -12.7 | -9.4 / -16.1 |

- The good gap is 2020 alone (+7.1 points; the other years sum to about -2). 2009-16: -.19 (.09). Whole record: **-.05 (.08)**. So plan a small cost, not a gain.
- It limits sudden falls, not slow ones: 2022 cost 12.4% against 11.2%.
- Weekly link with MINT .14 (plain .13); in bad share weeks .46 (plain .60).

**Beside MINT** (third's joint histories, 8,000; once in ten years shares fall 20% and MINT 10% on one day; same planned return; each engine at its best size). Marks: fall -10%, losing year -3 points.

| Shares pay | MINT worth | Plain shares | With yearly put |
|---|---|---|---|
| .26 (plan) | 10% | +1.5% / -.3 | -1.7% / -.7 |
| .26 | 14% | +4.1% / +.2 | +1.0% / .0 |
| .37 | 10% | -1.6% / -1.5 | **-11.0% / -3.4** |
| .37 | 12% | +1.2% / -.4 | -3.3% / -1.3 |
| .37 | 14% | +2.3% / -.1 | -.7% / -.5 |

- That day costs plain shares 13.6% of their money, the package 5.4% (35% fall: 23.8 and 6.1).
- The .37 rows are description, added later, at 2017-25 option prices. At the dearer 2008-16 prices the case misses (-4.8% / -1.8); then shares must pay about .42.
- It needs 45% of the money in the package. One SPY option covers about $60,000 of shares: not for small accounts.

**Failure:** both marks missed. **Cause:** the put removes the worst day, but reward stays near .26. **Root:** capping a loss does not create pay; and a MINT worth 12 to 14% already beats this payer.

## 2. Second design
- **No shares at all** (2008-16 only): selling yearly puts, hedged, earned reward .80 to .86, but lost 10.5% in August 2011. Every cover bought for it left -.68 to +.31. **The income was the pay for the panic.**
- **Call spread** (yearly call bought, call one swing higher sold, loss limited): real gap 2017 on SPY +.14 (.11), QQQ +.02, IWM -.03. Beside MINT +1.1% / .0 (10%), +2.4% / +.2 (14%). Even at .37 it fails. **Rejected:** in long histories the sold upside is worth more than it brought.

## 3. Which part is overpaid?
35 cells (7 to 365 days, seven distances), three markets, hedged daily, in points of volatility after the spread. map_*.csv.

| | 2008-16 | 2017 to June 2025 |
|---|---|---|
| Bought, all 35 | all lose, -1.4 to -5.2 | 7 above zero, none by 1.5 errors |
| Sold yearly put, one swing down (the choice) | +3.22 (.75) | **-.05 (1.94)** |
| Sold straddle, 30 days | +.98 (.49) | +.24 (.57) |
| Sold yearly call, one swing up | +2.61 (.67) | **-4.14 (1.71)** |
| Sold 7-day call, two swings up | +.93 (.34) | +1.26 (.28) |

- Sellers of long insurance were paid until 2016 and not since. **Rejected.** The late error is large, so about +3.8 is not excluded.
- Buyers never had a cheap corner we could name in advance.
- Trace: the 7-day far call was positive in both periods (Holm over 70 cells .0005). But I saw it after opening, bids are 1 to 4 cents, and it brings .45 (.08) points a year on a full share holding, at MINT's size under .2. Cannot tell, not worth pursuing.

The 30-day part of 2017 on was already opened by optq (strip, condor); other lengths were unread.

## 4. Old studies now settled
| Old entry | Then | At real quotes, 2017 on |
|---|---|---|
| round4 T1, put spreads | -.04 (.17) share-free, prices by formula | **-.49 (.25)**; 2008-16 +.16 (.27).  **Rejected** |
| p226 MI1-D2, VO-SELL: sell only when options look dear | cannot tell | dear days **-.11 (.10)**, others +.04 (.09). Rejected on shares; Bitcoin stays open |
| six/options: gold volatility at the price = .95 of the index, 1 point cost | assumed | On shares **.83, .90, .91** of the index; half spread .05 to .15 points |

**Consequence for gold (estimate):** selling was flattered, and **buying was judged too harshly**. If gold were like shares, calls for its trend would lose about 1 point a year, not 3.8. Gold may differ. Its readings could note this ratio; marks unchanged.

Not settled: income_crypto T3 (no old Bitcoin quotes here), dealer positions (need signed trades).

## 5. Checks and faults
- Made-up fair market: every cell within .8 points of zero (4 paths).
- Doubled spreads change no verdict.
- Calls plus T-bills are not quite the same as shares plus puts: 1.1 points a year less on SPY, .2 more on IWM.
- **Memory:** during one of my runs the system stopped a large Python process, not mine; probably a coins/ job. **Its owner should check for a missing file.** I also listed file names in /tmp/chain once; nothing was opened.
- Errors for yearly options rest on 5 to 6 blocks.
- The .20 crash, the links and the prices before 2008 are assumptions. Early exercise and tax are left out. The quotes come from a preserved public copy whose source is undocumented.

## Next
1. A second person should rebuild the SPY gap and the .37 row. It changes how a second payer would be held, not whether.
2. Still open: what MINT is worth, and what shares will pay. Option tests cannot answer it.
3. Close: selling options on these markets.

## After the independent review (2 January 2027): these lines override the text above
- "Yes, and cheaply" becomes: yes for sudden falls. Cost about .05 (.08) of reward over 2009-25; .18 in 2009-16.
- The .37 row is a what-if added later. It passes or fails with the draws and option prices chosen. Cannot tell.
