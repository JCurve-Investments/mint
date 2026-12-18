# MINT Stage 3: speed-first vs surprise-based vs reaction-based (backtest only, 2026-12-18)

**Question.** Can any of three event-driven approaches make consistent risk-adjusted profit after realistic costs?
**Answer.** No. None of the three passed the out-of-sample gates. The common cause is that no method gets the **direction** right.
Speed, surprise size and reaction size are all measurable, but direction is still close to a coin flip, so the 0.18% round-trip cost turns
every rule into a loss.

## Method (same discipline as Stages 1-2)
- **Data (free):** Kraken Futures 1-minute candles, 2024-01-01 to 2026-12-18, 1.56M minutes per asset.
  - Bitcoin uses PF_XBTUSD trades.
  - Gold uses Kraken's PAXG **spot index**. The perp's own trade candles are 92% flat (stale); the index is 1.9% flat.
- **Split:**
  - Train 2024-01 to 2025-06
  - Validation 2025-07 to 2026-03
  - **Untouched test 2026-04 to 2026-12** (same test start as Stage 1)
- **Selection:** a rule is chosen on train, must be positive on train and on validation, and is then reported once on test.
- **Costs:** 0.18% round trip (taker fee + slippage + half spread, as in the paper engine), plus funding charged as a cost on every hour held.
- **Execution:** entry 1 minute after the signal. One position per asset at a time.
- **Risk metrics:**
  - net basis points (bp) per trade, with a 95% range from a day-block bootstrap
  - annualised Sharpe from daily P&L, with no-trade days counted as 0
  - max drawdown
  - trades per year

## A. Speed-first: trade news L minutes after publication (`speed.py`)
- **Sample:** 254 two-hour news episodes from MINT's live events (58 rated "high impact" by the AI). Train is before 1 December; test is December.
- **Grid:** latency L = 0, 1, 5, 15 or 60 minutes, or MINT's actual detection time. Hold = 15, 60 or 240 minutes.
- **Direction from:**
  - AI analysis
  - MINT forecast
  - the market's own first-L-minute move
  - the reverse of that move
  - always-down

| 60-min hold, all episodes | L=0 | L=1 | L=5 | L=15 | detection |
|---|---|---|---|---|---|
| AI direction, net bp/trade, train / test | -18 / -21 | -17 / -22 | -17 / -13 | -16 / -10 | -16 / -13 |
| Early market reaction, net bp/trade, train / test | n/a | -21 / -14 | -19 / -18 | -21 / -8 | -15 / -23 |
| **Perfect direction (oracle), gross bp** | 42 | 43 | 44 | 41 | 41 |

- **Even instant detection (L=0) loses.** With AI direction the result before costs is about -3 bp, so there is no skill to speed up.
  The high-impact subset is no better: AI direction is -25 to -16 bp on test.
- **The opportunity exists only with direction known.** A perfect-direction trader would gross 42 bp in 60 minutes and 81 bp in 240 minutes, clearing costs in 58% and 79% of episodes.
- **Always-down over 240 minutes was +10 bp on test.** This reflects the November-December downtrend, not skill: the same rule loses over 60 minutes.
- **Verdict: rejected.** Faster detection cannot help while direction is unknown.

## B. Surprise-based: scheduled US data at 08:30 New York (`surprise.py`)
- **Signal:** free consensus data does not exist, so the surprise is **market-implied**: the first k-minute move after 08:30 ET on every weekday.
  - Trading it needs no calendar, so the calendar cannot leak future information.
- **Grid (216 configs):** signal asset × traded asset × k ∈ {1, 2, 5} × threshold ∈ {top 50%, 25%, 10%} × hold ∈ {15, 60, 240} × continuation or reversal.
- **08:30 is special in size:** the 1-minute move is 11.9 vs 8.1 bp for BTC and 6.2 vs 2.8 bp for gold, compared with other clock minutes.
- **Best on train:** gold signal → BTC trade, reversal. Train +43 bp (n=39), but **validation -48 bp**.
- **Passed train + validation:** BTC 5-minute move in the top 10%, reversal, 240-minute hold.
  - Train +39 bp [-15, +98], validation +20 bp (n=13)
  - **Test -41 bp [-127, +46], n=16, hit rate 31%, Sharpe -1.28, -23 bp even before costs**
  - The same rule at 40 random non-release clock minutes did as well or better 62% of the time.
- **Only 12 of 216 configs** were net positive on test.
- **Persistence:** the sign of the pre-cost result matched from train to validation in 48 of 102 configs (chance level). The train-test correlation is -0.09.
- **FOMC decisions (14:00 ET, 24 meetings, descriptive):** a perfect-direction trader entering 2 minutes after the decision would have grossed 74 bp (BTC) and 47 bp (gold) over 60 minutes, clearing costs 75% of the time. No tested signal supplies that direction.
- **Verdict: rejected** with free data. A true surprise test needs consensus forecasts, which are a paid data source. That is the only remaining variant of this approach.

## C. Reaction-based: trade the market's own shock (`reaction.py`)
- **Signal:** a k-minute move beyond q standard deviations of trailing-24h volatility (no look-ahead).
- **Grid (144 configs):** continuation or reversal × hold ∈ {15 min, 1h, 4h, 24h} × k ∈ {5, 15, 60} × q ∈ {3, 4, 6} × 2 assets.
- **0 of 144 configs were positive on both train and validation.** Nothing reached the test.
  - For transparency: only 4 of 144 were net positive on test.
  - Effects flip between periods: the pre-cost sign matched train-to-validation in only 24 of 72 configs. The train-test correlation is 0.11.
- **News-conditioned, from 6 Nov 2026:** shocks within 2 hours after a MINT news event are no better than shocks without news.
  - BTC 15-minute continuation, 1h hold: news -34 bp [-62, -2] (n=34) vs no news -20 bp.
  - Gold: -20 vs -20 bp.
  - Every combination is negative.
- **Verdict: rejected.**

## What this means
1. **The bottleneck is direction, not speed or cost.** Before costs, every chosen rule is near zero or negative. A cheaper venue or maker orders would not make them profitable.
2. **Size is predictable; direction is not.**
   - Scheduled 08:30 data moves markets 1.5-2.2 times more than other minutes.
   - FOMC moves clear costs 75% of the time.
   - High-impact news is 1.38 times larger in the first hour after publication (Stage 2).

   This is the only stable predictability found in Stages 1-3.
3. **MINT's best use is as an event-risk monitor, not a direction forecaster.** A testable next step is **risk management**: cut exposure before scheduled high-volatility slots and size positions by forecast volatility (a "volatility-managed" portfolio). It can be tested against plain buy-and-hold on the same data, with the same gates.

## Limits
- **Event calendars:** FOMC dates come from the Fed's published schedule and are used for description only. The 08:30 rule uses no calendar.
- **News sample:** speed-first rests on 5.5 weeks of news in a single regime. Publication times are RSS timestamps that cannot be verified independently.
- **Gold prices:** gold uses the spot index as its price. The paper engine trades the perp mid, which stayed within 0.1% of mark.
- **Overlapping grid:** configs overlap and are correlated, so "N of M configs" counts are indicative, not independent tests.
- **Runtime:** about 15 to 25 seconds per script on 4 CPUs. Data fetch about 1 minute.
