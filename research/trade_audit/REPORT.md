# MINT trade audit and unified-strategy proposal (research only)

18 Dec 2026. Nothing here changes the trading engine, the strategies, the frozen trial or MINT's forecasting. All of it is paper-only analysis.
Reproduce: `audit.py` → `summarize.py` → `controls_alts.py` → `table.py`, run on the ledger, `data/seen_events.json` and Kraken 1-minute candles (see the docstrings). Every trade, row by row: `TRADES.md`.

## 1. Bottom line

1. **Every closed trade was audited: 29 trades by A-D, which come from only 15 distinct news events.** Adaptive (D) copies trades from the other three, so there are 15 independent outcomes, not 29.
2. **The results are what chance would produce.**
   - 23 trades ended at their stop or target. 16 of them won. A coin-flip market would give 15.5 wins with the same stop and target distances.
   - Over each forecast window, 12 of the 15 events moved less than normal market noise.
   - Of the 16 winners, 15 are best described as luck and 1 as earned.
3. **MINT's trades did no better than random entries.** Average net result per trade:
   - MINT's trades (A-D): −0.23% of position
   - Random-entry controls (F, same exits and costs, 285 trades): +0.44%
   - 11% of random samples did worse than MINT. So MINT is not significantly worse than random, but there is no sign it is better.
4. **The losses are mostly structural, not bad luck on single trades.**
   - The news was often old.
   - The forecasts were smaller than ordinary price noise.
   - Many events were not market-moving news.
   - The stop and target design needs a 64% win rate after costs.
   - Costs were $151 of the $253 total loss.
5. **A unified weighted strategy is the right long-term shape, but not yet.**
   - There is currently nothing with proven predictive value for it to weight.
   - With 15 independent outcomes, any weights it learned would be fitted to noise.
   - The sequence I recommend is in section 6.

## 2. What was audited and how

**Data**
- Every `trade` record for portfolios A-D in the validation ledger, 9-18 Dec 2026.
- Each trade was joined to:
  - its decision record: the engine's features at the moment of the decision (probability, size of the move already happened, trend, volatility, costs, spread)
  - its signal record
  - MINT's event record: headline, sources, first published report, MINT's prediction and reasoning, similar past events, and MINT's own verdict
- Prices: Kraken Futures 1-minute candles.
  - Bitcoin: PF_XBTUSD trades.
  - Gold: the PAXG spot index, because 77% of the perpetual's minutes have no trades.

**Replay check**
- The engine's exits were re-simulated from the candles.
- The replay matches the recorded result of every trade to within 0.03-0.08% of position size. The small differences come from fills versus candle extremes, and from gold spot versus the perpetual.
- So the alternative exit rules below are replayed reliably.

**Per-trade measures**
- why it was opened (the engine's own reason text)
- what MINT considered: headline, number of sources, prediction, confidence, similar past events
- news age at entry
- how much of the move happened before MINT saw the news
- whether the forecast was right at the end of its window
- whether that move was bigger than normal noise for the window
- stop and target distances and reward-to-risk
- position size and risk as % of equity
- costs (fees, slippage, spread, funding)
- MFE and MAE: the furthest the price went for and against the trade while it was open
- seven alternative exit rules
- a verdict

**How the verdict is decided** (fixed rules, applied to every trade the same way)

| Verdict | Rule |
|---|---|
| luck | won, but the window move stayed inside normal noise |
| noise loss | lost, and the move stayed inside noise |
| forecast failure | a real move went against the trade, or the window ended with the trade against the price |
| earned | won, and a real move beyond noise went the trade's way |

## 3. Findings

| | Ride (A) | Confirm (B) | Fade (C) | Adaptive (D) | All |
|---|---|---|---|---|---|
| Trades / wins | 11 / 5 | 6 / 3 | 3 / 2 | 9 / 6 | 29 / 16 |
| Net $ | −71.7 | −92.9 | −67.5 | −20.6 | −252.7 |
| Costs $ | 64.7 | 25.3 | 16.7 | 44.7 | 151.4 |
| Average win / loss $ | 54 / 57 | 29 / 60 | 13 / 94 | 27 / 60 | 34 / 61 |
| Target ÷ stop distance, as designed | 0.78 | 0.38 | 0.30 | 0.41 | 0.53 |
| Win rate needed to break even | 51% | 67% | 88% | 69% | 64% |

Verdicts across all 29 trades: 15 luck, 1 earned, 5 noise losses, 8 forecast failures.

**Forecast accuracy (15 events)**
- MINT's direction was right at the end of the window for 6 of 15 events.
- "Always down" would have been right for 9 of 15.
- 10 of the 15 forecasts said down.

**Speed**
- 8 of the 12 events with a known publication time were more than 2 hours old at entry.
- Typical age: about 5 hours. Oldest: 17-19 hours.
- Example (trade 1): "Gold hits three-week high…" was 17 hours old. Gold had already moved +1.8% before MINT saw it.

**Size of the forecasts**
- 24 of 29 trades forecast a move smaller than one standard deviation of normal price swings over the same window.
- 12 of 15 events finished their window inside that noise band.
- So most forecasts are too small to tell apart from noise even when they turn out right.

**Exits that ran out of time**
- 6 trades (3 events) closed at the end of the forecast window. All 6 lost: −$217, 86% of the total loss.
- These are the trades where the predicted move never happened.

**How far trades moved while open** (in units of R, the stop distance)
- Winners: went +0.47R their way on average, at worst −0.21R against.
- Losers: went at most +0.29R their way, −0.80R against.
- Losers rarely looked right at any point. Stops were not being hit by brief spikes: only 2 trades were stopped out within an hour and then recovered.

**Size and risk**
- Every trade risked about 1% of equity at its stop, as designed.
- Sizing worked correctly and caused none of the losses.

### Patterns that recur across winners and losers

| Pattern | Evidence | Kind |
|---|---|---|
| Stale news | 8 of 12 dated events more than 2 h old at entry. Old-news trades: −$250 over 18 trades. Fresher ones: −$100 over 7 | systematic (detection speed) |
| Move already done | 4 events had already moved more than half the forecast before MINT saw them | systematic |
| Weak event choice | Of 15 events, 4 were price-recap or opinion headlines ("Gold falls from 3-week peak…", "Gold's 2027 outlook"), 8 were minor crypto crime or legal stories, and only 3 were plausible market movers | systematic (relevance filter) |
| Leaning down | 10 of 15 forecasts said down. Recap headlines were read backwards: "Gold falls…" was forecast as up twice | systematic (prediction step) |
| Forecasts inside noise | 24 of 29 trades | systematic (forecast step) |
| Payoff shape | The stop is always at least as far as the target (`min_stop_to_target` = 1.0). Average reward-to-risk 0.53, so break-even needs 64% wins. Without an edge, this shape wins often in small amounts and loses less often in larger amounts. That is exactly what happened ($34 average win, $61 average loss) | design choice (does not lose money gross by itself) |
| Costs | About 0.09% of position per trade, and 60% of the total loss. The forecasts are too small to cover them | systematic |
| Long vs short | Longs −$272 (13 trades), shorts +$20 (16 trades) during a falling market | market conditions |

## 4. Would different decisions have done better? (hindsight, cross-checked)

Average net result per trade under each exit rule, replayed on MINT's trades and on the two random controls.

| Exit rule | MINT A-D (29) | Random selector E (186) | Random entry F (285) | Consistent? |
|---|---|---|---|---|
| Actual | −0.23% | −0.33% | +0.44% | |
| Take profit at half the target | **+0.40%** | −0.01% | +0.15% | **No**: helps E and MINT, hurts F |
| Stop twice as far | +0.02% | −0.10% | +0.49% | Small gain in all three, within noise |
| No stop, keep the target | +0.03% | −0.08% | +0.55% | Same as above |
| Move stop to entry at +0.5R | −0.28% | −0.37% | +0.34% | **Worse in all three** |
| Stop half as far | −0.31% | −0.35% | +0.48% | Mixed |
| Hold to the end of the window, no exits | −0.63% | −0.59% | +0.09% | Worse in all three |

Reading:
- No exit rule turns these trades into a dependable edge.
- "Half target" looks best on MINT's own trades (26 of 29 would have won), but it fails on the random-entry control. Treat it as a fitted result, not a rule.
- Moving the stop to break-even (the BE challenger in the live trial) would have hurt everywhere in hindsight. The live challenger result, not this replay, decides it.
- Under a market that moves without memory, no stop or target arrangement can create profit. Only the direction call can.
- This confirms what you said earlier: better execution cannot fix the forecasts.

Per trade, the better alternative was usually **not to trade at all**. That applies to every trade where the forecast was smaller than the noise band and the news was more than 2 hours old.

## 5. A unified adaptive strategy: should we build one?

### What it would be
One decision model per alert:

1. Score the expected value of each possible action: buy, short, wait, avoid, and exit for open positions.
2. Expected value = (probability the move goes our way × target) − (probability it goes against us × stop) − costs.
3. The probabilities come from a weighted combination of the variables you listed.

The question is how those weights get set.

### Critical comparison with the adaptive selector (D)
- D already is a small version of this. It picks ride, confirm, fade or no trade from fixed thresholds on how much the price has already moved, the trend, probability and the number of sources.
- D lost least (−$21) and had the highest win rate (6 of 9). But its 9 trades come from 5 events. The engine's own evaluation ranks it at the 56th percentile of the random selectors: +$52 ahead, but the 95% range is −$210 to +$244, so that is noise. Against random entries, A-D rank only at the 24th to 32nd percentile.
- A unified model would beat D only if at least one input has real predictive value that D ignores.
- The evidence so far says none of the candidate inputs does, on their own:
  - Stage 1 (price-based state, 4.5 years): no skill after costs.
  - Stage 2: news direction adds nothing; news plus market context improves forecast accuracy by +0.024, too small to count.
  - Stage 3: speed-first, surprise and reaction approaches all failed.
  - Stage 5: genuine prediction-market consensus surprises are priced within a minute.
  - This audit: MINT's trades did no better than random entries.
- Weighting inputs with no predictive value does not create an edge. It adds parameters that fit noise.

### Overfitting arithmetic
- The net result per trade has a standard deviation of about 2.5% of position.
- Showing a real +0.5% per trade edge (80% power, 5% significance) needs about 200 independent events.
- Showing +0.25% needs about 780.
- At the current rate of about 1.7 independent events a day, that is roughly 4 months and 15 months.
- A model with 8 dynamically weighted inputs needs far more data than either. With 15 events, any learned weights would be noise.

### Proposed architecture (only once the evidence supports it)
Three layers. Only the middle one learns, and it learns slowly.

1. **Gates: no fitting, decided from what we already know.** Each gate maps to a weakness this audit found.
   - **Freshness:** news at most 60 minutes old at entry, and less than half the forecast move already done.
   - **Signal above noise:** forecast move at least 1× the window's normal swing, and at least 4× round-trip costs.
   - **Relevance:** skip price-recap and opinion headlines, and minor legal or crime stories, unless MINT's own records show that category moves prices.
   - **Calendar:** no new entries in the 30 minutes before scheduled economic releases or Fed meetings (from Stage 4).
2. **Probability: shrunk, slow, few inputs.**
   - At most 4 inputs, fixed in advance. Candidates: MINT direction, AI impact rating, news age, 24-hour trend.
   - A logistic model whose weights start at zero and only move as evidence accumulates (each weight needs about 30 or more independent events behind it). This is what "performance in similar conditions" means in practice. Each condition bucket starts at "no edge" and has to earn its weight.
   - Refitted only at monthly checkpoints, on past data only. Frozen in between.
   - Never refitted because of a single loss.
3. **Action:** trade only if expected value after costs is above zero with a margin (the lower confidence bound above zero). Otherwise wait or avoid.
   - Exits stay a fixed, simple shape. Section 4 shows exits cannot create edge.

### Alternatives considered

| Approach | Verdict |
|---|---|
| Keep D, add the layer-1 gates only | **Recommended first.** Fixes the systematic flaws found with no fitting at all, and is testable within weeks |
| Unified slow-learning model (above) | Second step, once at least one input shows value on new data |
| Gradient boosting or neural network over all variables | Rejected for now. Far too little data |
| Bandit (Thompson sampling) choosing among strategies | Principled learn-as-you-go, but it can only pick the least bad of strategies with no edge. Worth adding once one of them shows an edge |
| Equal-weight vote of A/B/C | Same information as D with no selection. No reason to expect better |

### How a candidate would be evaluated (fixed before any result)
- **Runs as a new paper portfolio in parallel** with the frozen A-D, E/F controls and the challengers, on the same alerts, prices and costs. It is never swapped in.
- **Main measure:** net profit per independent event, after costs. Secondary measures: Sharpe ratio, maximum drawdown, and its rank against the random-entry and random-selector controls.
- **Pass:**
  - at least 100 independent events
  - beats D and the random-selector median, with a one-sided p below 0.05 by permutation
  - positive in at least 2 of 3 market regimes (up, down, sideways)
  - no single event more than 25% of profit
- **Learning:** checkpoints are scheduled. Weights change only at a checkpoint, on held-out data. Every change is logged and needs your approval. There is no automatic live change.
- **Stop rule:** if it is still below the random median after 100 events, retire it. Do not keep tuning it.

## 6. Recommended sequence (each step needs your approval)

1. **Now, no engine change:**
   - Add the four gates to the read-only forecast tracker as labels, so every new alert is recorded as "would pass / fail gates".
   - After 4-6 weeks, compare gated and ungated alerts on fresh data.
   - This is the cheapest test of the main finding: are stale, sub-noise and minor-news trades the problem?
2. **If gated alerts do clearly better:** run a "D + gates" paper challenger next to the frozen trial.
3. **Only after an input shows value on new data:** build the slow-learning probability layer as a further paper challenger, evaluated as in section 5.
4. **In parallel, the biggest single lever is detection speed.**
   - Stage 2 found high-impact news moves prices 1.38× normal in the first hour after publication, but MINT typically trades hours later.
   - Faster sources, rather than better weighting, are where an edge could come from.

## 7. Limitations
- 15 independent events in 9 days of a mostly falling market. Every pattern above is a hypothesis for fresh data, not a proven rule.
- 3 events have no record in `seen_events.json`, so their news age is unknown. Their direction comes from the ledger's signal record.
- Gold price paths use the spot index, not the perpetual's own trades. Gold MFE and MAE can be off by a few hundredths of R.
- The verdict labels follow fixed rules, not judgement. "Luck" means the result was indistinguishable from noise. It does not mean the trade was unreasonable when it was made.
- The event-category split (recap / legal / market-moving) was assigned by hand from the headlines. It is not an automatic classifier yet.
