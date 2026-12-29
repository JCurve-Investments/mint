# Audit of FUSION-1's historical figures, 29 December 2026

**All five figures are reproduced, and all five hold with a remark. None is wrong.** An own account built from raw files gives Full Trend 27.8 / 9.6 and the gentler entry 27.0 / 7.9, about 0.3 points a year above the published figures. No decision uses a later price in the window since 2020.

The figures are correct sums. They are not a forecast. The past was used to choose the rules, and ten trades made all of the net profit.

Window: 1 January 2020 to 26 June 2025, unless another start is named. "Fall" is the worst fall at daily closes. Every pair is return a year / worst fall, in percent. Points are points of the whole account.

## 1. Verdict per figure

| Version | Published | Engine again | Verdict | Remark |
|---|---|---|---|---|
| Refined MINT | 26.6 / 11.9 | 26.61 / 11.86 | Holds with remark | The fall inside the day is 13.7. Since October 2015 the fall is 15.3 |
| GROWTH | 24.3 / 8.5 | 24.34 / 8.53 | Holds with remark | The fall inside the day is 10.0. 0.6 points come from modelled crash orders |
| CORE | 16.5 / 5.7 | 16.53 / 5.66 | Holds with remark | The fall inside the day is 7.4. Crash orders and reserve give 0.8 points together. United States Bitcoin funds opened only in January 2024, so the earlier years are a model |
| Full Trend | 27.4 / 9.6 | 27.43 / 9.60 | Holds with remark | Own account 27.8 / 9.6. The fall inside the day is 11.2 |
| Full Trend, gentler entry | 26.6 / 7.9 | 26.64 / 7.92 | Holds with remark | Own account 27.0 / 7.9. The fall inside the day is 10.3, only 0.9 better than Full Trend |

**The gentler entry's advantage in fall shrinks inside the day.** At daily closes it falls 1.7 points less than Full Trend, inside the day 0.9 points less. It earns 0.8 points a year less.

## 2. The own account

The file `rebuild.py` reads Coinbase and Binance hourly prices, Binance funding, T-bill rates and GLD closes. It imports no project code. It keeps coins at 37.5% of the account, brings the holding to target with futures, and puts the rest in T-bills. It has no exchange, no transfers and no margin calls. Its Bitcoin cost is a flat 0.12% of each trade, its gold cost 0.05%.

| Run of the own account | Full Trend, 2020 | Gentler entry, 2020 | Full Trend, Oct 2015 | Gentler entry, Oct 2015 |
|---|---|---|---|---|
| A raw files only, 3% funding | 27.2 / 9.6 | 26.3 / 7.9 | 31.7 / 11.3 | 29.1 / 10.3 |
| B = A plus the project's crash income | 27.8 / 9.6 | 27.0 / 7.9 | 32.0 / 11.4 | 29.4 / 10.3 |
| A, actual funding | 28.7 / 9.4 | 28.1 / 7.9 | 32.6 / 11.3 | 30.1 / 10.3 |
| B, actual funding | 29.3 / 9.5 | 28.7 / 7.7 | 32.9 / 11.4 | 30.4 / 10.3 |
| A, zero funding | 26.4 / 9.7 | 25.5 / 8.0 | 30.8 / 12.1 | 28.2 / 10.5 |
| A, Coinbase prices all the way | 27.5 / 9.6 | 26.3 / 7.9 | 31.1 / 12.2 | 29.1 / 10.5 |
| A, costs doubled | 26.1 / 9.8 | 25.4 / 8.1 | 30.6 / 11.7 | 28.2 / 10.5 |
| A, no .20 band (sizes follow daily) | 25.8 / 9.5 | 25.8 / 8.4 | 30.5 / 11.4 | 29.7 / 10.5 |
| A, gold averages in sessions | 25.0 / 9.6 | 24.1 / 7.9 | 30.3 / 10.8 | 27.7 / 10.0 |
| A, Bitcoin 6 h late | 26.9 / 9.5 | 26.1 / 7.8 | 31.2 / 11.4 | 28.8 / 10.6 |
| A, no coins held (futures only, pays funding) | 27.0 / 9.5 | 26.2 / 7.8 | 31.2 / 11.6 | 28.6 / 10.5 |
| A, GLD fee 0.40, no coin fund fee | 27.2 / 9.6 | 26.4 / 7.9 | 31.7 / 11.2 | 29.1 / 10.3 |

"B" adds the project's crash income, which is not in the raw files. Everything else is raw.

**What explains the rest.**

| Version | Compared | Engine | Own account | Gap in return |
|---|---|---|---|---|
| Full Trend | as published, crash income in | 27.43 / 9.60 | 27.76 / 9.61 | +0.33 |
| Full Trend | no crash orders | 26.81 / 9.62 | 27.17 / 9.58 | +0.36 |
| Full Trend | no crash orders, no trading costs or fees | 28.34 / 9.43 | 28.45 / 9.42 | +0.11 |
| Full Trend gentler | as published, crash income in | 26.64 / 7.92 | 26.98 / 7.88 | +0.34 |
| Full Trend gentler | no crash orders | 26.00 / 7.94 | 26.34 / 7.90 | +0.34 |
| Full Trend gentler | no crash orders, no trading costs or fees | 27.30 / 7.72 | 27.39 / 7.70 | +0.09 |

- The daily returns of both accounts are practically the same (correlation above 0.999).
- About 0.25 of the 0.33 points are costs. Mine are lower: the engine also pays for moving coins and money, and pays more in wild markets.
- About 0.1 points remain with all costs off. That is the engine's idle money at the exchange and the simpler collateral.
- Bitcoin sizes and gold sizes are the same, except for some days after February 2018 (see section 4).

**Limits of this independence.** Both accounts use the same raw files. I read the engine before writing mine. FUSION-1's brief leaves out four rules that I took from the engine: the 0.20 band, gold one session late, averages over calendar days, and the 20-day half-life. With Coinbase prices all the way the figure is 27.5 / 9.6, so the choice of exchange hardly matters since 2020.

**Two choices of the rules matter as much as the accounting.**

- **Gold's averages count calendar days, not trading days.** This is in the frozen specification, so it is no error. Counted in trading days, Full Trend earns 2.2 points a year less since 2020, and 1.4 less since October 2015. "50-day average" usually means trading days. The published figure stands on the better of the two readings.
- **The trading hours.** Moving all four hours by 1 to 5 hours gives this (own account, no crash income):

| Trading hours moved by | Full Trend, 2020 | Full Trend, Oct 2015 | gentler, 2020 | gentler, Oct 2015 |
|---|---|---|---|---|
| 0 h | 27.2 / 9.6 | 31.7 / 11.3 | 26.3 / 7.9 | 29.1 / 10.3 |
| 1 h | 26.5 / 9.6 | 30.8 / 13.2 | 26.3 / 8.0 | 29.3 / 10.4 |
| 2 h | 27.4 / 9.4 | 30.7 / 12.1 | 26.1 / 7.8 | 29.4 / 10.7 |
| 3 h | 26.3 / 9.2 | 29.1 / 14.0 | 26.2 / 8.0 | 27.5 / 12.1 |
| 4 h | 26.6 / 9.2 | 29.9 / 13.2 | 26.6 / 7.6 | 27.4 / 13.2 |
| 5 h | 26.9 / 8.9 | 30.8 / 12.1 | 26.8 / 7.6 | 28.6 / 12.8 |

The published hours are above the middle in return, not the best since 2020. Since October 2015 they are the best for Full Trend, by about 0.9 to 2.6 points, and they have its smallest fall.

## 3. What each assumption is worth

Change against the published setting: return / fall. A plus in the fall means a deeper fall. The published setting is 3% funding, usual costs, T-bills less 0.25%, a gold fund at 0.10%.

Since January 2020:

| assumption | refined MINT | GROWTH | CORE | Full Trend | Full Trend gentler | Best MINT |
|---|---|---|---|---|---|---|
| funding actual instead of 3% | +1.55 / -0.14 | +1.68 / -0.14 | +0.00 / +0.00 | +1.69 / -0.15 | +1.91 / -0.20 | +1.51 / -0.77 |
| funding zero | -0.74 / +0.67 | -0.70 / +0.09 | +0.00 / +0.00 | -0.78 / +0.10 | -0.89 / +0.13 | -0.76 / +1.01 |
| funding -3% | -1.49 / +1.64 | -1.45 / +0.18 | +0.00 / +0.00 | -1.61 / +0.21 | -1.77 / +0.26 | -1.52 / +2.00 |
| costs x1.5 | -0.83 / +0.42 | -0.64 / +0.10 | -0.32 / +0.10 | -0.75 / +0.12 | -0.65 / +0.11 | -1.45 / +1.35 |
| costs x2 | -1.64 / +1.18 | -1.29 / +0.21 | -0.65 / +0.19 | -1.54 / +0.24 | -1.30 / +0.22 | -2.89 / +2.67 |
| T-bills full rate (no 0.25 cut) | +0.08 / -0.01 | +0.07 / -0.01 | +0.09 / -0.02 | +0.05 / -0.01 | +0.05 / -0.01 | +0.05 / -0.07 |
| T-bills 1 point lower, floor 0 | -0.24 / +0.05 | -0.22 / +0.05 | -0.30 / +0.09 | -0.15 / +0.03 | -0.17 / +0.03 | -0.16 / +0.24 |
| T-bills zero | -0.93 / +0.49 | -0.84 / +0.24 | -1.18 / +0.38 | -0.64 / +0.16 | -0.67 / +0.16 | -0.62 / +0.66 |
| gold fund fee 0.40 instead of 0.10 | -0.10 / +0.02 | -0.08 / +0.02 | -0.06 / +0.03 | -0.11 / +0.02 | -0.11 / +0.02 | -0.10 / +0.06 |
| crash orders off, money in T-bills | not used | -0.64 / +0.02 | -0.61 / +0.02 | -0.62 / +0.02 | -0.64 / +0.02 | not used |
| crash income half | not used | -0.47 / +0.06 | -0.45 / +0.06 | -0.43 / +0.06 | -0.46 / +0.06 | not used |
| crash income zero, money still tied up | not used | -0.94 / +0.11 | -0.89 / +0.12 | -0.92 / +0.12 | -0.94 / +0.12 | not used |
| CORE reserve in T-bills | not used | not used | -0.17 / +0.03 | not used | not used | not used |
| orders one step late (6 h, gold 1 session; CORE 6 h) | +0.28 / -0.17 | -0.24 / -0.12 | -0.28 / +0.30 | -0.14 / -0.07 | -0.12 / -0.16 | +0.27 / +0.19 |
| Bitcoin one extra day late | +0.04 / +2.73 | -1.08 / +1.50 | not used | -0.75 / +1.60 | -0.37 / +0.20 | -0.04 / +3.15 |
| CHEAT test: Bitcoin one step early | +6.27 / -1.72 | +4.90 / -0.77 | not used | +5.51 / -0.89 | +4.46 / -0.85 | +6.28 / -2.23 |
| CHEAT test: gold one session early | +0.10 / +0.00 | +0.11 / +0.03 | +0.06 / -0.00 | +0.09 / +0.00 | +0.12 / +0.04 | +0.06 / +0.35 |
| worst fall inside the day | +0.00 / +1.81 | +0.00 / +1.50 | +0.00 / +1.75 | +0.00 / +1.55 | +0.00 / +2.34 | +0.00 / +1.22 |
| tax 20% of yearly net gain (illustration) | -5.15 / +2.37 | -4.71 / +2.20 | -3.23 / +2.04 | -5.29 / +2.33 | -5.15 / +2.84 | -4.84 / +2.52 |
| tax 30% of yearly net gain (illustration) | -7.75 / +3.72 | -7.10 / +4.48 | -4.86 / +3.90 | -7.96 / +4.73 | -7.75 / +5.31 | -7.28 / +3.77 |

Since October 2015:

| assumption | refined MINT | GROWTH | CORE | Full Trend | Full Trend gentler | Best MINT |
|---|---|---|---|---|---|---|
| funding actual instead of 3% | +0.90 / +0.00 | +0.97 / +0.00 | +0.00 / +0.00 | +0.98 / +0.00 | +1.09 / +0.00 | +0.88 / +0.00 |
| funding zero | -0.81 / +0.73 | -0.76 / +0.13 | +0.00 / +0.00 | -0.85 / +0.81 | -0.92 / +0.16 | -0.80 / +0.80 |
| funding -3% | -1.61 / +1.48 | -1.53 / +0.46 | +0.00 / +0.00 | -1.72 / +1.67 | -1.82 / +0.97 | -1.60 / +1.60 |
| costs x1.5 | -0.83 / +0.53 | -0.63 / +0.14 | -0.30 / +0.11 | -0.77 / +0.43 | -0.65 / +0.14 | -1.44 / +0.82 |
| costs x2 | -1.65 / +1.04 | -1.29 / +0.27 | -0.61 / +0.21 | -1.56 / +0.83 | -1.30 / +0.27 | -2.86 / +1.65 |
| T-bills full rate (no 0.25 cut) | +0.08 / -0.08 | +0.08 / -0.03 | +0.11 / -0.12 | +0.07 / -0.07 | +0.06 / -0.03 | +0.06 / -0.06 |
| T-bills 1 point lower, floor 0 | -0.26 / +0.33 | -0.23 / +0.04 | -0.33 / +0.48 | -0.17 / +0.26 | -0.17 / +0.04 | -0.17 / +0.26 |
| T-bills zero | -0.72 / +0.56 | -0.65 / +0.04 | -0.92 / +0.80 | -0.50 / +0.45 | -0.51 / +0.04 | -0.48 / +0.47 |
| gold fund fee 0.40 instead of 0.10 | -0.11 / +0.04 | -0.09 / +0.00 | -0.06 / +0.03 | -0.11 / +0.05 | -0.11 / +0.00 | -0.10 / +0.04 |
| crash orders off, money in T-bills | not used | -0.32 / -0.01 | -0.30 / -0.14 | -0.30 / -0.13 | -0.31 / -0.01 | not used |
| crash income half | not used | -0.28 / +0.00 | -0.26 / +0.00 | -0.25 / +0.00 | -0.26 / +0.00 | not used |
| crash income zero, money still tied up | not used | -0.55 / +0.00 | -0.51 / +0.00 | -0.53 / +0.00 | -0.54 / +0.00 | not used |
| CORE reserve in T-bills | not used | not used | +0.01 / -0.27 | not used | not used | not used |
| orders one step late (6 h, gold 1 session; CORE 6 h) | -0.24 / +0.43 | -0.26 / +0.33 | +0.37 / -1.15 | -0.35 / -0.40 | -0.17 / +0.07 | -0.07 / +0.57 |
| Bitcoin one extra day late | -1.09 / +2.73 | -1.38 / +0.83 | not used | -1.40 / +0.19 | -0.98 / +0.81 | -0.87 / +2.12 |
| CHEAT test: Bitcoin one step early | +5.33 / -3.76 | +3.85 / -1.90 | not used | +4.63 / -2.61 | +3.90 / -2.35 | +5.58 / -3.97 |
| CHEAT test: gold one session early | -0.04 / +0.21 | -0.03 / +0.00 | -0.01 / +0.12 | -0.06 / +0.25 | -0.03 / -0.00 | -0.03 / +0.35 |
| worst fall inside the day | +0.00 / +0.23 | +0.00 / +2.24 | +0.00 / +0.30 | +0.00 / +1.03 | +0.00 / +1.48 | +0.00 / +0.24 |
| tax 20% of yearly net gain (illustration) | -6.02 / +6.68 | -5.56 / +5.49 | -3.64 / +4.87 | -6.12 / +6.96 | -5.66 / +5.01 | -5.65 / +6.28 |
| tax 30% of yearly net gain (illustration) | -9.05 / +10.02 | -8.37 / +8.81 | -5.47 / +7.30 | -9.21 / +10.45 | -8.52 / +7.86 | -8.50 / +9.42 |

How to read it:

- **Funding at 3% is careful for the past.** Actual funding averaged about 13% a year, and would add 1.5 to 1.9 points. Zero funding costs 0.7 to 0.9. CORE uses no futures. The file has no funding before 2020, so 3% stays there.
- **Costs are the largest accounting risk.** Double costs take 1.3 to 1.6 points from the futures versions, 0.7 from CORE and 2.9 from Best MINT.
- **Crash orders are a model, not a recorded account.** They earned about 7.7% a year on their money, on 187 days, with a worst day of -0.3%. Real crashes can be worse. Without them, with the money in T-bills, 0.6 points go. Before 2020 the series is zero.
- **CORE's reserve** adds 0.17 points since 2020. Before 2020 it is booked at zero, even without T-bills. That makes CORE's longer figure slightly too low.
- **The fall inside the day** adds the lowest hour of Bitcoin, gold and crash orders on the same day, as if they came together. It is therefore a careful upper estimate.
- **Tax** is left out of all published figures. The 20% and 30% rows are illustrations, not tax advice: a tax on each year's net gain, with losses carried forward. AP's own rate is not known here. The deeper fall comes from paying it at the year's end.
- **Cheat rows** show what a hidden look into the future would look like. One step early would add 4.5 to 6.3 points.

## 4. Does any decision use a later price?

- **Scramble test.** I replaced all prices after a moment with random ones, at 5 dates and 4 hours, for 6 versions. In all 120 tests no earlier size changed. Later sizes did change.
- **Shift test.** Orders one 6-hour step late change the return since 2020 by -0.3 to +0.3 points. A figure that lived on a later price would collapse. One full day late costs Full Trend 0.75 points and 1.6 points of fall.
- **One small fault in old data.** After Binance's outage of 9 February 2018, 43 hourly bars start at 28 minutes past the hour. The engine books them on the full hour, so it knows prices 28 minutes early for two days. Corrected, no figure since 2020 changes. Since October 2015 the returns change by at most 0.01 points a year. The scramble test cannot see this, because the fault is in the loading of the file.
- **A price is decided on and traded at the same moment.** The cost charge must cover the delay. The late-order row shows that this is acceptable.

## 5. Measures since January 2020

|  | Return a year | Worst fall, daily closes | Worst fall, inside the day | Yearly swing | Sharpe | Sortino | Longest days under water | Worst full calendar year | Worst 365 days | Trades | Ten best trades, % of net profit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| refined MINT | 26.6 | 11.9 | 13.7 | 14.4 | 1.53 | 2.40 | 512 | -8.8 (2022) | -10.5 | 55 | 110 |
| GROWTH | 24.3 | 8.5 | 10.0 | 12.4 | 1.61 | 2.59 | 494 | -2.6 (2022) | -4.7 | 53 | 103 |
| CORE | 16.5 | 5.7 | 7.4 | 8.2 | 1.58 | 2.45 | 318 | -1.1 (2022) | -2.8 | 60 | 103 |
| Full Trend | 27.4 | 9.6 | 11.2 | 14.0 | 1.61 | 2.57 | 500 | -3.6 (2022) | -5.7 | 55 | 104 |
| Full Trend gentler | 26.6 | 7.9 | 10.3 | 13.2 | 1.65 | 2.64 | 311 | -1.5 (2022) | -3.8 | 55 | 102 |
| Best MINT | 25.0 | 12.6 | 13.8 | 14.3 | 1.45 | 2.26 | 556 | -9.8 (2022) | -11.3 | 55 | 116 |
| Bitcoin | 63.5 | 76.6 | 77.1 | 63.6 | 1.06 | 1.55 | 846 | -64.2 (2022) | -76.2 |  |  |
| gold (GLD) | 14.9 | 22.0 | 22.9 | 15.9 | 0.79 | 1.13 | 1305 | -4.1 (2021) | -15.2 |  |  |
| 50/50 monthly | 44.1 | 50.3 | 51.1 | 33.6 | 1.18 | 1.74 | 829 | -37.4 (2022) | -50.2 |  |  |
| T-bills | 2.7 | 0.0 | 0.0 | 0.1 |  |  |  | 0.0 (2021) | 0.0 |  |  |

## 6. Measures since October 2015

|  | Return a year | Worst fall, daily closes | Worst fall, inside the day | Yearly swing | Sharpe | Sortino | Longest days under water | Worst full calendar year | Worst 365 days | Trades | Ten best trades, % of net profit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| refined MINT | 31.0 | 15.3 | 15.5 | 14.8 | 1.76 | 2.82 | 512 | -9.2 (2018) | -15.1 | 98 | 88 |
| GROWTH | 28.6 | 9.7 | 11.9 | 12.9 | 1.85 | 3.01 | 506 | -2.6 (2022) | -8.4 | 89 | 83 |
| CORE | 18.6 | 7.7 | 8.0 | 8.9 | 1.73 | 2.72 | 510 | -2.7 (2018) | -7.6 | 100 | 86 |
| Full Trend | 31.6 | 11.8 | 12.8 | 14.6 | 1.82 | 2.94 | 510 | -5.4 (2018) | -11.7 | 99 | 84 |
| Full Trend gentler | 29.0 | 10.4 | 11.9 | 13.6 | 1.79 | 2.90 | 508 | -3.1 (2018) | -9.6 | 99 | 84 |
| Best MINT | 29.1 | 16.4 | 16.6 | 14.7 | 1.67 | 2.65 | 556 | -10.2 (2018) | -16.3 | 98 | 92 |
| Bitcoin | 87.2 | 83.2 | 83.5 | 69.4 | 1.23 | 1.82 | 1073 | -73.0 (2018) | -83.1 |  |  |
| gold (GLD) | 11.4 | 22.0 | 22.9 | 14.5 | 0.68 | 0.99 | 1305 | -4.1 (2021) | -15.2 |  |  |
| 50/50 monthly | 53.4 | 57.5 | 57.8 | 36.3 | 1.30 | 1.95 | 953 | -44.0 (2018) | -57.4 |  |  |
| T-bills | 2.1 | 0.0 | 0.0 | 0.1 |  |  |  | 0.0 (2021) | 0.0 |  |  |

- Sharpe and Sortino are above the full T-bill rate, from daily returns, times the root of 365.
- The worst full calendar year leaves out 2015 and 2025, which are incomplete.
- The 50/50 mix is set back to half and half each month at 0.1% cost. Bitcoin and gold are held without costs, GLD after its own fee.
- A trade is one unbroken time of holding Bitcoin, or one of holding gold. Its profit is counted before costs, in points of the account of that day, not compounded.

**The ten best trades made more than the whole net profit since 2020, in every version (102% to 116%).** All other trades, costs, funding and interest together lost a little. Since October 2015 the share is 84% to 92%. This is normal for following trends, but it means the return hangs on about two great trades a year.

**Against the benchmarks:** Bitcoin and the 50/50 mix earned more, with falls four to fourteen times as deep. All six versions beat every benchmark in Sharpe and Sortino. That comes partly from choosing the rules on this same past.

## 7. Return in each calendar year

|  | 2015 (Oct to Dec) | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 (to 26 June) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| refined MINT | 27.2 | 45.9 | 65.1 | -9.2 | 36.6 | 63.1 | 18.1 | -8.8 | 44.5 | 30.2 | 10.6 |
| GROWTH | 24.1 | 40.4 | 57.2 | -2.5 | 31.0 | 49.1 | 13.3 | -2.6 | 41.8 | 32.1 | 7.3 |
| CORE | 15.6 | 25.4 | 35.8 | -2.7 | 18.4 | 37.5 | 11.3 | -1.1 | 25.3 | 14.3 | 6.9 |
| Full Trend | 26.7 | 45.1 | 65.2 | -5.4 | 33.3 | 60.0 | 14.2 | -3.6 | 46.4 | 34.8 | 8.8 |
| Full Trend gentler | 23.6 | 40.0 | 46.2 | -3.1 | 33.5 | 56.0 | 12.8 | -1.5 | 41.7 | 35.5 | 9.9 |
| Best MINT | 26.3 | 43.9 | 60.2 | -10.2 | 35.1 | 60.8 | 16.8 | -9.8 | 42.5 | 28.2 | 10.1 |
| Bitcoin | 81.5 | 126.2 | 1309.2 | -73.0 | 94.3 | 302.0 | 59.8 | -64.2 | 155.6 | 121.3 | 14.3 |
| gold (GLD) | -5.0 | 8.0 | 12.8 | -1.9 | 17.9 | 24.8 | -4.2 | -0.8 | 12.7 | 26.7 | 26.7 |
| 50/50 monthly | 33.7 | 61.6 | 351.8 | -44.0 | 59.1 | 139.4 | 35.1 | -37.4 | 73.7 | 74.1 | 21.4 |
| T-bills | 0.0 | 0.3 | 0.9 | 2.0 | 2.1 | 0.4 | 0.0 | 2.0 | 5.2 | 5.1 | 2.1 |

2022 was the worst full year since 2020 for every version. Since October 2015, 2018 was worse for every version except GROWTH, where both were nearly the same.

## 8. What I would write next to each figure

1. "On past prices, before tax." It is missing in the brief.
2. The fall inside the day beside the fall at closes.
3. That 0.6 points come from modelled crash orders.
4. That gold's averages count calendar days.
5. For CORE, that its Bitcoin fund did not exist before 2024.

## 9. Not checked

- Whether the crash income and the reserve series are right. I only switched them off.
- Margin calls and forced closings. My account has none.
- Whether the rules will work after June 2025. No such day was used.

Files: `engine_audit.py`, `rebuild.py`, `compare.py`, `outage_check.py`, `mkmd.py`; `reproduce.csv`, `assumptions.csv`, `rebuild.csv`, `gap.csv`, `hours.csv`, `lookahead.csv`, `measures.csv`, `years.csv`, `daily_engine.csv`, `daily_rebuild.csv`.
