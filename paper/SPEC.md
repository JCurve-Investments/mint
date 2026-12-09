# MINT Paper Trading — V1 Specification

Status: **V1, paper trading only.** Separate from the Personal Project documentation.

## 1. Purpose

MINT V1 finds out, with real market data and realistic costs, three things:

- whether MINT's forecasts contain a tradable signal;
- whether choosing a strategy per signal beats choosing at random;
- whether MINT's probabilities mean anything.

It is a measuring instrument, not a money-maker. It holds no credentials and cannot place a real order.

## 2. Hard constraints

| # | Constraint | How it is enforced |
|---|---|---|
| C1 | Paper trading only | No API keys anywhere. Only public GET endpoints are called. `config.json` must contain `paper_only: true`, or the run refuses to start. A test fails if any order or account endpoint, or any key name, appears in the code. |
| C2 | Cannot harm MINT | Separate package (`paper/`) that never imports MINT modules (enforced by a test). It reads `data/seen_events.json` read-only and writes only to `paper/` and `docs/paper/`. Its workflow steps run **after** MINT's own save step, have `continue-on-error: true`, a 2-minute timeout and no secrets, and commit separately. |
| C4 | Rollback | Kill switch: set the GitHub repository variable `PAPER_TRADING` to `off` (Settings → Secrets and variables → Actions → Variables) and both paper steps are skipped from the next run, with no code change. Alternatively set `"enabled": false` in `config.json`. For full removal, `git revert` the merge commit: MINT's own lines in the workflow are unchanged. |
| C3 | No overengineering | Python standard library only. Runs inside MINT's existing 5-minute GitHub Actions job. No server and no database. |

## 3. Market data and venue

**Venue:** Kraken Futures public API, with perpetual contracts **PF_XBTUSD** (Bitcoin) and **PF_PAXGUSD** (gold, via the PAX Gold token).

- **Why not Binance:** MINT runs on GitHub's US servers, and Binance answers US addresses with HTTP 451 for futures data.
- **Gold proxy:** PAX Gold is the same token MINT already uses as its gold price. Its order book is thin, so realistic slippage matters there.

**Fees:** Kraken deprecated its Futures fee-schedule endpoints (and the instruments' `feeScheduleUid` field) on 2026-06-22. Their values no longer match the fees charged, and the real per-account rate needs an API key. V1 therefore uses a **documented published tier** from `config.json`: Tier 1 (30-day futures volume under $5M), maker 0.02% and taker 0.05%, from Kraken's published fee table (as of 2026-07-09). The source and date are shown on the dashboard. No fee endpoint is called and there are no keys.

**Read from the API:**

| Item | Source | Refresh |
|---|---|---|
| Funding rate and interval | Real historical rates; the interval is measured from the timestamps. The current period uses the live ticker rate (absolute rate ÷ mark price). | Every run |
| Quantity step and tick | Instruments list | Daily |
| Order book, bid/ask | Live, at decision time | Every run |
| Candles | 1-minute candles (exits, reaction) and 1-hour candles (volatility, trend), closed candles only | Every run |

**Sanity checks:** a taker fee outside 0–0.2%, a crossed book, a spread over 2%, funding over 1% per period, or an empty response each count as a data error. **On any data error, no new trades are opened on that asset.** Exits are re-checked from candles at the next good run, with candles going back up to 48 hours. A gap longer than that raises a warning.

## 4. Signals and eligibility

A Signal is one MINT forecast. It carries:

- event id, asset and direction;
- low, mid and high predicted move (%);
- time window and probability;
- event factor and headline;
- the number of independent organisations that had reported the event when the forecast was made;
- news time (the earliest report).

| Rule | Reason |
|---|---|
| MINT state must be `alerted` | Context items are never alerts |
| Forecast at most 30 minutes old | A live signal, not a stale one. The engine runs right after MINT, so the typical age is about 1 minute |
| Probability at least 55% | A pass/fail filter only. **Probability never changes position size** in V1 |
| Forecasts MINT re-made after the event (`note` set) are ignored | Not live forecasts |
| Not yet an alert but younger than 30 minutes → wait | It may still become an alert |

Every ineligible signal is recorded once, with its reason.

## 5. Portfolios

Every portfolio starts with **$10,000**, has the same risk limits and sees the same signals at the same time.

| Id | Portfolio | Decides by |
|---|---|---|
| A | Ride the news | Trades MINT's direction immediately |
| B | Wait for confirmation | Enters once the price has moved 25% of the predicted size the predicted way, within the first third of the window. The target is what is left of the predicted move |
| C | Fade the overreaction | If the price has already moved at least 1.5× the predicted size, bets on half of the excess reversing. It watches during the first third of the window |
| D | Adaptive | A rule table picks A, B, C or no trade (section 6) |
| E01–E25 | Random selector (25 runs) | Seeded random choice between A, B and C |
| F01–F25 | Random entry (25 runs) | Seeded random long or short; same timing, exits and limits as A |
| G | Buy and hold | Half Bitcoin and half gold, long, held from the start; pays real funding |

**Reproducibility:** each random choice uses `Random("{seed}:{run}:{event_id}")`, so the same inputs always give the same choice.

## 6. Adaptive selector (V1 rule table, checked top to bottom)

1. Predicted move below 3× the estimated round-trip cost → **no trade**.
2. The market has already moved at least 1.5× the predicted size the predicted way → **fade**.
3. The market has moved at least 0.5× the predicted size *against* the forecast → **no trade**.
4. 24-hour trend at or below −1.0 normal-day moves against the forecast → **no trade**.
5. Probability at least 65% with 2 or more sources, or at least 70% with a single source, and trend not against (score above −0.5) → **ride**.
6. Otherwise → **confirm**.

**Inputs used in V1:** probability, predicted size versus costs, how far the market already moved, trend, number of sources.

**Recorded on every decision for later analysis:** event factor, spread, order-book depth within 0.5%, forecast duration, hour of day, last funding rate, signal age, volatility over the window.

## 7. Risk and sizing (shared by every portfolio)

| Rule | Value |
|---|---|
| Risk per trade | 1% of equity: size = 1% of equity ÷ stop distance |
| Maximum single position | 50% of equity |
| Maximum total exposure | 100% of equity (no leverage), after a buffer for fees |
| Maximum open positions | 2, and one per asset |
| Daily loss stop | 3% below the day's starting equity → no new trades until the next UTC day |
| Cost hurdle | Target distance at least 3× the round-trip cost |
| Rounding | Down to the exchange's quantity step; a size that rounds to zero is rejected |

**Exits:**

- **Target:** the predicted move (or what is left of it).
- **Stop:** the larger of the target distance and 1× the volatility over the forecast window. The fade strategy uses its own stop.
- **Time stop:** the end of MINT's forecast window.

## 8. Simulation rules (the paper broker)

1. **Entries and time exits:** decisions use the book fetched at decision time. The engine then **waits the configured execution delay (2 s), fetches a NEW order book, and fills every queued order against that execution-time book** (exits first, then entries). Decision-time prices are never used as fill prices. Sizing and limits are checked against the real fill estimate. An extra slippage allowance (3 bps) covers what a public book cannot show. An order bigger than the visible depth is rejected; there are no partial fills.
2. **Stops and targets:** assumed to rest on the exchange and checked against real 1-minute candles that closed after the entry candle.
   - If one candle hits both, the **stop is assumed to fill first**.
   - A gap through the stop fills at the candle **open**.
   - Both pay the taker fee and the slippage allowances.
3. **Time exits:** run at the first engine run after the window ends, at the live book. This matches how the system would actually behave.
4. **Funding (Kraken perpetuals):** accrues **continuously** while a position is open and settles at the end of each funding period or when the position closes.
   - Partial periods are charged pro rata; a position opened at 12:20 pays 40/60 of that hour's rate.
   - Funding stops at the exit time, which for a stop or target is the candle in which it filled.
   - The unsettled part of the current period counts in equity and is recomputed each run, so it is never double counted.
   - Longs pay positive rates; shorts receive them.
5. **Fees:** taker fee on both sides, using the value read from the exchange.
6. **Known limitations:** historical order books are not available, so stop and target fills use candle prices plus the allowance. Market impact and queue position are not modelled. Results are a best case and should be read that way.

## 9. Reliability safeguards

| Risk | Safeguard |
|---|---|
| Overlapping runs | GitHub's concurrency group runs MINT one job at a time. A lock file (fresh for 15 minutes) blocks a second local run. The state's sequence number blocks a save if the state changed during the run. |
| Duplicate trades | Deterministic ids: decision = hash(portfolio, event, stage); position = hash(portfolio, decision); trade = hash(position). A signal is decided once for all portfolios (`state.signals`). The same run time is never processed twice. Ledger appends skip ids that already exist. |
| Corrupted state | Atomic writes (temporary file, fsync, rename). A checksum on the state. The previous good copy is kept and restored automatically, with the incident logged. If both copies are bad, the run **refuses to run**; it never silently resets. |
| Data outage | No new trades on the affected asset. Exits are re-checked from candles at the next good run. Errors are shown on the dashboard. |
| Workflow impact | `continue-on-error`, a 4-minute step timeout, no secrets, writes only to its own folders. |

## 9a. Validation mode and the official start

`config.json` → `mode`:

- **`validation`**: a separate state, ledger and run log in `paper/validation/`. The dashboard data goes to `docs/paper/validation/data.json` and the page is `/paper/?run=validation`, with a "validation run" banner.
- **`official`**: `paper/state/` and `paper/ledger/`, starting from fresh $10,000 balances.

Switching the mode is the reset: the official experiment starts clean and every validation record is kept. A state file from the other mode is refused.

`python -m paper.validate` checks the following and writes `validation_report.md`:

- state integrity, ledger duplicates, run gaps and errors;
- candle freshness and the timing of every fill after the delay;
- portfolio accounting for every portfolio;
- funding consistency, fractions and direction;
- decision completeness and limits;
- that the dashboard matches the state.

## 10. Records

- **Ledger:** append-only daily JSON lines in `paper/ledger/`. Record types:
  - `signal`: eligibility, reason, features, snapshot id;
  - `snapshot`: market data at decision time, including the top 25 book levels;
  - `decision`: **every** portfolio's decision for each eligible signal, including `none` and `rejected` with the reason;
  - `open`: main portfolios only;
  - `trade`: entry, exit, reason, gross P&L, fees, funding, slippage, net P&L;
  - `funding`: individual payments, main portfolios only;
  - `run`: written only when there were errors or warnings.
- **State:** `paper/state/state.json` holds portfolios, positions, watches, the reference cache, health and equity history.
- **Dashboard data:** `docs/paper/data.json` is rewritten when something happened, or every 30 minutes. The page is `docs/paper/index.html` on MINT's website, under `/paper/`.

## 11. Evaluation methodology (locked before the first trade)

**The questions:**

- **Q1 Signal value:** A, B, C and D against the 25 random-entry runs. Reported as a percentile rank, plus a paired difference (total P&L minus the controls' average) with a cluster-bootstrap 95% range.
- **Q2 Selection value:** D against the 25 random-selector runs (rank and paired difference) and against an equal mix of A, B and C.
- **Q3 Confidence:**
  - calibration over **all eligible MINT forecasts since the start, traded or not**, by probability band (HIT / PARTIAL / MISS; no-clear-move excluded);
  - Brier score for HIT against MISS;
  - trade results by probability band.
- **Q4 Conditions:** exploratory only. Shows what the selector chose and how those trades did. Any pattern must be confirmed on later, unseen data before it changes a rule.

**Correlation handling:** signals on the same asset made within 12 hours of an episode's first signal form one **market episode**. All statistics resample whole episodes, never single trades. The dashboard reports the number of independent episodes alongside every result.

**Metrics:**

- net return after all costs;
- maximum drawdown;
- win rate, with average win and average loss;
- profit factor;
- Sharpe ratio on daily equity (only once there are at least 10 days);
- fees, funding and slippage separately, and costs as a share of gross P&L.

**Cost sensitivity:** closed trades are re-priced with fees ×1.5 and ×2, +5 and +10 bps slippage per side, funding ×2, and all of these together. This is approximate, because exits are not re-simulated.

**Checkpoint:** 8 weeks **and** at least 100 closed trades for each of A, B, C and D. This is an **initial checkpoint, not proof**. A result counts only if its 95% range excludes zero **and** it holds in more than one market regime.

**Change control:** no rule changes during the evaluation window. A proposed improvement runs as an extra *challenger* portfolio next to the existing ones. It replaces a rule only after beating it on data it has not seen.

## 12. V1 scope versus later

| V1 (built) | Later |
|---|---|
| 3 strategies, adaptive selector, 25 + 25 random controls, buy and hold | More strategies; a learned selector, tested as a challenger first |
| Kraken Futures public data; Bitcoin and PAX Gold perpetuals | More assets and venues (for example Binance when hosted outside the US) |
| Market orders, book-walk slippage, latency allowance, real fees and funding | Limit orders, a market-impact model |
| 5-minute loop, 1-minute candle checks | Always-on service with live price streams |
| JSON-lines ledger, static dashboard | Database, interactive analysis; archiving old ledger files |
| Fixed 1% risk | Confidence-based sizing, only if calibration is proven |
| Manual review | MINT analysing its own results and proposing challengers |

## 13. Commands

- `python -m paper.run` runs one cycle. GitHub Actions runs it after MINT every 5 minutes.
- `python -m paper.run --probe` checks every market-data endpoint and writes `paper/state/probe.json`. It trades nothing.
- `python -m pytest paper/tests -q` runs the test suite.
