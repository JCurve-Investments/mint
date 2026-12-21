# HYB-1 amendment 1: decision-layer specification (21 Dec 2026, written before any hybrid result)

Fixes the details ARCHITECTURE.md section 2 left open. Pushed before `hybrid.py` was first run.

## Target
- Direction/return model target: z5 = executed 5-session return / (EWMA-20 daily vol at t x sqrt 5). Label known at the
  close of decision m+5+lag (no overlap leakage: training rows must have known index <= fit index).
- p_up model: logistic on the same features for sign(5-session executed return); used for calibration metrics, the
  journal and the e_net sign check only.

## Features (standardised on the training window; a missing value = 0 after standardising = zero contribution)
Quant (both assets unless noted): trend sign (BTC 30-day momentum > 0; gold SMA50 > SMA200), momentum z (30-day),
distance below 365-day high, log(range-HAR / EWMA vol) (BTC), 7-day mean funding (BTC), COT managed-money net z (gold),
DIR-1 walk-forward p_up_5 logits (each DIR-1 model the file holds; frozen file for the frozen variant).
Economic: release within 7 days, shock class of the latest event (4 dummies, usable from event+2 days), S&P 3-month
return (BTC), real-yield and dollar 3-month changes (gold), VIX z (both).
Interactions (the three named in ARCHITECTURE): release-within-7 x funding (BTC) / x COT (gold); trend x VIX z;
shock-any x momentum z.
Delivered components from WS-B/C/D enter as further features by the same rule when they arrive before the cutoff.

## Fit
Ridge regression (closed form) for z5; ridge-penalised logistic (existing common.logistic_fit) for p_up. Penalty from
{1, 10, 100, 1000} chosen by the last 20% of the training window (time-ordered). Minimum 500 training rows.
- HYBF (frozen): fitted once at the first decision day >= 2020-01-01, never refitted.
- HYB (scheduled): refitted at each quarter start. Adaptive/regime/champion-challenger variants follow ARCHITECTURE section 4
  and are compared to HYBF under gate G2.

## Decision
mu_r = mu_z x sigma5. c = round-trip cost (2 x (fee + slip)). Long-flat:
- enter when mu_r > c; stay while mu_r > 0; exit after 2 consecutive days with mu_r <= 0;
- size when long = clip(target_vol / vol_forecast, 0, 1) (target 40% BTC, 12% gold; vol_forecast = range-HAR BTC,
  EWMA gold); drawdown brake: size x 0.5 while hybrid equity < 85% of its running peak.
- Event timing (no entries 30 min before releases) is intraday and cannot act on the daily panel; recorded, not simulated.

## Comparison variants (same simulator, sim.run, same costs)
QNT = conventional base C (trend x vol sizing, research/v3/unified/u3.py); INT = stack with economic features only (no
quant features); HYB; HYBF; Original MINT = published TM learner; buy-and-hold.
