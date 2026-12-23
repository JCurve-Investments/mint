# MI-1 Track E pre-registration: distributional decision layer (23 Dec 2026)

Pushed before any development-period outcome (2020-01..2025-06) of these rules was computed. The only numbers computed
first are the frozen parameters in `priors.json`, which use data known before 2020-01-01 (rule fixed in `decide.py`).
Development data has been seen by many MINT studies, so every result is HISTORICAL. The holdout stays locked.

## What is new against DO_NOT_REPEAT (named change)
Closest failures: ridge stack v0/v1 (shrunk to zero, dropped trend asymmetry), U1 expected-net sizing (REV-1), U3-ML
(p >= 0.5), Time Machine learner (learned beta). Changes: (1) the whole outcome distribution enters expected log growth,
not a mean or a hit probability; (2) the direction premium is not fitted on development data at all: it is a Sharpe
prior of 0.30 +- 0.30 updated once with pre-2020 data, by trend state; (3) only risk and calibration learn.

## Decision rule D (one configuration, both assets; constants at the top of decide.py)
Each decision day, for exposure w in {0, 0.05, .., 1}:
U(w) = (N/5) E[log(1 + w (R5 - funding) + rf (1 - 0.5 w))] - one-way cost x |w - w_prev|, maximised subject to
5% expected shortfall of w R5 <= that of a normal at C's target volatility (40% BTC, 12% gold). R5 = 5-session return =
premium x vol + vol x empirical standardised shape of the current trend state (year weights half-life 3 years; 200 points);
the premium is integrated over its posterior (5 Gauss-Hermite nodes). N = mean remaining length of the trend state before
2020, at most 63 sessions (BTC on 27.8, off 16.4; gold 63). Smallest trade 0.10 except to zero; a held position above the
shortfall cap is tolerated up to 0.10. The six actions are the best score inside each class of w. rf = 13-week T-bill.
Posterior Sharpe (frozen): BTC on 0.65, off 0.27; gold on 0.51, off 0.35.
Volatility = mixture of EWMA half-lives 10/20/40/80, weights exp(-discounted Gaussian log loss), memory 126 sessions.

- **D-L (learning)**: expert weights update daily, outcome shapes monthly, using only outcomes already known
  (`known_idx`: 5 sessions, plus gold's one-session lag).
- **D-F (frozen twin)**: identical code; weights and shapes stop at the first development day. The premium is frozen in both.

## Confirmatory tests (4; raw one-sided p, campaign-wide Holm)
| id | test | statistic |
|---|---|---|
| E1 | D-L vs C, BTC | annual alpha of the daily net difference on buy-and-hold (u3.boot_alpha, block 20) |
| E2 | D-L vs C, gold | same |
| E3 | D-L vs D-F, BTC | mean reduction in 5-session CRPS / EWMA-20 volatility (block bootstrap, block 20), all eligible days |
| E4 | D-L vs D-F, gold | same |
Net = sim.run net (fees, slippage, funding) + T-bill interest on (1 - 0.5 x exposure), credited to every strategy alike.
Alpha rather than the raw difference, so more market exposure alone cannot win.
Pass E1/E2: campaign Holm p < 0.05, alpha > 0 and raw difference > 0 at costs x1 and x2.
Pass E3/E4: campaign Holm p < 0.05 AND net alpha of D-L over D-F > 0 at costs x1 and x2. The profit p-value is reported
beside it; the score is primary because profit cannot decide this question in 5.5 years (BRK-1 power study).
C = u3.base_signal x sim.vol_scale, band 0.1. Seed 20261223. Window: phase2.window. Report 90% ranges and the smallest
detectable effect 2.49 x tracking error / sqrt(years).

## Exploratory (leads only, never a pass)
Alternatives, one configuration each: vol-targeted hold (VTH), probability threshold 0.5 on D's own distribution (PTHRESH),
regime half-size (REGIME), wealth-weighted expert mixture of cash/VTH/C (HEDGE), adaptive conformal size (CONFORMAL),
ridge v0 and HYBF from hybrid.py, original TM learner. Ablations of D-L: no shortfall cap, no cost term, no T-bill, no mean
uncertainty, normal shape, no trend state, unshrunk premium, premium learning online, EWMA-20 only, margin 0 and 1.
Also: years, regimes, six-action counts, removal of the best 5 trades, attribution example.
Configurations counted: 2 confirmatory rules x 2 assets + 5 new alternatives x 2 + 11 ablations x 2 = 36.

Expectation written in advance: with constant Sharpe, log-growth sizing IS volatility targeting (w = Sharpe / vol), so C is
already close to D for BTC; D differs mainly in the off state and through costs. For gold the shrunk premium barely
covers 5% funding, so D may hold much less than C and may lose to it in a rising market.
