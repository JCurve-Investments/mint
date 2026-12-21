# Hybrid MINT: architecture (HYB-1, 21 Dec 2026)

Goal (AP, 21 Dec 11:03 UTC): one unified, independently optimised decision system per asset (Bitcoin, gold, $10,000
virtual each) that combines economic intelligence, quantitative intelligence, and risk/execution intelligence. Every
component may influence direction, timing, size, expected move, risk and abstention, **in proportion to its demonstrated
out-of-sample value**. Paper only. Holdout (>= 2025-07-01) locked. Existing experiments, portfolios and forward rules
untouched.

## 1. Layers
```
L0  Point-in-time store (research/timemachine/pit.py) + forward collectors (Deribit surface, Kalshi snapshots,
    primary-source news, Binance positioning, GVZ). Every row carries available_at.
         |
L1  Components (each writes walk-forward forecasts per research/v3/INTERFACE.md + section 3 below)
    A. Economic intelligence        B. Quantitative intelligence       C. Risk & execution intelligence
       anticipation engine (WS-C)      trend: BTC 1m TSMOM, gold MA       cost model: fees, slippage, funding
       expectations & surprises        carry / funding                    vol forecast: BTC range-HAR, gold EWMA
       independent nowcasts            positioning: funding, OI, COT      magnitude: M1 / EWMA-normal quantiles
       scenario reaction maps          taker-flow imbalance (H2)          crash-risk (H1)
       regime state (H6)               options: DVOL, GVZ, fwd surface    drawdown & exposure limits
       priced-in measure               cross-asset (S&P, VIX, DXY, 2y)    entry/exit and abstention rules
       asset drivers                   announcement premium (H3)          release-hour variance (H4)
       news reader (forward only)
         |
L2  Evidence-weighted decision layer, one per asset (section 2)
         |
L3  Learning layer: frozen | scheduled refit | adaptive weights | regime weights | champion-challenger (section 4)
         |
L4  Decision journal + explanation + Time Machine replay export (section 5)
```

## 2. Decision layer (how components combine without arbitrary weights)
For each panel day t and asset:
1. **Base position** b_t in [0, 1] (long-flat) from the trend rule (BTC 1m TSMOM; gold MA 50/200). This is the
   quant-only benchmark's direction.
2. **Direction model.** Each direction-capable component k gives a calibrated probability p_k (isotonic on its own past
   walk-forward output). The combiner is a ridge-penalised logistic stack on logit(p_k), the base signal and a short,
   pre-registered list of interactions (event-day x crowding, regime x trend, surprise x regime). It is fitted only on
   data available at the last checkpoint, with the penalty chosen by time-series CV inside the training window.
   A component with no out-of-sample skill gets a weight near zero automatically; no hand-set weights.
3. **Expected net edge** e_t = (2 p_t - 1) * E|r| (from the magnitude quantiles) - expected cost (fees + slippage +
   funding over the holding period). Abstain (no new position, hold existing only if the stack still agrees) when
   e_t <= 0.
4. **Size** s_t = clip( target_vol / vol_forecast_t ) x conviction(p_t) x event_mult_t x crash_mult_t, capped at 1x
   notional (no leverage beyond the existing paper engine's limits). conviction, event_mult and crash_mult are
   monotone maps whose shapes are fixed in the pre-registration and whose levels are fitted like step 2.
5. **Exit** when the stack's direction flips, when e_t turns negative for 2 consecutive days, or at the risk stops
   (daily loss stop 3%, drawdown brake: halve size below -15% from peak). Timing changes (enter now vs wait for a
   release) come from the event engine: no new entries 30 min before top-tier releases; size cut on event days by
   event_mult.

## 3. Interface additions (extend research/v3/INTERFACE.md)
Component files `research/hybrid/<component>/out/forecasts_<asset>.csv`, same date clock, plus optional columns:
| column | meaning |
|---|---|
| `p_crash_10d` | probability of a fall below -10% (BTC) / -5% (gold) within 10 sessions |
| `event_mult` | multiplier for expected variance today from scheduled events (1 = none) |
| `regime` | categorical regime label known at t |
| `ant_<release>_<field>` | anticipation features: e.g. `ant_cpi_nowcast_gap` (independent nowcast minus market median, in s.d.), `ant_cpi_p_hot`, `ant_cpi_implied_move` |
| `surprise_<release>` | realised surprise in s.d., only on rows dated after release time |
| `flow_imb_<h>` | taker buy-minus-sell imbalance features |
Every file must have a `<model>_frozen` twin (fitted once on data <= 2019-12-31, or the first 2 years where history starts later).

## 4. Learning layer (each compared with an identical frozen twin)
| Variant | Rule |
|---|---|
| Frozen | Stack fitted once at the first checkpoint, never changed |
| Scheduled | Refit every quarter on all data available then |
| Adaptive weights | Component weights updated monthly by exponentially weighted out-of-sample log-score skill (half-life fixed in prereg) |
| Regime weights | Separate stack weights per regime, shrunk toward the pooled stack |
| Champion-challenger | Scheduled/adaptive challengers replace the champion only when they beat it on >= 60 later unseen decisions with paired-bootstrap lower bound > 0 |
A learning variant is adopted only if it beats the frozen twin under PREREG_HYB1 gate G2.

## 5. Decision journal (one row per asset per decision day, plus one per trade)
`decision`, `reason`, `inputs_hash`, `available_inputs` (list of series and their latest available_at),
`contrib_<component>` (signed contribution to logit and to size), `p_up`, `e_net`, `size`, `abstain`, `cost_expected`,
`outcome_ret`, `cost_actual`, `evidence_ok` (was e_net > 0 with p from a calibrated model at the time),
`counterfactual_best` (what the realised outcome would have favoured), `model_version`, `rule_change` (if the learner
changed weights since the last decision). A good decision is judged by e_net and calibration at the time, not by P&L.

## 6. Comparison set (Time Machine, development 2020-01 .. 2025-06; warm-up from earliest data)
Original MINT (published TM learner) | Quant-only (base + V2 vol sizing + magnitude, no economic intelligence) |
Intelligence-only (economic intelligence stack without the trend base) | Hybrid (learning, nominated variant) |
Hybrid frozen | Buy-and-hold. Regimes for **evaluation only**: bull / bear / sideways / volatile from trailing 63-session
return and volatility terciles.

## 7. What cannot be historical (stated in every result)
- **LLM news reading:** headlines before Nov 2026 are inside the model's training window. The reader enters the hybrid
  only through forward data (SH-1 and the new forward shadow). Historical "news" features are limited to non-LLM,
  point-in-time series: release calendar, Kalshi expectations and surprises, ALFRED vintages, GPR.
- **Option skew / event premium:** Deribit history before collection is not free. Forward only (DVOL index is historical).
- **Primary-source latency:** measured forward.
