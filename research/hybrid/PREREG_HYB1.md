# HYB-1 master pre-registration: Hybrid MINT unified models (frozen 21 Dec 2026, before any hybrid result)

Component tests (WS-B, C, D) are pre-registered in their own files before their results; this file fixes how the
hybrid is assembled and judged. Changes after this commit are amendments, dated, made before the affected result, and
listed in the report.

## Data and periods
- Development 2020-01-01 .. 2025-06-30, one decision per panel day (research/v3/INTERFACE.md clock). Warm-up uses the
  earliest available data. All results are **historical** (data already seen by the project) and labelled so.
- Holdout 2025-07-01 onward locked. Used once per asset for the final nominated hybrid, only with AP's approval.
- Forward paper after the freeze date (FWD-HYB, separate prereg) is the only unseen test.

## Assembly rules (fixed now)
1. Candidate components = every component that delivers walk-forward forecasts with a frozen twin by end of day 2
   (23 Dec 2026 23:59 UTC). Late components are excluded from HYB-1 (they can enter HYB-2).
2. The decision layer is exactly ARCHITECTURE.md section 2. Ridge penalty by time-series CV inside each training window.
   Interactions limited to the three named there. Checkpoints quarterly.
3. The nominated hybrid per asset is the learning variant chosen by gate G2 below, or the frozen hybrid if none passes.
   Chosen by rule, not by P&L.
4. Costs: the paper engine's 0.18% round trip + funding (BTC perpetual) as in research/v3/unified/u3.py; also x2 costs.

## Gates (Holm within each family, per asset)
| Gate | Comparison | Pass rule |
|---|---|---|
| G1 | Hybrid (nominated) vs Quant-only | Annualised excess return, 90% stationary-bootstrap CI (block 21) lower bound > 0, **and** Sharpe higher |
| G2 | Each learning variant vs frozen hybrid | Same CI rule; the passing variant with the highest point estimate is nominated |
| G3 | Ablation: hybrid minus each component (refit without it) | Reported per component: improved / no effect / damaged (90% CI excludes 0 either way = improved/damaged) |
| G4 | Calibration | Hybrid p_up reliability: Brier skill vs trailing climatology >= 0 and calibration slope CI includes 1 |
| G5 | Drawdown | Hybrid max drawdown no worse than Quant-only by more than 5 points |
A hybrid is a **holdout candidate** only if G1, G4 and G5 pass. Deflated Sharpe reported with >= 650 configurations.

## Metrics for the final tables (both assets; Original MINT | Quant-only | Hybrid; also Hybrid frozen, Intelligence-only, buy-and-hold)
Directional accuracy (excess hit rate vs same-mix caller, and Brier skill); magnitude (quantile loss, 50/90% coverage);
volatility (QLIKE); probability calibration (Brier, reliability slope); net and annualised return; Sharpe; max drawdown;
transaction costs (% of gross); performance by evaluation regime (bull / bear / sideways / volatile).

## Controls
Placebo: shuffled event dates for every event-conditioned component. No LLM output on pre-cutoff headlines. Gold
FOMC timing (Yahoo GC=F settles 13:30 ET) handled by lagging gold event features one session.

## Disclosure (21 Dec 2026, 11:16 UTC)
The forward-wrapper thread (FWD-HYB) ran a pipeline dry run on 1 Nov to 21 Dec 2026, inside the locked holdout, with the
day-1 params (a899d50). The skill gate was closed on every day (positions = base rule); the stack's 5-session hit rate
was 21.7% BTC (n 46) and 28.6% gold (n 28). Outputs were deleted and nothing was tuned on them (FWD_HYB_PREREG.md s8).
HYB-1's decision rule was already frozen by amendment 4 before this run. The skill gate must always be fed out-of-sample
walk predictions (journal_<asset>_HYB.csv), never predictions from params fitted on the same rows.

## Amendment (21 Dec 2026, 11:35 UTC, before any run with workstream components)
AP asked to finish today. Component cutoff moved from 23 Dec 23:59 UTC to **21 Dec 14:00 UTC**. Components delivered
later go to HYB-2. Nothing else changes.

## Note (21 Dec 2026, 11:50 UTC): all components delivered before the cutoff
WS-B latency (e1ea7fdfa), WS-C anticipation (6ca86c6, features copied to research/hybrid/anticipation/out/forecasts_<asset>.csv) and WS-D quant/risk (6eb94c26f) were all delivered by 11:38 UTC, before the 14:00 UTC cutoff. The final HYB-1 run therefore starts now with every delivered component; nothing later enters HYB-1. Final evaluation code: research/hybrid/engine/final_eval.py (gates G1-G5 exactly as above; G3 ablation by the component groups in export_replay.GROUPS; G4 slope CI by 21-day block bootstrap).
