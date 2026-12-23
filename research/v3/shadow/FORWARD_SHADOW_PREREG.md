# Forward shadow tests SH-1 (reader veto) and SH-2 (U3-ML Bitcoin): pre-registration, 21 Dec 2026

Approved by AP on 21 Dec 2026 ("Approve both forward shadow experiments"). Written and pushed before the first forward
decision (first decision: 2026-12-22 00:00 UTC). **Paper only:** no portfolio, no orders, no change to main, to any
live portfolio, to the BTC forward rules (BTC-FWD-1), to the original engine or to the frozen trial. A shadow is a
decision log plus an evaluation script on branch `claude/project-thread-evowtm`.

## 1. Question
Do (a) the improved AI news reader and (b) U3-ML (MINT event/volatility signals as a meta-label on the trend rule)
outperform the conventional strategies **on data no one has seen**?

## 2. Strategies logged every day (decision at 00:00 UTC, only data known before that moment)
| id | asset | rule |
|---|---|---|
| C_btc | BTC | 1-month momentum (close / close 30 panel days earlier − 1 > 0) long-flat, size clip(0.40 / EWMA(20) vol, 0, 1) — the V3-U conventional base (same rule as forward portfolio BM) |
| C_gold | gold | MA 50/200 long-flat, size clip(0.12 / EWMA vol, 0, 1) |
| R_btc, R_gold | both | **SH-1 reader veto:** same as C, but flat on any decision day on which the reader feed holds at least one event for that asset with `call = −1` and `detected` in (t − 24 h, t]. (The base rules are long-flat, so only a −1 call can change a position.) |
| ML_btc | BTC | **SH-2 U3-ML frozen:** take C_btc's trade only if the meta-label probability ≥ 0.5 (features, model and rule exactly as research/v3/UNIFIED_PREREG.md §2), logistic model fitted once on all labelled rows known by 2025-06-30, never refitted |
| MLL_btc | BTC | **SH-2 learning twin:** same, refitted on the first decision day of each month on rows whose labels are known by then, **excluding** every row with a decision date from 2025-07-01 to 2026-12-21 (the locked holdout and the gap), so the holdout stays unused |
Range-HAR coefficients inside feature f1 are the walk-forward fit as of 2025-06-30, frozen. Release dates come from the
PIT store up to 2025-06-30 and from Kalshi event close times afterwards (CPI, payrolls, FOMC); shock classes use FRED DGS2
and Yahoo ^GSPC on the event date, usable from event date + 2 days, as in V3-U.

## 3. Execution and costs (identical to research/timemachine/sim.py)
BTC fills at the 00:00 UTC decision price; gold fills at the next GC=F close (lag 1). Fee 0.05%, slippage 0.03% BTC /
0.07% gold, plus 0.02 × daily vol per unit traded; no-trade band 0.10; funding at the sim's assumed rates (BTC 8%/yr,
gold 5%/yr) on held exposure. Prices: Yahoo BTC-USD, GC=F, SPY, ^GSPC; FRED DGS2, DFII10.

## 4. Integrity
- Code and frozen model are hashed at launch (`frozen_model.json`, `RULES_HASH` in the log). A rule change after launch
  ends that shadow; a new one needs a new pre-registration.
- A decision row is written by the daily run before any outcome for that day exists in the data the run reads. Rows
  computed late (a missed run) are marked `backfilled = 1` and reported separately as well as included.
- The retrospective reader feed (9 Nov – 21 Dec 2026) was seen and is **excluded**. Only events detected after
  2026-12-21T07:58Z (the reader's R2 freeze) can trigger a veto.
- Outcomes are computed only by `evaluate.py`, from prices, never typed in.

## 5. Verdicts (frozen now)
Primary verdict date: **52 weeks** after the first decision (2027-12-21), aligned with BM. Interim reports at 13 and 26
weeks are descriptive only (no early stop for success; a stop for a broken data feed is allowed and reported).
- **SH-1 (per asset):** daily net-return difference R − C. Pass if the annualised mean difference has a 90% block-bootstrap
  CI (10-day blocks, 2,000 reps, seed 20261224) above 0 **and** there were at least 20 veto days, Holm across the two assets.
  Secondary (no gate): hit rate of the reader's −1 / +1 calls on the next 1 and 5 sessions vs always-up on the same days.
- **SH-2:** daily difference ML − C: same CI rule; plus ML's Sharpe above C's and its max drawdown no deeper. Learning twin:
  MLL − ML, CI above 0 (fails → frozen stays the candidate).
- Anything that passes becomes a candidate for a forward **paper portfolio**, which needs AP's separate approval.
- Both shadows are small-sample by nature (BTC momentum trades ~13 times a year; vetoes need a −1 call while long). A
  fail at 52 weeks with a CI that includes large gains will be reported as "inconclusive", not as proof of no effect.

## 6. Amendment after launch, 23 Dec 2026 (approved by AP, "Yes, fix and note it")
The learning twin MLL_btc excluded rows *decided* from 2025-07-01, but not late-June 2025 rows whose 21-session outcome
falls in July 2025, inside the locked holdout (at most 10 rows with the trend rule long). They are now excluded from every
refit. This departs from section 4 (a rule change ends the shadow): AP approved continuing because the test was two days
old and no decision changes. The Bitcoin trend rule was flat on 22 and 23 Dec, so MLL_btc held nothing either way; rerunning
both days gives identical rows. C, R and ML (frozen) are untouched, as are logged rows, dates and verdict rules. The rules
hash changes from `380a4a0f73517720`; the new value is in `frozen_model.json`. Older rows keep the old hash.
