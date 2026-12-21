# FOMC causal pilot: validation pre-registration (FOMC-CAUSAL-VAL-1)
Written 21 Dec 2026 before running any of the tests below. Research only, paper only. Holdout (>= 2025-07-01) stays locked: no data on or after that date is downloaded or scored.

## A. Replication (already run; protocol fixed by the pilot document)
Independent re-implementation of the pilot from its text (`replicate.py`). Gate, as the pilot states it: the split model must beat BOTH the raw-news and market-only models on Brier with a bootstrap interval that excludes zero. Holm correction across the 6 pilot tests (one-sided bootstrap p = share of resamples where split is not better, max over the two baselines).

## B. Robustness of the pilot's best candidate (Gold, 5 sessions) — `robustness.py`
Reported, not used to tune anything:
1. Feature date = last session strictly BEFORE the announcement day (instead of the announcement-day close).
2. Regularization C = 0.01 and C = 1.0.
3. Gold dated with the pit.py DST bug (fixed UTC-5 offset), to see how fragile the result is to a one-day shift.
4. Placebo: 2,000 random relabelings of policy-vs-information (same count of policy events per sample); share of placebos whose split-minus-raw Brier gain is at least the real one.
5. Exit horizons 3, 4, 6, 7 sessions (is 5 a lucky pick?).

## C. Out-of-sample in an earlier, unstudied era (the main new test)
Same protocol, same features, same C = 0.1, same costs, no changes:
- Train: scheduled FOMC decisions 2001-01-01 .. 2007-12-31. Test: 2008-01-01 .. 2014-12-31.
- Assets: Gold (GC=F, New York dating) at 1 and 5 sessions. BTC has no data then.
- H-C1 (primary): Gold 5 sessions, split Brier < raw Brier AND < market-only Brier, bootstrap one-sided p < 0.05 for each.
- H-C2: Gold 1 session, same gate.
- Holm across H-C1 and H-C2. Also report hit rate and net return after 0.18% per trade.
- Pass = H-C1 survives Holm. Anything else = the candidate is not confirmed.
