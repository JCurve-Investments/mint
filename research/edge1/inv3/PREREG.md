# EDGE-1 investigation 3: learning across markets. Registered 23 Dec 2026, before any outcome was looked at
Paper only. Nothing dated 2025-07-01 or later. Seen before this file: file lengths, and the SIZE of moves around contract changes (rollcheck.py); no clue has been set against a result.
## Question
Does learning on 19 futures (no gold, no silver), from information not used before, give skill that carries to 22 markets never used, to 2013-2025, and to gold and Bitcoin?
## Data
- Training pool: ZW ZC ZS CT SB KC LE CL NG HO HG 6E 6J 6B 6A ZN ZB ES NQ. Never used: PL PA HE GF OJ ZO ZR ZM ZL RB YM RTY 6C 6S 6N 6M ZF ZT NKD KE BZ 6Z (a platinum price file was in an earlier matched-events set; no clue was tested on it). Cocoa: Yahoo gives no history. Commodity carry: left out; the energy department's second contract prices are refused by the proxy.
- Contract jumps: Yahoo's joined series jumps on the first bar after the exchange's last trading day (moves 1.5-5.7 times normal exactly there). That bar and the next are set to no return (platinum, palladium: three bars). Worst offenders by that ratio: HE, LE, ZO, ZT, SB, ZC; results are shown without them.
- Week: decision at the close of the first trading day of a week, result to the same point next week, in units of the market's own volatility (40-day half-life), limited to +-3.
## Clues (sign fixed: plus = expect a rise)
1. carry: expected yearly income / yearly volatility. Currencies: 3-month rate abroad minus US, monthly average used from the next month. Bonds: yield minus bill rate plus roll-down (duration times slope between neighbouring maturities). Shares: dividends of the last 12 months of the matching fund minus bill rate (Nikkei: Japanese rate). Gold, Bitcoin: minus the bill rate. Commodities: none. Not priced away because it pays for bearing risk.
2. macro: average of 12-month trends over their 10-year spread. Growth = fall of unadjusted first jobless claims (public after 9 days); inflation = change of unadjusted 12-month CPI inflation (used 48 days after the month's first day; ALFRED's Jan 2013 vintage is identical to today's file, claims differ in 1.9% of weeks by at most 0.8%); rates = 2-year yield; dollar = DXY. Shares +g -i -r -d; bonds -g -i -r +d; commodities +g +i -d; gold, Bitcoin +i -r -d; currencies: trend of the rate difference. Slow reaction to slow news.
3. oi_own, 4. oi_class: 52-week growth of futures open interest (market; middle of its class, pool markets only), against its past 156 weeks. Hedging demand rises before prices do (Hong, Yogo 2012).
5. traders: the same for the number of large traders.
6. conc: net share of the four largest sellers minus that of the four largest buyers, against its past 156 weeks. Large hedgers pay for insurance.
   CFTC clues: Tuesday's count, used from six days later (Monday).
7. link: last month's return of economically linked markets, table in panel3.py, fixed now (e.g. bonds up is good for shares, shares up bad for bonds; copper and oil for commodity currencies). Pool markets use pool markets only.
Controls ("already known"): own 1-, 3-, 12-month trend and recent against usual volatility.
## Clones (10, seeds 960001 on)
Direction: D1 pooled ridge on the 7 clues; D2 the same with class differences shrunk to the pool. Major winner: W1 ridge, W2 small trees, both on (rise above 1.25) minus (fall below -1.25). Continuation: C1 ridge on whether the trend's direction pays, position = trend sign x max(forecast, 0). Regime: R1 two learned states (k-means on growth, inflation, rates, VIX), slopes per state shrunk to the pool. Expected value: V1 = D1, but trades only when the forecast gain beats the cost; V2 four-week forecast. Adaptive: A1 refitted each January on the pool; A2 the same with a 3-year half-life; against D1 frozen.
Benchmarks: equal weight of the 7 raw clues; trend votes; always long; nothing.
## Practice and exam
Practice: pool, forward by year 2005-2012 (first fit on 2001-2004). Winner of each family = higher Sharpe after costs. "Best other" = highest among W, C, R, V. Then one fit to the end of 2012, frozen (A excepted).
Link = correlation of the clone's score, with the controls removed, and the next week's result. Points a year = after 0.04% a side, at 10% yearly risk.
Six exam p-values, one-sided, 13-week block bootstrap:
- E1 direction winner, never-used markets, 2013 to June 2025, link > 0 (main).
- E2 direction winner, same pool, 2013 to June 2025, link > 0.
- E3 best other, never-used markets, 2013 on: return after costs above trend votes at equal risk.
- E4 adaptive winner above D1 frozen, all 41 markets, 2013 on, equal risk.
- E5 direction winner, gold, 2013 on, link > 0. E6 the same, Bitcoin 2015 on.
Pass: Holm-corrected p below .05 AND link at least .017 (gold .050, Bitcoin .051) AND more after costs than trend votes AND right sign when one day later, without the best year, without the worst offenders, and with ridge penalty 100 and 1000. Never-used markets 2005-2012 are shown without p (same years as training).
## Also reported
Number of independent bets from the correlation of clue x result; learning curve 1, 5, 10, 19 training markets (30 random draws); link by group, period, volatility, trend strength; each clue alone; share of the largest rises and falls caught.
Simulated worlds (960100 on), diagnosis only: weekly panels with fat tails, common factor, crashes and dead markets; planted link 0, .02, .05, misleading clues that follow the past price, a link that dies at the end of 2012.
