# Devil's Advocate A: review
Paper research to 30 June 2025. Points are points a year for MINT at equal risk; errors in brackets.

## 1. FG-XFUND: rebuilt, status "awaiting" stays, but two things change
- **Rebuilt** with my own rule and account code on the team's stored raw files: +.59 (.22), +.16 at doubled cost, 153 trades. Same number.
- **Attacks.** Filled 1, 4 or 12 hours after the close: .64, .67, .58 (against .66 on the same days). So the price that marks the gap is not the source. One day late .28 (.27); two days late .38 (.15). Without Solana, Dogecoin and Avalanche .22 (.12), and -.08 at doubled cost. Above $5m traded a day: .01 (.10). Most coins trade $0.5m to $0.9m a day at Deribit, so it is small money.
- **Hidden assumption: borrowing.** The account charges T-bills on 40% of the money, meaning about five times leverage on each exchange. With both sides fully paid for in cash the gain is **-.04 (.19)**. The entry must say this. Failure of an exchange is not counted.
- **The missing second exchange, run now.** Kraken's funding history cannot be cut at June 2025, so I did not open it. Its price candles can be cut. I rebuilt funding from Kraken's 5-minute contract and index prices, with the plan committed first and the team's rule frozen.
  - Registered version (hourly rate = premium / 8, today's setting for these contracts): 411 trades, 2.15% (.60) a trade before a cost of .24%, p .004. Beside MINT +5.0 (1.0). **Do not quote this**: funding averages far above Binance's, and the divisor may be wrong.
  - Added after looking (premium / 24, documented for Kraken's older contracts; I could not open the page for these ones): 236 trades, .71% (.17), p .009. MINT +1.14 (.46), doubled +.53, one day late +1.05 (.49), without the three coins +.62 (.13). Fully paid in cash: -.01 (.49).
- **Ruling: awaiting.** The effect shows again on a second exchange, but on rebuilt rates, and p .004 becomes about .3 after Holm over 76 tests. The team's own finishing line (p < .05) is weaker than PREREG and cannot give "supported".
- **What settles it:** Kraken's true hourly rates for 16 coins, March 2022 to June 2025, cut by a script before anyone reads them (needs AP's yes, because the answer also holds locked months); the real margin each exchange asks for; then the pooled p after Holm. Rejected if the gain at the true margin is not above zero.

## 2. The clock fault: confirmed
Fed decisions: densest half hour of headlines at a median of 210 minutes after the release (15 meetings; one in summer 2022: 330). US inflation: 210 (25 releases), and 293 in summer to 2022 (4). Bitcoin's move before 13,185 price headlines stops at the half hour starting 210 minutes before the stamp, in all three source files. Late by 3.5 hours is certain for 2022 on. The 4.5 hours in summer rest on few cases, and 2019 to 2021 has few headlines.

**Verdicts with true times** (own 24-hour books, plus the team's trade engine rerun: same numbers).

| Idea | Original use, 90% range | Separate book, 90% range | Ruling |
|---|---|---|---|
| FOLLOW-0 | -6.1 to -1.8 | -5.1 to -1.3 | stays class 4 |
| FOLLOW-R2, NEWS-DIR | -4.1 to -1.0 | -5.1 to -1.3 | stays |
| FOLLOW-R5 | -4.2 to -0.3 | -5.1 to -1.3 | stays |
| FOLLOW-R3 | -5.3 to -1.4 | -4.0 to **+0.2** | back to 5, by a hair |
| LIVE-A | -3.9 to **+0.2** | -3.3 to **+0.8** | back to 5 |
| LIVE-B, LIVE-D | -3.4 to -0.1, -4.3 to -0.8 | -3.3 to **+0.8** | back to 5 |
| C65 | -2.3 to **+1.2** | -1.0 to **+2.5** | back to 5 |
| LIVE-C | -5.3 to +0.1 | -2.9 to +0.1 | stays: link ends at .034, needed .060 |
| NEWS-FADE71 | -3.6 to +0.2 | -2.1 to +0.6 | stays: link ends at .048, needed .060 |

- Rule 4(a) needs both ranges below zero; for five ideas that is no longer so. Rule 4(b) would hold for LIVE and C65 only just (.056 and .060 against .060), and only by leaning on 629 company headlines, a stand-in with 64% power. That is not enough. They are unresolved, not good: LIVE chance of a true gain is 3 to 9%, C65 16 to 40%.
- LIVE-C and NEWS-FADE71 lean mostly on company shares, as before.
- S3-SPEED stays: with true times the first hour after a story gives +.015% (.014) by words and +.022% (.015) by the AI's reading, against .10 to .20% needed. NEWS-LIB stays (Bitcoin link -.018, .011). DIR-H7 and LAT-SPEED never used these headlines: unchanged.

**A gain nobody looked at (exploratory).** Not the first hours: nothing there. But the AI's own side on MINT's alerts, **without the veto**, held 48 hours: +2.22 (1.00), doubled +1.03, 12 hours late +2.13; holds of 72 to 120 hours +1.6 to +2.1. On the late clock it was -.67. Against it: best of some 30 looks; a day late +.79; with the veto -1.25; no link outside the alerts; the reader may remember history. A reader without memory, but taught on the same readings, gives +1.02 (.73) and -.26 at doubled cost. Only a forward log can tell. Log the raw side, the true time and the price 48 hours later.

## 3. U3-LEARN: status right, explanation half right
- "Learning adds nothing" (+.02, .30) was measured on shares, where the book earns nothing anyway. On Bitcoin and coins the learned book earns .80 (.36) reward for risk against .23 (.40) for its frozen twin: difference **+.58 (.38)**. Not proven, but the claim that learning is not the source is not shown there.
- The slow trend is real in it: a plain one-year trend rule without learning gets .77 (.40). The rate part alone earns nothing (-.18, .39).
- **Does MINT lack it?** Not in simple form. Beside MINT, Bitcoin only: one-year trend -.03 (.57), trend plus rate plus dollar +.32 (.62), learned book +1.00 (.69). What the full book adds beyond MINT, Bitcoin, gold and one-year trend is 1.2 (1.0) a year. Undecided. Stays exhausted.

## 4. "Supported as a forecast": none of the three meets the rule
- **CLONES-FOUR:** its test was registered, p .0012. With 75 p values in the entries it is third: .0012 x 73 = **.088** after Holm (.083 if shared tests count once). Fails. Chance of profit 34%, upper end 1.75: **exhausted**.
- **U-MIND:** its registered test was money, p .38. The forecast was not named in PLAN.md. **Exhausted** (chance 35%).
- **S2-CLUES:** the same, p .86. Chance 3.5%, upper end +.03: **rejected** as profit (rules 2a and 2b).
- The links of the last two did repeat on unused shares (p .00005 or less). Say so in words, not as a status.

## Limits
Deribit's funding and prices were taken from the team's download, not fetched again. Its spread before November 2024 cannot be measured. The Kraken rates are a stand-in. The U3 check uses the team's panels and models. I read no price or funding data after June 2025; one Kraken call returned today's contract list.
