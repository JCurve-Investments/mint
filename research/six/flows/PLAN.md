# PLAN, division A and C part 1: forced flows with a known clock
Written 31 December 2026 before any direction was looked at. Seen so far: swings of the hours, volume by minute, file headers.
**Mechanism.** Option hedgers with negative gamma and leveraged funds buy after rises and sell after falls, near the close (Baltussen, Da, Lammers, Martens 2021; Gao, Han, Li, Zhou 2018). US coin funds are valued on the 15:00-16:00 New York reference rate; BITX (since 27 June 2023) resets near 16:00.
**Form F(clock H).** x = log price at H-1h over price at H on the previous US trading day (weekends: Friday to Monday). Position sign(x) from H-59min (one minute late) to H. After: position -sign(whole move to H) from H+1min to H+16h ("next day"). US trading days, New York time with summer time.
## Bitcoin (Binance spot minutes from Aug 2017, Coinbase hours 2015-17 without delay)
- MAIN B1: H = 16:00, 27 June 2023 to June 2025, ODD ISO weeks only. Even weeks stay CLOSED for design two.
- Placebos: same hour before 27 June 2023; weekends in the fund era; the other 23 clocks of the day (B1 must be in the top 2).
- Second clocks, reported not chosen: 16:00 London, 08:00 UTC (every day), funding 00/08/16 UTC: position minus sign of the running rate in the hour before the stamp, plus sign in the hour after; running rate = the rate of the stamp before.
- Coins: contracts hourly, own move less beta x Bitcoin (trailing 30 days), same form F at 16:00; day average is the one observation. Mostly a placebo: only Ether has large US funds.
## Gold
- MAIN G1: PAXG minutes, H = 13:30 New York (COMEX settlement), Sept 2020 to June 2025, odd weeks; a day counts only if both prices traded in the last 10 minutes. Second: 16:00, London fixes 10:30, 15:00. XAUT as a check.
- MAIN G2 (daily, GLD since Nov 2004): after today's move close to close, position minus its sign from close to next open. Second: next open to close; overnight gap foretells open to close (sign kept).
- Panel: same G2 form on SPY MDY XLF XLE XLK SOXX SMH GDXJ FXI EWZ TLT KRE XBI XHB VNQ OIH XOP EWJ since 2009 (leveraged funds exist), equal swing, day as unit; placebo: the same before June 2006, and EWA EWC EWG EWH EWL EWP EWS EWU EWW EZA (none or tiny). CLOSED reserve: GDX SLV USO UNG QQQ IWM EEM IAU, not yet fetched.
## MINT's own orders (free timing)
Bitcoin half's order changes at 00, 06, 12, 18 UTC since Aug 2017. MAIN O1: saving if every order waits 1 hour. Map: each clock, waits of 1, 2, 3 hours. Mechanism says orders with the move at 18 UTC should not wait past 21 UTC.
## Pass
Net gain above two errors at taking costs (BTC .06% a side, .03% resting; gold fund .02%, futures .01%), main clock beats its placebos, both halves of its period positive. Errors: day means, months as blocks. Then Sharpe over T-bills, sideways days, link with MINT's half.
## Power, before the result
BTC hour swing .58%, 252 odd-week days: error .037% a day; seen at .073% (link .13); cost .12% = .21 swings. So a link under about .25 cannot pay at taking cost, .13 when resting. Equity papers report links near .13 to .16 (R2 1.6 to 2.6%). Expected before the look: visible at best, pays only if far stronger than in shares. PAXG: hour swing .20%, error .008% a day; cost .02 to .04% (futures, fund). GLD: 5,190 nights.
## Second design
At most one, chosen after the reason of failure is known, written in Amendment 1, opened once on even weeks / the reserve funds. Every run in LEDGER.csv.
## Amendment 1 (after design one failed on odd weeks; even weeks and reserve funds still closed)
Reason found on odd weeks: the push exists only from 15:55 to 16:00 New York (+3.2 bp (1.3)) and is given back by 17:00 (16:00-16:55 about -8 to -11). Hour 16-17 was the worst of 24 clocks for the momentum form (-7.9 (2.2)), so this is a chosen hour and will shrink.
**DESIGN TWO, the opposite trade: be paid for taking the other side.** x = move from the previous 16:00 to 15:55. At 16:01 New York on US trading days since 27 June 2023 take position -sign(x), out at 17:00. MAIN T1: even weeks, all days, gross above two errors; it is an income only if net of .06% (both orders resting) is above two errors, taking .12%. One second version, T2: only |x| over one swing (std of the previous 60 values). Placebos on even weeks: weekends; other 23 clocks; before June 2023 (all seen already: +3.6 (2.5)). Ether contract at the same hours as a linked check. Power: error about 2.2 bp, so 4.4 bp seen; odd weeks showed 7.9, chosen as largest of 24, honest expectation 3 to 5.
Free timing O2: 18 UTC orders of MINT wait until 17:00 New York; at a turnover near 2 a year the most it can bring is about .2 points on the Bitcoin half.
Gold: design one showed nothing at any clock or size of day, so no second design; reserve funds opened once with the SAME G2 form as a check, with GDX (large leveraged funds) named beforehand as the likeliest.
