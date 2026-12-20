# MINT — full project context (as of 20 Dec 2026, 13:30 UTC)

Upload this file to the MINT Project's knowledge. Every thread should read it first.
Companion files in the repo: `research/HANDOFF.md` (running log), `research/v2/MINT_V2_REVIEW.md`
(critical review + V2 proposal), stage reports in `research/stage1..5/REPORT.md`.

---

## 1. What MINT is

- **Repo:** GitHub organisation repo `JCurve-Investments/mint`. Public site:
  https://jcurve-investments.github.io/mint/ . Paper-trading dashboard: https://jcurve-investments.github.io/mint/paper/
- **MINT V1 (forecasting):** reads news (RSS etc.), classifies events, matches them to a historical event
  library, asks an LLM for a prediction, and publishes up/down forecasts with probability and magnitude for
  **Bitcoin** and **gold**. Files: `predict.py`, `library.py`, `forecast.py`, `decision.py` (DO NOT MODIFY).
  Existing MINT tests: `python test_supervisor.py` (27) and `python test_telegram.py` (28).
- **Paper-trading engine (`paper/`):** simulates trades on **live public Kraken Futures data**
  (perpetuals `PF_XBTUSD` and `PF_PAXGUSD`; PAXG = tokenised gold). No account, no keys, no orders.
  Tests: `python -m pytest paper/tests -q` (~100 tests). Tests ban strings like sendorder, editorder,
  cancelorder, api_key, apikey, withdraw, /derivatives/api/v3/accounts in `paper/*.py`.
- **Automation:** `.github/workflows/main.yml` runs every 5 minutes on GitHub Actions: MINT run →
  `python -m paper.run` → commits `paper/` and `docs/paper/` (author mint-bot). The workflow has **no numpy**
  (engine code is pure Python). `paper-probe.yml` runs tests on the `paper-trading` branch only.
- **Mode:** "validation" since 2026-12-09T10:36:41Z. Official mode is OFF and needs the user's separate approval.
  Kill switch: set repo variable `PAPER_TRADING=off`.
- **Paper config:** risk 1% per trade, max position 50%, daily loss stop 3%, execution delay 2 s, extra
  slippage 3 bps; round-trip cost ≈ 0.18% (fees + slippage), funding charged on perps.

### Live paper portfolios (all must be preserved)
| ID | What | Notes |
|---|---|---|
| A ride, B confirm, C fade, D adaptive | Original 4 strategies following MINT forecasts | all negative to date |
| G | Buy-and-hold benchmark | |
| E01–E25, F01–F25 | Random-entry / control benchmarks | |
| C65, BE, C65BE, SAME | Replay challengers (confidence ≥65%, breakeven stop, both, control) | frozen what-if trial |
| U (archived 20 Dec) | Unified Model, combined BTC+gold, $10k | ended −1.86% ($9,814), 4 trades; history kept |
| **UB** | Unified Model · Bitcoin, $10k | live since 2026-12-20 05:03 UTC |
| **UG** | Unified Model · Gold, $10k | live since 2026-12-20 05:03 UTC |

### Unified Model (current "primary" live model)
- Files: `paper/unified.py`, `paper/unified_learn.py`, `paper/unified_review.py`, models
  `paper/unified_btc_model.json`, `paper/unified_gold_model.json`, frozen rule challengers
  `paper/unified_split_shadow.json`.
- Pure-Python ridge regression on standardised features of each MINT forecast
  (news age, share of move done before detection, forecast vs noise, probability, number of sources,
  trend agreement, alerted, relevance, short side). Expected net = intercept + Σ w·z; trades only if > 0.
- Per-asset weights; a feature is "own", "shared" or zero depending on bootstrap evidence and stability in
  both time halves. Intercept = −0.18 (i.e. "no edge, don't trade") unless a stable edge is shown.
- Learning: candidates fitted at checkpoints; adopted only if they beat the active model on later unseen
  forecasts (≥60 forecasts, ≥30 episodes, paired bootstrap lower bound > 0) AND the user approves
  (`auto_adopt: false`).
- Rule challengers R0–R5 scored per asset on unseen forecasts (R2 "hold to end" is experimental, never tradable).
- Gate journal `paper/validation/gates/opportunities.json` records every forecast with a standard trade
  outcome (entry +60 s, target = forecast move, stop = max(target, 1σ), 0.18% cost).

### Weekly scheduled task
"MINT weekly evaluation", Mondays 10:17 IST, id `trig_01Pm43XnX3ruLrvwnXNS4Azd`, fires into the ORIGINAL
Claude Code session (not the Project). Pre-registered rules: (a) a challenger passes → propose practice
portfolio; (b) ≥100 fresh forecasts beat always-down at p<0.05 → resume directional news research;
(c)/(e) 8 weeks with neither → redesign the signal source. It never changes rules itself.

---

## 2. How the user works (important for every thread)

- Non-programmer. Explain in plain English; give exact copy-paste steps when the user must act.
- Windows (cmd). Has had trouble finding folders/git; prefers Claude to push directly when possible.
- In Claude Code cloud sessions, GitHub push works after `add_repo` for `JCurve-Investments/mint`
  (access "push"). Branch work, then the user says "Merge <branch>".
- Merge procedure used so far (main moves every 5 min because of bot commits):
  `git fetch origin main && git rebase origin/main && git push origin HEAD:main`, retried up to 4 times,
  then verify the next scheduled run is healthy.
- Research branch: `chal` (all research code + reports live there; pushed).
- Commit trailer used: `Co-Authored-By: Claude …` + session link (follow the current session's guidance).
- A plain claude.ai chat cannot run code or read the repo unless GitHub is connected; heavy tasks
  (data download, backtests) need a **Claude Code** session with the repo attached.

---

## 3. Research history and evidence (what we learned)

1. **Reliability checks:** two validator FAILs were measurement staleness, fixed (commit 28ccfc928);
   later 19 PASS / 0 FAIL.
2. **Original strategies A–D:** all negative; average win $39 vs loss $59; costs ≈0.175% round trip.
3. **Forecast audit (309 live forecasts):** MINT direction hit rate 54% vs "always down" 53% (p = 0.60);
   alerted forecasts 48%; stated probability not calibrated (non-monotonic); hit rate decayed
   74% → 55% → 43% by fortnight; Bitcoin predicted "up" only 2 of 94 times. Root causes: down-biased keyword
   rules, self-reinforcing event library (matched MINT's own past events incl. pre-news moves),
   probability = library agreement not calibration, late detection (25% of detections > 4.9 h after news).
4. **Website accuracy audit:** 59.1% displayed accuracy reproduced; strict 49.8%; always-down 59.4%.
5. **Stage 1 (market-state models, walk-forward):** no model beats climatology (Brier skill BTC −0.005,
   gold +0.001). Break-even hit rate 56% BTC / 60% gold at 24 h; 62–72% at 6 h. 10-year daily gold model
   53.2% vs always-up 53.7%.
6. **Stage 2 (370 news events, 1-minute Kraken):** no abnormal movement overall; "high impact" news moves
   1.38× in the first hour after publication but only 0.81× after MINT detects it → opportunity gone.
   Median 13% of the 24 h move done before detection.
7. **Stage 3 (2024–2026, 1-minute):** speed-first, surprise-proxy and market-reaction approaches ALL rejected.
   Even at zero latency news direction was negative (−18 to −21 bp). Oracle shows moves exist (42 bp/60 min):
   **magnitude is predictable, direction is not.**
8. **Stage 4 (volatility targeting):** improves risk not return. Gold buy-and-hold vol-targeted Sharpe .97 vs .82,
   drawdown 23% vs 28%; gold TSMOM + vol targeting Sharpe .54 vs .29 out of sample. Event de-risking by
   trading costs 24–45%/yr → rejected; zero-cost version = no new entries 30 min before scheduled releases.
9. **Stage 5 (genuine surprise via free Kalshi consensus, 184 CPI/NFP/FOMC events):** surprise is real
   (corr with first-5-min BTC move −0.78 for CPI) but priced within ~1 minute; trading after minute 1–5 is
   negative net (−15 to −22 bp). Rejected for MINT.
10. **Trade audit (29 trades):** MINT trades −0.23%/trade vs random entry +0.44%; causes: stale news,
    forecasts inside the noise band, weak relevance, down bias, costs.
11. **Gate study:** fresh + above-noise forecasts looked good in-sample (+1.33%, n = 14) but not significant
    after correction (Holm 0.27); walk-forward p = 0.33.
12. **Unified Model:** first trade was regime bias (BTC −31% in the training month), a coin flip. Profit analysis
    (307 forecasts): following MINT on BTC +1.01% then −0.27% per trade (bear market effect); gold −0.11%
    (gross +0.07% vs 0.18% cost). Stop 5.07% vs target 2.98% needs 57–63% hit rate; actual 56–59%.
    Split fit (train older / test newer): no model profitable.
13. **R2 (hold to end) downside:** BTC mean +1.82% but p5 −6.8%, worst −10.1%, worst intra-trade −28%;
    newer half +0.36%. R5 (stop, no target) inconsistent. Not tradable.
14. **Critical review (20 Dec, `research/v2/MINT_V2_REVIEW.md`):** the problem is the signal, not the
    architecture. News at retail speed carries no directional edge; intraday horizons are cost-dominated;
    8 weeks of paper trading cannot prove a realistic edge (Sharpe 1 needs ≈4 years at t = 2).

### Bottom line
Directional news trading is closed as a research line unless the weekly rule (b) triggers. News stays as a
**risk / volatility input**. The next system must be built on slower, documented market factors and tested on
years of history.

---

## 4. Data available (probed 20 Dec 2026)

Allowed hosts in the cloud environment: futures.kraken.com, query1.finance.yahoo.com, api.gdeltproject.org
(rate-limited), api.elections.kalshi.com, gamma-api.polymarket.com, clob.polymarket.com,
fred.stlouisfed.org, publicreporting.cftc.gov, raw.githubusercontent.com, huggingface.co, package registries.

| Source | What | History | Notes |
|---|---|---|---|
| Kraken Futures candles | PF_XBTUSD, PF_PAXGUSD, spot index; 1m/1h/1d | 1m used from 2024-01 (2022–23 via MINT_LONG opt-in in research/common.py) | PAXG perp thin: 92% of 1-min bars flat |
| Kraken funding `/derivatives/api/v4/historicalfundingrates` | hourly funding | **only ~1 year** (8,832 rows from 2025-12-17) | BTC ≈ +3.6%/yr avg, positive 67% of hours; PAXG ≈ +9.4%/yr |
| Kraken analytics `/api/charts/v1/analytics/<sym>/<type>` | open-interest (daily from 2023-03-07), liquidation-volume, aggressor-differential, long-short-ratio | liquidations etc. **only last 30 days** | must be collected going forward |
| Kraken order book | live only | none | only useful at seconds horizon — not for MINT |
| Yahoo Finance chart API | BTC-USD 2014+, GC=F 2000+, GLD, IAU, TIP, DX-Y.NYB, ^TNX, ^IRX, ^VIX, SPY, IBIT, GBTC, RINF | daily | `range=max` returns monthly; use period1/period2 for daily |
| Coin Metrics community CSV (GitHub) | BTC on-chain daily: FlowInExUSD/FlowOutExUSD, SplyExNtv, AdrActCnt, TxCnt, CapMVRVCur, HashRate… | 2009/2011 → **2026-05-23 (no live updates)** | exchange-flow labels are revised retroactively → look-ahead risk |
| FRED | real yields DFII10, breakevens T10YIE, etc. | decades | use ALFRED vintages / publication lags for point-in-time |
| CFTC COT (Socrata API) | weekly positioning, gold | 1986+ | Tuesday data released Friday → lag 3 days |
| Kalshi / Polymarket | consensus for CPI/NFP/FOMC | 2021+ partial | used in Stage 5 |
| GDELT | news volume/tone | 2015+ | rate-limited (429 / resets) |
| MINT's own forecast/news archive | | only since MINT launch (Nov 2026) | too short for history |
| Paid (NOT approved) | Glassnode/CryptoQuant ($30–$800/mo), Coinglass (~$29+/mo), FMP/EODHD consensus ($29–100/mo) | | only if a free historical test justifies it |

Research containers may `pip install numpy pandas scikit-learn` (container only; not in the Actions workflow).

---

## 5. MINT V2 plan (from the critical review; approved in principle by the user)

Per asset (Bitcoin, Gold), independent engines:
- **Core:** trend / time-series momentum (fixed lookbacks chosen a priori, e.g. 1/3/12 months) +
  **volatility-targeted sizing**. Daily decision at a fixed time.
- **Factors admitted one at a time** only if they add net value over the core on history (walk-forward,
  multiple-testing correction, regime stability, placebo).
  - Bitcoin candidates: funding rate, spot-perp basis, open interest change, liquidations (collect first),
    exchange flows and on-chain (history only), ETF flows (weak), macro risk-off filter (VIX/equities/dollar).
    Order-book imbalance: skip.
  - Gold candidates: dollar momentum, real-yield changes (relationship broke 2022–24), breakevens, COT extreme
    positioning, geopolitical risk as volatility input, ETF flows (weak). Economic surprises: rejected (Stage 5).
- **Market-neutral carry sleeve:** long spot exposure + short perpetual to collect funding (BTC, PAXG), entered
  only when expected funding over the holding period > costs.
- **News:** risk overlay only (reduce size / no new entries before big scheduled events).
- **Decision rule:** expected net = forecast × calibrated payoff − costs − funding; trade only if the lower bound
  of expected net > 0, else abstain. Size = vol target ÷ forecast vol × conviction (capped). Exit on the next
  rebalance signal + catastrophic stop (k×σ); no tight target/stop pairs; no-trade band to cut turnover.
- **Learning:** scheduled re-estimation, champion/challenger, user approval to adopt.

Evaluation protocol: realistic costs (≈0.18% RT, funding, stress 2×); metrics net CAGR, Sharpe, Sortino,
max drawdown, Calmar, expected net per trade, turnover, cost share; benchmarks buy-and-hold, vol-targeted
buy-and-hold (exposure matched), 50/200 MA, TSMOM, cash; regime breakdown (bull/bear/sideways by 6-month
trend; high/low volatility); deflated Sharpe, Holm, probability of backtest overfitting, shuffled placebo.
Pass = test-period net Sharpe above the exposure-matched benchmark with 90% CI of the difference > 0, drawdown
not worse, consistent in ≥3 of 4 regimes.

Honest expectation: net Sharpe ≈0.5–1.0 BTC, ≈0.4–0.7 gold, main value = smaller drawdowns, plus a modest
carry income (recently ≈3–9%/yr before costs). Large profits from reading news are not supported by evidence.

---

## 6. NEW: Historical market simulation ("time machine") — user's request

User's request (20 Dec 2026, verbatim essentials):
> Create a historical market simulation environment covering approximately five years, where MINT travels back
> in time and experiences the market chronologically. Separate Bitcoin and Gold models should:
> 1. receive only information genuinely available at each historical moment;
> 2. independently make simulated trading decisions;
> 3. experience realistic fees, slippage, funding, liquidity and execution delays;
> 4. analyse every profitable trade, losing trade and missed opportunity;
> 5. identify recurring weaknesses and successful decision patterns;
> 6. learn and progressively improve the decision model using accumulated evidence;
> 7. experience bullish, bearish, sideways and highly volatile conditions.
> By the time the simulation reaches today, MINT should have years of simulated trading experience.
> Investigate supervised learning, reinforcement learning, online learning and periodic statistical retraining;
> objectively determine which is most appropriate. Compare the self-learning model against identical models that
> do not learn. Strictly prevent future-data leakage, hindsight bias, overfitting, unrealistic execution and
> memorisation. Reserve genuinely unseen data for final evaluation and do not repeatedly optimise against it.
> Combine with the full V2 roadmap. Evaluate feasibility, data requirements, computational costs, limitations
> and recommended architecture BEFORE implementing. Paper-only. Preserve all existing experiments.

### 6.1 Assessment (Claude, 20 Dec 2026)

**Verdict: feasible, cheap to compute, and the right way to build V2 — with five important caveats.**
Technically this is an *event-driven walk-forward backtest with an embedded, scheduled learning loop*. It is
exactly how professional teams accumulate "experience" safely, provided learning is only allowed to use the past
at each simulated moment and every learning method is compared against a non-learning twin.

**Caveat 1 — "years of experience" is fewer independent lessons than it sounds.** 5 years ≈ 1,826 daily
decisions per asset, but trend positions last weeks; effective independent trades ≈ 50–150 per asset. Regimes:
only a handful of bull/bear cycles. Learning must be slow and heavily regularised; conclusions need confidence
intervals.

**Caveat 2 — there is only ONE historical path.** Every time we re-run the simulation and tweak the design, we
leak knowledge of that path into the design (memorisation by the researcher, not the model). Control: an
experiment registry counting every configuration run, a small pre-registered design space, deflated Sharpe, and a
holdout that is opened once.

**Caveat 3 — no LLM inside the historical simulation.** Any LLM (including Claude) was trained on text describing
2021–2025 market outcomes; asking it to "judge" historical news is hindsight leakage. Historical simulation must use
only mechanical, timestamped data (prices, funding, OI, macro series, COT, GDELT counts). MINT's LLM news
reading can only be evaluated forward (live), as it is now.

**Caveat 4 — point-in-time data is the hardest part.** Macro data is revised (use ALFRED vintages or publication
lags), COT is released 3 days after its date, Coin Metrics exchange-flow labels are revised retroactively
(treat as look-ahead-contaminated unless proven otherwise), Kraken funding history is only ~1 year (carry sleeve
can't be simulated over 5 years from Kraken alone), liquidation/OI history is short. Every series needs an
`available_at` timestamp.

**Caveat 5 — our "unseen" data is not fully unseen.** Stages 1–5 already examined 2024–2026 data. A 2025-07 →
2026-12 holdout is the best historical option but partly contaminated by our past research. **The only truly
unseen data is the future:** the forward paper period after V2 launches must be the final judge.

### 6.2 Learning methods compared

| Method | How it learns | Fit for MINT | Verdict |
|---|---|---|---|
| **Periodic statistical retraining** (ridge/logistic on admitted factors, expanding window, monthly refit, shrink toward equal weights) | Re-estimates weights on all past data at fixed intervals | Small data, interpretable, auditable, low overfitting; matches existing Unified infrastructure | **Primary method** |
| **Online learning** (recursive least squares with forgetting factor, online gradient descent) | Updates after every observation | Adapts faster to regime change but chases noise; forgetting factor is a hyperparameter to fix in development | **Challenger** |
| **Supervised ML** (gradient-boosted trees, small nets) | Learns non-linear interactions | 1,800 noisy daily rows per asset → high overfitting risk; only with ≥3 admitted factors and a stated interaction hypothesis | **Challenger, later** |
| **Bandit / strategy selection** (Thompson sampling or exponentiated weights over a few pre-validated strategies: trend, carry, cash) | Shifts capital toward strategies that have worked recently | A disciplined form of "dynamic adaptation"; risk of chasing | **Challenger** |
| **Reinforcement learning** (DQN/PPO agent on the simulator) | Learns a policy by trial and error | Needs far more independent episodes than one 5-year path offers; learns to exploit simulator quirks; replays the same path → memorisation; opaque | **Not recommended** for decisions; at most a future research item for execution timing |
| **No learning (frozen twin)** | Fitted once on the warm-up period, then fixed | Required control | **Mandatory baseline** |

Learning is judged by **frozen vs learning twins** on the same data, same costs, same factors: paired
bootstrap on daily returns; learning must improve net Sharpe and not worsen drawdown in the holdout.

### 6.3 Recommended architecture ("MINT Time Machine")

```
 point-in-time store        simulated clock (daily, hourly for execution)        outputs
 ───────────────────        ─────────────────────────────────────────           ───────
 every row has              for t in history:                                   trade journal
 value + available_at  ──►    view = data where available_at ≤ t − latency      decision journal (incl. abstain
                              features = factor_library(view)                      & missed opportunities)
                              decision = agent[asset].decide(features)          post-mortem attribution
                              fills = execution_sim(decision, bars after t,     experiment registry
                                       delay, fees, slippage(vol, liquidity),   equity / metrics by regime
                                       funding)                                  learning log (every weight
                              journal.record(...)                                 change, with evidence)
                              if t is a scheduled learning checkpoint:
                                  learner proposes; validator tests on data
                                  after the previous checkpoint only; adopt if
                                  pre-registered gate passes (sim) — live adoption
                                  still needs user approval
```

Components (new code under `research/timemachine/` first; promoted to `paper/` only with approval):
1. **Point-in-time data store**: CSV/parquet per series with `observed_at`, `available_at`, `value`, source,
   revision note. Unit tests that no feature reads beyond `available_at`.
2. **Simulated clock + execution simulator**: decision at t, fill at next bar open after a delay; Kraken fee
   schedule, spread + slippage scaled by volatility and a liquidity penalty for PAXG; hourly funding;
   reuse cost conventions from `paper/broker.py`. Stress test at 2× costs.
3. **Agents (one per asset)**: factor library → combiner → expected net with uncertainty → abstain/trade →
   vol-targeted size → exits (rebalance signal + catastrophic stop).
4. **Learners**: periodic retrain (primary), online, GBM, bandit — each with a frozen twin.
5. **Journal + post-mortem**: every trade, abstention and missed opportunity (with hypothetical outcome), with
   attribution to signal / sizing / execution / cost / regime. "Patterns" found here become **hypotheses for the
   next fold only**, never re-tested on the data that suggested them.
6. **Experiment registry**: every run logged (config hash, data range, metrics) → used for deflated Sharpe and
   to stop silent re-optimisation.
7. **Evaluator**: metrics, benchmarks, regime table, paired comparisons, final holdout report.

### 6.4 Time split (proposal)

| Period | Use |
|---|---|
| 2019-01 → 2019-12 | Warm-up (features need history; frozen twin fitted here). Daily spot data (Yahoo BTC-USD, GC=F); Kraken perps did not exist yet, so costs use the Kraken fee model and funding is **estimated and flagged** |
| 2020-01 → 2025-06 | Development: simulation runs, method comparison, design choices. The user wants the replay to start in **2020** (COVID crash, 2020–21 bull, 2022 bear with LUNA/FTX, 2023–24 bull with ETF launch and halving, gold bull) |
| 2025-07 → 2026-12 | **Locked historical holdout** — opened once per final design (partly seen in Stages 1–5: caveat 5) |
| 2027-01 → | Forward paper trading = truly unseen final judge (≥3 months, ideally 6+) |

Longer daily history (BTC 2014+, gold 2000+) may be used for factor admission and robustness, never to tune on
the holdout.

### 6.5 Compute and cost

Daily simulation, 2 assets, 5 years, monthly refits, ~50–200 registered configurations: seconds to minutes in
Python/numpy in a Claude Code container. Hourly execution detail: still minutes. No GPU. Data: free sources only
(Section 4). RL, if ever tried, would be the only expensive part — not recommended. Main cost is research time
and discipline, not compute.

### 6.6 Limitations to state honestly in every report
- One historical path; few independent regimes.
- Partial point-in-time data (funding ~1 yr on Kraken, liquidations 30 days, on-chain flows revised).
- No historical LLM/news simulation (hindsight).
- Holdout partly seen in earlier research; forward paper is the real test.
- Simulated fills are approximations; PAXG liquidity is thin.

---

## 7. Integrated roadmap (V2 + Time Machine)

| Stage | Work | Gate to proceed | Cost |
|---|---|---|---|
| 0 | Stop directional news research & R-rule expansion; keep all live portfolios as controls | user approval | $0 |
| 1 | Point-in-time data store (Section 4 sources, `available_at`, leakage tests); start forward collection of Kraken liquidations/OI/funding hourly | data checks pass; leakage tests pass | $0 |
| 2 | Simulator + execution model; replicate benchmarks (buy-and-hold, vol-targeted BH, MA, TSMOM) and Stage 4 numbers | benchmarks reproduce; costs sane | $0 |
| 3a | Carry sleeve (BTC, PAXG) on available funding history | net > 0 with CI > 0 after costs | $0 |
| 3b | Factor admission per asset (pre-registered list) in the simulator, development period only | ≥1 factor per asset passes; else core only | $0 |
| 4 | Learning comparison: frozen vs periodic retrain vs online vs bandit (vs GBM if justified), development period | a learner beats its frozen twin (paired CI > 0, DD not worse) — else ship frozen | $0 |
| 5 | Final design frozen → **open holdout once** | Section 5 pass criterion | $0 |
| 6 | V2 BTC + V2 Gold (+ carry) as new $10k paper portfolios beside UB/UG (needs merge approval) | ≥3 months tracking within the simulated range; no operational failures | $0 |
| 7 | Paid data only if a free historical test justified it | user approval | varies |
| — | Official mode / real money | not in scope | user's separate approval |

Stop list: news-direction models, LLM prompt tuning for direction, intraday target/stop rules, seconds-level
surprise trading, order-book signals, adding untested variables to the Unified ridge, major dashboard work.

---

## 8. Repo map (key paths)

- `paper/` engine: run.py (hooks), engine.py, broker.py, strategies, validate.py, gates.py, challengers.py,
  forecast_quality.py, unified*.py, equity_log.py; `paper/config.json`; `paper/validation/` (state, ledgers,
  journals); `paper/tests/`.
- `docs/paper/index.html` dashboard (views Overall / Bitcoin / Gold / Archived; header link to Time Machine); `docs/paper/validation/*.json`.
- `docs/timemachine/` replay viewer (index.html, manifest.json, sample_btc/gold.json, SCHEMA.md); `research/timemachine/` (make_sample.py, check_replay.py, viewer_check.js).
- `ui/index.html`, `docs/index.html` main site (has nav link to paper dashboard).
- `research/` (branch `chal`): HANDOFF.md, stage1–5, whatif (TRIAL_PLAN.md frozen), gates, trade_audit, audit,
  unified, split, r2, profit, v2 (MINT_V2_REVIEW.md), project (this file).
- `research/common.py`-style helpers in stage folders: Kraken 1m fetch, caches (re-fetchable).

---

## 9. Thread briefs (one task per thread; paste the brief as the first message)

Each thread: Claude Code session with `JCurve-Investments/mint` attached (push access), branch from `chal`
(or a new branch named below), never touch `main` without approval, end by updating `research/HANDOFF.md`.

**T1 — Point-in-time data store.** Build `research/timemachine/data/` fetchers + store for: Kraken candles
(1h/1d, BTC & PAXG perp + spot index, 2021-12→now as far as available), Kraken funding (all available) and OI;
Yahoo daily (BTC-USD, GC=F, GLD, TIP, DX-Y.NYB, ^TNX, ^IRX, ^VIX, SPY, IBIT); FRED (DFII10, T10YIE, DGS10) with
publication lag / ALFRED vintages; CFTC COT gold (available Friday after Tuesday); Coin Metrics CSV (flag
retroactive-revision risk). Every row has `available_at`. Write leakage tests. Report coverage table and gaps.
Gate: all series load, no feature can read past `available_at`.

**T2 — Simulator + benchmarks.** Event-driven daily simulator with hourly execution, Kraken fees, slippage by
volatility, PAXG liquidity penalty, hourly funding, execution delay. Implement benchmarks: buy-and-hold,
vol-targeted BH (exposure-matched), 50/200 MA, TSMOM 1/3/12 m (fixed). Metrics + regime table. Experiment
registry. Gate: reproduces Stage 4 direction of results; cost stress 2× included.

**T3 — Carry sleeve.** Using Kraken funding history (BTC, PAXG): long spot / short perp simulation, entry/exit
rule fixed a priori (enter when trailing funding forecast > cost hurdle), costs on both legs, basis risk.
Gate: net annualised > 0 with bootstrap CI > 0; max drawdown small. Report honestly that history is ~1 year.

**T4 — Factor admission, Bitcoin.** Pre-register ≤10 factors (funding, basis, OI change, macro risk-off,
exchange flows/on-chain history-only, ETF volume) with sign/horizon/≤3 variants each. Test incremental value
over TSMOM+vol core in development period only. Holm + deflated Sharpe, regime stability, placebo.
Gate: report which pass; none may be tuned on the holdout.

**T5 — Factor admission, Gold.** Same as T4 with dollar, real yields, breakevens, COT extremes, VIX/risk-off,
GDELT geopolitical volume (as volatility input), ETF volume.

**T6 — Learning comparison.** In the simulator, development period: frozen twin vs periodic retrain vs online
(RLS with forgetting) vs bandit over {trend, carry, cash} (vs GBM only if ≥3 admitted factors). Same factors and
costs. Paired bootstrap. Include a short written feasibility note on RL (why not now). Gate: a learner beats its
frozen twin with CI > 0 and drawdown not worse; else ship frozen.

**T7 — Journal & post-mortem analytics.** Trade/abstain/missed-opportunity journal with attribution (signal,
sizing, execution, cost, regime); pattern mining produces hypotheses tagged with the fold they came from; they
can only be tested in later folds.

**T11 — Time Machine replay viewer (user request, 20 Dec).** See section 10. **Status: preview LIVE** (merged to main 20 Dec 2026 13:25 UTC, user approved) at https://jcurve-investments.github.io/mint/timemachine/ , showing labelled SAMPLE data; the viewer reads `docs/timemachine/manifest.json` and switches from sample files to `replay_btc.json` / `replay_gold.json` automatically. Exporter contract: `docs/timemachine/SCHEMA.md`; validate with `research/timemachine/check_replay.py`. Remaining work for T11: only polish after real data arrives. Build once T2 produces a real
simulation journal (T7 adds the lessons). Until then only a layout prototype with clearly labelled sample data.
Gate: plays smoothly on phone and laptop, every trade opens its explanation, every number traceable to the journal.

**T8 — Final assembly + holdout.** Freeze the V2 design per asset from T2–T7, write the pre-registration, open the
2025-07→2026-12 holdout once, report against Section 5 criteria, with limitations (Section 6.6).

**T9 — Paper deployment (needs approval).** Add V2-BTC, V2-Gold (+ carry) as new $10k paper portfolios beside
UB/UG with dashboard cards, tests, no real orders. Merge only on "Merge <branch>".

**T10 — Monitoring.** Weekly read of live portfolios (UB/UG, A–D, benchmarks, challengers, R0–R5) and rule
(a)–(e) decisions. (Currently done by the scheduled task in the original session.)

**Current priority (user, 20 Dec): T1 data store and T2/T6 learning engine, to replace the sample replay with genuine results. The objective is profitable BTC and Gold paper models, not the viewer.**

Order: T1 → T2 → (T3, T4, T5 in parallel) → T6 → T7 (can start with T2) → T11 (after T2/T7) → T8 → T9. T10 continuous.

---

## 10. Time Machine replay viewer — user's requirements and design spec

User's request (20 Dec 2026): *"I want to see an animation of the strategy at work, e.g. in 2020 we can see the
trades it makes and there is a small explanation attached if I want more info on why it made that trade, and
later, X days later, we can see what it learnt from that trade, whether it was good or not, why, and what it will
do next time. Smooth, interactive animations. Clean."*

**What the user sees**
- Tabs: **Bitcoin** · **Gold** (independent models). Header shows the simulated date, portfolio value and
  "Simulated on historical data — not real trading" (always visible).
- **Playback bar:** play / pause, speed (1 day/s, 1 week/s, 1 month/s), draggable scrubber 2020 → today, jump
  to next trade, jump to next learning checkpoint. Keyboard: space, ← →.
- **Animated price chart:** the line draws forward as time passes; background bands tint the regime
  (bull / bear / sideways / high volatility) with a small legend.
- **Trade markers** appear as they happen (▲ long, ▼ short, ● exit; hollow ○ = missed opportunity or
  abstained decision). Hover: one-line summary. Click/tap: the **trade card** slides in.
- **Trade card, part 1 — "Why it traded"** (shown at entry): plain sentence ("Bought because the 3-month trend
  was up and funding was not crowded"), top 3 factor contributions as small bars, expected net profit after
  costs with its uncertainty range, position size and why (volatility), costs paid.
- **Trade card, part 2 — "X days later"** (unlocks only when playback reaches the exit, so no hindsight in the
  animation): result after costs; **decision grade** separated from outcome —
  good decision + good result / good decision + bad luck / bad decision + lucky / bad decision + bad result —
  judged by whether the result sat inside the expected range and whether the inputs were valid at the time;
  **what it learnt:** the evidence this trade added (e.g. "trend-up trades in high volatility: 14 so far, average
  −0.3%"); **what it will do next time:** shown only when a scheduled learning checkpoint actually changed a
  weight or rule, with the before → after values and the evidence; otherwise "No change yet — one trade is not
  enough evidence" (rules are never changed by a single trade).
- **Learning checkpoints** appear as small diamonds on the timeline; clicking shows the weight changes, the
  test they passed, and the frozen-twin comparison.
- **Equity panel:** learning model vs frozen twin vs buy-and-hold, drawn in step with playback; numbers for
  return, drawdown, win rate, costs.
- **Trade list** (collapsible): every trade with filters (won/lost, long/short, regime), clicking jumps the
  playback there.

**Rules**
- All text in cards is generated **mechanically** from the simulation journal (templates filled with logged
  numbers). No LLM writes explanations of historical trades (hindsight risk), and nothing is shown that the
  model could not have known at that moment, except in part 2 after the exit date is reached.
- Data source: `docs/timemachine/replay_btc.json`, `replay_gold.json` exported by T2/T7 (trades, decisions,
  abstentions, checkpoints, equity series, regimes, factor contributions). Thinned to daily points to keep
  files small (< 2 MB each).
- Style: same quiet-luxury look as the paper dashboard (muted colours, gold accent, strong typography,
  generous spacing); smooth 60 fps animation with `requestAnimationFrame` on canvas/SVG, eased card
  transitions (200–300 ms), respects "reduce motion". Works on phone (cards become bottom sheets) and laptop.
  No external libraries required.
- Location: `docs/timemachine/index.html` (served at https://jcurve-investments.github.io/mint/timemachine/),
  linked from the paper dashboard and the main site. Merge to main only with user approval.
- Tests: JSON schema check, every trade id in the list opens a card, part 2 hidden before exit date, page loads
  with no console errors (Playwright, desktop + phone).

## 11. Glossary (plain English)
- **Paper trading:** pretend trades with real live prices; no money.
- **Walk-forward:** test the model only on data that comes after what it learned from, step by step.
- **Holdout:** a period kept locked and looked at once, at the end.
- **Leakage / look-ahead:** accidentally using information that wasn't available at the time.
- **Sharpe ratio:** return divided by its volatility; higher = smoother profit.
- **Max drawdown:** biggest fall from a peak.
- **Funding rate / carry:** periodic payment between long and short holders of a perpetual future; can be
  collected with a hedged (market-neutral) position.
- **TSMOM:** time-series momentum — hold the asset when its own past return is positive.
- **Vol targeting:** scale position size so expected risk stays constant.
- **Frozen twin:** an identical model that never updates; used to prove learning helps.
