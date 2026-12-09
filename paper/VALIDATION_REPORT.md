# MINT Paper Trading: final technical validation report

Date: 9 December 2026. Branch: `paper-trading` (3 commits, not merged). Paper trading only: no API keys, no order endpoints.

**Status key:**
- **PASS**: verified with the evidence shown.
- **NOT RUN**: blocked, with the reason given.
- **READY**: implemented and tested offline; the live run is still to come.

| # | Check | Status |
|---|---|---|
| 1 | Fees do not use deprecated or authenticated endpoints | **PASS** |
| 2 | Funding: continuous accrual, partial periods, direction, closure | **PASS** |
| 3 | Fills use execution-time data, not decision-time prices | **PASS** |
| 4 | Probability thresholds configurable; rejected forecasts still evaluated | **PASS** |
| 5 | Branch pushed; every endpoint verified against live responses | **NOT RUN** (GitHub access unavailable) |
| 6 | 48–72 h live integration and reliability test | **NOT RUN live**; offline 72 h rehearsal **PASS** 16/16 |
| 7 | Validation results kept separate; official run starts at original balances, logs kept | **READY** |
| 8 | MINT's existing functionality unaffected | **PASS** |

---

## 1. Fees (PASS)

- **Finding confirmed:** Kraken's docs mark the Futures fee-schedule endpoints, and the instruments' `feeScheduleUid` field, deprecated from 2026-06-22. The real rate now needs an authenticated Spot API key.
- **Change:** the fee-schedule call and the `feeScheduleUid` field were removed. Fees now come from a documented published tier in `config.json`:
  - Tier 1 (30-day futures volume under $5M): maker 0.02%, taker 0.05%;
  - source: Kraken's "cross-platform fee tier changes" article, as of 2026-07-09.

  The source and date are shown on the dashboard.
- **Evidence:** test `test_fees_come_from_the_published_tier_not_the_deprecated_api`:
  - no request URL contains `feeschedules`;
  - each position's fee equals qty × price × 0.0005;
  - `feeScheduleUid` is not read anywhere.

  Test `test_no_credentials_or_order_endpoints_anywhere` finds no key names (`APIKey`, `Authent` and others) and no order or account endpoints.

## 2. Funding (PASS)

- **Change:** funding now accrues continuously.
  - Completed periods settle at each period end.
  - The current partial period is held as unsettled funding: it counts in equity and is recomputed each run, never added twice.
  - On close, the partial period settles pro rata up to the exit time. For a stop or target, that is the candle in which it filled.
  - The current period uses the live ticker rate (absolute ÷ mark) when the history has not caught up yet.
- **Evidence (unit tests):**
  - `..._direction_long_pays_short_receives`: long −$0.02, short +$0.02 over 2 h at 0.01%/h on $100.
  - `..._partial_periods_are_pro_rata`: opened at :20 → 40/60 of the hour settled; 30 min of the next hour unsettled; the next run recomputes it to 50/60 with no double counting.
  - `..._stops_at_closure_and_settles_the_partial_period`: 35/60 settled at close; a repeat call adds nothing.
  - `current_period_uses_live_rate...`: the historical rate applies for hour 9 and the live rate for hour 10.
- **Evidence (72 h rehearsal):** 322 settlements. The ledger total matches positions plus trades exactly ($−9.323525 both). No bad fractions, none after an exit, none in the wrong direction.

## 3. Execution timing (PASS)

- **Change:** fills now happen in two phases.
  - Decisions use the decision-time book.
  - The engine then waits 2 s, fetches a **new** book, and fills all queued exits, then entries, against it.
  - The latency allowance in bps was removed, because the delay is now real.
  - Position-size caps are checked against the actual fill estimate.
- **Evidence:**
  - Test `test_execution_uses_the_post_delay_book_not_decision_prices`: the price jumps 1% during the delay. Decision mid 90,000; fill mid 90,900; fill price above 90,900; fill time = decision + 2 s.
  - 72 h rehearsal: 187 fills, none timestamped before decision + 2 s; 35 execution books, all fetched 2.0 s after the decision.
  - The first rehearsal found 14 fills up to $1.36 over the 50% cap, because slippage was not counted in sizing. That is fixed; the second run had 0.

## 4. Thresholds (PASS)

- **Configurable in `config.json`:**
  - the eligibility floor (`min_probability` 0.55);
  - ride thresholds of 0.65 with 2 or more sources (`ride_min_probability`) and 0.70 with a single source (`ride_min_probability_single_source`).
- **Evaluation:** a new dashboard table, "Forecasts kept out by thresholds", shows MINT's own HIT / PARTIAL / MISS verdicts for:
  - forecasts below the probability floor;
  - each selector "no trade" reason;
  - "ride threshold not met (sent to confirm)";

  each shown next to the eligible forecasts. Calibration still covers all eligible forecasts, traded or not.

## 5. Live endpoint verification (NOT RUN)

- **Blocker 1:** pushing to GitHub has failed on every attempt since 13:20 IST ("service temporarily unavailable").
- **Blocker 2:** this workspace's network allowlist blocks Kraken.
- **Ready to run:** the branch-only workflow `paper-probe.yml` runs `python -m paper.run --probe` on GitHub's servers when the branch is pushed. It checks:
  - instruments;
  - ticker, including the raw field names;
  - order book;
  - funding history, the measured interval, whether timestamps fall on period boundaries, and whether the ticker rate is consistent with the history;
  - 1-minute and 1-hour candles for both contracts.

  It also runs the test suite.
- **Safety net if a live format differs:** the engine records a data error and opens no trades. MINT is unaffected.

## 6. 48–72 h integration test (NOT RUN live; offline rehearsal PASS)

**Offline 72 h rehearsal.** It went through the production code path (`run.make_engine`, dashboard writer, `paper.validate`) on a simulated market. Injected faults:

- 8 skipped GitHub runs;
- 12 runs of Kraken outage;
- a corrupted state file at hour 50.

The run had 791 runs and 28 MINT events. **16 of 16 checks passed:**

- state checksum;
- 0 duplicate or corrupt ledger lines (1,877 records);
- run gaps (8, maximum 10.8 min);
- error runs (11 of 791 — exactly the outage window);
- duration (max 0.2 s offline);
- candle freshness (max lag 0.98 min);
- fill timing;
- 0 pending decisions;
- accounting identity in all 55 portfolios (largest difference $0.00000000);
- funding consistency and direction;
- every eligible signal decided by all 54 trading portfolios;
- every decision has a reason;
- risk limits;
- dashboard matches the state.

**Two real bugs found by the rehearsal, both fixed:**
- after restoring a corrupted state file, the next save crashed;
- the position-size cap ignored slippage.

**The live test still needs two things:**
- GitHub access, to push the branch;
- **your approval to merge to `main` in validation mode.** GitHub only runs scheduled (5-minute) workflows from `main`, so a 48–72 h scheduled test cannot run on a side branch.

**What validation mode does:**
- it writes only to `paper/validation/` and `docs/paper/validation/`;
- its page is `/paper/?run=validation`, with a red "validation run" banner;
- `python -m paper.validate` produces the pass/fail report at the end.

## 7. Separation and reset (READY)

- `config.json` → `"mode": "validation"`.
  - Validation: state, ledger and run log in `paper/validation/`, page data in `docs/paper/validation/`.
  - Official: `paper/state/`, `paper/ledger/`, `docs/paper/data.json`.
- After validation, changing `mode` to `"official"` starts fresh $10,000 portfolios and a fresh evaluation clock. **Nothing from validation is deleted.**
- The engine refuses a state file from the other mode.

## 8. MINT unaffected (PASS)

- **MINT's own tests:** `test_supervisor.py` 27/27 and `test_telegram.py` 28/28, before and after the changes.
- **Files changed outside the new folders:** only the two below (`git diff origin/main` excluding `paper/` and `docs/paper/`).
  - `.github/workflows/main.yml`: +8/−1. One step was added after MINT's own step, with `continue-on-error: true`, `timeout-minutes: 4` and **no secrets**. The commit line adds `paper`.
  - `.github/workflows/paper-probe.yml`: new; runs only on the `paper-trading` branch; read-only permissions.
- **No MINT imports:** the paper package never imports MINT modules (`test_paper_never_imports_mint_agents`) and only reads `data/seen_events.json`.
- **Paper test suite:** 32/32 passing.

## Remaining actions

1. **Once GitHub access works:** push `paper-trading`, read the probe result, and fix any field-format differences.
2. **With your approval:** merge to `main` in **validation** mode and let it run 48–72 h. Then run `python -m paper.validate --mode validation` and share the report.
3. **If validation passes:** switch `mode` to `official` (one-line change, your approval) to start the experiment at the original balances.
