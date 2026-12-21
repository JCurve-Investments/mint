# MINT R&D Phase 3: comparison report, 21 Dec 2026

Claude Doc: https://claude.ai/artifact/38ofWCnmhexTNm6nygXzfg

Research only, paper only, free data only. Nothing is merged and nothing live has changed. The holdout (1 Jul 2025 onward)
**was not used**. Every test was pre-registered before its result was computed:
- unified strategy and report: research/v3/UNIFIED_PREREG.md (af168b1fa);
- direction: research/direction/PREREG.md (57f1e8bfe);
- magnitude: research/v3/magnitude/MAGNITUDE_PREREG.md (37e5da50c, 410cbd107);
- volatility: research/v3vol/PREREG.md (7bbddc07b, 8ee28ca3e);
- news reader: R2_PREREG.md (f339b64f2).

## 1. Bottom line
- **No new MINT intelligence passed its pre-registered gate** in this round, for either asset.
  - Direction: 0 of 10 tests passed.
  - Magnitude: failed. One part passed: Bitcoin at 1 day only.
  - Volatility: no new model beat the previous best (0/16, including 4 GDELT news-attention and news-tone tests).
  - Unified strategy: neither version beat the plain conventional strategy (gate U1).
- **"Improved MINT" makes more money than current MINT, but not because of intelligence.** It makes more because it uses the plain 1-month trend rule for Bitcoin (and the MA 50/200 rule for gold) instead of current MINT's learning model. A version with no MINT intelligence at all does just as well.
- **The one real improvement is in forecasting Bitcoin volatility.** The range-based volatility model from the previous phase forecasts better than current MINT's method. That better forecast did not raise profits.
- **Can MINT's news intelligence give a measurable advantage?** Not shown. It cannot be tested on past data:
  - MINT's headline archive starts in November 2026;
  - older headlines fall inside the AI's training window.

  The improved reader reads the news far better than current MINT, but on 79 past calls that did not turn into better calls (58.2% vs 55.7% right, p 0.79). Its real test is forward, from 21 Dec 2026.
- **There is no holdout candidate**, so I do not recommend unlocking the holdout.

## 2. The comparison table (historical: development period Jan 2020 to Jun 2025, data already seen in earlier work)
**Current MINT** = the published Time Machine learning model: EWMA volatility, and a "size = volatility" range for move sizes. Live-record figures are marked "live".
**Improved MINT** = the best model that passed its own gate, or current MINT's method where nothing passed. For trading, this is the unified strategy U3.

### Bitcoin
| Metric | Current MINT | Improved MINT | Improvement |
|---|---|---|---|
| Directional accuracy (5 sessions) | 53.1% on the 77% of days it made a call. Always-up on the same days: 54.2%. Live: 54.6% vs always-down 54.3% (24 h, n 319) | No direction model passed. Best candidate: 54.0% vs always-up 55.2% (1 session) | **None demonstrated** |
| Magnitude accuracy (average quantile loss; lower is better) | 1 day: 0.00752. 5 days: 0.01759. 90% range covered 90% / 89% of moves | 1-day model M1: 0.00743, 91% covered. No 5-day model passed | **1.2% lower loss at 1 day** (Holm p 0.004). None at 5 days (0.3%, not significant) |
| Volatility accuracy (QLIKE score; lower is better) | −5.884 (EWMA 20 days) | −5.930 (range-based HAR) | **+0.046, 90% CI [+0.011, +0.083]**. This is the V2 result, not a new one |
| Net return | +243% total, 25.1%/yr | +571%, 41.4%/yr | +16.3 points per year. **This comes from the trend rule**: the version with no MINT intelligence makes +573% |
| Risk-adjusted return (Sharpe) | 0.86 | 1.28 (the version with no MINT intelligence: 1.33) | +0.42, from the trend rule |
| Maximum drawdown | −34.2% | −42.4% | **8.2 points deeper.** The volatility-sized version is worse than the plain rule's −37.4% |

### Gold
| Metric | Current MINT | Improved MINT | Improvement |
|---|---|---|---|
| Directional accuracy (5 sessions) | 55.3% on the 86% of days it made a call. Always-up on the same days: 57.0% | No direction model passed. Best candidate: 50.8% vs always-up 51.5% | **None demonstrated** |
| Magnitude accuracy (average quantile loss) | 1 day: 0.00254. 5 days: 0.00572 | M1: 0.00253 / 0.00566 | 0.5% / 0.9% lower loss, **not significant** (Holm 0.71) |
| Volatility accuracy (QLIKE score) | −8.120 (EWMA) | Unchanged (nominated model: EWMA) | **None** |
| Net return | +31% total, 5.0%/yr | +48%, 7.3%/yr | +2.3 points per year, from the MA 50/200 rule (the version with no MINT intelligence) |
| Risk-adjusted return (Sharpe) | 0.53 | 0.72 | +0.19, from the MA rule |
| Maximum drawdown | −21.0% | −15.9% | 5.1 points shallower, from the MA rule |

Holdout column: not run, because no candidate exists. Forward column: starts with the reader feed (21 Dec) and the BTC forward portfolios (21 Dec). Neither has enough data yet.

## 3. Does MINT intelligence add profit beyond conventional strategies? (gates U1 to U3, Holm)
| Test | BTC | Gold |
|---|---|---|
| U3 (combines the components that passed) minus the conventional base, extra return per year (90% CI) | −0.6% [−5.0, +4.6], Holm 1.0 | Same as the conventional base: no component qualified |
| U3-ML (meta-labelling: MINT's event and volatility signals decide whether to take each base trade) minus the conventional base | +2.7% [−5.4, +10.6], Holm 0.80 | −2.3% [−5.9, +2.3] |
| U2: Sharpe and drawdown | U3 fails (1.28 vs 1.33). U3-ML passes (1.43 vs 1.33; drawdown −32% vs −37%) | U3-ML fails (0.35) |
| U3g: learning minus frozen | U3 +0.4% [−0.5, +1.3]. U3-ML +1.5% [−5.6, +8.4] | U3-ML +1.0% [−2.3, +4.6] |
| Current MINT learner minus its frozen twin | −4.7% [−15.5, +6.7] | +1.0% [−2.4, +4.3] |
| Doubled costs | Same ranking. U3-ML +1.8% [−6.2, +9.4] | U3-ML turns negative (−1.7%/yr) |

- **Deflated Sharpe** assumes at least 600 configurations tried across the project. For BTC it is: plain trend rule 0.86, U3-ML 0.91, current MINT 0.48. For gold, everything is below 0.16.
- Read this way, even the BTC trend rule's Sharpe is not decisive once you allow for how much has been tried.
- **The best lead is U3-ML for Bitcoin:** a smoother path (2022: −8% vs −32%) for similar returns. It is still not significant, so it is a lead, not a result.

## 4. Where profit is made and lost (conventional BTC base; full tables in research/v3/unified/out/u3.json)
- **Exits:** holding until the signal flips beats a fixed 21-session hold by +24%/yr. Trend profits come from a few long rides: 44% of episodes win, the average win is +10.4% and the average loss −3.3%.
- **Sizing:** volatility sizing adds +16%/yr compared with the same trades at a constant size.
- **Entry timing:** a 1–2 day delay costs little (−0.9 to +2.5%/yr). Speed is not the edge at this horizon.
- **Missed moves:** the rule captures 44% of what a perfect-direction rule with the same sizing would earn. It was flat on 160 days that came before large rises.
- **Costs:** fees and slippage take 6.5% of gross profit, and funding takes another 4.1%/yr. Gold meta-labelling traded too often: costs took 39% of its gross profit.

## 5. What this means
1. **Direction:** across Stages 1–6, the gold study, V2 and this round, dozens of pre-registered direction tests (hundreds of configurations) have now failed. The only directional edge MINT has is a published anomaly (Bitcoin trend), and that is not news intelligence.
2. **Magnitude and volatility:** the forecasts are measurably better, but only slightly (BTC volatility, BTC 1-day ranges). They help with risk reporting, not profit.
3. **News intelligence:** whether it works is still an open question, and only forward data can answer it. The test that matters is now running: the reader's daily shadow feed, frozen 21 Dec.
4. **Proposed next steps** (each needs AP's approval and its own pre-registration):
   - (a) a forward shadow log comparing reader-filtered and unfiltered BTC momentum decisions, scored after a pre-set number of events;
   - (b) U3-ML BTC as a forward shadow (no portfolio), so the lead is judged on unseen data;
   - (c) keep the holdout locked until a candidate passes U1.

## 6. Data and method notes
- **Gold FOMC timing (found by the magnitude thread):** Yahoo's GC=F close is the 13:30 ET settlement, which comes before the 14:00 ET FOMC statement. So the gold FOMC reaction shows up in the next session.
  - This does not affect the U3-ML shock classes, which come from 2-year yields and the S&P 500.
  - It does affect the V2-P1 gold event-day descriptions.
- **Gold GVZ:** it formally passes one volatility test, but same-day GVZ is published after the gold settlement. The clean, lagged version fails Holm. Treat it as a forward lead only.
- **Clarifications made during coding, before any results were seen:**
  - the shock class "unclassified" counts as no shock;
  - shock classes are used from two days after the event, because the 2-year yield is published the next day;
  - the current-MINT learner was run exactly as published.
- **BTC volatility forecasts** were recomputed with the identical V2-P1 code, because the volatility thread's files were not yet pushed.
