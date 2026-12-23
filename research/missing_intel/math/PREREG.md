# Track A (maths): pre-registration, 23 Dec 2026, written before any Track A outcome was computed

Data: development only (sim.Data, 2020-01-01..2025-06-30 scored; earlier rows train only). Already heavily seen: results are
HISTORICAL. Known in advance from RESULTS_INTERIM.md: U3-ML and C headline results. Not known: anything about the corrected rule.
**Closest failure and named change:** U3-ML (p >= 0.5 filter). The change is the decision formula (payoffs enter it), not a tuned
threshold: the break-even p is computed from known labels at each refit and is never searched over.

## Identity
E[r] = pW - (1-p)L = (2p-1)E|r| + 2p(1-p)(W-L), with W = E[r|win], L = E[-r|loss], E|r| = pW+(1-p)L.

## Primary rule U3-EV (one configuration per asset, 2 in all)
Everything (features, monthly refit, logistic, min 400 rows, label y = [21-session executed return f21 - c > 0], known-label
clock, EWMA sizing, band 0.1) is u3.ml_positions unchanged; p is its own returned probability. Only the test changes:
- at the same monthly refit and on the same training rows (base on, features finite, label already known):
  W = mean f21 over y=1; L = -mean f21 over y=0 (gross returns, expanding window, no scaling);
- take the base trade iff p*W - (1-p)*L - c > 0, c = 2*(fee+slip), as in the label. Where p does not exist, take = 1, as in U3-ML.
Trades executed by sim.run with the full cost model.

## Four confirmatory tests (one-sided)
A1 BTC U3-EV - U3-ML; A2 BTC U3-EV - C; A3 gold U3-EV - U3-ML; A4 gold U3-EV - C.
Statistic: phase2.alpha_boot (annual intercept of the daily net difference on buy-and-hold; 20-day blocks, 2,000 draws, seed
20261230 + test number), i.e. the original U1 statistic. Raw p-values go to the campaign Holm. Pass: campaign Holm p < 0.05, 90%
range above 0, and alpha > 0 at costs x2. If the two position series are identical the test is reported as p = 1.
Smallest detectable effect: 2.49 x bootstrap SE (one-sided 5%, 80% power). Also reported, not tested: mean difference, Sharpe,
drawdown, buy-and-hold, exposure-matched hold.

## Collapse criterion (fixed now)
If U3-EV keeps >= 95% of base-on scored decision days, it is reported as "collapses to the base rule, adds no intelligence",
whatever its p-value against U3-ML.

## Sensitivity only (LEADS at most, never a pass)
S1 W, L scaled by known EWMA vol (21-session sd) at each day; S2 rolling 3-year window of known labels; S3 funding (current daily
rate x 21) added to c; S4 medians instead of means; S5 ridge/OLS regression of f21 on the same features, trade if forecast > c;
S6 the ARCHITECTURE shortcut (2p-1)E|r| - c > 0; S7 U3-EV with the frozen (2019-12-31) model.

## Descriptive
Every changed decision day and episode with its next executed return x size; the user's 44% / +10.4% / -3.3% example against
21-session W, L and break-even p; calibration of p (base rate as reference).
Intraday reporting line (hybrid/quant/intraday.py H2, "learning", 4/8/12/24 h): published probabilities + 1h Binance Vision bars.
Correct edge: move sizes given up and given down, each divided by the row's own eabs, expanding means over labels known at t
(min 200), times eabs; trade when |pU-(1-p)Dn| > 0.0018. Compare trade count and net bp with the published line.
Other suspected errors get one small reproduction script each; they are arithmetic checks, not strategy tests.
