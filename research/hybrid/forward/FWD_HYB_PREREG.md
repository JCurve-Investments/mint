# FWD-HYB: forward paper test of the Hybrid MINT models (pre-registration, drafted 21 Dec 2026)

Workstream F of research/hybrid/PLAN_3DAY.md. Separate from SH-1/SH-2 (research/v3/shadow), which stay untouched.
Status: **drafted before the hybrid exists and before any forward hybrid decision.** Section 7 lists the only items
completed at launch (day 3); they are mechanical (hashes, nominated variant by HYB-1 gate G2, launch date), not choices.
Paper only: no orders, no keys, no change to main, to any live portfolio, to BTC-FWD-1 or to SH-1/SH-2.
Showing these as dashboard portfolios later needs AP's "Merge <branch>".

## 1. Question
On data that nobody had seen when the rules were frozen, does each asset's Hybrid MINT beat (a) the identical model with
no economic intelligence (Quant-only), (b) its own frozen twin, and (c) buy-and-hold, after realistic costs?

## 2. What is logged (one row per asset per panel day, decision at 00:00 UTC, data known before that moment)
| id | description |
|---|---|
| HYB_<asset> | Nominated hybrid (the learning variant chosen by HYB-1 gate G2, else the frozen hybrid), $10,000 virtual |
| HYBF_<asset> | Frozen hybrid: the same decision layer, parameters fixed at launch, never refitted, $10,000 virtual |
| QNT_<asset> | Quant-only: the same decision layer with every economic-intelligence component removed (HYB-1 definition) |
| BH_<asset> | Buy-and-hold, same costs (one entry) |
Existing logs used as further benchmarks, read only: SH-1/SH-2 (C_*, R_*, ML_btc), BTC forward portfolios (BM, BV, BC).

## 3. Learning in the forward period
- Model parameters at launch come only from data up to 2025-06-30 (development). Rows dated 2025-07-01 .. launch day
  (holdout and gap) are **never** used to fit anything, so the holdout stays usable.
- HYB (if a learning variant is nominated) updates only on its pre-registered schedule, using development rows plus
  forward rows whose outcomes are known at the update. Every update is journalled (old vs new weights, evidence).
- HYBF never changes. Learning is judged by HYB − HYBF (gate F2).

## 4. Execution, costs, inputs
- Clock and fills as research/timemachine/sim.py: BTC at the 00:00 UTC decision price, gold at the next GC=F close.
- Costs: the paper engine's fee 0.05% + slippage (BTC 0.03%, gold 0.07%) + 0.02 × daily vol per unit traded; funding
  from Kraken PF_XBTUSD / PF_PAXGUSD hourly funding (futures.kraken.com, public) on held exposure, the sim's assumed
  rate when a day is missing. Risk limits exactly as ARCHITECTURE.md §2 (1x cap, 3% daily stop, drawdown brake).
- Inputs: fresh fetches into a scratch PIT store (same fetchers as research), forward collectors (Kalshi, Deribit,
  news-reader feed). Every input's latest `available_at` is written in the journal (`available_inputs`).
- A component whose input is missing on a day is treated as "no information" (its contribution 0, as in training) and
  the journal says so; more than 10 missing days in any 30 for a component → report, and the verdict lists that component
  as degraded.

## 5. Decision journal (ARCHITECTURE.md §5)
Written by the daily run **before** the outcome exists: decision, reason, inputs hash, available inputs, signed
contribution of each component (to logit and to size), p_up, expected net edge, size, abstain flag, expected cost,
model version, rule change since last decision. Outcome fields (realised return, actual cost, counterfactual best,
`evidence_ok`) are filled only by `evaluate`, from prices, in a separate file keyed by date and model. A decision is
judged by its expected edge and calibration at the time, never by P&L alone.

## 6. Verdicts (frozen now)
Primary verdict: **52 weeks after the first decision.** Descriptive reports at 4, 13 and 26 weeks (no early stopping for
success; halts only for broken data or a rule-hash mismatch).
| Gate | Rule (per asset; Holm across the two assets within each gate) |
|---|---|
| F1 hybrid vs Quant-only | Daily net-return difference HYB − QNT: annualised mean, 90% stationary-bootstrap CI (mean block 21, 2,000 reps, seed 20261225) lower bound > 0, **and** HYB Sharpe > QNT Sharpe |
| F2 learning | HYB − HYBF, same CI rule (only if HYB is a learning variant) |
| F3 market | HYB alpha vs buy-and-hold (OLS on BH net returns), 90% CI lower bound > 0 |
| F4 calibration | Brier skill of HYB's p_up vs trailing 365-day climatology ≥ 0 over all forward days, and reliability slope 90% CI includes 1 |
| F5 drawdown | HYB max drawdown not worse than QNT's by more than 5 points |
| F6 components (descriptive) | Per component: forward contribution × realised outcome, and the forward version of the HYB-1 ablation (QNT + that component vs QNT) |
A hybrid passes the forward test only if F1, F4 and F5 pass. A pass → proposal of a dashboard paper portfolio (needs AP).
A fail whose F1 interval still contains large gains is reported as **inconclusive** (expected: the gap analysis power
table needs well over a year of daily data for effects of a few % a year).

## 7. Completed at launch (mechanical, recorded in LAUNCH.md and committed before the first decision)
Launch date and first decision day; commit hash of the hybrid code; SHA-256 of the fitted parameter files for HYB, HYBF,
QNT; which learning variant G2 nominated (or "frozen"); the component list that entered HYB-1 (assembly rule 1); the
verdict date (first decision + 364 days).

## 8. Amendments and disclosures (dated)
- 21 Dec 2026, before launch: the skill gate in the forward wrapper uses the stack's **out-of-sample** development record
  (hybrid quarterly walk, `journal_<asset>_HYB.csv`, dates ≤ 2025-06-30) plus forward predictions; never the launch
  parameters' in-sample development predictions, never holdout/gap rows. The drawdown brake's equity starts at the first
  forward decision.
- **Disclosure (holdout exposure):** while testing the wrapper on 21 Dec, two dry runs were scored on 1 Nov – 21 Dec 2026,
  which lies inside the locked holdout: (a) day-1 hybrid params: skill gate closed on every day, so positions equalled
  the quant base (flat); stack p_up hit rate on 5-session moves 21.7% (BTC, n 46) and 28.6% (gold, n 28); (b) SH dry run
  (research/v3/shadow, 1 Jan – 21 Dec 2026): C_gold −0.6%, R_* and ML_btc identical to C (no vetoes, ML always took the
  trade). Outputs were deleted and nothing was tuned on them. Future dry runs use development dates only.
- **23 Dec 2026, after launch (logging bug fix, approved by AP the same day):** the daily run checked "already logged" by
  date and model but not asset, so once gold was logged for a date, Bitcoin rows for that date were skipped for good. The
  check now uses date, asset and model. Nothing else changed: same signals, parameters, sizing, gates, costs, first
  decision and verdict date. At the time of the fix the journal held 8 gold rows (22 and 23 Dec) and no Bitcoin rows; they
  are left untouched. The Bitcoin 22 Dec decision is backfilled after the fact and carries `backfilled=1`. The rules hash
  changes as a result; old and new values are in LAUNCH.md.
- **23 Dec 2026, after launch (timing fix, approved by AP the same day, "Yes, fix and note it"):** two faults raised by an
  outside audit. (a) Development decisions of late June 2025 whose 5-session outcome is known only after 2025-06-30 (5 for
  Bitcoin, 6 for gold) were read by the skill gate, and the gold learner would have trained on them at its first refit in
  January 2027. They are now excluded from both. The launch parameters never used them. (b) The drawdown brake counted
  gold's return one session before its closing price was known; it now waits for that close (`hybrid.positions`). The
  brake has not triggered since launch, and on 2020-2025H1 the change alters no position. Nothing else changed: same
  parameters, signals, sizing, costs, first decision and verdict date. Rerunning 22 and 23 Dec with the new code gives the
  same positions and gate state for all 14 logged rows, which are left untouched.
- **Disclosure, 23 Dec 2026:** the forward data store has no Bitcoin funding series, at launch or since. The feature
  `q_funding7` is therefore the assumed constant 8% a year in both the launch fit and every forward day, and adds nothing to
  the Bitcoin model. The audit's same-day funding fault affects the historical HYB-1 replay only (6 days change).
