# Independent review of BOTTLE-2 (31 December 2026)
Own code, data cut at 30 June 2025. Errors in brackets, from months. "Points" = per cent a year on the gold half; halve for the whole of MINT.

## 1. Cheaper gold (S2)
**Independently supported as a past price gap and at .10% fees. Cannot tell for money in practice: it needs dollars ready at the exchange the same evening, and it loses at a .40% fee.**

Built from 14.7m Binance trades and all 1.11m Kraken dollar trades.

**The gap is real.**
- Swing around its 60-day middle: .51% Binance, .54% Kraken. The two gaps link .93. Kraken trades in dollars, so tether is not the cause.
- Clock right, winter and summer.
- Not stale: on cheap days the last Binance trade was .3 minutes old (Kraken 5).
- Ounces known the day before give the same figure. The middle uses past days only.
- "The token comes back, gold does not follow": **not confirmed.** The gap closes (-.35 to -.48 per 1% in three days, errors .06), but I cannot say which leg moves (errors .2 to .3).

**Holder form, only while E1 holds gold, fee .10%, real fills after 17:00:**

| | Binance | Kraken |
|---|---|---|
| $1,000 | **+2.04 (.62)** | **+1.87 (.62)** |
| $5,000 | +2.10 (.62) | +1.88 (.64), 12 missed orders |
| $25,000 | +2.09 (.66) | +1.50 (.60), 56 missed |
| To 2022 / 2023 on | +.69 (.46) / +3.26 (1.07) | +.76 (.81) / +2.87 (.91) |
| Trades, won, mean | 21, 100%, .58% | 25, 88%, .45% |
| Threshold .3 / .8 / 1.2% | 2.01 / 1.44 / .84 | 1.87 / 1.58 / .99 |
| Middle 30 / 90 days | 1.77 / 2.08 | 1.38 / 1.85 |
| **Both legs a day late** | **+1.03 (.66)** | **+.11 (.47)** |
| **Fee .25%** | +.98 (.48) | +.61 (.53) |
| **Fee .40%** | **-.07 (.43)** | **-.66 (.55)** |
| Shifted copies: mean, best | -.7, +.1 | -1.0, -.4 |
| Open and close looks | +3.42 (.78) | +3.11 (.73) |
| Break-even fee one way | .39% | .32% |

- Whole MINT: **+1.0 (.3)** and +.9 (.3).
- By year, per cent of the gold half (Binance): 2020 0, 2021 .9, 2022 .7, 2023 2.8, 2024 4.4, half of 2025 .8.
- Kraken is **not a second sample**: same years, same gaps, daily gains link .74. It confirms the prices only. The gold exam had already seen these years.
- "Open and close looks" stands in for intraday sight (I had no hourly gold); seen data.

**Fills after 17:00.**
- Volume a day, $m, 2020 to 2025: Binance .4, 5.3, 5.5, 2.0, 3.0, 11.4; Kraken .2, .3, .5, .3, .3, .7.
- Half spread since 2021: .02 to .03%; Kraken .03 to .09%.
- Minutes to buy $1k, $5k, $25k in 2024: 4, 14, 47; Kraken 50, 90, 90 when filled.
- Not filled in four hours, 2024: 0, 0, 4%; Kraken 15, 40, 77%.
- These follow other people's trades and wait. An order that crosses at once may pay more.

**Attacks.**
- Not coin stress: 1 of 21 Binance trades (7% of gain) began after Bitcoin fell over 10% in five days; Kraken 2 of 25.
- Best five trades are 40% of the gain, best three months 44%.
- Fading: cannot tell. The swing was .77% in 2023, .50% in 2024, .28% in 2025.
- **Cash is the weak point.** Selling the fund gives money a day or more later; the token must be bought that evening. "No extra capital" holds only with spare dollars on the exchange. Paid from the gold half's own idle cash, the gain is **+.56**, not 2.04.
- The fund is sold at the very close that sets the signal. After hours at .05% cost: +1.83.
- **Risk.** Token held on 11% of days (15% Kraken), average weight .09 to .12 of the half. Break-even yearly chance of losing it all, if failure is no likelier when the token is cheap: 23% and 16%; at two errors lower, **9% and 5.5%**. But it may be cheap because failure is feared: one trade began on 10 February 2023, near a regulator's action on the same issuer (from memory).

The registered marks are met at a .10% fee, not at .40%.

## 2. Coin breakout ranking
**Rejected as reported. Numbers reproduce; the meaning is wrong.**

- My code gives new lows **+.129 (.026)**, highs +.099 (.032). Size, swing and past 60-day return do not remove it. Halves of coins: +.129, +.127. Years 2022 to 2025: .12, .12, .17, .05.
- No look-ahead in the clues. Dead coins are in and change nothing.
- **The fault is the measure.** "Inside the month" ranks events of different days against each other. It mostly compares days.
  - Take off the median coin's return over the same 20 days: score **+.004 (.019)** highs, **+.024 (.014)** lows.
  - Compare only events of the same day: +.03 (.02) and +.03 (.02).
  - Day averages against the market's next 20 days: +.28 and +.24 inside the month, **-.04 and +.07** (.06) over the whole period.
  - Empty clue (minus the market's last five days): **+.29 (.04)** on lows.
  - Pure random walk, no information: **+.33**. A clue that rises after falls gets this for free.
- Low funding is nil against other coins (-.02, -.02; errors .02).
- **What is left (promising):** heavy real buying on new lows, over the median coin **+.059 (.019)**; coin halves .054, .060; every year 2022 to 2025 positive; 2020-21 +.02 (.05); highs +.03 (.02). Small, on seen data, found by me after several looks.
- Against me: on highs, the better less the worse half of the same week made 2.7% (.9) in 20 days in simple returns; in logs 1.0% (.7).
- **"Information about coins against each other, no income shown, nothing for Bitcoin alone" is not fair wording.** Say: "The link inside months was mainly an artefact of mixing days. A small lead remains for taker share on new lows. No income shown; nothing for Bitcoin."
- The same fault sits in the I2 repair (+.121, +.125), F1 (+.097) and probably F3, whose code uses raw, not relative, returns although the plan says relative. It also explains why PAIRS did not earn: little coin information was there.
- I3 ranks coins on one date, so it is not affected.

## 3. Quick checks
- **N1: rejected, stands.** Own code: +.003 (.012), then -.030 (.012); wrong sign.
- **N2: rejected, stands.** -.79 (.22), 7 of 23 years won.
- **S1a: rejected for today, stands.** Own code from 2024: -.83 (.24), 49 coins. S1c short for small coins: not rebuilt.
- S3, S4, S5: report read, not rebuilt. I saw no error that turns a verdict.

**Holm.** 11 planned main tests (I1 to I5, S1 to S4, N1, N2), F1 to F3, and cheaper gold: 15.

- N2: p .0004, mark .0033, but wrong sign.
- **Cheaper gold: p .0010, mark .0036, passes** at a .10% fee.
- N1 and S2's first form: p .02, mark .0038, fail. All others: p .04 or more.

F2 is scored with the median coin removed (1.7); as reported (5) it would pass on an invalid measure. With 21 trades the gold p value is rough.

## Could not check
Order books, real fees by account and country (levels here are assumptions), dollar-to-tether conversion, venue access, issuer redemption, hourly gold (one source refused).

Files: s2rev.py, attack.py, extra.py (gold); brk.py, brk2.py, brk3.py (coins); t3.py, s1chk.py. I3 and I5 were rerun with the study's own code.
