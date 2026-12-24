# PLAN, architecture team (written 24 Dec 2026, before any outcome was computed)
Seen before writing: the p226 trend and mind reports, RESURRECT-1, THREE-1, EIGHT-1, RECOVERY-1, BOTTLENECK-1, SIZE and SWITCH entries, TM-BTCOTH (vote of four speeds: -3.39 (2.44) on MINT, +.065 Sharpe on 736 other markets). From new files only names, dates and lengths.
## Question
With the same information (daily prices), do other DECISIONS beat MINT's on/off, single-speed, two-market, fixed-split design?
## Panel for new evidence (paper prices, relative tests old design against new design)
- shares: ^GSPC 1928, ^N225 1965, ^IXIC 1971, other ^ indexes from 1985 on (Yahoo; no dividends: 3% a year added), above T-bills. .03% a side.
- bonds: US 1, 2, 3, 5, 7, 10, 20, 30-year from FRED yields, 1962 on, return = yield/252 - duration x change, above T-bills. .04%.
- currencies: 12 against the dollar from FRED, 1974 on (floating or managed), both directions, interest gap left out. .04%.
- raw materials: WTI, Brent, two New York fuels, propane (FRED spot, 1986 on; not tradable as such) and Yahoo futures 2000 on without gold (rolls unadjusted). Other metals (silver, platinum, palladium, copper) also shown alone. .04%.
- coins: all Binance USDT coins with 400+ days, dead ones included, without BTC, stable, gold-backed and leveraged tokens, median daily turnover of the first 90 days at least $1m. 2017 on. .15%.
The Kenneth French industry file was asked for once and refused; not used. "Futures 1980s" themselves are not free: FRED yields, currencies and spot oil stand in.
**What is new:** forecast-proportional sizing, trend-strength abstention and trend-strength ranking inside a panel were never tested by a MINT study as a replacement of on/off (closest: R7, funds, 2008 on; TM-BTCOTH, votes). Prices themselves were partly used for other questions (shares from 1928, currencies from 1971, coins, in RESOLVE-153). So "new for this question", not unseen by everyone.
## Rule on a panel market (MINT's logic)
Signal: coins 30-day change; others 50/200-day average (gold's rule). Position = u x F, u = min(1.3, median past volatility / volatility now), volatility half-life 20 days; F = 1 if signal up, else 0 (currencies: +1/-1). Trade only when the change exceeds .25 or F becomes 0 (MINT's band .2 of about .8). One day's delay (coins: none, as MINT's Bitcoin half). Each design's returns divided by its own full-period spread; the score is the difference in yearly reward for risk (Sharpe), averaged over a class's markets each day, error by 1-year blocks, classes pooled by random effects.
z = signal in units of its own random-walk spread (30-day change / (sd x sqrt 30); average gap / (price x sd x theoretical spread of the gap)).
## Confirmatory (one-sided p, expected sign positive)
- **C1 forecast-proportional sizing**: F = z held between 0 and 2 (currencies -2 to 2), same signal, against on/off. Primary: pooled Sharpe difference. Neighbours: caps 1, 1.5, 3; band .1 and .4.
- **C2 abstention**: on only when z > .5 (off when z < .25, to avoid flicker), against on/off. Neighbours: .25, 1, 1.5.
- **C3 ranking**: in each era universe (1974-1999: shares, bonds, currencies, oil; 2000-2025: raw materials, shares, currencies, bonds; coins 2018-2025) weekly, all risk to the third of trending markets with the largest |z|, against equal risk in all trending markets. Total size scaled to the same number of units. Primary: pooled difference in portfolio Sharpe. Neighbours: top quarter, top half, weights proportional to |z|.
Holm over these and over all teams by the lead. Doubled costs always shown.
## Exploratory
- **H** MINT rebuilt (core.py logic, checked against best.parquet), then each part switched off alone: signal (always hold), volatility sizing (constant same average), band, brake, cap, four-times split, funding, T-bills. 2020-June 2025 and July 2015-June 2025. Also reset interval between halves (daily, monthly, quarterly, never) and idle-risk use (when one half is out the other gets x1.5, cap .85 lifted to 1.0). Label: SWITCH was near this.
- **B** on MINT: continuous (C1's law), four-speed vote (repeat of TM-BTCOTH), four-speed continuous (10/30/90/180 days Bitcoin; averages 25/100, 50/200, 100/400 gold), two speeds. On the panel too.
- **C** clock: rule checked every 1, 2, 5, 10, 20 days on the panel and MINT; event only (act only when the signal flips). Hourly checks reused: S2, -6.1 (2.9).
- **E** fixed, inverse volatility (repeat RISK-SPLIT), equal risk contribution (equals inverse volatility for two assets), shrunken mean-variance (own past Sharpe pulled 75% to the common one), performance gate (half with negative last 180 days gets half weight). MINT and 200 random unlike panel pairs.
- **A** separate engines at trailing-risk budgets next to MINT: Bitcoin trend, gold trend, funding, a multi-market trend stream (panel 2000 on), index dips (repeat O4). Budgets: equal risk; and 20% of risk to each addition.
- **F** expected 20-day return per market by ridge on z, volatility ratio, 5-day return, on all earlier years and all markets, heavily shrunk; position proportional to it. Label: RESURRECT-1 forecast trade results. State data needs from the measured R2.
- **G** on MINT's own Bitcoin trades: skip the worst-rated share q (10 to 50%) with a planted clue of rank link 0, .05, .1, .2, .3, .5 with the trade result: points a year at equal risk; break-even clue.
- **Honest pick**: each January from 2018 choose the MINT variant (all of B, C, E, H above) with the best Sharpe on earlier years; the picked chain against MINT. And best in hindsight, for contrast.
- **Ceiling**: number of independent bets, correlation of trend streams, Sharpe needed for +5 and +10 points.
## Made-up worlds (controls; before the panel results are believed)
Two-market and 24-market worlds, 10 years, 200 paths, from bench.py's maker: none planted (days shuffled, mean removed), drift only, trends weak and strong, reverting, planted clue. Every design against MINT's rule. False-positive and hit rate of the C1-C3 tests: whole panel with trend memory destroyed (block shuffles of days) must give p < .05 about 5% of the time; with planted trend memory the rate is reported.
## Decision
A design enters the final proposal only if its confirmatory test passes AND it is positive on MINT and at doubled costs. Otherwise "no gain shown".
## Amendments
1. (Before any real outcome; seen: two trial worlds per control.) A flat .04% on a 1-year bond is 3% of its yearly risk per trade and would decide the bond class by cost alone. Bond costs now shrink with duration (.04% at 8 years' duration and above). Days above +200% in a coin are set to zero (a new coin under an old name), Brazil's shares start in 1995 (inflation before).
2. (Same moment.) Own fault: Sharpe differences were printed in units 16 times too large (daily risk scaled to 1, not yearly). Fixed. Planted trend memory set to weak .15, middle .30, strong .45 of the smoothed past move.
3. (After C1-C3, the panel tables and MINT's switch-off table to 'event only' were seen.) Cap: +.63 on MINT, so its neighbours and the same change on the panel are added, exploratory.
4. (After C1-C3 and the panel tables were seen.) Own fault: "band 9" could never buy at all, so it was not "act on events only"; its panel line (-.32) is dropped, and MINT's version now freezes the size at entry. C1, C2, C3 are unchanged by this. Added, exploratory: the expected-return model without costs and as a filter, to see why it fails; always-hold without currencies (it has no meaning there).
