# Recommended decision and learning design, per asset (MI-1 Track E)

Paper only. Nothing here changes a live shadow. Launching anything needs AP's approval.

## 1. Unified strategy
| layer | Bitcoin | Gold | may it learn? |
|---|---|---|---|
| Direction | hold when 30-day return > 0 | hold when SMA50 > SMA200 | no: frozen |
| Size | min(1, 40% / EWMA-20 volatility) | min(1, 12% / EWMA-20 volatility) | only through a promoted risk calibration |
| Trading | change only if the target moves by 0.10 | same, filled at the next close | cost estimates from logged fills |
| Idle capital | carry book beside it (existing FWD-CARRY lead), else T-bills | T-bills | no |
| Risk check | 5% shortfall over 5 sessions no worse than a normal at target volatility | same | calibration only |
| Shadow | D-F scores six actions daily and never trades | same | D-L is its challenger |
This is C. D stays as a **journal and explanation layer**: it says what each action was expected to earn, what it would cost and
how sure we are. It does not set the position, because in testing it earned less than C.

## 2. The six-action score (decide.py)
U(w) = (N/5) E[log(1 + w (R - funding) + T-bill (1 - 0.5 w))] - cost x |w - held|, under the shortfall cap.
- enter / increase: best w above the held one; maintain: w = held; reduce / exit: below it; cash: w = 0 from flat.
- No-trade zone: act only when the growth gained over N sessions exceeds the cost. No separate threshold is tuned.
- Asymmetry comes from the outcome distribution, never from P(up). A 45% hit rate with 3:1 payoffs scores well.
- Do not add a confidence cut-off: P >= 0.5 cost 43%/yr of alpha on BTC.

## 3. Journal: one row per asset per decision day, traded or not
Written **before** the outcome: time, data stamps, model version, trend state, volatility, premium used, outcome quantiles, hurdle
(funding + T-bill), score of all six actions, chosen w, w of C and of the frozen twin, expected growth, expected cost, reason
for rejection. Added **when known** (5 sessions, plus one for gold): return, cost paid, CRPS, position of the outcome in the
forecast (PIT), luck. `journal_example.csv.gz` has this form. Rejected and cash days are scored the same way, so the record
is not limited to trades that looked good. Rows are never edited; corrections are new rows.

## 4. Decision quality against luck
1. Decision value = U(chosen) - U(C) at decision time. It is only as good as the forecast, hence step 2.
2. Forecast quality = CRPS, coverage of the 90% range, PIT; scored on every eligible day.
3. Realised growth = expected + forecast error already visible in earlier rows + the rest. The rest divided by its forecast standard deviation is the luck z.
4. |z| < 2 over a year: call it luck and change nothing. |z| > 2 on the running total: open an error case (step 5).
Never label a single trade right or wrong by its profit.

## 5. Systematic error and regimes
Checked monthly on known outcomes, by trend state and volatility tercile (4 to 6 fixed checks, Holm-corrected): mean of (outcome - forecast) / volatility; realised / forecast
variance; share outside the 5% and 95% lines; PIT level. An error case may change **risk calibration, outcome shape and
cost estimates** only. A drift error (direction premium) is reported to AP, never applied: the online premium learner
gained nothing (BTC -0.6%/yr, gold +0.4%, both ranges span zero). Regimes enter as state-specific calibration shrunk to the pooled value (at
least 250 outcomes per state), not as separate strategies.

## 6. Protection from leakage and overfitting
Labels enter a fit only after `known_idx`; the scramble test in learn.py must show 0 violations before any release; one
challenger at a time per asset, configuration frozen and hashed first; every challenger counted; no refit after looking at results.

## 7. Promotion rule (champion = frozen twin / C)
A challenger replaces the champion only if all hold:
1. at least 250 scored sessions covering both trend states;
2. evidence on its registered score (`eprocess`, valid at any stopping time) reaches 20, i.e. 5% false-promotion rate; with
   k challengers over time, 20k;
3. direct bias test favours it: realised / forecast variance closer to 1;
4. net profit against the champion not below -1 tracking error, at costs x1 and x2;
5. for anything touching direction: a profit or many-market test, Holm-corrected. Scores do not shorten this.
Demote by the same evidence in reverse. No promotion is the normal outcome.
Checked in simulation over 750 sessions: with no true difference 1.5% (BTC) and 0% (gold) were promoted; with a 50% volatility error 68%
and 98%, median 492 and 279 sessions; with a 20% error 6% and 38%. So small risk errors take years to prove.

## 8. Expected timetable
| question | first honest answer |
|---|---|
| range or volatility off by 50% | gold ~6 months, BTC ~1 year |
| volatility off by 20% | gold ~2 years, BTC ~4 years |
| any rule beats C by 5%/yr | gold ~9 years, BTC ~50 years |
Hence: spend effort on carry, financing and execution, where tracking error is small, not on a cleverer direction learner.
