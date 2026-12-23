# EDGE-1 inv1: new information for the direction of Bitcoin and gold (written 23 Dec 2026, before any outcome was looked at)
Seen before writing: only the clues themselves (coverage, level of the USDT premium by quarter, revisions). No clue has been compared with a later price.

## Research that shaped the choice
Bitcoin on-chain: price leads hash rate, addresses and transactions by 13 to 61 days (arXiv 2605.21316), so the prior for network clues is low. Shelton 2024: fair-value clues fail out of sample. Liquidity and lira premium: no rigorous test found. Hong and Yogo 2012: a one-standard-deviation rise in commodity open-interest growth goes with +0.72% a month. Wikipedia page views (attention, Liu and Tsyvinski) would have been a stronger free candidate, but the host is refused here.

## Clues (sign fixed; bigger = higher price expected)
| id | asset | mechanism; why maybe not priced in | formula | known | neighbours |
|---|---|---|---|---|---|
| liqB | Bitcoin | more reserves in private hands push into risky assets with a delay; weekly plumbing data few retail holders follow | 13-week change of log(WALCL - WDTGAL - 1000 RRPONTSYD) | Wednesday value from the end of Thursday | 4, 8, 26, 52 weeks |
| mvrv | Bitcoin | holders far above cost sell; slow capital | -(log MVRV - 2-year mean)/2-year sd | next day | 1 year, 3 years, plain -log MVRV |
| hash | Bitcoin | miners' forced selling ends when hash rate recovers | exp(-d/30), d = days since the 30-day mean crossed back above the 60-day mean after at least 5 days below | next day | 20/40, 45/90, plain log ratio |
| iss | Bitcoin | low miner income = less new supply sold | -log(IssTotUSD / 365-day mean) | next day | 180, 730 days |
| adr | Bitcoin | adoption noticed late | log(28-day / 182-day mean of active addresses) | next day | 14/91, 28/365, TxCnt |
| usdt | Bitcoin | fiat arriving faster than arbitrage in capital-controlled countries | mean of TRY and BRL premium over Yahoo rate, 5-day mean minus previous 60-day mean | same day 24:00 UTC | 3/30, 10/120, TRY only, BRL only |
| gbtc | Bitcoin | premium forces coin purchases through new shares, 6-month lock slows arbitrage | 5-day mean of GBTC close over coins per share x Bitcoin at 16:00 New York, minus 1 (0.000896 coins a share in Jan 2024, 2% yearly fee) | same day | 1, 21 days, 20-day change |
| liqG | gold | same as liqB | same | gold: from Friday | same |
| oi | gold | hedgers' demand meets limited risk-taking (Hong and Yogo) | mean of z of 52-week change of log open interest, 52-week change of log number of traders, minus 52-week change of the net share of the largest 4 (long and short mean); z over trailing 156 weeks | Tuesday report from Monday; late reports of the 2013, 2018-19 shutdowns and the 2023 outage from their real dates | each part alone, 26 weeks |
| cur | gold | exporters' currencies look ahead at commodity income (Chen, Rogoff, Rossi) | 21-day log rise of the mean of AUD CAD NZD NOK ZAR against the dollar, minus that of the euro | next session | 5, 10, 63 days, euro not removed |
| oi20 | 20 other futures | same as oi | same, weekly, per market | Monday | same |

## Samples
Practice: liqB mvrv hash iss adr 2012 to 2020; gbtc 2015-06 to 2018; usdt 2020-03 to 2022; gold liqG 2004 to 2013, cur 2004 to 2013, oi 2001 to 2013. Exam: Bitcoin 2021 to 2025-06-30, gbtc 2019 to 2021-02, usdt 2023 to 2025-06, gold 2014 to 2025-06. oi20 has no practice of its own (practice = oi on gold); its exam is 2001 to 2025-06.
## Statistic
Rank link of the clue with the next-5-day return over volatility (days sampled daily; oi20 weekly, ranks inside each market), after removing by regression the ranks of past returns over 5, 21, 63, 252 days and of volatility. One-sided p from a 91-day block bootstrap (oi20: 13-week blocks over all markets together). 21 days is shown, not judged.
## Selection and pass marks
1. A clue goes to the exam if its practice link is positive with p < .20. At most 5 single clues, smallest practice p first, plus one combination (Bitcoin or gold, whichever has more passing clues, at least 2): the mean of the passing clues, each scaled with practice mean and sd. oi20 goes to the exam if oi has a positive practice link.
2. Exam pass: p < .05 after Holm over all four investigations (raw p reported here); size change of the simple book (trend x volatility size x clip(1 + 0.5 z, 0, 2), z scaled on practice) gains at least +1 point a year at equal risk after costs; still positive one day late, without its best year, and in at least 3/4 of the neighbours.
3. Also shown: own position (book + 0.5 x size x z/2), own position alone, share right against always "up", halves.
If few or none reach the exam, that is the answer; pass marks do not move.
## Known weakness
A 4.5-year Bitcoin exam has an error of about .055 on the 5-day link: it sees about .14 and up. A failure says "not visible", not "zero". mvrv and iss contain the price itself, so small-sample bias favours their sign in practice.

## Amendment 1 (23 Dec 2026, after practice, before any exam number)
Practice: hash (+.088, p .0002), adr (+.046, p .12) and iss (+.030, p .16) go to the exam alone and as the equal-weight combination; oi20 goes (oi on gold +.002, barely above zero, as the rule allows). liqB, mvrv, usdt, gbtc, liqG, oi and cur stop here, with no exam number.
gbtc came out clearly the wrong way round (-.131, all neighbours alike). Forced buying is rejected. New hypothesis for the sixth and last exam place: gbtcR, the fund premium as a measure of small investors' enthusiasm (closed-end-fund premium as sentiment, Lee, Shleifer and Thaler 1991). Holders could not redeem and lenders had few shares, so the premium shows enthusiasm that the coin price only partly shows; a high premium is followed by lower returns. Formula: minus the gbtc clue. The theory also covers discounts, so the exam is 2019-01-01 to 2024-01-10 (the day before the conversion). The sign was learned on practice only; 2019 and later was not looked at. Same pass marks.
