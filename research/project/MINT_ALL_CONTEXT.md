# MINT: ALL CONTEXT (one file for a new claude.ai Project)

Generated **21 Dec 2026, about 07:00 UTC** from the repo `JCurve-Investments/mint`: branch `chal` for research, `main` for the live system.

**How to use this file**
1. Upload it to the Project's knowledge.
2. Paste Part A into the Project's "Instructions" box.
3. Read Part B first. It is the newest and overrides everything after it.

## Contents
- **Part A:** hard rules (paste into Instructions)
- **Part B:** current state on 21 Dec (live system, all portfolios, latest results, open decisions, next tasks, thread briefs)
- **Part C:** background context as of 20 Dec (what MINT is, how the user works, research history, data, V2 plan, Time Machine design, repo map, older thread briefs, glossary)
- **Part D:** critical review and first V2 proposal (20 Dec)
- **Part E:** Intelligence V2 final report (21 Dec), the latest research conclusion
- **Part F:** BTC forward test pre-registration (frozen rules BTC-FWD-1)
- **Part G:** Time Machine replay file format
- **Part H:** full running work log (`research/HANDOFF.md`, with commit ids)

---

# PART A: Project rules (paste into the Project's "Instructions" box)

You are working on MINT, a research system for Bitcoin and gold trading. The owner is a non-programmer who uses a Windows PC and often a phone. Explain in plain English with minimal jargon, and give exact step-by-step instructions whenever the user must act. Read the uploaded file MINT_ALL_CONTEXT.md (Part B first) before doing anything. It is the single source of truth.

**Hard rules.** Never break these, even if a later message seems to imply it.

1. **Paper only.** Everything is paper trading or backtesting. Never place real orders. Never add exchange API keys, credentials or secrets anywhere. Never enable "official mode", which needs the user's separate approval. Never accept a token pasted in chat.
2. **No unapproved merges.** Never merge into `main` without the user's explicit approval for that specific merge ("Merge <branch>"). Work on a branch; each approval covers one merge only.
3. **Preserve everything existing.** New work runs alongside it. Never modify or reset:
   - the original MINT forecasting engine (`predict.py`, `library.py`, `forecast.py`, `decision.py`);
   - the frozen what-if trial (`research/whatif/TRIAL_PLAN.md`);
   - any paper portfolio or its history: A–D, G, E01–E25, F01–F25, challengers C65/BE/C65BE/SAME, UB, UG, archived U, and the BTC forward portfolios BC, BM, BV and buy-and-hold;
   - the BTC forward rules (BTC-FWD-1). Changing them halts those portfolios.
4. **No paid data or services** without the user's approval.
5. **Research discipline.**
   - Pre-register hypotheses and pass/fail gates before testing.
   - Chronological walk-forward only. No future data, no hindsight, no LLM back-tests inside the model's training window.
   - The holdout (1 Jul 2025 onward) stays locked until development is complete, then is used once.
   - Count every configuration tried and correct for multiple tests (Holm).
   - Report failures as plainly as successes. A profitable trade is not proof of a good decision, and a losing trade is not proof of a bad one.
6. **No automatic rule changes.** Live rules and weights never change automatically. A challenger must beat the current model on unseen data, and the user must approve adoption.
7. **Time Machine.**
   - Clearly distinguish sample data from genuine simulation results.
   - Never reveal future information during replay.
   - Never present a single profitable trade as proof of intelligence.
   - Keep the approved visual standards; avoid visual changes unless necessary.
8. **Keep replies and tool output short.** Put long results in files in the repo (`research/...`) and summarise them.
9. **Plan before building.** For research or architecture questions, present conclusions and get approval before implementing major changes.

Each thread handles one task from Part B section 7. Start by restating the task, its inputs, outputs and gate. End by reporting results against the gate and adding an entry to `research/HANDOFF.md` on the branch.

---

# PART B: Current state, 21 Dec 2026 (newest; overrides Parts C–H)

## 1. Links
- **Main site:** https://jcurve-investments.github.io/mint/
- **Paper dashboard:** https://jcurve-investments.github.io/mint/paper/
  - Unified Model Bitcoin / Gold / Overall / Archived, plus the original four strategies under research.
  - Header links go to the forward test and the Time Machine.
- **BTC forward test:** https://jcurve-investments.github.io/mint/paper/forward/
- **Time Machine:** https://jcurve-investments.github.io/mint/timemachine/
  - Genuine development-period simulation, badge "Simulation result".
- **Repo:** GitHub organisation repo `JCurve-Investments/mint`.
  - `main` is the live system. Bot commits every 5 minutes.
  - `chal` holds all research, pushed.
- **Private report pages (claude.ai artifacts, owner-only):**
  - Intelligence V2 report: https://claude.ai/artifact/9n9F7A94xYaxbUzkqqbPEz

## 2. Live system (all paper, Kraken Futures public data, validation mode)
- **Workflow.** `.github/workflows/main.yml` runs every 5 minutes: MINT run, then `python -m paper.run`.
  - `paper/run.py` calls each side module in its own try/except: challengers, forecast_quality, gates, unified (UB/UG), unified_review, btc_forward.
  - The workflow environment has no numpy, so engine code is pure Python.
- **Original portfolios:**
  - A ride, B confirm, C fade, D adaptive: follow MINT forecasts; all negative.
  - G: buy-and-hold.
  - E01–E25 and F01–F25: random-entry controls.
- **Challengers (replay, frozen what-if trial):** C65, BE, C65BE, SAME.
  - Weekly result on 21 Dec: 1 of 50 events so far (SAME −$102, BE −$2.23, C65 and C65BE $0).
- **Unified Model:**
  - **UB (Bitcoin) and UG (gold):** $10,000 each, live since 20 Dec 05:03 UTC.
    - Pure-Python ridge on forecast features.
    - Intercept −0.18 means "no edge, don't trade".
    - On 21 Dec: 0 trades each, 1 unseen forecast each.
  - **U (combined):** archived 20 Dec at $9,814, 4 trades; history kept.
  - **Rule challengers R0–R5:** R2 is strictly experimental and never tradable.
- **BTC forward test** (merged 21 Dec 03:24 UTC, launched 2026-12-21T03:28:16Z, rules hash `35fb0e0b429748bb`):
  - **BC Carry:** long BTC spot, short PF_XBTUSD of the same size.
    - Wallets start 75% spot, 25% futures collateral.
    - Enters when 7-day funding is above 5%/yr; stays in while above 0.
    - Rebalances by 60-minute simulated transfers. Emergency cut when the margin ratio falls below 20%. Liquidation at 1% margin is a kill criterion.
    - Spot prices are labelled estimates.
  - **BM Momentum:** 1-month BTC momentum, long or flat, volatility-targeted at 40%.
  - **BV:** same sizing without the momentum filter (benchmark).
  - **Buy-and-hold line.**
  - **Verdicts:** BC after 26 weeks (return above T-bill, Sharpe above 1, drawdown better than −5%, no margin breach). BM after 52 weeks (bootstrap alpha CI above 0, Sharpe above BV).
  - **First daily decision:** 00:00 UTC on 22 Dec.
  - **Live signals on 20 Dec:** funding 2.9%/yr, so carry waits. Momentum −21%, so Momentum is flat.
  - **Code:** `paper/btc_forward.py`, rules in `paper/FORWARD_BTC_PREREG.md`, tests `paper/tests/test_btc_forward*.py` (23).
  - **Stress tests:** `research/forward/CARRY_STRESS.md`. There was no liquidation in any development-period worst case; only instant gaps of about +33% or more liquidate.
- **Tests:**
  - `python -m pytest paper/tests -q`: 123 pass.
  - MINT: `python test_supervisor.py` (27) and `python test_telegram.py` (28).
  - The tests ban order and credential words in `paper/*.py`, including "withdraw".
- **Reliability checks:** 45 checks, 0 FAIL on 21 Dec. Website accuracy display: 52.3% (strict 44%) vs always-up 55.4%, n = 277.

## 3. Scheduled tasks (fire into the ORIGINAL Claude Code session, not the Project)
- **MINT weekly evaluation:** Mondays 04:47 UTC (10:17 IST), id `trig_01Pm43XnX3ruLrvwnXNS4Azd`. Pre-registered decision rules:
  - (a) a challenger passes → propose a practice portfolio;
  - (b) ≥100 fresh forecasts beat always-down at p < 0.05 → resume directional research;
  - (c)/(e) 8 weeks (until 12 Feb) with neither → redesign the signal source.
  - It never changes rules. On 21 Dec the decision was "keep collecting".
- **One-shot check:** `trig_01BGY5UuZe7i2Pe5rPSneAZB` at 2026-12-22T00:20Z verifies the first BTC forward daily decision. Report only; change nothing.

## 4. Latest research conclusions (detail in Part E and `research/intel/`)
1. **Current MINT intelligence has no measurable skill.**
   - Audit of 319 live forecasts: 54.6% right at 24 h, against always-down 54.3% and random-time 53.0% (p = 0.29).
   - Brier skill −0.066, AUC 0.456.
   - Size equals volatility by construction.
   - The AI (Groq gpt-oss-120b) is forced to choose up or down and gets no context.
   - The library is 73% MINT's own recent events, which makes it a trend echo.
2. **News direction is not predictable at MINT's speed.** Six studies agree: Stages 1–5 plus Stage 6, where 16 pre-registered tests all have Holm p = 1.00, from minutes to 10 days.
3. **"Will it move" and "how big" are partly predictable.** Release days carry about 1.7× the expected variance for BTC, and high-impact news brings 1.64× movement in the first hour. "How much is left after detection" is about nothing.
4. **Richer context did not improve direction.** It gave a non-significant hint for magnitude (BTC +11%, p 0.15).
5. **Recommended: redesign to Intelligence V2.**
   - Event-risk and market-state intelligence.
   - The AI reads news into structured facts; statistical models forecast.
   - Abstention is built in.
   - Direction only from strategies with passed tests.
   - Profit expected from carry and trend, protected by V2 risk signals.
   - Roadmap: Phase 0 (fixes), 1 (build offline), 2 (Time Machine), 3 (forward paper), 4 (user decision).
6. **Time Machine (development 2020 to June 2025):**
   - BTC model +243% vs hold +1,407% (average exposure 0.48).
   - Gold model +29% vs hold +116%.
   - The learner does NOT beat its frozen twin (its gain came from higher exposure).
   - BTC 1-month momentum alpha +20.5%/yr [+2.6, +37.9]. BTC carry CAGR +4.8%, Sharpe 4.2, drawdown −1.2% (Binance funding proxy).
7. **Gold long-history study:** 0 of 13 pre-registered tests pass. MA 50/200 was the only one positive in both samples but failed the Sharpe gate.

## 5. Open decisions waiting for the user
1. **Phase 0 go-ahead.** A date bug in `research/timemachine/data/pit.py` is confirmed.
   - Yahoo `y_gold_fut*` and `y_dxy*` bars are dated one day early during US daylight-saving time (Sunday bars present, Fridays missing). That is a look-ahead leak.
   - Stage 6 corrected it locally with `dst_fix`.
   - Fixing pit.py and re-running `research/gold` and Time Machine gold changes the published Time Machine gold results, so it needs approval.
   - The leak could only flatter results, so "no gold strategy passes" stands.
2. **Network allowlist additions (all free):** Deribit (DVOL implied volatility), Binance/Bybit (funding and open-interest history), ALFRED (point-in-time macro), GPR index, World Gold Council. This is an environment change and needs the user's approval.
3. **Phase 1 of Intelligence V2:** build offline on `chal`. Needs approval.
4. **Later, also needing approval:** a news-filtered Momentum challenger, a PAXG carry forward portfolio, and website accuracy display changes.

## 6. Branches, commits and files (21 Dec)
- **`main`:** live. btc-forward merged as commits 5ae84a6b1 + 3829dc293.
- **`chal`:** research, all pushed.
  - 803371597: gold prereg.
  - 61f3f3644: gold study.
  - 804fc3ed4: intel audit, literature, data sources.
  - 4e59abdec: Stage 6.
  - 887fd4fe9: Intelligence V2 report + HANDOFF entry 23.
- **Research folders on `chal`:**
  - `research/stage1..5`, `whatif` (frozen), `gates`, `trade_audit`, `audit`, `unified`, `split`, `r2`, `profit`, `v2`;
  - `timemachine` (pit.py data store, sim.py, engine.py, study.py);
  - `gold` (study_gold.py, PREREG);
  - `forward` (stress_carry.py);
  - `intel` (AUDIT.md, LITERATURE.md, DATA_SOURCES.md, stage6/, INTELLIGENCE_V2.md);
  - `project` (this file).
- **Data hosts allowed:** futures.kraken.com, query1.finance.yahoo.com (browser User-Agent), fred.stlouisfed.org (no User-Agent), publicreporting.cftc.gov, api.gdeltproject.org (rate-limited; about 1 call per 5 s; blocks for hours if overused), api.elections.kalshi.com, gamma-api / clob.polymarket.com (price history returns 410), huggingface.co.
- **Not allowed:** api.kraken.com (spot), Binance, Deribit, Glassnode, Farside, WGC, GPR, CME, FMP, SEC.
- **Kraken spot index daily candles:** `https://futures.kraken.com/api/charts/v1/spot/PF_XBTUSD/1d?from=&to=`. Funding history returns about 1 year only.

## 7. Next tasks: thread briefs (one per thread; Claude Code session with `JCurve-Investments/mint` attached with push access)

Every thread:
- branches from `chal` (or a named new branch);
- never touches `main` without "Merge <branch>";
- ends by adding to `research/HANDOFF.md`.

**N0: Fix the point-in-time date bug (needs user go-ahead).**
- In `research/timemachine/data/pit.py`, date Yahoo futures and index bars by New York trading date. Port `dst_fix` from `research/intel/stage6/stage6.py`.
- Add a test: no weekend bars; daily-return correlation of gold with GLD ≥ 0.85.
- Re-run `research/gold` and the Time Machine gold replay. Report what changed.
- Updating the live Time Machine needs a separate merge approval.

**N1: Finish Stage 6 data.**
- When GDELT allows, run `research/intel/stage6/gdelt_fetch.py`, then `stage6.py`. This completes H6/H7 for gold and the remaining BTC queries.
- No code changes. Report against the pre-registration.

**N2: Intelligence V2 reader (Phase 1, needs approval).**
- Event-record schema: type, source tier, novelty, numbers, scheduled or surprise, Kalshi consensus surprise, price move since publication in σ.
- An AI "reader" prompt with no direction question.
- Hand-check 200 headlines. Gate: ≥ 90% correct on event type and novelty.
- Runs offline, beside MINT; never edits the original engine.

**N3: Risk forecaster per asset (Phase 1).**
- HAR / EWMA volatility baseline plus calendar, news-intensity and state terms (funding/basis for BTC; COT, real yields, dollar for gold).
- Each term is admitted only by walk-forward QLIKE gain with Holm correction.
- Calibrated probability of a move larger than X% in N hours. Development period only.

**N4: Time Machine test of V2 risk signals (Phase 2).**
- Apply V2 sizing to trend and carry: plain vs sized vs learning vs frozen twin, against exposure-matched benchmarks.
- Gate: Sharpe and drawdown better, with block-bootstrap CI above 0.
- The holdout is used once, only after Phase 2 is final.

**N5: News-filtered Momentum (pre-registered).**
- BTC 1-month momentum that stays out when a novel high-impact counter-event appears, vs plain momentum.
- Development period first, then forward paper (needs approval).

**N6: Gold research continues.**
- PAXG carry forward-only (funding history is about 1 year), regime models, after N0.
- No strategy is adopted without passing pre-registered gates.

**N7: Monitoring.**
- Weekly evaluation (already scheduled).
- BTC forward portfolios: no early verdicts. BC is judged at 26 weeks, BM at 52.

## 8. Merge procedure (main moves every 5 minutes)
```
for i in 1 2 3 4; do git fetch -q origin main && git rebase -q origin/main && git push -q origin HEAD:main; git fetch -q origin main && git merge-base --is-ancestor HEAD origin/main && { echo MERGED; break; }; sleep 5; done
```
Then verify the next scheduled run, the live URLs and that there are 0 errors. Commit trailers follow the current session's attribution guidance.

---

# PART C: Background context as of 20 Dec 2026 (Part B is newer and wins on any conflict)

## MINT — full project context (as of 20 Dec 2026, 13:30 UTC)

Upload this file to the MINT Project's knowledge. Every thread should read it first.
Companion files in the repo: `research/HANDOFF.md` (running log), `research/v2/MINT_V2_REVIEW.md`
(critical review + V2 proposal), stage reports in `research/stage1..5/REPORT.md`.

---

### 1. What MINT is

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

#### Live paper portfolios (all must be preserved)
| ID | What | Notes |
|---|---|---|
| A ride, B confirm, C fade, D adaptive | Original 4 strategies following MINT forecasts | all negative to date |
| G | Buy-and-hold benchmark | |
| E01–E25, F01–F25 | Random-entry / control benchmarks | |
| C65, BE, C65BE, SAME | Replay challengers (confidence ≥65%, breakeven stop, both, control) | frozen what-if trial |
| U (archived 20 Dec) | Unified Model, combined BTC+gold, $10k | ended −1.86% ($9,814), 4 trades; history kept |
| **UB** | Unified Model · Bitcoin, $10k | live since 2026-12-20 05:03 UTC |
| **UG** | Unified Model · Gold, $10k | live since 2026-12-20 05:03 UTC |

#### Unified Model (current "primary" live model)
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

#### Weekly scheduled task
"MINT weekly evaluation", Mondays 10:17 IST, id `trig_01Pm43XnX3ruLrvwnXNS4Azd`, fires into the ORIGINAL
Claude Code session (not the Project). Pre-registered rules: (a) a challenger passes → propose practice
portfolio; (b) ≥100 fresh forecasts beat always-down at p<0.05 → resume directional news research;
(c)/(e) 8 weeks with neither → redesign the signal source. It never changes rules itself.

---

### 2. How the user works (important for every thread)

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

### 3. Research history and evidence (what we learned)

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

#### Bottom line
Directional news trading is closed as a research line unless the weekly rule (b) triggers. News stays as a
**risk / volatility input**. The next system must be built on slower, documented market factors and tested on
years of history.

---

### 4. Data available (probed 20 Dec 2026)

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

### 5. MINT V2 plan (from the critical review; approved in principle by the user)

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

### 6. NEW: Historical market simulation ("time machine") — user's request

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

#### 6.1 Assessment (Claude, 20 Dec 2026)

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

#### 6.2 Learning methods compared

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

#### 6.3 Recommended architecture ("MINT Time Machine")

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

#### 6.4 Time split (proposal)

| Period | Use |
|---|---|
| 2019-01 → 2019-12 | Warm-up (features need history; frozen twin fitted here). Daily spot data (Yahoo BTC-USD, GC=F); Kraken perps did not exist yet, so costs use the Kraken fee model and funding is **estimated and flagged** |
| 2020-01 → 2025-06 | Development: simulation runs, method comparison, design choices. The user wants the replay to start in **2020** (COVID crash, 2020–21 bull, 2022 bear with LUNA/FTX, 2023–24 bull with ETF launch and halving, gold bull) |
| 2025-07 → 2026-12 | **Locked historical holdout** — opened once per final design (partly seen in Stages 1–5: caveat 5) |
| 2027-01 → | Forward paper trading = truly unseen final judge (≥3 months, ideally 6+) |

Longer daily history (BTC 2014+, gold 2000+) may be used for factor admission and robustness, never to tune on
the holdout.

#### 6.5 Compute and cost

Daily simulation, 2 assets, 5 years, monthly refits, ~50–200 registered configurations: seconds to minutes in
Python/numpy in a Claude Code container. Hourly execution detail: still minutes. No GPU. Data: free sources only
(Section 4). RL, if ever tried, would be the only expensive part — not recommended. Main cost is research time
and discipline, not compute.

#### 6.6 Limitations to state honestly in every report
- One historical path; few independent regimes.
- Partial point-in-time data (funding ~1 yr on Kraken, liquidations 30 days, on-chain flows revised).
- No historical LLM/news simulation (hindsight).
- Holdout partly seen in earlier research; forward paper is the real test.
- Simulated fills are approximations; PAXG liquidity is thin.

---

### 7. Integrated roadmap (V2 + Time Machine)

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

### 8. Repo map (key paths)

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

### 9. Thread briefs (one task per thread; paste the brief as the first message)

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

### 10. Time Machine replay viewer — user's requirements and design spec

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

### 11. Glossary (plain English)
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



---


---

# PART D: Critical review and first V2 proposal (20 Dec 2026; refined by Part E)

## MINT: critical review and V2 proposal (research only, 20 Dec 2026)

No code, configuration or portfolio was changed for this review. UB/UG, the archived combined portfolio, the four
original strategies, A–G/E/F benchmarks and the frozen what-if trial keep running as they are.

---

### 0. Verdict in one paragraph

MINT's problem is not its architecture, its weights or its exit rules. It is the **signal**. Across five research
stages, 300+ live forecasts and ~3 years of 1-minute Kraken data, **public news read at retail speed has shown no
reliable ability to predict direction**. Magnitude (that something will move) is predictable; direction is not.
Where a genuine news edge exists (economic surprises) it is priced within the first minute, faster than MINT can
act. On top of that, MINT trades on **intraday horizons where costs (0.18% round trip) are as large as the typical
move**, especially for gold. No combination of weights, gates or stops can turn a zero-edge input into a profitable
strategy; the Unified Model correctly concluded "intercept −0.18, don't trade" for exactly this reason.
**Recommendation: stop directional news research, demote news to a risk input, and rebuild each asset's engine on
documented, slower market factors (trend, carry/funding, volatility), tested on years of history first, with paper
trading used to confirm implementation rather than to discover the edge.**

---

### 1. Assessment

#### 1.1 What the evidence says (our own results)

| Finding | Source | Number |
|---|---|---|
| MINT direction accuracy ≈ "always predict down" | Forecast audit, 309 forecasts | 54% vs 53%, p = 0.60 |
| Stated probability is not calibrated (non-monotonic) | Forecast audit | alerted forecasts 48% |
| Hit rate decays as the market regime changed | Forecast audit | 74% → 55% → 43% by fortnight |
| No abnormal price movement around news overall | Stage 2, 370 events | ratio ≈ 1.0 |
| Opportunity gone by MINT's detection time | Stage 2 | 1.38× in the first hour after publication, 0.81× after detection |
| Speed-first: every direction source negative at every latency, incl. zero delay | Stage 3 | −18 to −21 bp per trade |
| Market-reaction rules: 0 of 144 survive train + validation | Stage 3 | sign flips |
| Genuine surprise (Kalshi consensus) is real but priced in ~1 minute | Stage 5 | −15 to −19 bp net even at 1-min entry |
| Market-state models do not beat climatology | Stage 1 | Brier skill BTC −0.005, gold +0.001 |
| Volatility targeting improves risk, not return | Stage 4 | gold BH Sharpe .97 vs .82, DD 23% vs 28% |
| Gold trend (TSMOM) + vol targeting helped out of sample | Stage 4 | Sharpe .54 vs .29 |
| Live: following MINT's BTC calls was +1.01% then −0.27% per trade; gold −0.11% | Profit analysis | gold gross move +0.07% vs 0.18% cost |
| Stop 5.07% vs target 2.98% needs 57–63% hit rate; actual 56–59% | Profit analysis | structurally negative |

#### 1.2 Root causes, ranked

1. **No directional information in the input (fundamental for this approach).** Public headlines are seen by
   everyone; for liquid assets they are priced in seconds to minutes. MINT sees them 5 minutes to 5 hours later
   (25% of detections > 4.9 h). This cannot be fixed by better prompts or better weights.
2. **Wrong horizon for the cost structure (solvable).** Following MINT on gold earned +0.07% gross per forecast
   against a 0.18% round-trip cost, and Stage 1 found intraday break-even needs a 62–72% hit rate at 6 h. BTC is better but still marginal. At daily/weekly
   horizons, the same cost is 5–20× smaller relative to the move.
3. **Statistical power (partly fundamental).** 307 forecasts in one month, one regime (BTC −27%, 88% of forecasts
   "down"). The positive BTC result in the first half was the bear market, not MINT. To confirm a Sharpe-1 strategy
   at t = 2 needs ≈ 4 years of daily returns; **8 weeks of paper trading cannot prove or disprove a realistic edge.**
   Paper trading must verify implementation; historical out-of-sample tests must provide the evidence.
4. **Exit geometry (solvable, but secondary).** Stops wider than targets require a hit rate we don't have. Fixing it
   (R2/R5) only re-distributes a zero edge.
5. **Self-referential learning (solved by design change).** The old library matched MINT's own past events,
   including pre-news moves, which reinforced the down-bias.
6. **Venue for gold (practical).** PAXG perp on Kraken is thin (92% of 1-minute bars flat). Fine for daily
   positions; poor for intraday.

#### 1.3 Challenging our assumptions

| Assumption | Verdict |
|---|---|
| "News is the core of MINT's edge" | **Not supported.** Keep news as a *risk* input (it predicts that volatility rises, not which way). |
| "A smarter combiner will find the edge" | **False.** Combiners amplify signal; with ≈0 signal they amplify noise. Adding 20 variables to the Unified ridge without testing each first would overfit. |
| "Live paper results will tell us within weeks" | **False** for realistic edges (see power). Use years of history; paper to check fills, costs, timing. |
| "Both assets must each beat buy-and-hold" | **Reframe.** Success = better risk-adjusted net return than an exposure-matched benchmark, out of sample, across regimes. In a bull market a good trend model can still lag buy-and-hold. |
| "Intraday is where opportunities are" | For a 5-minute GitHub Actions bot with taker costs, **no**. Daily is our natural horizon. |
| "More data sources = more intelligence" | Only if each adds incremental, out-of-sample value. Most proposed macro variables *explain* gold same-day; few *predict* it. |

#### 1.4 What a professional quant team would do differently

1. Start from **documented risk premia / anomalies** (trend, carry, volatility management) and a pre-registered
   hypothesis list, not from a narrative source.
2. Use **long histories** (BTC 2014+, gold 2000+) and **daily or slower horizons**, with costs, funding and
   slippage modelled from day one.
3. Test **one factor at a time for incremental value** over a baseline, with purged walk-forward validation,
   multiple-testing correction (deflated Sharpe, Holm) and an untouched final holdout used once.
4. **Combine weak signals simply** (z-score, equal-risk or heavily shrunk weights), then size by volatility.
5. Accept that single-asset signals typically deliver **Sharpe 0.3–1.0**; pros get higher Sharpe from **breadth**
   (many assets). With two assets, our realistic ceiling is modest, so drawdown control matters as much as return.
6. Treat **market-neutral carry** (spot vs perpetual funding) as a separate, low-risk return stream.
7. Separate **research, paper verification and live** by evidence gates. Never let individual outcomes change rules.

---

### 2. Candidate variables (none assumed useful until tested)

Legend: **Prior** = my honest expectation of incremental net value at a daily horizon (Low / Med / High).
"Allowed" = reachable from this environment today.

#### 2.1 Bitcoin

| Variable | Why it might predict | Research support | Data (history / live / cost) | Fits MINT? | How to test incremental value | Prior |
|---|---|---|---|---|---|---|
| **Momentum / trend** (1–12 week returns) | Slow information diffusion, flows chase returns | Strong: Liu & Tsyvinski (2021) crypto TS momentum; Moskowitz-Ooi-Pedersen (2012) general | Yahoo BTC-USD 2014+, Kraken candles; free, allowed, daily | Yes | Baseline factor itself; vs buy-and-hold & vol-targeted BH | **High** |
| **Volatility (for sizing)** | Vol clusters; scaling by vol raises Sharpe | Strong: Moreira & Muir (2017); our Stage 4 | Same as above | Yes | Sharpe/drawdown vs unscaled, same exposure | **High (risk), not alpha** |
| **Funding rate** (perp) | Crowded leverage → mean reversion; also a carry yield | Moderate: He et al. (2022) perpetuals; Christin et al. (2022) crypto carry | Kraken: hourly, **only ~1 year** via API (8,832 rows); live free, allowed. Longer history needs Binance/Bybit (not allowed) | Yes | (a) directional: extreme funding → next 1–7 d return, beyond momentum; (b) carry P&L net of costs | **Med** (carry), Low–Med (direction) |
| **Spot-futures basis** | Same as funding; cash-and-carry yield | Moderate (same papers) | Kraken perp vs spot index, free, allowed | Yes | Carry strategy net P&L; basis as directional factor | **Med** (carry) |
| **Open interest** | Rising OI + price = new leverage; OI flush = capitulation | Weak / mostly practitioner | Kraken daily since 2023-03 (1,385 pts), free, allowed | Yes | Interaction with momentum (OI change × return sign) | Low–Med |
| **Liquidations** | Forced selling cascades overshoot → short-term reversal | Weak, practitioner; effects are minutes–hours | Kraken hourly, **only ~30 days** retained; must be collected going forward; Coinglass (paid, ~$29+/mo) for cross-exchange history | Partly | Event study of large liquidation hours → next 1–24 h | Low |
| **Order-book imbalance** | Order-flow imbalance predicts next price ticks | Strong but **seconds horizon**: Cont, Kukanov & Stoikov (2014) | Kraken live, free; no history | **No** (5-min cadence, taker costs) | Not worth testing at our latency | **Very low** |
| **Exchange inflows/outflows** | Coins moving to exchanges → selling | Mostly vendor/blog research; mixed academic evidence | Coin Metrics community CSV on GitHub, daily 2011 → **stops 2026-05-23** (no live feed); live needs Glassnode/CryptoQuant (paid, ~$30–$800/mo) | History only | Historical test first; pay only if it passes | Low–Med |
| **On-chain activity** (active addresses, MVRV, tx count) | Network adoption ↔ value; MVRV extremes ↔ cycle tops/bottoms | Liu & Tsyvinski (2021): network factors relate to returns at weekly+ horizons; MVRV mostly cycle-scale | Coin Metrics CSV (same limits) | History only; weekly/monthly use | Weekly-horizon regression beyond momentum | Low–Med (slow, few independent cycles) |
| **ETF flows** (IBIT etc.) | Institutional demand | Flows tend to *follow* returns (performance chasing) | Yahoo IBIT volume 2024+ (proxy); true flows from issuer sites/Farside (scraping, no API) | Weak | Do flows lead returns after controlling for past returns? Only 2 years of data | Low |
| **Macro** (dollar, rates, equities, VIX) | BTC trades as a risk asset | BTC–Nasdaq correlation documented; predictive evidence weak | Yahoo DX-Y.NYB, ^TNX, SPY, ^VIX daily; free, allowed | Yes | Risk-off regime filter (VIX/equity trend) vs baseline | Low–Med (as regime filter) |

#### 2.2 Gold

| Variable | Why it might predict | Research support | Data (history / live / cost) | Fits MINT? | How to test | Prior |
|---|---|---|---|---|---|---|
| **Momentum / trend** | Trend-following works across commodities | Strong: Moskowitz-Ooi-Pedersen (2012); our Stage 4 (Sharpe .54 vs .29) | Yahoo GC=F 2000+, GLD 2004+; free, allowed | Yes | Baseline factor | **High** |
| **Volatility (sizing)** | Same as BTC | Strong; Stage 4 | Same | Yes | Same | **High (risk)** |
| **US dollar (DXY)** | Gold priced in USD | Strong *contemporaneous* link, weak *predictive* | Yahoo DX-Y.NYB daily, allowed | Yes | Does dollar momentum lead gold beyond gold's own trend? | Low–Med |
| **Real yields** (10y TIPS) | Opportunity cost of holding gold | Erb & Harvey (2013); **relationship broke in 2022–24** with central-bank buying | FRED DFII10 daily, free, allowed; Yahoo TIP ETF as proxy (allowed) | Yes | Change in real yield → next 1–4 week gold return; regime stability check | Med (unstable) |
| **Nominal yields** | Same as above | Weaker than real yields | Yahoo ^TNX, ^IRX, allowed | Yes | Same | Low |
| **Inflation expectations** (breakevens) | Gold as inflation hedge | Weak at short horizons (Erb & Harvey) | FRED T10YIE (allowed); Yahoo RINF proxy | Yes | Same framework | Low |
| **Central-bank purchases** | Structural demand since 2022 | Real driver of the recent bull market, but **quarterly** and lagged | World Gold Council (free summaries, quarterly) | Only as a regime tag | Cannot be tested at daily horizon (too few observations) | Low (for timing) |
| **ETF flows** (GLD/IAU holdings) | Investor demand | Flows mostly follow price | Yahoo volume; holdings from SPDR site (no API) | Weak | Same as BTC ETF test | Low |
| **Futures positioning (CFTC COT)** | Extreme speculator positioning → reversal | Mixed: hedging-pressure literature (de Roon et al. 2000) modest; weekly, 3-day lag | CFTC public API free, weekly since 1986, allowed | Yes (weekly) | Extreme net-spec percentile → next 1–4 week return, beyond trend | Low–Med |
| **Geopolitical risk** | Safe-haven demand | Caldara & Iacoviello (2022) GPR index; effects mostly contemporaneous | GPR index (free monthly/daily CSV, host not allowed); GDELT (allowed, rate-limited); MINT's own news | Yes, via MINT | As **volatility/risk** input, not direction | Low (direction), Med (risk) |
| **Economic surprises** | New information on rates | **Our Stage 5: real but priced within 1 minute** | Kalshi (allowed) | No | Already rejected for direction | **Very low** |
| **Carry (PAXG perp funding)** | Shorts pay longs or vice versa | Same as BTC carry | Kraken: **≈ +9.4% annualised average over the last year** (vs BTC ≈ +3.6%) | Yes | Cash-and-carry backtest net of costs and basis risk | **Med** (worth checking first) |

#### 2.3 How each variable's incremental contribution will be measured

For every variable, before it can enter V2:
1. **Hypothesis written down first**: sign, horizon (1 d / 1 w / 4 w), transformation. No searching over variants
   beyond a small, pre-registered set (≤ 3 variants per variable).
2. **Baseline** = the asset's trend + vol-targeting model (or buy-and-hold for carry).
3. **Test** = net Sharpe and drawdown of baseline + variable vs baseline alone, chronological walk-forward
   (train → validation → untouched test), costs and funding included, purge gap equal to the horizon.
4. **Corrections** for the number of variables tested (deflated Sharpe ratio, Holm adjustment).
5. **Stability**: same sign in each regime (bull / bear / sideways / high-vol) and in both time halves.
6. **Placebo**: shuffled or time-shifted variable must fail.

---

### 3. Methodology comparison

| Approach | Strengths | Weaknesses for us | Verdict |
|---|---|---|---|
| **Trend / time-series momentum** | Decades of evidence across assets; few parameters; daily horizon; low turnover | Whipsaws in sideways markets; lags at turning points | **Core of V2** |
| **Volatility targeting** | Proven drawdown reduction; our Stage 4 confirmed | Not a source of return | **Core sizing layer** |
| **Carry / market-neutral (spot vs perp)** | Documented in crypto; independent of direction; works in bear markets | Yields compress (BTC ≈ 3.6%/yr recently); funding can flip; needs two legs; exchange risk in real life | **Separate sleeve, test first (cheap)** |
| **Mean reversion** | Works at very short horizons and in ranges | Short-horizon = cost-dominated; conflicts with trend | Only as a filter (e.g. extreme funding) |
| **Multi-factor weighted model** | Combines weak, independent signals | Overfits if factors are not pre-screened | **Yes, after factor admission**, with shrunk/equal weights |
| **Statistical forecasting** (ARIMA/GARCH) | Good for *volatility* | Poor for direction of liquid assets | Use GARCH-type vol for sizing only |
| **Machine learning** (GBM, neural nets) | Captures non-linearity, interactions | Two assets, ~3,000–6,000 daily observations, low signal-to-noise → overfitting; hard to audit | **Not now.** Revisit only if ≥ 3 admitted factors and a clear interaction hypothesis |
| **Regime detection** (Markov switching, vol/trend states) | Useful for risk and for switching trend vs carry | Regimes are identified late; many parameters | As a **conditioning variable**, tested like any factor |
| **News + quant** | News predicts *volatility* (Stage 3) | Direction not predictable at our speed | **News as risk input**: smaller size or no new entries around major events |
| **Longer horizons** (daily–weekly) | Costs become small; matches our infrastructure (5-min Actions) | Fewer trades → slower evidence | **Yes** |
| **Dynamic adaptation** | Responds to regime change | Main source of overfitting if driven by recent outcomes | Only **scheduled** re-estimation with champion/challenger gates |

---

### 4. MINT V2 design (per asset, independent)

```
 Data layer (point-in-time)          Factor library               Decision engine (per asset)
 ─────────────────────────          ──────────────               ───────────────────────────
 Kraken candles, funding, OI  ──►   trend (fixed lookbacks)  ─┐
 Yahoo macro (DXY, yields, VIX)     carry / funding           ├─► combined forecast (z-score,
 CFTC COT, FRED (if allowed)        [each admitted only after │    equal-risk or shrunk weights)
 Coin Metrics history               passing section 2.3]     ─┘           │
 MINT news ──► event-risk score ───────────────────────────────────►  risk overlay
                                                                          │
                       expected net = forecast × calibrated payoff − costs − funding
                       uncertainty  = bootstrap / walk-forward error band
                       trade only if lower bound of expected net > 0, else ABSTAIN
                                                                          │
                       size = vol target ÷ forecast vol × conviction (capped, fractional)
                       entry = once daily at a fixed time; no new entries 30 min before scheduled releases
                       exit  = next rebalance signal; catastrophic stop at k × σ; no tight target/stop pairs
                       no-trade band (hysteresis) to cut turnover
```

**Learning without overfitting**
- Re-estimate on a fixed schedule (monthly), expanding window, never after individual trades.
- Every change is a **challenger** run in shadow; promoted only if it beats the champion on unseen data with a
  pre-registered test, and only with your approval (same rule as the Unified Model today).
- Every decision is logged with its inputs, expected net, uncertainty and result, so decision quality is judged
  separately from outcomes (good decision ≠ profitable trade).

**What is reused**: the paper engine, Kraken data access, the Unified Model's cost-aware abstain logic,
bootstrap uncertainty, champion/challenger and approval gates, dashboards. **What changes**: the inputs (market
factors instead of news direction), the horizon (daily instead of hours), and exits (signal-driven instead of
target/stop).

**Separate carry sleeve** (BTC and PAXG): long spot index exposure + short perpetual, sized to a fixed notional,
collecting funding; exit when expected funding over the holding period < costs. Market-neutral, tracked as its own
portfolio.

---

### 5. Evaluation protocol

| Item | Rule |
|---|---|
| Data split | Train ≤ 2022, validation 2023–mid 2025, **untouched test mid 2025 → now, used once**. BTC 2014+, gold 2000+ (daily). |
| Walk-forward | Expanding window, monthly refits, purge gap = holding horizon, no future data (COT lagged to release date, FRED to publication date). |
| Costs | Kraken taker fee + 3 bps slippage per side (≈ 0.18% round trip as now), funding on perps, stress test at 2×. |
| Metrics | Net CAGR, Sharpe, Sortino, max drawdown, Calmar, expected net per trade, turnover, cost share, hit rate × payoff. |
| Benchmarks | Buy-and-hold; vol-targeted buy-and-hold (exposure matched); simple 50/200 MA; TSMOM (1/3/12 month, fixed a priori); cash. |
| Regimes | Bull / bear / sideways (by 6-month trend) and high/low volatility; results reported for each. |
| Overfitting control | Pre-registered parameter grid (small), deflated Sharpe, Holm correction, probability of backtest overfitting, placebo (shuffled signals). |
| Pass criterion | Test-period net Sharpe above the exposure-matched benchmark with bootstrap 90% CI lower bound > 0 for the difference, max drawdown not worse, consistent sign in ≥ 3 of 4 regimes. |
| Paper phase | ≥ 3 months live paper; pass if results sit within the backtest's expected range (tracking check), fills/costs match assumptions, no operational failures. Not used to "prove" alpha. |

---

### 6. Roadmap

| # | Stage | Work | Time / difficulty | Cost | Gate to proceed |
|---|---|---|---|---|---|
| 0 | **Stop & preserve** | Stop directional news research, R-rule expansion and exit-geometry tuning. Keep UB/UG, benchmarks and the trial running untouched as controls. | done in a day | $0 | your approval |
| 1 | **Data foundation** | Daily point-in-time dataset: Kraken candles/funding/OI, Yahoo macro, Coin Metrics history; FRED + CFTC (now allowed). Start *collecting* Kraken liquidations/OI hourly going forward (no history exists). | 3–5 days, easy | $0 | data checks pass (gaps, timestamps, lag rules) |
| 2 | **Benchmark suite** | Buy-and-hold, vol-targeted BH, MA, TSMOM for both assets, full protocol. This is the bar every factor must beat. | 3–5 days, easy | $0 | reproducible numbers; Stage 4 results replicated |
| 3a | **Carry sleeve test** | BTC and PAXG cash-and-carry backtest on Kraken funding (1 year available) + regime notes. | 2–3 days, easy | $0 | net annualised > 0 with CI > 0 after costs, drawdown small |
| 3b | **Factor admission** | Pre-registered list (≈ 10–12 variables from section 2, High/Med priors first), each tested for incremental value. | 2–3 weeks, medium | $0 | ≥ 1 factor per asset passes 2.3 incl. corrections; otherwise V2 = trend + vol only |
| 4 | **V2 build (shadow)** | Per-asset engine of section 4 using only admitted factors; untouched test run **once**. | 1–2 weeks, medium | $0 | passes section 5 criterion on the untouched test |
| 5 | **Paper verification** | V2 BTC + V2 Gold (+ carry sleeve) as new $10k paper portfolios next to UB/UG. | ≥ 3 months | $0 | tracking within backtest range; no operational issues |
| 6 | **Paid data (optional)** | Only if a free historical version of a variable passed 3b and needs a live feed (e.g. exchange flows → Glassnode/CryptoQuant ~$30–$800/mo; liquidations → Coinglass ~$29+/mo). | — | **needs your approval** | variable passed 3b on history |
| — | Official mode / real money | Not part of this roadmap. | — | — | your separate approval |

**What to stop now**: news-direction models, LLM prompt tuning for direction, intraday target/stop rules (R1–R5
expansions), seconds-level surprise trading, order-book signals, adding more variables to the Unified ridge
without admission tests, and major dashboard work until V2 has something worth showing.

**Data worth acquiring (all free first)**: Kraken funding/OI/candles (have), Yahoo macro (have), Coin Metrics
community history (have), FRED (real yields, breakevens) and CFTC COT (now allowed). **Not worth paying for
yet**: on-chain flow feeds, ETF flow APIs, liquidation aggregators, economic-surprise indices.

**Honest expectations**: the most likely good outcome is a trend + volatility-targeting engine with net Sharpe
≈ 0.5–1.0 for BTC and ≈ 0.4–0.7 for gold, whose main value is smaller drawdowns, plus a modest carry sleeve
(recently ≈ 3–9% a year before costs). That is realistic, sustainable and testable. A system that makes large
returns from reading news is **not** supported by anything we have measured. If stages 2–4 show no factor beats the
benchmarks, the honest conclusion is to run the vol-targeted benchmark itself as the model.

#### Key references
Moskowitz, Ooi & Pedersen (2012) *Time series momentum*; Liu & Tsyvinski (2021) *Risks and returns of
cryptocurrency*; Liu, Tsyvinski & Wu (2022) *Common risk factors in cryptocurrency*; Moreira & Muir (2017)
*Volatility-managed portfolios*; Christin, Routledge, Soska & Zetlin-Jones (2022) *The crypto carry trade*;
He, Manela, Ross & von Wachter (2022) *Fundamentals of perpetual futures*; Erb & Harvey (2013) *The golden dilemma*;
Caldara & Iacoviello (2022) *Measuring geopolitical risk*; de Roon, Nijman & Veld (2000) *Hedging pressure effects
in futures markets*; Cont, Kukanov & Stoikov (2014) *The price impact of order book events*; Bailey & López de Prado
(2014) *The deflated Sharpe ratio*; López de Prado (2018) *Advances in financial machine learning*.

#### Data probe (20 Dec 2026, this environment)
Kraken BTC funding history 8,832 hourly rows from 2025-12-17 (≈ +3.6%/yr average, positive 67% of hours); PAXG
funding ≈ +9.4%/yr; Kraken OI daily from 2023-03-07; liquidations/aggressor/long-short only last 30 days; Coin Metrics
GitHub CSV daily 2009/2011 → 2026-05-23 (exchange flows, active addresses, MVRV; no live updates); Yahoo daily for
BTC-USD 2014+, GC=F 2000+, GLD, TIP, DXY, ^TNX, ^IRX, ^VIX, SPY, IBIT, GBTC, RINF; FRED and CFTC were blocked at first;
both hosts allowed by you on 20 Dec and confirmed reachable (DFII10 to 2026-12-17); GDELT rate-limited.



---


---

# PART E: Intelligence V2 final report (21 Dec 2026, research/intel/INTELLIGENCE_V2.md)

# MINT Intelligence V2: final research report and proposed architecture

Prepared 21 Dec 2026. Research only. Nothing in the live system, the frozen trial, the forecasting engine or any portfolio was changed.
Sources:
- `research/intel/AUDIT.md`: 319 live forecasts, read line by line.
- `research/intel/LITERATURE.md`: verified academic evidence.
- `research/intel/DATA_SOURCES.md`: free and paid data, tested for reachability.
- `research/intel/stage6/`: pre-registered slow-reaction event study, 2017 to June 2025.
- Stages 1–5, the Time Machine study and the gold study (`research/HANDOFF.md`).

---

## 1. Bottom line

1. **MINT's current intelligence shows no measurable skill.**
   - At 24 h it is right 54.6% of the time. Always saying "down" scores 54.3%, and the same calls made at random times score 53.0% (p = 0.29).
   - Its probabilities are slightly worse than useless: Brier skill −0.066, AUC 0.456.
   - Its "size" and "timing" outputs are volatility restated (the formula forces size ≈ 1σ).
   - The cause is the design, not bad luck. The AI is forced to pick up or down. It gets no expectations, prices or market state. Its "memory" is 73% MINT's own headlines from the previous two weeks, so it echoes the recent trend.
2. **Across six independent studies, direction after news is not predictable at MINT's speed, from minutes to 10 days.** This has now been tested with:
   - genuine consensus surprises (Stage 5);
   - market-implied surprises (Stage 3);
   - reaction continuation (Stage 3);
   - slow drift, surprise × positioning, pre-event run-ups, news attention and tone (Stage 6, 16 pre-registered tests, all Holm p = 1.00);
   - context-aware historical matching (Stage 6 H8).

   All failed out of sample after costs. This matches the published evidence.
3. **What is predictable is *whether* and *how much* markets will move, not *which way*.**
   - Scheduled releases and big news reliably come with larger moves (1.5–2.2× at 08:30 ET; 1.64× in the first hour after high-impact news; BTC release days carry about 1.7× the variance a volatility model expects).
   - Volatility in general is very forecastable.
4. **Recommendation: redesign, not refinement.**
   - V2 should stop forcing directional calls on news and become an *event-risk and market-state intelligence*: it predicts when and how much, explains why, and knows when to stay out.
   - The AI's job changes from "predict the price" to "read the news into structured facts", which a statistical model then scores.
   - Direction is attempted only where a pre-registered test earns it (Momentum with a news filter is the one candidate worth testing).
   - Profit comes from *using* that intelligence to size, time and protect strategies that have their own edge (carry, trend), not from headlines alone.

This is not the answer you hoped for. "Make MINT predict event direction better" is, on all the evidence, the wrong target for a system that sees news minutes to hours late. Section 8 explains why I think the redefined target is still a real competitive advantage, and how we would know if I'm wrong.

---

## 2. The four questions: what can be predicted

| Question | Evidence | Predictable? | Can it make money? |
|---|---|---|---|
| **1. Will this event move the market?** | Audit: AI "high impact" news = 1.64× normal movement in the first hour after publication. Stage 3: 08:30 ET release minutes 1.5–2.2× larger. Stage 6 H5: BTC release days about 1.7× the variance a HAR volatility model forecasts. Literature: volatility is highly forecastable. | **Yes, partly.** The AI recognises important news. A calendar knows when the big days are. But the release-day term did *not* beat a good volatility model out of sample (p 0.28), so the extra value over a price-only model is still unproven. | **Indirectly.** Sizing, stops and "don't open a trade 30 minutes before CPI" (Stage 4: zero cost). Not a strategy by itself. |
| **2. Which direction?** | Audit p = 0.29. Stage 2: no direction source beats always-down. Stage 3: every source is negative at every latency, including zero delay. Stage 5: genuine surprise explains the *first minute* (corr up to −0.78), then nothing is left. Stage 6: 0 of 16 tests pass at 1–10 days. Literature: direction after public detection is near-unforecastable. | **No**, at MINT's speed and horizons, for both assets. | **No** on its own. The one open lead is *filtering* an existing trend strategy (news-filtered Momentum), which is a different test. |
| **3. How big, and for how long?** | MINT's size = 1σ by construction; its window does not predict the peak (Spearman −0.004). Stage 6 H8: context matching improved BTC magnitude error by 11% (p 0.15, not significant). Literature: magnitude and volatility are predictable from calendar, leverage and news intensity. | **Magnitude: plausibly, with a proper volatility model. Duration: no evidence.** | **Indirectly**, as in question 1. Stop distances and position size scaled to the expected move. |
| **4. How much is left after MINT detects it?** | Median detection delay 0.67 h (p90 12 h). High-impact news: 1.64× in the first hour after publication, then **0.90×** after detection. Stage 2: 13% of the 24 h move is done at detection, and movement afterwards is 0.81× normal. Stage 5: surprise is priced within ~1 minute; even 1-minute entry loses after costs. | **We can predict it: close to nothing in direction after costs.** | **No.** Speed would need seconds and co-located execution. That is not realistic or affordable for MINT. |

**What this means for the design:** questions 1 and 3 are where intelligence can add value. Questions 2 and 4 are where MINT currently spends all its effort, and that is why it shows no skill.

---

## 3. Does richer context beat headline-only analysis?

**Short answer: not yet shown. In every test so far, context did not improve direction, and the data was too limited to rule out a small benefit.**

| Test | Context added | Result |
|---|---|---|
| Audit: MINT's market "lenses" (volume, buy/sell flow, COT) | Live context nudging the probability | When lenses agreed, forecasts were right **48%** of the time, slightly worse than without. The lens is effectively a 24 h momentum vote (it matches the prior 24 h move 79% of the time). |
| Stage 2: combined market + news model | Market state plus news features | Brier skill +0.024 (n 103, not significant). |
| Stage 6 H2: surprise × positioning (funding for BTC, COT for gold) | Expectations + crowding | BTC −0.3%, gold −1.9% vs the surprise-only model. |
| Stage 6 H8: context k-nearest-neighbour matching vs headline-category averages | Trend, volatility, positioning and surprise at the time of each past event | Direction: BTC −4%, gold −13% (worse). Magnitude: BTC **+11%** (p 0.15), gold −2%. |

**Honest reading.**
- Context does not rescue direction. Direction itself is not predictable, so no amount of context can fix it.
- The only hint of value is for **magnitude**, and that is the right place to look.
- Samples were small: 43–80 test events per asset. The test can rule out a large effect, not a small one.
- The context available for free history is thin. There is no options-implied volatility (Deribit is blocked), only one year of Kraken funding, and gold positioning is weekly.

So context is still in V2. Its job is to set **risk and sensitivity**, and it must earn its place by beating a price-only volatility model.

---

## 4. Current intelligence vs Intelligence V2

| Component | Current MINT | Evidence | V2 | Decision |
|---|---|---|---|---|
| News collection | Google News RSS on 22 sites; BTC queries are negative by construction ("ban", "hack", "collapse") | Structural down bias; Bitcoin "up" called 15 of 137 times | Balanced queries (adoption, approvals, flows as well as risks); GDELT volume as an attention measure | **Redesign** |
| Timestamps | RSS publication time (unverifiable) + MINT run time | Library outcomes are measured from publication, so they include moves MINT could never trade | Record publication, first-seen and "price move since publication" in σ units; score only from detection | **Redesign** |
| Relevance / classification | Headline keyword rules | 31% of forecasts are price-move reports, 13% are opinion; at least 6 of the 20 most confident calls were semantic misreads | AI reads the article into a structured record: event type, primary vs second-hand source, novelty, numbers, scheduled vs surprise. Price reports and opinion are dropped. | **Redesign** (AI kept, job changes) |
| Novelty / duplicates | Headline-word similarity 0.5 | 49% repeat a theme from the past week | Novelty score against the last 7–30 days; repeats can't create new signals | **Redesign** |
| Source reliability | One approved source is enough; social counts as proof | 59 of 205 alerts were social-only, against stated policy | Source weight by type (primary > wire > aggregator > social); social can only start a watch | **Redesign** |
| Historical event library | Shared headline words; 73% MINT's own recent events; starter set chosen with hindsight | It is a disguised recent-trend signal | Event-study table: event type × surprise × market state → distribution of *absolute* moves and volatility, measured from detection, point-in-time | **Remove the current library; replace** |
| Rules (headline → up/down) | Regex per factor, with "down" defaults | 49.4% accurate | None | **Remove** |
| AI prediction | Groq gpt-oss-120b, forced "You MUST choose up or down"; no prices, time or context | Sets the direction in 311 of 315 forecasts; no skill; fluent but circular explanations | AI **extracts and explains**. It does not predict price. Explanations quote the measured statistics. | **Redesign** |
| Direction output | Always up or down | p = 0.29 vs drift | "No directional view" by default. Direction only from a pre-registered model that has passed its test (none yet). | **Remove forced direction** |
| Magnitude / window | IQR of similar moves, window = f(σ) | ≈1σ by construction; window no better than chance | Volatility model (HAR / EWMA) + event-day and news-intensity terms, admitted only if they beat it out of sample | **Redesign** |
| Probability | Agreement among votes, clipped 0.2–0.9 | AUC 0.456; 70%+ calls right 58% | Calibrated probabilities of a move larger than X% in N hours (isotonic / Platt on the training window), with reliability shown publicly | **Redesign** |
| Market context | Lenses nudge probability; 24 h momentum in disguise | No value | Explicit state model: trend, volatility regime, funding/basis, COT, real yields, dollar, scheduled calendar. It drives *risk*, not direction. | **Redesign** |
| Abstention | None | Confident calls with no skill are the main damage | Built in: no view when the event is stale, already priced, a duplicate, or when the expected remaining move is below cost | **New** |
| Learning / feedback | Appends price moves to the library; never checks whether MINT was right | Self-reinforcing trend bias; 38 verdicts lost | Error-based learning on a fixed, versioned dataset. Changes proposed, tested out of sample, adopted only by rule (the Time Machine already does this). | **Redesign** |
| Evaluation / website accuracy | Re-judged on a rolling 30-day price file; compared with nothing | Flattering; the sample silently shrinks | Frozen verdicts at forecast time, shown against always-down, always-up and drift benchmarks | **Redesign** (display change needs your approval) |
| Alerts | "Strong" factors B1, B2, G1, G2 | BTC alerts structurally bearish | Alert = "risk event": expected volatility jump, with what it means for open positions | **Redesign** |
| What to keep as is | The detection pipeline's plumbing (scouts, scheduler, Supervisor, GitHub workflow), the AI provider integration, the paper engine, the Time Machine and point-in-time data store, the forward portfolios | Reliable; 0 failures in reliability checks | Reused by V2 | **Retain** |

---

## 5. Proposed Intelligence V2 architecture

```
News, calendar, social          Market data (Kraken, Yahoo, FRED, CFTC, Kalshi)
        |                                     |
 [1] Reader (AI)                      [3] Market-state model
  - event type, source tier,           - trend, volatility regime
    novelty, numbers, scheduled?       - funding / basis (BTC), COT, real yields, dollar (gold)
  - surprise vs consensus (Kalshi)     - calendar: next release, time to it
  - "already moved?" (σ since pub)             |
        |                                      |
        +---------------> [2] Event record <---+
                               |
                  [4] Risk forecaster (statistical)
                   - P(|move| > X% in N h), expected range
                   - volatility model + admitted event / news terms
                               |
                  [5] Decision layer
                   - abstain unless the remaining expected move is
                     worth the cost
                   - risk signals to strategies: size down, widen or
                     tighten stops, no new entries before releases
                   - direction ONLY from strategies with a passed test
                     (carry, trend, future news-filtered momentum)
                               |
                  [6] Explanation (AI): plain-English reason,
                      quoting the numbers from steps 2–4
```

Principles:
1. **The AI measures; statistics forecast.** The LLM turns text into numbers and words; a transparent model turns numbers into probabilities. This avoids the LLM memorisation problem, where back-tests inside its training window are invalid, and makes every component testable on history.
2. **Separate models for Bitcoin and gold.** They share the architecture, not the parameters. Gold state: real yields, dollar, COT, central-bank buying (slow and revised; first-release only), geopolitical risk. Bitcoin state: funding, basis, open interest, ETF flows (lagged at least one day), equity risk, regulation.
3. **Abstention is a feature.** "No clear effect expected" is a valid, scored output.
4. **Everything is point-in-time.** Each input carries the time it became known; the Time Machine store enforces it.
5. **Nothing is adopted without out-of-sample proof.** The same pre-registered gates as the paper experiments.

---

## 6. Ranked improvements

Ranked by demonstrated predictive value first, then contribution to profitability, cost and difficulty. Costs assume free data only. Nothing here buys data.

| Rank | Improvement | Demonstrated value | Profit contribution | Cost / difficulty | Test |
|---|---|---|---|---|---|
| 1 | **Stop forced direction; add abstention** | Strong (negative evidence): removes a confirmed zero-skill output | Avoids losses from confident wrong calls | Low / low | Forward: abstaining V2 vs current on fresh forecasts, scored against drift benchmarks |
| 2 | **Honest evaluation: frozen verdicts and benchmarks on the website** | Strong: current display flatters (59.1% vs always-down 59.4%) | None directly; stops us fooling ourselves | Low / low | Display change, needs your approval |
| 3 | **Volatility / event-risk forecaster** (HAR + calendar + news intensity) | Medium: release-day variance 1.7× is real; the added term not yet significant | Medium: better sizing and stops for carry and trend; no-entry windows (zero cost) | Low / medium | Walk-forward QLIKE vs HAR; then sizing in the Time Machine vs constant size |
| 4 | **AI as reader: structured event records, novelty, source tier, price-report filter** | Medium: fixes 31% non-events, 49% repeats, misreads (all measured) | Indirect: cleaner inputs for 3 and 6 | Medium (LLM cost about the same as now) / medium | Labelling accuracy on a hand-checked sample; then does the clean record improve rank 3? |
| 5 | **Market-state model per asset** (trend, vol regime, funding/basis, COT, real yields, dollar) | Medium for risk, none for direction (Stage 1, 6) | Medium via 3; regime filters already helped gold trend (Stage 4) | Low / medium | Walk-forward, exposure-matched |
| 6 | **News-filtered Momentum** (stay in a trend unless a novel, high-impact counter-event appears) | Untested; literature support only for under-attended assets | Potentially high if it works | Low / low | Pre-registered: filtered vs plain BTC 1m momentum, Time Machine dev, then forward paper |
| 7 | **Replace the event library with a surprise × state event-study table** | Weak so far (H8 magnitude +11%, not significant) | Low to medium | Medium / medium | Larger event calendar (Kalshi 2021+; more GDELT queries), same H8 test |
| 8 | **Expectation data (Kalshi consensus) in live records** | Strong as a measure (corr −0.78 with the first move); no tradable direction | Low directly; feeds 3, 4 and 7 | Low / low (already allowed) | Already validated in Stage 5 |
| 9 | **Faster detection** (direct primary feeds, more frequent polling) | Speed matters, but even 1-minute entry lost (Stage 5) | Low at achievable speeds | Medium / medium | Measure delay reduction; no direction test expected to pass |
| 10 | **Paid data** (options-implied volatility history, on-chain, consensus feeds) | Unknown | Unknown | $29–999/month; needs your approval | Only after free-data versions of 3 and 5 show value |

---

## 7. Roadmap

Every step is paper-only and runs alongside the existing system. Each phase ends with a gate; failing a gate means stop or redesign, not "tune until it passes".

**Phase 0: housekeeping (about 1 day).**
- Fix the point-in-time store date bug (section 9) and re-run the gold study and Time Machine gold. Needs your go-ahead, because it changes published Time Machine gold results.
- Finish the GDELT downloads when the rate limit clears, and run the two untested Stage 6 gold tests. No code changes are needed.

**Phase 1: build V2 offline (1–2 weeks).**
1. Event-record schema and the AI "reader" prompt (no direction question). Hand-check 200 headlines for labelling accuracy (target ≥ 90% on event type and novelty).
2. Risk forecaster per asset: HAR baseline + calendar + news intensity + state terms, each admitted only by walk-forward QLIKE improvement with Holm correction.
3. Abstention rule pre-registered: abstain when the expected remaining move is below the 0.18% round-trip cost × 2.
4. Explanation generator that quotes the measured numbers.

**Phase 2: historical training in the Time Machine (1–2 weeks, development period 2020 to June 2025 only).**
- Point-in-time replay of V2 risk signals applied to the existing trend and carry rules. Compare four versions:
  - plain strategy;
  - strategy + V2 risk sizing;
  - V2 with learning;
  - V2 frozen twin.
- Gate: risk-adjusted return (Sharpe, drawdown) better than the exposure-matched benchmark, with a block-bootstrap CI excluding zero. The learning version must beat its frozen twin.
- Limitation: we cannot replay the LLM reader on history without memorisation risk. History uses rule-based and GDELT features; the LLM's value is tested **forward only**.
- **Holdout (July 2025 onward) stays locked** until Phase 2 is finished, then is used once.

**Phase 3: forward paper testing (8–12 weeks minimum).**
- V2 runs alongside the current intelligence on the same live news. Both are scored on frozen verdicts against drift benchmarks. V2's risk scores are scored with QLIKE and calibration.
- Adds a V2-sized version of the BTC forward portfolios as a separate portfolio. The originals stay untouched.
- Gates set in advance: calibration slope 0.8–1.2; risk forecasts beat HAR on fresh data; sized portfolio's drawdown smaller at equal or better return.

**Phase 4: decision (your approval).** Adopt V2 as MINT's public intelligence only if Phase 3 passes. Otherwise keep it as research and report why.

Already running and unaffected: the frozen trial, challengers, Unified BTC/gold, the BTC forward Carry and Momentum portfolios, and the weekly evaluation (decision deadline 12 Feb).

---

## 8. Challenging assumptions: yours and mine

1. **"Better intelligence about events will produce profitable direction calls."** Six studies and the literature say no, at MINT's speed. The edge in news direction belongs to whoever reads it in milliseconds. *Intelligence* can still be MINT's advantage: knowing which moments are dangerous, how big the swing will be, and when nothing new has happened. That is what institutions pay risk desks for.
2. **"Richer context will fix it."** Not for direction. For magnitude, possibly; that is what we test next.
3. **"An LLM can reason its way to good forecasts."** Its back-tests are contaminated by memorisation, and forward it showed no skill. Use it to read, not to predict.
4. **"Learning from every trade makes it smarter."** Only if it learns from *errors* on a held-out basis. MINT's current learning made it worse, and the Time Machine learner's advantage was mostly higher market exposure.
5. **My own assumptions.**
   - All studies covered limited periods: Stage 6 tested only 43–80 events per asset. Our negative results rule out large effects, not small ones.
   - Free data lacks options-implied volatility, long funding history and genuine historical news timestamps.
   - Gold work had a date bug (section 9). It could only have *flattered* gold results, so the "nothing works" conclusion stands.
   - I may be wrong that slow multi-day drift is absent. Stage 6 had little power there. News-filtered Momentum is the cheapest way to find out.
6. **Profitability will most likely come from carry and trend, protected by V2.** Carry made +4.8% a year with a −1.2% drawdown in development (it is being forward-tested now). BTC 1-month momentum showed alpha of +20.5%/yr [+2.6, +37.9]. Gold has no strategy that passed yet.

---

## 9. Data gaps and decisions for you

1. **Date bug in the research price store (confirmed).**
   - Yahoo gold futures and dollar-index bars are labelled one day early during US daylight-saving time. In summer 2023–24 there are Sunday bars and no Friday bars.
   - A back-test therefore "knows" those prices about a day early: a look-ahead leak.
   - It affects `research/timemachine` (gold/DXY replay) and `research/gold`. The live paper engine (Kraken data) is not affected.
   - Stage 6 corrected it locally. I recommend fixing `pit.py` and re-running gold. That changes the published Time Machine gold results, so it needs your approval.
2. **Free data that is blocked by this environment's network allowlist.** These would materially help ranks 3 and 5:
   - Deribit (BTC implied volatility, DVOL);
   - Binance/Bybit (multi-year funding and open interest);
   - ALFRED (point-in-time macro);
   - GPR geopolitical index;
   - World Gold Council (ETF flows).

   All are free. Allowing them is an environment change I'd ask you to approve.
3. **GDELT.** Rate-limited during Stage 6. Only the "bitcoin" query was obtained, so the gold news-attention tests are pending. A re-run when the limit clears completes them.
4. **No paid data is recommended yet.** Prove the free versions first.

---

## 10. Previous failures (do not repeat without a methodological change)

| Idea | Where tested | Result |
|---|---|---|
| Headline rules → direction | Audit | 49.4% |
| Similar-headline library votes | Audit, forecast audit | 53%, trend echo |
| AI forced direction | Audit, Stage 2, 3 | No skill at any latency |
| Agreement-based probability | Audit | AUC 0.456 |
| Higher confidence threshold (C65) | Challengers | Replay gain likely spurious (probability not predictive) |
| Market-state direction model | Stage 1 | No model beats climatology |
| News + market direction | Stage 2 | Brier skill +0.024, not significant |
| Speed-first trading | Stage 3 | Negative even at zero delay |
| Market-implied surprise | Stage 3 | Test −41 bp |
| Reaction continuation | Stage 3 | 0 of 144 configurations pass |
| Event de-risking by trading | Stage 4 | Costs 24–45%/yr |
| Genuine surprise (Kalshi) after minute 1–5 | Stage 5 | −15 to −22 bp net |
| Slow drift, surprise × positioning, run-up reversal, attention, tone, context matching | Stage 6 | 0 of 16 pass (Holm 1.00) |
| Self-learning vs frozen | Time Machine | Gain = higher market exposure; CI includes 0 |
| Gold trend / momentum / regime variants | Gold study | 0 of 13 pass |

**Recommended next step (needs your go-ahead):** Phase 0, then Phase 1, built on the `chal` branch as research. Nothing goes live and nothing is merged without your approval.

---

# PART F: BTC forward test pre-registration (paper/FORWARD_BTC_PREREG.md on main, frozen as BTC-FWD-1)

# Bitcoin forward paper test — pre-registration (frozen)

Rules version **BTC-FWD-1**. Written 20 Dec 2026 and amended 21 Dec 2026, both before launch (see the end). The code that runs these rules
(`paper/btc_forward.py`) stores a hash of its `RULES` at launch. If the rules are edited afterwards, every
portfolio stops and the page says why. A change of rules means a new version with a new launch, not an edit.

**Paper only.** No exchange account, no keys, no order is ever sent. Public Kraken Futures data only.

## Why these two

Both came out of the development-period study (2020–mid 2025, `research/timemachine/REPORT.md`). Neither is
proven: the historical test is in-sample for the choice of strategy, so this forward test is the real check.

* BTC 1-month momentum, long or flat, volatility-targeted: alpha +20.5%/yr versus buy-and-hold, 90% interval
  [+2.6, +37.9], Sharpe 1.33, worst drawdown −37%. It was 1 of 9 benchmarks tried, so some of that is luck.
* BTC funding carry: +4.8%/yr with Sharpe 4.2 and −1.2% worst drawdown (2022-03 to 2025-06, basis included).
  The history used a Binance funding proxy and a cheaper spot fee than a small account pays.

## Portfolios (each starts with $10,000)

| | What it holds | Purpose |
|---|---|---|
| **BC** carry | BTC spot long + PF_XBTUSD perpetual short of the same quantity | strategy |
| **BM** momentum | PF_XBTUSD perpetual long or flat | strategy |
| **BV** benchmark | same size as BM, always long (no momentum filter), same costs | benchmark |
| Buy and hold | $10,000 of BTC bought at launch at the index price, spot fee paid | benchmark |

## Rules

**Decision clock.** Once a day, at the first engine run after 00:00 UTC (runs are every 5 minutes). Only days
and funding periods completed before 00:00 are used. No decision on the launch day.

**BC carry**
* Signal: mean of Kraken's published PF_XBTUSD relative funding rate over the last 7 days of completed periods,
  annualised (× 8,760 for hourly periods). At least 80% of the periods must be present, otherwise no change.
* Enter when the signal is above 5%/yr. Stay in while it is above 0. Exit when it is 0 or below (funding reversal).
* Capital: the whole $10,000 is committed and returns are always measured on all of it, in or out of the trade.
* Two separate wallets, as on a real exchange: a **spot wallet** ($7,500 at launch, buys the BTC) and a **futures
  wallet** ($2,500, collateral for the short). Money moves between them only by a simulated transfer that arrives
  **60 minutes** later. Money in flight counts in equity but not as collateral.
* Margin ratio = futures wallet (after marking the short to market) ÷ short notional, starting near 33%.
  **Unrealised gains on the spot BTC never count as margin.** Checked every run (about every 5 minutes):
  * below 20%: both legs are cut at once (buy back part of the short, sell the same BTC) until the futures wallet
    alone covers 1/3 of what is left. Both legs' costs are paid. The spot proceeds stay in the spot wallet.
  * above 50%: the excess over 1/3 is transferred to the spot wallet.
  * daily, while in the trade: both legs are resized toward 75% of equity when they are more than 10% off, using only
    money already in each wallet, then transfers are started so the futures wallet holds 1/3 of the target short.
* Liquidation: if the highest hourly price since the last check would have pushed the futures wallet down to the 1%
  maintenance margin, the short is closed at that price with a 0.5% penalty plus the taker fee, and the BTC is sold.
  Any deficit beyond the futures wallet is kept as a loss (no exchange bailout assumed). This is a margin breach and
  stops BC (kill criterion).
* Funding: accrued continuously from Kraken's published hourly rates. The short receives positive funding and pays
  negative funding.
* Costs: spot leg 0.40% taker fee (Kraken Pro published tier for under $10k monthly volume) plus 0.05% slippage on
  the spot index price. Perpetual leg: walk of the live order book after a 2-second delay, plus 3 bp extra
  slippage and 0.05% taker fee (paper/config.json). A full round trip costs about 1% of the 75% notional.

**BM momentum**
* Price: Kraken PF_XBTUSD spot-index daily closes (today's still-forming candle is never used).
* Momentum = last close ÷ close 30 days earlier − 1. Volatility = EWMA of daily returns, half-life 20 days,
  annualised with 365 days.
* Target weight = min(1, 40% ÷ volatility) if momentum > 0, else 0. Trade only when the target differs from the
  current weight by more than 0.10, or when it goes to 0.
* Execution on the PF_XBTUSD perpetual: same book walk, delay, slippage and taker fee as above. Funding paid.
* BV is identical except that it ignores the momentum sign.

## Evaluation (frozen)

Interim numbers on the page are descriptive only. Statistics appear after 30 daily observations. No verdict before
the minimum period. "Inconclusive" means keep running, not adopt. Computed by `evaluate()` in
`paper/btc_forward.py` from the daily 00:00 UTC equity values.

| | Minimum | Pass | Kill (stop at once) |
|---|---|---|---|
| **BC** | 26 weeks | annualised return on the whole $10,000 > mean 3-month US T-bill yield (FRED DTB3) over the same window, **and** Sharpe > 1, **and** worst drawdown better than −5%, **and** no margin breach | drawdown worse than −5% or any margin breach |
| **BM** | 52 weeks | alpha versus buy-and-hold (daily OLS, annualised) with 90% block-bootstrap interval (20-day blocks, 2,000 resamples) entirely above 0, **and** Sharpe above BV's | drawdown worse than −45% |

Also reported, never used to pass: beta to BTC, cost and funding totals, time in trade, number of trades.

## Known limits

* **Spot prices are estimates.** Spot is not executed on a real spot order book (`api.kraken.com` is not reachable
  from the research environment): the spot leg is priced on Kraken's spot index plus or minus a fixed 0.05%
  slippage, and every spot fill is marked `price_estimated` in the ledger and on the page.
* The 60-minute transfer time is an assumption; Kraken does not guarantee one.
* Funding for a period is valued at the mark price of the run that settles it (runs are 5 minutes apart).
* **Not modelled:** exchange or counterparty failure (Kraken insolvency, hacks, funds frozen on the exchange),
  auto-deleveraging, changes to Kraken's margin or funding rules, and tax. A carry trade holds both legs on one
  exchange, so an exchange failure would hit both at once.
* One year of BTC is one market regime. A pass is evidence, not proof.

## Stress test before launch

`research/forward/stress_carry.py` runs the real Carry code on adverse paths sized from the worst moves of the
development period (results in `research/forward/CARRY_STRESS.md`; the holdout is not used). Carry survives the
worst 1-day (+18.2%, intraday +20.8%), 7-day (+38.9%) and 30-day (+120%) rallies, a 6-hour and a 24-hour engine
outage during a rally, a −37% crash and funding reversals of −19%/yr for 10 days. It is liquidated only by an instant
jump of about +33% or more between two runs, losing about 1.4% of capital in that case. These properties are tested in
`paper/tests/test_btc_forward_stress.py`.

## Amendment before launch (21 Dec 2026)

Nothing had launched. The user asked that unrealised spot gains must not cover futures margin losses without a
realistic transfer, and that estimated spot prices and unmodelled risks be labelled. Changes: separate spot and futures
wallets, a 60-minute transfer delay, the margin responses above (the earlier version re-balanced instantly using
spot proceeds), liquidation deficits kept as losses, estimate labels and a limits list on the page. The entry and
exit signal, the momentum rules and the evaluation criteria are unchanged.

---

# PART G: Time Machine replay file format (docs/timemachine/SCHEMA.md on main)

# Time Machine replay files — format (schema 1)

The viewer (`docs/timemachine/index.html`) reads `manifest.json`. While `real.btc` / `real.gold` are `null`, it shows
`sample_btc.json` / `sample_gold.json` with a "Sample data" badge. The historical simulation (threads T2/T7) writes
`replay_btc.json` / `replay_gold.json` in this format with `meta.kind = "simulation"` and sets the manifest entries;
the viewer then switches automatically and shows a "Simulation result" badge. No viewer change is needed.

Generator of the sample files: `research/timemachine/make_sample.py`. Check: `python3 research/timemachine/check_replay.py <file>`.

## Top level
| key | type | meaning |
|---|---|---|
| `meta` | object | `kind` ("sample" \| "simulation"), `schema` (1), `asset`, `instrument`, `generated`, `start`, `end`, `capital`, `notice` (shown in the banner), `run_id` (simulation), `horizon_days` (for missed-chance text), `learning` (one line) |
| `factors` | array | `{id, name, plain}`, the evidence the model weighs |
| `regimes` | array | names for regime codes 0–3 (default Rising, Falling, Sideways, Very volatile) |
| `days` | array | one row per trading day: `[date, price, equity_learning, equity_frozen, equity_buyhold, regime_code, position]`. `position` = signed share of portfolio (+ long, − short, 0 out). Regime must be computed from past data only |
| `weights` | array | `{date, w:{factor_id: weight}}`. Weights in use from `date` on; first entry = starting rules (frozen twin) |
| `checkpoints` | array | `{id, date, kind ("start"\|"checkpoint"), before, proposed, adopted, evidence:{n, test_gain_pct?, threshold_pct?, frozen_vs_learn?, ci?, note}, summary}` |
| `trades` | array | see below |
| `decisions` | array | optional `{date, action, trade?}` log |
| `missed` | array | `{date, reveal_date, move_pct, score, reason}`. Shown only once `reveal_date` is reached |

## Trade
`{id, side ("long"|"short"), entry_date, entry_price, size, score, regime, contributions:{factor_id: value},
expected_net_pct, expected_range:[lo,hi], evidence_n, cost_pct, vol_pct, exit_date, exit_price, net_pct, gross_pct,
days_held, grade, evidence:{label, n, won, avg_net_pct}, next_checkpoint, open?}`

- Everything known at entry (contributions, expected values, size, costs) must use only data up to `entry_date`.
- `grade` ∈ `sound_good`, `sound_unlucky`, `weak_lucky`, `weak_poor`, `wrong`. Decision quality must come only from information at entry (sample rule: sound = expected net > costs AND ≥10 similar past trades AND |signal| ≥ 0.2); the outcome only picks good/unlucky or lucky/poor; `wrong` = net result below `expected_range[0]`.
- `evidence` uses only trades closed on or before `exit_date`.
- `next_checkpoint` = id of the first checkpoint after `exit_date` (the viewer shows its changes only once reached).

## No-future rules enforced by the viewer
Price line, y-axis range, markers, stats, weights, checkpoints and the decision feed use only rows/events dated on
or before the replay date. A trade's result and lesson unlock only when the replay reaches `exit_date`; missed
chances appear on `reveal_date`.

---

# PART H: Running work log (research/HANDOFF.md, oldest first; later entries override earlier ones)

# MINT handoff (updated 2026-12-18 ~06:30 UTC)

## Objective
MINT (repo JCurve-Investments/mint, org repo) = news/forecast system for Bitcoin and gold. V1 paper-trading engine (paper/) simulates
strategies on live Kraken Futures data (PF_XBTUSD, PF_PAXGUSD). User's ultimate goal: understand how real-world events move markets
and reach SUSTAINABLE PROFITABILITY AFTER REALISTIC COSTS (not just accuracy). Paper trading / backtesting only.

## Standing constraints (all still in force)
- Never: real trading credentials, real orders, secrets in code/env, push to main, merge without user approval, official mode
  (stays OFF until separate approval). User merges manually.
- Frozen trial: no change to original strategies, engine rules, config, balances. Approved forward what-if trial (TRIAL_PLAN.md)
  frozen: Idea 1 min confidence 65%, Idea 2 breakeven stop at half-way; cutoff 2026-12-18T04:17:30Z; pass = >=50 independent events,
  97.5% bootstrap range > 0, positive in both halves, worst trade not worse.
- Original MINT forecasting engine (predict.py, library.py, forecast.py, decision.py) must NOT be modified; improvements developed
  and evaluated independently. Present evidence before each next stage.
- Minimise context/tool output going forward.

## Live system state
- Validation run live since 2026-12-09T10:36:41Z, mode "validation", every 5 min (main.yml). 72h passed; still running. End-of-test
  `python -m paper.validate --mode validation` NOT run (user undecided). Kill switch = repo variable PAPER_TRADING=off (not set).
- Premium dashboard live via PR #3 (docs/paper/index.html + paper/equity_log.py + run.py hook + equity.json). URL unverified, best
  guess https://jcurve-investments.github.io/mint/paper/?run=validation (check Settings > Pages).
- Scheduled task trig_01Pm43XnX3ruLrvwnXNS4Azd "MINT trial weekly check", Mondays 10:17 IST (cron CRON_TZ=Asia/Kolkata 17 10 * * 1),
  fires INTO THIS SESSION: run scratchpad/whatif/trial_report.py, report events toward 50 + health; no rule changes.
  Extend it to also read docs/paper/validation/challengers.json and forecast_quality.json once installed.

## Delivery constraint
This session can clone/read but CANNOT push (git proxy 403: repo not in session's authorized set; add_repo "service unavailable").
User's PC not reachable. Working delivery route: artifact copy-paste pages + GitHub web editor.

## Unpushed work (local clone /home/user/work/mint)
Branch `chal` (base origin/main 00e717f93):
- a86088b60 challengers (paper/challengers.py, paper/tests/test_challengers.py, run.py hook)
- 44551284c forecast-quality tracker (paper/forecast_quality.py, paper/tests/test_forecast_quality.py, run.py hook)
- f95339b10 research/stage1 (fetch.py, backtest.py, gold_daily.py, results JSON, REPORT.md)
- b6fae3dfc research/stage2 (fetch1m.py, event_study.py, directional.py, REPORT.md)
Branch `dash-v3`: 3 old commits (homepage nav link, 53-test test_paper.py, full equity.json); dashboard itself already live.
Patches: scratchpad/chal.patch.txt, scratchpad/dash-v3.patch.txt. Durable private backup artifact (HANDOFF + both patches): https://claude.ai/artifact/1dRJgSGeE36PpFcSNkcYcD (slug 0515c10c-c9fb-4e21-85e4-9a7c83596a5e).
Install page artifact (challengers + tracker, 5 files incl. full run.py): https://claude.ai/artifact/3a8TbK1AooxuUMpJTst6vq
(slug 14d26b0d-c0a4-4fc1-be9a-40993b5774fe). User has NOT yet confirmed install / PR link. Don't merge before I check CI.
Tests at last run: paper 67/67 (47 old + 14 challengers + 6 tracker), MINT 27/27 + 28/28.

## Completed research and results
1. Reliability checks (verified): "dashboard matches state" FAIL = data.json 30-min throttle staleness (exact match at same time).
   "Market data accuracy" FAIL = MINT hourly reference staleness; vs Kraken 1m spot index median |dev| 0.025% BTC / 0.015% gold,
   max 1.0% / 0.23%; mid vs mark max 0.11%. Validator fix (use 1m reference) proposed, not made.
2. Results review (27 closed A-D trades to 12-18): all four negative; payoff asymmetry (avg win $39 vs loss $59), costs ~0.175% RT.
3. What-if replay (in-sample): C65 +$439, BE +$414 vs baseline; fidelity 27/27.
4. Challengers built: replay-based C65 / BE / C65BE + SAME control (fidelity 27/27, $0.16 total diff). Caveat: replay, not
   independent portfolios; forecast audit shows probability not predictive, so C65 likely spurious.
5. Forecast audit (309 live forecasts, MINT's own forecast-time HIT/MISS, 194 decisive): MINT 54% vs always-down 53%, chance 54%
   (p=0.60); alerted only 48%. Components: rule 50%, library votes 53%, AI 53%. Bitcoin predicted up 2/94. Stated probability
   non-monotonic. Hit rate decays 74%->55%->43% by fortnight. Markets don't move more after alerts than random times.
   Root causes: down-biased keyword rules + self-reinforcing library (own events, d1 incl. pre-news), probability = library
   agreement not calibration, late detection (25% >4.9h).
6. Stage 1 (research/stage1): market-state walk-forward (train/val to 2026-03-31, untouched test after; costs 0.18% RT + funding):
   no model beats climatology (Brier skill BTC -0.005, gold +0.001); baselines ~50%; break-even hit rate 56% BTC / 60% gold at 24h
   (62-72% at 6h). 10y daily gold: model 53.2% vs always-up 53.7%. Shuffled-label control clean.
7. Stage 2 (research/stage2): 370 events, 234 episodes, Kraken 1m. No abnormal movement around news overall (ratio ~1.0).
   AI "high impact" = 1.38x in first hour after publication, but 0.81x after MINT detection -> opportunity gone. Median 13% of 24h
   move done at detection. Direction vs always-down: 0 to +0.24% pre-Dec, -0.52 to 0 in Dec test (all CIs incl 0). Combined
   market+news BSS +0.024 (n=103, not significant). Abstention filter chosen on train failed on test.
   Limits: RSS timestamps unverifiable (no pre-publication rise), no consensus data, GDELT connection resets, 5.5 weeks, one regime.

8. Stage 3 (research/stage3, commit f7509977c on chal): Kraken 1m 2024-01..2026-12 (gold = PAXG spot index; perp trades 92% flat).
   Train 2024-01..2025-06 / val 2025-07..2026-03 / test 2026-04... ALL THREE REJECTED. Speed-first: every direction source negative at
   every latency incl. L=0 (AI L=0 60m: -18 train / -21 test bp; ~-3bp gross); oracle 42bp/60m -> moves exist, direction doesn't.
   Surprise (08:30 ET market-implied, 216 cfgs): train+val pick BTC k5 top10% rev 240m -> TEST -41bp [-127,+46] n16, -23bp gross;
   placebo 62% as good; 08:30 moves 1.5-2.2x larger; FOMC oracle clears cost 75%. Reaction (144 cfgs): 0 pass train+val; sign flips
   (24/72 persist); news-conditioned shocks no better. Conclusion: magnitude predictable, direction not -> next proposal:
   volatility-managed / event-risk de-risking vs buy-and-hold (not started; needs user go-ahead).

9. Stage 4 (research/stage4, commit 680133cde): vol targeting vs exposure-matched benchmarks on Kraken hourly + Yahoo daily
   (BTC 2014+, gold 2000+). 5 cases passed val; 3 improved test, 2 meaningfully (D gold BH Sharpe .97 vs .82, DD 23 vs 28; H gold
   TSMOM .54 vs .29); H gold BH worse. Event de-risking by trading costs 24-45%/yr -> rejected; zero-cost alternative = no new
   entries 30 min before releases/FOMC. Consensus sources (unverified, hosts blocked): FMP $29-69/mo, EODHD ~$100, Kalshi/Polymarket free.
   Recommended next: timeboxed genuine-surprise test (free Kalshi/Polymarket first; needs allowlist), low prior.

10. Stage 5 (research/stage5, commit 0e46964a9): genuine surprise via free Kalshi consensus (184 events: CPI, core, NFP, FOMC;
   train <2025, test 2025+). Measure valid (corr surprise vs first-5-min BTC move: CPI -0.78, core -0.66, NFP -0.54; FOMC -0.18).
   Pre-registered trade after minute 5: negative net (15m BTC -19bp, gold -22bp; ~0 gross). Even 1-min entry: -18/-15bp net.
   Surprise priced within the first minute -> needs seconds-level execution; rejected for MINT. Kalshi/Polymarket hosts added
   to Default env (user approved). common.py: MINT_LONG=1 opt-in prepends 2022-23 data (stages 3-4 unchanged, verified -41.3).

11. Reliability fix (commit 28ccfc928, paper/validate.py + tests/test_validate_fixes.py): dashboard check compares data.json
   with equity.json + closed trades AS OF the page's run time (validate runs before the page rewrite -> always stale before);
   market check uses only runs within 5 min of the hourly reference (was 45). On live main data: both PASS, 0 FAILs total;
   tampered equity / trade count / 3% price error all FAIL correctly. Tests 69/69 paper, 27/27 + 28/28 MINT.
12. Website accuracy audit (research/audit/WEBSITE_ACCURACY_AUDIT.md): 59.1% reproduced exactly (107 HIT + 20 PARTIAL / 215);
   strict 49.8%; always-down 59.4%; +-6.6pt; 25% no-clear-move excluded; BTC MINT 61.6 vs always-down 64.7. Display changes
   proposed, NOT made (need approval).
13. Install page v2 (artifact 14d26b0d..., https://claude.ai/artifact/3a8TbK1AooxuUMpJTst6vq): 7 files (challengers, tracker,
   3 test files, validate.py, run.py) - run.py/validate.py on main unchanged since base, so full replacements are safe.
   INSTALLED by user directly on main 2026-12-18 (commits ebe686a9b..89ade839c). Live since run 07:27 UTC: challengers +
   tracker inception 2026-12-18T07:27:19Z; reliability panel 07:37 UTC: 19 PASS, 0 FAIL. Engine/config/strategies unchanged.
14. Weekly task renamed 'MINT weekly evaluation' with pre-registered decision rules (a) challenger passes -> practice portfolio,
   (b) >=100 fresh forecasts beat always-down p<0.05 -> resume directional research, (c) 8 weeks (to 2026-02-12) neither -> redesign.
   New strategy research PAUSED by user until weekly evaluations decide.

## Environment
Default env allowed hosts: futures.kraken.com, api.gdeltproject.org (resets), query1.finance.yahoo.com (works).
pip-installed numpy/scikit-learn (container only). Data caches: scratchpad/stage1/data.pkl, stage2/min.pkl (re-fetchable).

## Remaining tasks
- Research paused (see 14); install DONE. Await: weekly evaluations; optional approval for website display changes. Old note: Stage 3 decision (proposed: speed-first scheduled releases with exact times + consensus source -> user must provide
  a consensus data source; still must clear 56-60% break-even), or pause.
- Await user: install challengers + tracker via artifact, send PR link -> verify CI before merge.
- Weekly scheduled check (Mon 10:17 IST).
- Optional: validator fix (1m reference; compare dashboard against same-time snapshot); end-of-test validate run; homepage link + tests from dash-v3.


## Update 18 Dec 2026 (trade audit)
- Commit 6e3057e21 on `chal` (unpushed: git proxy 403): `research/trade_audit/` holds the audit scripts, REPORT.md, TRADES.md and the proposed dashboard change (dashboard/index.html.proposed plus patch_markers.py, applied to main's docs/paper/index.html at 5081d3ad2).
- Findings: 29 trades from 15 events. 16 of 23 barrier exits won vs 15.5 expected by chance. MINT trades averaged -0.23%/trade vs random-entry +0.44%. Systematic causes: stale news, forecasts inside the noise band, weak event relevance, down bias, costs.
- Proposal (awaiting approval): add 4 gates as tracker labels, then a "D + gates" challenger, later a slow-learning probability layer. Pass criteria are in REPORT section 5.
- Artifact: https://claude.ai/artifact/5tjpm8cWhpnan77bQbAMKW (report, trade table, install page for clickable trade markers).

## Update 18 Dec 2026 (gate study + unified design)
- Commits 7e36437bb and 9dafefce2 on `chal` (unpushed): paper/gates.py (read-only gate tracker), paper/tests/test_gates.py (10 tests), run.py hook; research/gates/ (history backfill: 291 forecasts), research/unified/ (fit.py, DESIGN.md, fit_history.json).
- Install page (3 files, not installed yet): https://claude.ai/artifact/FWcSuUb6qUiVonHgV34q9R. Tests: paper 79/79, supervisor 27/27, telegram 28/28.
- History (in-sample): fresh +0.32% vs +0.03%; fresh+above_noise +1.33% (n=14, Holm 0.27); relevance gate does not help; MINT's ex-ante EV does not rank outcomes. Weights: only sources (+) and gold (-, drift) have evidence; walk-forward p=0.33 (no advantage).
- The weekly task prompt now includes the gate study and, from about 2027-01-18, the monthly fit.

## Update 18 Dec 2026 (Unified strategy U: primary development focus)
- Commit cbd5bafd5 on `chal` (unpushed): paper/unified.py (portfolio U, own $10,000 account, live Kraken data, engine-identical costs and risk limits), paper/unified_learn.py (pure-Python ridge, episode bootstrap, zero weight without evidence, 28-day checkpoints, validation on unseen data only), paper/unified_model.json (v1-initial: done_fraction -0.020, sources +0.048, gold -0.082, intercept 0; in-sample), paper/tests/test_unified.py (9 tests), run.py hook, docs/paper/index.html (U card + line + stories + learning analytics + clickable markers). Paper tests 88/88.
- Adoption: a proposal must beat the active model on forecasts made after its checkpoint (paired episode bootstrap, lower bound > 0, >=60 forecasts/30 episodes) AND be listed in `approved` in paper/unified_model.json (auto_adopt false).
- Install page (8 files, supersedes the gates page): https://claude.ai/artifact/G37UArz6ppFrmW5USi4UjQ. Not installed yet.
- Remaining: user installs; verify first runs; weekly task reports U vs A-D and controls; first proposal ~28 days after U inception.
- 18 Dec 14:10 UTC: user installed all 8 files (verified identical). U inception 2026-12-18T14:13:25Z; first trade short Bitcoin at 14:13 (expected +0.065%). Fix commits 665e12272 (entry_fee in docs) and 00b0591d8 (Leading badge = benchmarks only) await install via the same page (now a 2-file fix page).

## Update 18 Dec 2026 ~14:45 UTC (first-decision investigation + U review)
- Commit 228a5ae4d: research/unified/FIRST_DECISION.md (+ first_decision.py/json, make_shadow.py), paper/unified_review.py (read-only, hourly -> docs/paper/validation/unified_review.json), paper/unified_shadow.json (frozen challengers P1-confident >=80% bootstrap agreement, P2 14-day recency refit, P3 news <=60 min, ALL; frozen ~14:38 UTC), paper/tests/test_unified_review.py (5 tests), run.py hook, dashboard section "Is the Unified Model working?". Paper tests 93/93.
- Verdict: first trade = regime bias (Bitcoin -31% in the training month; Bitcoin-down forecasts +0.78%), expected +0.065% with 57% refit confidence, i.e. a coin flip. Next design candidate: a trend-regime feature in place of the asset flag.
- Install page (6 files incl. the 2 display fixes): https://claude.ai/artifact/G37UArz6ppFrmW5USi4UjQ. Not installed yet.
- 18 Dec 14:55 UTC: GitHub access now works in this session (add_repo succeeded). chal pushed to origin. u-review (6 files) merged to main as a7010e612 with the user's approval; first review run 14:58 UTC OK; live dashboard shows the review section, the benchmark-only Leading badge and the real entry fee.

- 20 Dec 05:10 UTC: split-u branch pushed (UB Bitcoin / UG Gold, $10k each; U archived; per-asset evidence-gated sharing, stability rule, intercept -0.18 when no stable edge; per-asset review with frozen rules R0-R4 in paper/unified_split_shadow.json; dashboard views Overall/Bitcoin/Gold/Archived). Report: research/split/REPORT.md on split-u. 99 paper + 55 MINT tests pass. NOT merged: awaiting user approval. After merge: update weekly task trig_01Pm43XnX3ruLrvwnXNS4Azd to read unified_btc_review.json / unified_gold_review.json.
- 20 Dec: split-u MERGED 04:58 UTC (user approved); first live run 05:03 UTC: UB/UG $10k each, U archived intact. Branch r2-risk pushed (R2 downside study research/r2, gates journal extra fields, R5 challenger, per-rule downside in review): awaiting merge approval.
- 20 Dec 05:18 UTC: r2-risk MERGED (user approved); 05:23 run OK (UB/UG $10k, no warnings). R5 appears in reviews once new journal records carry stop_no_target_net_pct. Weekly task prompt updated for UB/UG + R0-R5.

15. 20 Dec: critical review + MINT V2 proposal written (research/v2/MINT_V2_REVIEW.md, research only). Recommends: stop news-direction research; V2 per asset = trend + vol targeting core, factors admitted one at a time on long daily history; carry sleeve (PAXG funding ~9.4%/yr, BTC ~3.6%); news as risk input. Roadmap stages 0-6 await user approval. FRED + CFTC hosts added to Default env (user approved card).
16. 20 Dec: user asked for a historical 'time machine' simulation (5 yrs, chronological, learning vs frozen twins). Assessment + integrated roadmap + thread briefs T1-T10 written to research/project/MINT_PROJECT_CONTEXT.md and PROJECT_INSTRUCTIONS.md (for user's new claude.ai Project 'mint'). Not implemented; awaiting go-ahead.
17. 20 Dec: Time Machine replay viewer PREVIEW built on branch timemachine-preview (commits addca94c4+): docs/timemachine/index.html (+manifest.json, sample_btc/gold.json, SCHEMA.md), research/timemachine (make_sample.py, check_replay.py, viewer_check.js), paper dashboard header link. Sample = real Yahoo prices + illustrative rule; labelled 'Sample data'. Viewer switches to replay_*.json automatically when manifest.json real.btc/real.gold are set (T2/T7 exporter must follow SCHEMA.md). NOT merged (needs 'Merge timemachine-preview'). Private preview artifact: https://claude.ai/artifact/4ggdBL9KqwoE25JAjotUoj (slug 1dd5d78e-9e7b-4afd-8de1-4289ad1c353a).
18. 20 Dec 13:25 UTC: timemachine-preview MERGED to main (user approved): f97a824ee, 5e6c6c2db, 797cef01c. Live: https://jcurve-investments.github.io/mint/timemachine/ (sample data). Next priority per user: T1 data store + learning engine (T2/T6) to replace sample data. Single all-context file: research/project/MINT_ALL_CONTEXT.md.

## 19. 2026-12-20: Time Machine immersive viewer live; T1/T2/T6 first genuine results
- timemachine-fix MERGED to main 13:54 UTC (user approved). Live check on desktop and iPhone 13: 60 fps in all windows and speeds, auto-pan and zoom, toasts, fullscreen, no leaks, 0 errors. User: keep these visual standards and avoid further visual changes unless necessary.
- T1 data store: research/timemachine/data (pit.py, store/*.csv.gz, COVERAGE.md, test_pit.py, 7 tests). T2 simulator: research/timemachine/sim.py (+ test_sim.py, benchmarks_dev.json); holdout locked in code. T6 engine: research/timemachine/engine.py → out/replay_*.json, summary.json, REPORT.md.
- Results (dev 2020-01..2025-06): BTC learning +264% (Sharpe 0.89, max drawdown −33%) vs frozen twin +184% vs buy-and-hold +871% (−79%). Gold learning +29% (0.49) vs frozen +12% vs buy-and-hold +65%. Learning−frozen CIs include 0, so the T6 gate is NOT passed. The gain is mostly the learned "long-term drift" tilt.
- Branch timemachine-real (from main): replay_*.json + manifest real.* set + phone open-label fix. NOT merged; awaiting the user's "Merge timemachine-real".
- Next: T4/T5 factor admission (pre-registered), learner variants (long-flat, RLS, bandit), T3 carry, then T8 holdout.

## 20. 2026-12-20: timemachine-real merged (user approved); dev study round 2
- Live Time Machine shows genuine dev-period results (badge "Simulation result"); verified on desktop and phone.
- Added b_btc_funding_8h (Binance via HF mirror Torch-Trade/btcusdt_perp_funding_8h_05_2021_to_02_2026, MIT; pip pyarrow needed) as the BTC funding proxy in sim.
- study.py → STUDY.md/study.json. Learning shows NO genuine advantage (BTC learner gain = higher beta; −41 points vs frozen in 2022). No factor admitted. BTC TSMOM 1m long-flat alpha +20.5%/yr [+2.6, +37.9] (1 of 9 benchmarks). BTC carry with basis CAGR +4.8%, Sharpe 4.2, max drawdown −1.2%.
- Replay regenerated on chal with Binance funding; live site still has the previous run (needs merge approval to update).
- Next candidates: forward paper test of BTC carry + TSMOM 1m long-flat (needs approval, T9); combined "carry when not long"; holdout stays locked until T8.

## 21. BTC forward portfolios built (20 Dec 2026) — branch btc-forward, commit 560248d4b, NOT merged
- paper/btc_forward.py: BC carry (75% spot / 25% perp collateral, rebalance outside 20–50% margin, liquidation = kill),
  BM 1m momentum long-flat vol-target 40%, BV cost-matched always-long benchmark, buy-and-hold line.
- Rules frozen in paper/FORWARD_BTC_PREREG.md (BTC-FWD-1); RULES hash stored at launch, edits halt portfolios.
- First daily decision is the 00:00 UTC after launch. evaluate() gives the frozen verdict (BC 26 wk, BM 52 wk).
- Page docs/paper/forward/ + one header link. Time Machine replays updated to the Binance-proxy run.
- 114/114 paper tests pass. Waiting for the user's explicit merge approval.
- Live signals at 20 Dec 14:41 UTC: 7-day funding 2.9%/yr (below 5% → carry waits); 30-day momentum −21% (→ flat).
- Next: gold research on chal (longer GC=F history, pre-registered MA/regime variants, PAXG carry forward-only).

## 22. Gold long-history study (21 Dec 2026) — branch chal, research only
- **Pre-registration** `research/gold/GOLD_PREREG.md` (GOLD-PREREG-1), committed and pushed before any test (803371597).
  - 13 tests: G1 momentum 1/3/12m long-short and long-flat; G2 MA 50/200 and 10-month SMA; G3 real yields (−); G4 dollar (−); G5 COT contrarian; G6 calm-vol; G7 equal-weight signs.
  - Samples: A = 2003-07..2019-12 (new); B = 2020-01..2025-06 (dev, seen before). The holdout stays locked.
- **New PIT series** `*_lh` (GC=F from 2000-08, DXY, VIX, IRX, DFII10 from 2003, legacy COT from 1986). All are truncated at 2025-06-30.
- **Code:** `research/gold/study_gold.py` (GoldLH has no holdout switch), `test_gold.py` (7 leakage/holdout tests).
- **engine.simulate** gained an optional `start_date` argument (the default is unchanged).
- **Result: nothing passed.** All Holm p₁ = 1.00.
  - 1-month momentum is significantly *negative* in both samples.
  - MA 50/200 is the only test with positive alpha in both samples (A +1.0 [−2.3, +4.6], B +2.9 [−1.8, +7.5]). It cuts drawdowns but fails the Sharpe condition in A.
  - Learner − frozen over 2003–2025: −0.82%/yr [−3.49, +1.58].
- **Next:**
  - a PAXG carry forward test;
  - a T-bill-linked gold financing assumption (the flat 5% dominates long-run results);
  - gold as a vol-targeted, MA-filtered diversifier (a portfolio test, not alpha).
- **Report:** `research/gold/GOLD_STUDY.md` and `gold_results.json`.

## 23. Intelligence investigation (21 Dec 2026) — branch chal, research only
- research/intel: AUDIT.md (319 forecasts: 54.6% vs always-down 54.3%, p 0.29; AUC 0.456; 11 ranked defects), LITERATURE.md,
  DATA_SOURCES.md, stage6/ (pre-registered slow-reaction study: 0/16 pass, Holm 1.00; H6/H7 gold untested, GDELT 429s),
  INTELLIGENCE_V2.md (final report: redesign to event-risk/state intelligence; AI reads, statistics forecast; abstention;
  Phase 0-4 roadmap). Commits 804fc3ed4, 4e59abdec + this.
- CONFIRMED BUG: pit.py dates y_gold_fut*/y_dxy* one day early in US DST (Sundays present, Fridays missing). Fixed only inside
  stage6 (dst_fix). research/gold + Time Machine gold uncorrected. Fix needs user approval (changes published TM gold results).
- Awaiting user decision on Phase 0/1 and allowlist (Deribit, Binance funding, ALFRED, GPR, WGC).
