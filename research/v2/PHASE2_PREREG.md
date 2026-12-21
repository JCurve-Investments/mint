# Intelligence V2, Phase 2 pre-registration (V2-P2), written 21 Dec 2026 before the Phase 1 tests finished

Research only, paper only, free data only, development period 2020-01-01 .. 2025-06-30. Holdout (2025-07-01 onward) stays
locked: the one-time holdout run happens only after AP separately approves unlocking it.
Disclosure: when this was written, the only Phase 1 outcome seen was the partial Track V result for V2 (range-based HAR,
gold p 0.036, BTC p 0.001, Holm not final). Nothing below depends on which tests pass; the rules are mechanical.

## 1. What goes into each asset's V2 model (decided by Phase 1, mechanically)
- **Volatility forecast:** HAR baseline (Track V) plus every V term that PASSES for that asset, all in one walk-forward
  OLS (same fitting rule as Phase 1). If no term passes: the HAR baseline alone.
- **Magnitude filter:** used only if M1 or M2 PASSES for that asset (if both pass, M2). (First draft: "on a day whose next day is a
  scheduled event"; corrected before any M result: M2 uses the event-day reaction, which is not known the day before.
  So the filter applies to the same window M predicts: for the 5 sessions after the Phase 1 entry close of each event,
  position size is multiplied by clip(σ5 / predicted |move|, 0.5, 1.0) = clip(1 / ẑ, 0.5, 1.0), with σ5 and ẑ as defined
  in the Phase 1 pre-registration. Otherwise no filter.
- **Direction:** the base rule is fixed now from earlier evidence, not from Phase 1:
  BTC = 1-month time-series momentum, long or flat; gold = MA 50/200, long or flat (the best gold lead, never passed).
  Every D test that PASSES for the asset adds an event sleeve: from the Phase 1 entry close, exposure = rule sign ×
  vol-scaled size, held 5 sessions. Base and sleeves add; total exposure is clipped to [−1, 1] (gold, BTC long-short
  only through a sleeve; the base rules stay long or flat).
- **Sizing:** exposure = clip(target / forecast annual vol, 0, 1). Targets fixed a priori, as in sim.py: BTC 40%, gold 12%.

## 2. Versions simulated (sim.py execution, costs and funding; BTC lag 0, gold lag 1)
| Version | Description |
|---|---|
| Plain | Base rule with the existing EWMA vol-targeting (sim.vol_scale) |
| V-sized | Base rule sized by the V2 volatility forecast |
| V2 full | V-sized + magnitude filter + direction sleeves (whatever passed) |
| Learning V2 | Existing Time Machine learner (engine.py) with the V2 volatility forecast in place of EWMA |
| Frozen V2 | Its frozen twin, same forecast |
Benchmarks reported: buy-and-hold, vol-targeted hold, exposure-matched hold, the existing Time Machine learning model and
frozen twin, and the existing fixed benchmarks (sim.benchmarks). Costs ×1 primary, ×2 reported.

## 3. Gates (per asset; Holm across the two assets within each gate)
- **G1 (value of V2):** alpha of the daily difference V2 full − Plain (study.diff method: OLS on buy-and-hold net returns,
  annualised), 90% block-bootstrap CI (20-day blocks, 2,000 reps) above zero, and one-sided p < 0.05 after Holm.
- **G2 (risk-adjusted):** V2 full Sharpe above the exposure-matched hold's Sharpe AND V2 full maximum drawdown shallower.
- **G3 (beyond market exposure):** V2 full alpha vs buy-and-hold, 90% CI above zero.
- **G4 (learning):** Learning V2 − Frozen V2 alpha, 90% CI above zero. A fail means the learner is not used.
- V2 for an asset **passes Phase 2** only if G1, G2 and G3 all pass. A pass is a candidate for the one-time holdout run
  (needs AP's approval) and then forward paper testing; a fail is reported plainly.

## 4. Time Machine
Schema 1 holds three equity lines (learning, frozen, buy-and-hold), so the replays are produced by the existing exporter
from the Learning V2 / Frozen V2 run (the learner with the V2 volatility forecast), with a clear "V2 research model,
development period" label; the V2 full model's results are written into the replay summary and the report.
(Amended 21 Dec before any Phase 1 result except the partial V2 term noted above.) On a branch from main. They are not merged without AP's approval. Existing replays stay.
