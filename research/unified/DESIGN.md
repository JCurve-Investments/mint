# Unified strategy: design, the learning loop and first evidence (research only)

18 Dec 2026. Paper-only. Nothing here changes the frozen trial, the trading engine or MINT's forecasting.

## 1. What was added

**Gate tracker** (`paper/gates.py`). It runs read-only every cycle once installed.
- It records **every** MINT forecast, alerted or not, taken or not.
- For each forecast it stores:
  - the facts known at decision time: news age, how much of the move had already happened, forecast size against normal swings, trend, sources, probability
  - the four gate results: fresh, above noise, relevant, calendar
  - MINT's own expected value at that moment
  - the result of one **standard hypothetical trade**: same rule for every forecast, stop/target/window exits, 0.18% costs
  - what A-D really made on that event, if they traded it
- Journal file: `paper/validation/gates/opportunities.json`. Evaluation file: `docs/paper/validation/gates.json`.
- Each record is written once, after its forecast window ends, and never edited.
- The gate rules are fixed in code and identified by version and hash.

**Evaluation** (`gates.json`). Each gate alone and all 15 combinations, every time new data arrives. For each set:
- accepted vs rejected: count, independent episodes, mean net, win rate
- a 95% range on the difference, resampling whole episodes
- whether the accepted set beats random subsets of the same size
- a Holm correction across the 15 sets
- MINT's own expected value against the realised result
- a decision-vs-outcome table: kept and won / kept and lost / skipped and would have won / skipped and would have lost

**Status per set (rules fixed before any fresh result):**
- *collecting*: fewer than 60 accepted forecasts or fewer than 30 episodes on fresh data
- *advantage shown*: all of these hold
  - Holm-adjusted p below 0.05
  - accepted mean is positive
  - the 95% range of (accepted − rejected) is above zero
- *no advantage shown*: otherwise

Everything before the install time is labelled history only. Thresholds were partly chosen after seeing it, so it cannot show an advantage.

**Weight fitting** (`research/unified/fit.py`).
- Ridge regression of the standard trade's net % on the decision-time features. The penalty is chosen by time-ordered cross-validation inside the training data.
- Weights are pulled toward zero unless the data insist. A weight counts as evidence only if its 95% episode-bootstrap range excludes zero.
- Then a week-by-week walk-forward: fit on earlier weeks only, decide this week, compare the taken trades with taking everything and with random subsets.

## 2. First evidence: history only (291 forecasts, 179 episodes, 9 Nov - 18 Dec)

**Gates.** Accepted vs rejected, net % per forecast after costs (`research/gates/history_gates.json`):

| Gate set | Accepted (n) | Accepted mean | Rejected mean | 95% range of difference | p vs random (Holm) |
|---|---|---|---|---|---|
| None (take all) | 291 | +0.19% | | | |
| Fresh | 162 | +0.32% | +0.03% | −0.20 to +0.81 | 0.12 (1.0) |
| Above noise | 35 | +0.53% | +0.14% | −0.44 to +1.49 | 0.16 (1.0) |
| Relevant | 146 | +0.12% | +0.26% | −0.72 to +0.43 | 0.71 (1.0) |
| Calendar | 290 | +0.20% | 1 rejected | (too few) | |
| Fresh + above noise | 14 | +1.33% | +0.13% | −0.08 to +3.07 | 0.018 (0.27) |
| All four | 10 | +1.05% | +0.16% | −0.76 to +3.38 | 0.09 (1.0) |

What this suggests (hypotheses only, to be tested on fresh data):
- **Freshness and above-noise point the expected way,** most strongly together. But that set has only 14 forecasts and does not survive the correction.
- **The relevance gate does not help.** As written, it rejects forecasts that did slightly better. Its fresh-data result decides whether it stays.
- **The calendar gate almost never triggers** (1 of 291). It is cheap and stays, but cannot be measured for months.
- **MINT's own expected value does not rank outcomes.** Forecasts MINT itself rated worst (below −0.5%) averaged +0.46%. Its probability should get no weight unless that changes.
- **Every real A-D trade in this window failed at least one gate:** −$320 in total on those events.

**Weights** (`fit_history.json`, ridge penalty 100):
- Only two weights have ranges excluding zero:
  - **Number of sources: +0.17** per standard deviation.
  - **Gold: −0.28,** which reflects gold's fall in this period. It is market drift, not skill.
- All other weights are indistinguishable from zero: news age, share of the move already done, forecast vs noise, probability, trend, alert vs context, relevance, short.
- **Walk-forward** (3 weeks, 186 forecasts tested): the model took 165, averaging +0.09% vs +0.06% for taking everything. Random subsets did as well 33% of the time. **No advantage.**

**Conclusion today:** the evidence supports no weighted model yet. Two things look promising for fresh data: the freshness and above-noise gates, and the number of sources. Everything else stays at zero weight. This is the expected answer with 179 episodes, and it is why the weights must come from the journal over time rather than be set now.

## 3. The unified strategy (target design)

Each MINT forecast leads to one of: buy, short, wait, avoid. Open positions can also be exited.

1. **Gates** (fixed rules): only those the fresh-data test supports stay in. Failed gate → avoid.
2. **Score** = a weighted sum of decision-time evidence.
   - Weights come only from `fit.py` on the journal.
   - Every weight starts at zero and moves only when its bootstrap range excludes zero.
   - Market-drift features (asset, side) are kept separate from skill features, so a falling market is not mistaken for MINT being good at shorts.
3. **Expected value** = predicted net % after costs, from the score.
   - Above zero with margin (the lower bound of its range above zero) → trade in MINT's direction.
   - Clearly below zero by the same margin → the opposite trade is considered only if that also passes the fresh-data test.
   - Otherwise wait, while the forecast window is still open, or avoid.
4. **Exits:** the existing simple stop / target / window rule. The audit showed exits cannot create an edge.
5. **Size:** the existing 1% risk per trade. No sizing by confidence until a calibrated probability exists.

## 4. How MINT learns, without confusing outcomes with decisions

- **Learn from every decision.** The journal holds taken trades, skipped forecasts and missed opportunities alike. Each gets the same hypothetical trade, so the model learns what each kind of forecast is worth, not only what happened to the ones someone chose.
- **Judge decisions by expected value at the time, outcomes in aggregate.**
  - A decision is graded by the expected value the frozen model of that time gave it, never by its result.
  - Whether the model's expected values are right is checked over many forecasts: realised mean by predicted band, the same way `gates.json` checks MINT's own expected values.
  - One win never raises a weight. One loss never lowers it.
- **Scheduled, frozen updates.**
  - Weights are refitted only at monthly checkpoints, on data up to the checkpoint.
  - The new weights first run as a shadow paper portfolio, next to the frozen A-D, the controls and the challengers, on the following unseen month.
  - They count only if they meet the rules below. Every refit is logged with its data range and hash.
- **Adoption** (fixed in advance; your approval is still needed):
  - at least 100 independent episodes in the shadow test
  - beats the adaptive selector and the random-selector median, permutation p below 0.05
  - positive in at least 2 of 3 market regimes
  - no single episode more than 25% of profit
  - If it is below the random median after 100 episodes, it is retired, not re-tuned.

## 5. Next checkpoints

| When | What |
|---|---|
| Weekly (Monday scheduled check) | `gates.json` fresh counts and statuses; any set that reaches "advantage shown" is reported, not applied |
| First monthly refit, about 18 Jan 2027 | `fit.py` on the full journal. If any non-drift weight has evidence and the walk-forward on the newest month beats random subsets, propose a shadow unified portfolio for your approval |
| 60+ accepted fresh forecasts per set (about 4-8 weeks at the current pace) | First real gate verdicts |

## 6. Limitations
- The standard hypothetical trade uses one exit geometry and fixed 0.18% costs. Real A-D trades use the strategies' own rules, and both are recorded.
- Gold uses the PAXG spot index for price paths. Real fills happen on the perpetual.
- History covers one mostly falling market. Weights that reflect drift (asset, side) will not carry over to a different market.
- The relevance keywords are a fixed rule list, not a learned classifier. Its weak history result is part of the evidence.
