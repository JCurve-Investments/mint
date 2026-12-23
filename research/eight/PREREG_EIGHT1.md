# EIGHT-1: eight ways to improve MINT (registered 23 Dec 2026, before any outcome was computed)
AP's request of 23 Dec 2026. Bitcoin and gold, paper only, free data, nothing on or after 2025-07-01 is requested or read. Only coverage counts of the new data were looked at before writing this. Existing experiments and running paper tests are not touched.
## 0. What was already settled, and is not rerun
| Idea | Existing evidence (all MINT, to 23 Dec 2026) | What is new here |
|---|---|---|
| 1 Poker | FILTER-1 0/8, NEWS-1 0/4, MARKETS-1 0/4, DIR-1 funding+OI, FG-1 order flow | **Direction in option prices** at the buy (hourly traded prices of expired options), spot-led vs futures-led buying |
| 2 Byakugan | FG-1 0/12, MI-1 cause of move 0/9; BRK exchange flow a lead (Holm 0.12); forced selling "unsettled, needs liquidation data" | **Real liquidation records** (Kraken 2022-03+), **order-book depth** (Binance 2023-01+), exchange flows and CME asset-manager positions at the buy |
| 3 L | SCALE-1 0/4, SCALE-2 no-go, SCALE-3 no-go, closed by rule on past data | Nothing. Reported from those results |
| 4 Dark Souls | FILTER-1 price-shape clues 0/8; 3-day wait hurts | Waits of hours with a price-acceptance condition |
| 5 Haki | ANT-1 0 passes (Kalshi, events); V3-VOL (DVOL index); MI-1 1-day option price improves next-day volatility | Skew and term structure 2019-2025, four separate tasks |
| 6 Shikamaru | MI-1 one-step decision layer 0/4; REV trailing stops lose | Many-step planning with costs |
| 7 Pokemon | HYB-D regime sizing worse; CARRY-2 K6, K7 fail | Moving capital between strategies by conditions |
| 8 Subaru | CLONE-1/2S, HYB-1, U3 learning vs frozen fail; planted static clue found (fix C) | Learning from own trade errors; noticing that a planted clue has died |
## 1. Common definitions
- **Bitcoin base** = version 1's Bitcoin rule with SPLIT-1 (four books 00/06/12/18 UTC), `../split/split1.py`. **Gold base** = version 1's gold rule. Costs as in version 1; x2 = doubled fees and slippage.
- **Gain at equal risk** = (Sharpe new - Sharpe base) x base volatility, % a year. p from a 91-day moving-block bootstrap (10,000 draws, paired, one-sided).
- **Buy signals** = FILTER-1's pooled signals (its rules, bars, outcome in volatility units, month-clustered errors), one-sided tests. Signals share periods used before with other clues.
- **Score** = plain average of the listed clues, each a z-score against its own previous 90 days (clipped +-3), signs fixed below. No fitting. Needs at least 2 clues, else missing.
- **Overlay for a score** = a trade that starts with score < 0 starts at half size and goes to full at the first later decision with score >= 0; missing = full.
- Timing: option trades up to the decision midnight; Coin Metrics flows of day D usable from D+1 24:00 UTC (one full day late; its exchange labels are revised later, a known weakness); CFTC report of Tuesday usable from Saturday 00:00; stock and fund closes from 22:00 UTC; Binance and Kraken data at the end of the bar.
## 2. Tests (17 p-values, one Holm family)
**Poker**
- P1 BTC signals from 2019-06: rank correlation of result with bluff score > 0. Clues: call-minus-put implied volatility (about 10% out of the money, about 25 days, divided by at-the-money) level +; its 5-day change +; spot minus perpetual taker-buy share, 24 h +; spot share of volume, 24 h +; open interest 5-day change -.
- P2 BTC overlay with that score, from 2019-06: gain > 0.
- P3 Gold signals from 2006-06: score of silver's 20-day return +, miners (GDX) minus GLD 20-day return +, gold's 20-day return measured against the dollar index (gold + dollar) +. Rank correlation > 0.
**Byakugan**
- B1 BTC signals from 2018-06: score of 7-day net exchange inflow over exchange supply -; CME asset managers' 4-week change in net position over open interest +; spot taker-buy share 24 h +; short liquidations share of the last 24 h's Kraken volume of liquidations, times size against 30 days -; bid minus ask depth within 5% +. Rank correlation > 0.
- B2 BTC overlay, from 2018-06: gain > 0.
- B3 Forced moves: hourly, 24 h move beyond 2.5 daily volatilities, non-overlapping 24 h, 2022-03+. Regression of the next 24 h return (signed by the move, in volatilities) on log liquidation volume of the losing side against its 30-day mean, controlling for move size. Slope < 0 (forced moves reverse).
- B4 Order book: does yesterday's median depth within 1% (log, against 30 days) improve next-day log realised variance beyond logs of 1, 5 and 22-day variance? Expanding fit, 200-day start, gain in QLIKE > 0.
**Dark Souls**
- D1 BTC: on a buy signal wait 12 h; buy then if the signal is on and price >= signal price, else at the first later 6-hour check that meets both. Gain > 0. Waits of 6, 24 and 48 h reported only.
- D2 Gold signals: wait 1 bar with the same condition; mean per-signal result (volatility units, costs in) delayed minus immediate > 0.
**Haki** (BTC, decisions daily from 2019-06, expanding fit refit every 30 days, first forecast after 500 days, embargo = horizon; added inputs: skew level, skew 5-day change, 25-day implied volatility over 20-day realised, 1-day over 25-day implied volatility; ridge penalty 1 on standardised inputs)
- H1 Direction, 5 days up or not: log-loss gain over base (constant, trend, 5-day return).
- H2 Magnitude, 5-day realised variance: QLIKE gain over base (1, 5, 22-day log variance).
- H3 Continuation, trend-on days: 10-day return > 0: log-loss gain over base (trend strength, volatility ratio).
- H4 Sudden reversal: lowest close of the next 5 days more than 1.5 x daily volatility x sqrt(5) below: log-loss gain over base (same inputs as H3).
- Gold: free history has only GVZ, already judged (helps the 5-day size, a lead). Skew: collected forward since 23 Dec.
**Shikamaru**
- S1 BTC, S2 gold: planner. States = 6 trend-strength bins x volatility rising or not. From past data only, refit every 1 January: average next-day move in each state (shrunk, n/(n+250), to the overall mean) and the chances of moving between states. The planner picks 0, 1/3, 2/3 or 1 of full size by dynamic programming (endless horizon, discount 0.98, 0.1% cost per change, risk aversion 4), replacing the on/off signal. BTC from 2017, gold from 2005. Gain > 0. Fixed stop, target and time exits reported only.
**Pokemon**
- K1 2020-07 to 2025-06, sleeves BTC base, gold base, carry (CARRY-2 `cx_net`). Frozen 40/40/20. Dynamic, weekly: BTC x1.5 if its trend is on and volatility is not rising, x0.5 if trend is off; gold the same; carry x1.5 if 7-day funding > T-bill + 3 points, x0.5 if below T-bill; rescaled to sum 1; 0.1% per unit moved. Gain > 0. Weights by trailing 180-day Sharpe reported only.
**Subaru**
- U1 BTC, U2 gold: on the pooled signals, a logistic model (FILTER-1's 13 clues) refitted every quarter on finished signals, mistakes weighted double unless one bar made more than half the loss (bad luck), against an identical model frozen at the start (BTC end 2018, gold end 2010). Log-loss gain > 0.
- U3 (rates, no p): planted daily clue, rank correlation 0.10 for 4 years, then dead for 2, on resampled Bitcoin returns, 400 worlds. Learner = entry test as fix C plus a drop rule (one-sided CUSUM). Marks: found >= 80%; found when nothing is planted <= 5%; dead clue dropped within a year >= 80%; live clue wrongly dropped <= 10% a year.
## 3. Verdicts
- **PROVEN**: Holm p < 0.05; money tests also positive at double costs and better in at least 60% of years.
- **PROMISING**: raw p < 0.10, right sign in both halves of the sample, and, where a money version exists, gain > 0. **FAILED**: anything else. **UNTESTED**: fewer than 60 usable cases.
- Smallest reliably visible effect (2.49 x se) is reported with every failure. Prior tests on this history the same day (about 47) are stated next to any pass; a raw p near 0.05 is therefore not evidence.
## 4. Combined system
Built only from PROVEN parts, on top of version 1 + SPLIT-1, and compared with each part alone and with the existing hybrid (HYBF Bitcoin, gold rule) at the same capital and risk. PROMISING parts go into a separate, clearly labelled what-if. No part is added because it looks good in the combination.
## 5. Forward collection
Order-book depth, liquidations, option skew and exchange flows: a collector is written and tested on development dates only; it starts when AP agrees.
## Amendment 1 (23 Dec 2026, before any outcome was computed)
- Kraken's liquidation record is one hourly total, without sides. So B1 uses log 24 h liquidations against their 30-day mean (-), and B3 uses the same total instead of the losing side's.
- Option forwards come from put-call parity at the near-the-money strikes (same day, else the median of the last 5 days), so that futures premium is not mistaken for skew.
- All paired p-values, forecasts included, use the 91-day block bootstrap; FILTER-1's month-clustered errors for the pooled signals, with standard errors clustered by month for D2.
- D1 keeps each book's own size once it enters; the brake is not recomputed for the few hours of waiting.
## Amendment 2 (23 Dec 2026, after 12 of the 17 results, before the runs it describes)
- Seen so far: K1 missed narrowly (gain +1.5, p 0.104). Taking its rule apart afterwards, the part "an asset whose trend is off lends capital to the others" gave +1.9 (p 0.03) on the same data. That is a guess found by looking, so it gets one fresh check:
- **K2** Bitcoin base and gold base, frozen 50/50, 1 Oct 2015 to 30 Jun 2020, a period not used by K1. Weekly, an asset whose trend is off gets x0.5, then rescaled to sum 1; 0.1% per unit moved. Gain at equal risk > 0. The Holm family becomes 18.
- S2 was first run on an engine history starting in 2014; the registered start is 2005, so it was rerun on MINT's gold series from 2000 (first run -> +0.1, rerun -> -0.3; both fail).
- D2 and U2 meet the letter of the pass rule. Checks written after the result (`D2_check`, `U2`'s constant forecast) decide whether they are useful; a check can only lower a verdict, never raise it.
## Amendment 3 (23 Dec 2026, after all 18 results, before the runs it describes)
H2 (size of the next 5 days) passed and H4 (sudden reversal) is promising. A better forecast is not profit, so both get one money test each, and the family becomes 20. MI-1 already found that sizing with a 1-day option price did 4.6% a year worse, so the prior is not friendly.
- **C1** BTC base with the 5-day volatility forecast of H2 (new model) in place of the 20-day average when setting the size; same target, cap, trade band. From the first forecast to 30 Jun 2025. Gain > 0.
- **C2** BTC base at half size on days when H4's reversal chance (new model) is above the 80% mark of its own earlier forecasts (at least 100). Same period. Gain > 0.
- Check on H4, can only lower it: does the same model predict sudden RISES of the same size equally well? If so it is a size forecast, not a reversal forecast.
- Check on H2: the gain over a stronger base that also has the last 6 hours' variance.
