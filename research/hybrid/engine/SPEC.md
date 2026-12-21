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

## Amendment 2 (21 Dec 2026, after the first BTC run; numerical defects, not tuning)
The first run showed an impossible frozen-hybrid Brier score (0.45) and overflow warnings. Cause: features that are
nearly constant before 2020 (e.g. BTC funding, where only the assumed rate exists early) get a tiny training s.d., so later
values standardise to huge numbers. Fixes: standardised features are clipped to [-5, 5]; in the frozen variant a DIR-1
model without a frozen twin is left out instead of using its learning version (that leaked learning into "frozen").
The first run's numbers are kept in out/first_run_btc.json for the record.

## Amendment 3 (21 Dec 2026, after the v0 run; design change, counted as a new configuration)
v0 (stack decides alone) lost to quant-only on both assets: BTC -8.2%/yr [90% CI -23.4, +4.5], gold -7.3%/yr [-12.8, -1.6].
Diagnosis: ridge shrinkage pulls the stack toward "no position", so it discards the trend rule's payoff asymmetry. The
principle "no component gets an arbitrary weight" means shrinking toward the **proven baseline**, not toward zero.
v1 (now the primary HYB/HYBF/INT rule): the quant base rule is the default position; the stack overrides it only when
its expected 5-session return clears the round-trip cost c (veto a base long after 2 consecutive days with mu_r < -c;
enter when the base is flat and mu_r > c; exit that entry as in v0). Sizing and drawdown brake unchanged. v0 results are
still reported (suffix _v0). Gates are judged on v1; the configuration count rises by 3.

## Amendment 4 (21 Dec 2026, after the v1 run; admission rule, counted as a new configuration)
v1 was worse than v0 for BTC (-12.1%/yr vs quant-only) and gold (-7.4%/yr): the stack's 5-session forecasts have no
skill (Brier skill about 0), so cost-hurdle overrides are noise that cuts trend rides. Following the brief ("contribution
reflects demonstrated value"), the override is now **admitted day by day only when the stack's own past out-of-sample
predictions show skill**: rank correlation of predicted vs realised z over the last 250 known predictions, one-sided
p < 0.05. Otherwise the position is the quant base. v2 = this gated rule; v0/v1 still reported. No further changes to
the HYB-1 decision rule will be made after this amendment; new ideas go to HYB-2.

## Amendment 5 (21 Dec 2026, before any run with WS-D components)
WS-D (research/hybrid/quant, branch claude/project-thread-m0xnfl at 6eb94c26f; 0/11 passed their own gates) enters the
stack as features only, by the unchanged amendment-4 rule: H1_crowd p_crash_10d (logit), H2_flow p_up_1 (logit) and
flow_imb_z_24h (BTC), H3_premium event_premium, H4_eventvar log(event_mult), H6_regime size_mult. Frozen variant uses
the *_frozen models. Outcome columns (y_realised_*) are never read. No crash_mult or event_mult size overlay is added
(the decision rule is frozen); those overlays are HYB-2 candidates.

## Amendment 6 (21 Dec 2026, before the final run): learning variants for gate G2
All use the amendment-4 decision rule and are compared with HYBF (frozen):
- ADAPT: monthly refit, training rows weighted by 0.5^(age/730 days).
- REGIME: quarterly refit; separate stacks for high/low volatility (EWMA-20 above/below its trailing 365-day median,
  known at t), each ridge-shrunk toward the pooled stack's weights; >= 250 rows per regime, else pooled.
- CC: champion = HYBF positions, challenger = HYB positions; at each month start switch to the other if its net-return
  advantage over the last 250 days has a 90% block-bootstrap (block 20) lower bound > 0.
- HYB (quarterly) as before. Nomination: the G2-passing variant with the highest point estimate, else HYBF.

## Amendment 7 (21 Dec 2026, 11:45 UTC, before the final run)
WS-B latency files (research/hybrid/latency, branch claude/project-thread-tjn2iv at e1ea7fdfa; their own gate L3 failed)
enter by the generic rule: done_frac and hours_since_release from model lat_er (lat_er_frozen for HYBF). The bookkeeping
column `insample` is never a feature. WS-C files enter the same way if delivered by 14:00 UTC.

## Amendment 8 (21 Dec 2026, 11:40 UTC, before the final HYB-1 run)
WS-B reported that gold `lat_er_frozen` rows flagged `insample=1` (up to 2022-08-31) use a curve fitted on events through 2022-08, which is future information for those dates. Every component row with `insample=1` is now treated as missing (NaN) for all its columns, in every variant. No results were inspected after this change was decided.
