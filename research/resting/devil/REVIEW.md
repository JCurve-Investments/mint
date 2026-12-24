# Devil's Advocate review of RESTING-1
Own code: `pair.py`, `trend.py`, `same_orders.py`, `clock.py`. Nothing dated 2025-07-01 or later was used. "Hundredths" = hundredths of a percent of the order. Gains are points a year at equal risk. Brackets = error.

**Verdict.** Resting the coin order very probably saves fees, and the arithmetic is right. It is a small cost saving that depends on the fee list, not a proven profit. The trend saving is overstated by about a fifth on Bitcoin and by half on Ethereum, because of a candle fault.

| Claim | Theirs | Mine | Verdict |
|---|---|---|---|
| Yearly turnover of the funding pair | 2.32 | 2.32 when the pair is sized on its own money; **1.71** when sized on MINT's whole account | arithmetic holds; the size depends on that choice |
| Bad-fill cost, every day | 1.15 (.39) | 1.04 (.35) | holds |
| Bad-fill cost, MINT's own 116 days | 3.05 (3.77) | 3.05 (3.96); -.40 without 13 May 2021 | holds, but one day decides it |
| Same, perpetual bought one minute later | 2.17, shown for every day only | every day 2.06; **MINT's own days 12.3 (5.5)** | missing, matters |
| Gain against simulated market orders | +.192 | +.192; +.147 if coin slippage is .01%, not .05%; +.14 with turnover 1.71 | holds; fair range +.14 to +.19 |
| Gain against MINT as recorded | +.074 (p .08) | +.074; +.19 with turnover 1.71 | holds, not shown to be above 0 |
| Something counted twice | - | nothing found | clean. The .05% coin slippage "saved" is assumed, not measured |
| Bitcoin trend orders before fees | -.85 (.22) | same rule -.77 (.22); candle fault removed **-1.18 (.23)** | too good by about .4 |
| Bitcoin trend orders after Kraken fees | +2.00 | **+1.64** | sign holds |
| Ethereum trend orders after Kraken fees | +1.84 | same rule 1.77; repaired **+.91** (before fees -1.85 (.36)) | sign holds, size halves |
| Money from the trend orders | +.134 | **+.109**; +.037 on Binance's ticks | corrected |
| Pair and trend together | +.326 / +.208 as recorded | +.302 / +.183 | corrected; cautious +.195 / +.076 is the better headline |

## Findings
1. **The candle fault.** Kraken's candles open at the previous close, not at a new trade. In 31% of cases that old price already lay beyond the new limit, so an order could count as filled with no new trade. I refused a first-minute fill whose only evidence is that carried price. This is slightly strict. `robust_trend.py` does not remove the problem on real quotes; it moves the limit instead.
2. **Book timing is fine.** Kraken's book rows match Binance best with no delay (link .937 at 0 s, .898 five seconds later). There is no look-ahead from late snapshots. 17% of rows repeat the row before, which is no sign of a stuck book.
3. **Kraken against Binance.** I sent the same 5,382 orders through both, on 23 days: Binance ticks -1.91 (.20), Binance squeezed into minutes -1.72, Kraken as in the study -.53, Kraken repaired -1.11 (.17). Of the gap of 1.38, .58 is the candle fault. The remaining .80 matches the wider gap between buyers and sellers on Kraken (.96 against .03). So the minute rule is nearly fair (about .2 too kind). For Kraken believe about -1.2; for a busy exchange with a tiny gap believe -1.9 to -2.2.
4. **Coinbase for Kraken's coin market.** It is a stand-in, not evidence. Coinbase is a larger market, so fills on Kraken may be slower. If the price must go .05% beyond the limit, the own-day cost is 9.9, fills 93%, gain +.10 (-.02 as recorded). At .10%: 15.7, 88%, +.02 (-.10). Perpetual one minute late: +.09 (-.03). Both .05% and late: about 0 (-.11). Break-even is a bad-fill cost of 20 hundredths against market orders, but only 9 against MINT as recorded.
5. **What the tests prove.** Before fees every resting method tested here loses. All three tests pass because a fee gap (.15%, .03%) was added as a fixed number. They prove that bad fills cost less than those gaps on these markets. They do not prove the gaps, Kraken coin fills, or profit. The p of 10^-57 is for every day. On MINT's own days the share kept is .79 (.26), lower limit about .35: **the "at least half" test would not pass there** (p about .13).

## Required changes
1. Repair the first-minute fill in `fills.py` (`rest`, and the re-pricing loop), rerun trend and money, and report both versions as a repair after looking.
2. Show the test on MINT's own days beside the main test, and the one-minute-late result for those days (12.3). State that the hedge must be automatic, within seconds.
3. Lead with "+.07 against MINT as recorded, not proven" next to "+.19 against market orders". Never show +.19 or +.33 alone. State the fee list with it: on Kraken's reported new entry fees the pair ends at **-.10** against the record, even with resting orders.
4. In `money.json`, "record against market orders" is in fact measured against MINT as recorded. Rename it.
5. Give a range for turnover (1.7 to 2.3) and for coin slippage. The printed errors (.025) contain neither fee nor fill doubt; say so or drop the p of 0.
6. The wider resize band (+.17 at 15%) was seen after looking and counts only costs, not the changed profit and margin risk (coins up to 86%). Mark it as an idea to test, not a result.
7. Status: "awaiting specific evidence", namely Kraken coin order-book fills with an automatic hedge and the owner's actual fee tier. "Supported" is fair only for "bad fills are smaller than a .15% fee gap on Coinbase".

## Not checked
Reported fee lists; Kraken's own coin market; full depth of the book; order sizes above about 1,000 dollars. The plan was committed at 09:26, before the results (09:37).
