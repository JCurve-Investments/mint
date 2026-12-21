# HYB-2 pre-registration: how new components join the hybrid (21 Dec 2026, 12:10 UTC, before any HYB-2 data)

AP (21 Dec 12:07 UTC) approved HYB-2: options positioning and hedging pressure (not expiry dates alone), and a market-neutral
Bitcoin carry upgrade (funding collection, futures basis, costs, capital efficiency). One unified model per asset stays the goal.
Paper only, free data, holdout (>= 2025-07-01) closed, HYB-1 code, results and FWD-HYB (evowtm rules hash) untouched.

## Every candidate component answers first (in its own prereg, before results)
1. Who pays us, and why? 2. Why does it persist? 3. Can MINT capture it with its data and speed (daily 00:00 UTC decision)?
4. Is it profitable after realistic fees, slippage, funding and borrow?

## Interface
Component threads deliver `research/hybrid/<component>/out/forecasts_<asset>.csv` (research/v3/INTERFACE.md): one row per
decision date, `model` = `<name>` (walk-forward) and `<name>_frozen` (parameters fixed on data to 2019-12-31 or the earliest
defensible date), every value known at 00:00 UTC that day, no outcome columns (`realised` / `NOT_A_FEATURE` columns ignored),
`insample` = 1 on rows whose values used later data (treated as missing). Options data with no free history are forward-only:
they cannot enter a historical test and go to a forward shadow instead.

## Two ways a component can add value (judged separately)
- **A. Signal for the directional hybrid** (positioning, hedging pressure, skew): added to HYB-1's feature set with the
  HYB-1 decision rule and skill gate unchanged. Test: hybrid+component vs the HYB-1 nominated model, annualised net excess,
  90% stationary-bootstrap CI (block 21) lower bound > 0; also the hybrid's Brier skill must not fall.
- **B. Market-neutral sleeve** (BTC carry): evaluated as its own return stream first (net Sharpe, drawdown, cost share),
  vs the existing Bitcoin Carry portfolio rules as benchmark. Then combined with the hybrid at a capital split chosen by a
  rule fixed in advance (inverse-volatility on trailing 365 days, refitted quarterly, no optimisation on outcomes).
  Test: combined vs hybrid alone, same CI rule on annualised net excess and Sharpe higher.
- Holm correction across every HYB-2 test of each asset. Development period 2020-01..2025-06 only.
- A component that passes joins HYB-2's unified model; one that fails is reported and left out. The holdout is a candidate only
  if the unified HYB-2 model passes HYB-1's G1, G4 (if it emits probabilities) and G5.
