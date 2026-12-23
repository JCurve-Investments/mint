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

## 24. Phase 0 (21 Dec 2026) — branch claude/project-thread-1d7oe9 (from chal), research only, NOT merged
- **Date bug fixed** in `research/timemachine/data/pit.py` (`yahoo_trade_date`, DST-aware exchange time zone; same in `research/gold/data_gold.py`). Stored files repaired with `pit.py repair-dates` (originals in `store_legacy_dstbug/`). Verified against a fresh Yahoo download in a parallel thread: exact match over the development period. 3 July half-day bars (stamped 09:30) handled.
- **Audit:** only GC=F and DX-Y.NYB were misdated; the `_lh` files had picked up the 1 Jul 2025 bar (never read; dropped); COT non-Tuesday dates now D+8. All other series, Stage 6 events, Stages 1–5 and live/paper engines checked: correct clocks.
- **Re-runs:** BTC results identical (no BTC model uses gold/DXY). Gold TM learner +28.7%→+30.6%, frozen +12.0%→+15.6%; learner vs frozen still CI incl. 0; gold study 0/13; Stage 6 0/16. Earlier claim that the leak "could only flatter" was wrong; no verdict changed. Details: `research/phase0/PHASE0_REPORT.md`, `COMPARISON.md` (from `compare.py`), pre-fix outputs in `research/phase0/pre_fix/`.
- `research/timemachine/engine.py` export now serialises numpy scalars (it crashed on the corrected gold run).
- **Time Machine update ready:** branch `claude/timemachine-datefix` (from main, one file `docs/timemachine/replay_gold.json`). Needs "Merge claude/timemachine-datefix".
- **Roadmap:** `research/phase0/ROADMAP_V2.md` — three independent tracks (direction, magnitude, volatility), awaiting approval.
- **Pending:** Stage 6 H6/H7 gold + remaining BTC GDELT queries (GDELT 429; parallel thread "Run GDELT tests and check free data" retrying). Free-source reachability probe in the same thread. New cloud environment "mint-research" (personal) allows Yahoo, FRED, ALFRED, CFTC, Kraken Futures, GDELT, Kalshi, Hugging Face, Deribit, Binance, Bybit, GPR, WGC.

## 25. Phase 0 network half (21 Dec 2026) — branch claude/project-thread-2sv2g7 (from claude/project-thread-1d7oe9), research only, NOT merged
- **Yahoo re-download check** (`research/phase0/network/REDOWNLOAD_CHECK.md`): GC=F and DX-Y.NYB re-fetched with the fixed fetchers into a scratch folder. Against the store at 9a106a6d1: same dates, closes and available_at on every development date, no weekend bars. Only residual is in the holdout (store 2025-07-03 close is really the 4 July 2025 bar). The 3 July half-day bug in `repair_dates` was found here and fixed in 9a106a6d1.
- **Free sources** (`research/phase0/network/FREE_SOURCES.md`, nothing stored): Deribit DVOL from 2021-03-24 (daily/hourly, BTC+ETH); Binance REST geo-blocked (451) but Binance Vision bulk files work (funding/premium from 2020-01, 5-min OI + long/short ratios from 2020-09); Bybit REST geo-blocked (403), Bybit bulk host not allowed and not needed; ALFRED vintages work (CPI back to 1998); GPR daily 1985 to 2026-12-14; WGC data files need a free sign-in (not automatable).
- **GDELT: still blocked.** 07:27-07:45 UTC: first call 429, then TCP resets ("connection reset by peer"), i.e. the hours-long block. Fetch stopped to avoid extending it; retry scheduled. H6/H7 gold and the remaining BTC queries remain untested; `gdelt_fetch.py` is unchanged and resumes from its cache.

## 26. Phase 1 + Phase 2 (21 Dec 2026) — branch claude/project-thread-1d7oe9, research only, NOT merged
- Pre-registrations: research/v2/PHASE1_PREREG.md (V2-P1: D 9, M 4, V 9 tests), research/v2/PHASE2_PREREG.md (V2-P2). Data from the data thread merged (da9dba3ef: y_spx_lh, f_dgs2_lh, e_fomc/cpi/nfp_release, d_btc_dvol_1d, b_btc_funding_8h_v, b_btc_oi_1d, g_gpr_1d).
- Phase 1 (research/v2/p1/out): only V2 range-based HAR for BTC passes (Holm 0.008, worst case). D 0/9, M 0/4. V6 (GDELT) pending; cannot change the others (worst-case Holm). Event-day moves match mechanism priors; no 5-day continuation.
- Phase 2 (research/v2/p2/out/phase2.json): V2 fails G1 for both assets; BTC G3 passes via momentum base rule; G4 fails. Replays exported; branch claude/timemachine-v2 (from main) shows them at ?model=v2 only. Needs "Merge claude/timemachine-v2" if wanted.
- Consolidated report: research/v2/report/REPORT_2026-12-21.md. Reader thread: claude/project-thread-gk1a1j (gate narrowly failed). Causal pilot: claude/project-thread-kbd9og (not confirmed).
- Pending: Stage 6 H6/H7 + V6 when GDELT unblocks (data thread retries).
- **Phase 1 ingestion (da9dba3ef):** nine new PIT series with fetchers (`pit.py fetch-phase1`), meta files and leakage tests (17 pass): y_spx_lh, f_dgs2_lh, e_cpi_release, e_nfp_release, e_fomc_release, d_btc_dvol_1d, b_btc_funding_8h_v, b_btc_oi_1d, g_gpr_1d. Verified in `research/phase1_data/DATA_NOTES.md` (all Kalshi CPI/payroll/FOMC dates match; Binance funding identical to the old mirror; S&P vs SPY 0.997). GPR available D+14 (observed lag 7 d). ALFRED quirk: >12 vintages per request are silently dropped (fetcher reads 10 and asserts).
- **GDELT alternatives (if the block persists):** (a) GPR daily (stored, peer-reviewed) as the gold geopolitical-attention input; (b) GDELT GKG theme counts from the Hugging Face mirror Nomercy24189/gdelt-gkg-themes-index (third-party, ~0.7 GB/month, its files are served from us.aws.cdn.hf.co, which is not on the allowlist); (c) no clean free substitute for BTC keyword tone. Any switch needs a written Stage 6 amendment before outcomes are seen.
## 25. AI news reader V2-R1 (21 Dec 2026) — branch claude/project-thread-gk1a1j (from claude/project-thread-1d7oe9), research only, NOT merged
- **Pre-registered** `research/v2/reader/READER_PREREG.md` (dcaef63dd) before any label or output; label and prompt hashes
  frozen in `FREEZE.md` (8c76e3c04) before the reader saw a test headline. 200 headlines = 100 gold + 100 BTC drawn
  (seed 20261221) from MINT's `seen_events.json` at main 5c33b9d16, 16 Nov–21 Dec 2026 (after the model's cut-off).
- **Engine** `reader.py` + `prompt.md`: deterministic source tier, numbers, TF-IDF novelty candidates (7 days), move since
  publication; one fixed prompt returns event type (14 classes), novelty, channel, sign, scheduled, surprise. Backends: groq
  (production model, not reachable here), anthropic, replay. Evaluated with a fresh Claude instance; answers saved in
  `data/reader_outputs_claude.jsonl`; `score.py` reproduces everything.
- **Gate FAILED narrowly:** event type 94.0% (pass), novelty 88.5% (needs 90%). Adjudicated 97%/91% (secondary, cannot pass).
- **vs current MINT (McNemar, Holm):** mechanism correct 84% vs 35%; channel 88% vs 56%; sign 97% vs 80%; event type 94% vs 32%;
  novelty 88.5% vs 69%; non-event detection 100% vs 0% (57% of MINT's events are price reports, opinion or junk). All p < 0.001.
- **Recurring errors:** novelty retrieval misses same-session reports (10/23 novelty misses); "new session" assumed despite
  same-day report (5); repeated alerts with new numbers called new (4, prompt rule ambiguity); stolen-fund transfers as
  market structure (4); peripheral crypto items as other (4). Details `REPORT.md`, `misses.csv`.
- **Nothing passes to Phase 2** (gate failed; reader cannot be replayed on history anyway). Proposed V2-R2 fixes (24-h same-asset
  candidates, detection gap, running-total rule, taxonomy) to be pre-registered and tested on 136 dev-pool + fresh forward headlines.
- Limits: labeller and reader are both Claude (AP audit sheet `audit_for_AP.csv`, 25 headlines); production Groq model untested.
## 24. FOMC causal-intelligence pilot validation (21 Dec 2026) — branch claude/project-thread-kbd9og (from chal), research only
- Independent re-implementation of AP's uploaded pilot (MINT_Causal_Intelligence_Pilot.md) in research/causal_pilot. Pre-registration FOMC-CAUSAL-VAL-1 (PREREG.md) pushed before sections B/C.
- Replication matches the pilot's event counts (47/36) and conclusions; hourly BTC rows match almost exactly. No test passes its gate after Holm.
- Gold 5-session candidate NOT confirmed: fails 2008–2014 out-of-sample (Holm p 0.83), only works at 4–5 session exits, flips under the pit.py DST date bug, placebo 16%.
- Potential: low as a direction signal (~125 events needed to confirm); possible use as an event-risk/volatility input (untested). Report: research/causal_pilot/REPORT.md.

## 28. R&D Phase 3 lead: unified strategy + comparison report (21 Dec 2026) — branch claude/project-thread-evowtm, research only, NOT merged
- Branch = claude/project-thread-1d7oe9 + merges of 2sv2g7, gk1a1j, kbd9og (HANDOFF union-merged).
- research/v3/DO_NOT_REPEAT.md (failed approaches D1-D15, vol/magnitude/trading status, spent data), INTERFACE.md (component
  forecast CSV contract, frozen variants), UNIFIED_PREREG.md (V3-U, af168b1fa, pushed before any run). Shared with the
  direction, volatility, magnitude and news-reader threads.
- research/v3/unified/u3.py → out/u3.json: C (conventional base), U3 (passed components only), U3-ML (meta-label), Current
  MINT TM learner/frozen, all sim benchmarks, gates U1/U2/U3g, comparison-table metrics, trade diagnostics, costs ×2.
- Components: DIR-1 fail (0/10); MAG-1 fail (BTC h1 only passes); V3-VOL fail, nominated BTC range-HAR (V2-P1 pass) used
  for U3 BTC sizing, gold EWMA; reader R2 forward-only (shadow feed from 21 Dec). Inputs copied to research/v3/unified/inputs.
- FINAL (research/v3/REPORT_PHASE3.md): U1 fails everywhere (U3 BTC −0.6%/yr; U3-ML BTC +2.7% [−5.4, +10.6], Holm 0.80;
  gold U3 = C, U3-ML −2.3%). Learning vs frozen fails. Improved MINT beats current MINT (BTC +571% vs +243%) only through the
  conventional trend rule. No holdout candidate; holdout not used. Proposed forward shadows: reader-filtered momentum, U3-ML BTC.
- **Forward shadows SH-1/SH-2 (AP approved 21 Dec 10:41 UTC):** prereg research/v3/shadow/FORWARD_SHADOW_PREREG.md (060284b41,
  before any forward decision); code shadow.py + frozen_model.json (7a181530b, rules hash 380a4a0f73517720; U3-ML fit on 2,098
  dev rows known by 2025-06-30; fresh-data features match the research store exactly on 2020-2025). Strategies logged daily:
  C_btc/C_gold (conventional), R_* (reader veto: flat after a reader −1 call detected in the prior 24 h), ML_btc (frozen),
  MLL_btc (monthly refit, holdout/gap rows excluded). First decision 2026-12-22. Scheduled task trig_01JyCuLpCcfWHPpwGTLJbCkL
  (fresh session daily 05:13 UTC, after the reader's 03:17 run) appends log/decisions.csv on this branch; Mondays evaluate.
  Verdict at 52 weeks (2027-12-21). V2 Time Machine: merged to main by another session (6d00e9a01).

## 33. MI-1 "Finding the missing intelligence" (23 Dec 2026), branch claude/project-thread-2s4rjn (cut from ll06yn), research only, NOT merged
- Folder research/missing_intel/: CAMPAIGN.md (rules), math/, pipeline/, why_moved/, why_moved_panel/, missing_info/, decision/, review/ (Devil's Advocate), holm_final.json.
- 23 confirmatory tests, 1 passes the campaign Holm: D3, the one-day at-the-money BTC option price improves next-day volatility forecasts (Holm 0.0046; about a third of the gain is
  same-evening price variance). Forecast only: sizing with it did 4.6%/yr worse than EWMA sizing [-9.9, +0.1].
- Maths: (2p-1)E|r| omits 2p(1-p)(W-L). Not used in live decisions in that form; its relative p >= 0.5 decides trades in u3.py:270 and the hash-locked SH-2. Corrected rule 0/4; it equals C when p is the past win rate.
- Live pipeline (17 Nov - 23 Dec, already seen): no direction skill over a coin flip (+0.14% per trade [-0.06, +0.34]); A-D -$750.91 on 38 trades (16 episodes). Bugs: learner trains on later facts
  (gates.py:208, supervisor.py:422), 125 of 471 forecasts deleted (supervisor.py:332-378), validation cannot approve "stop trading" (unified_learn.py:314). None fixed; needs AP.
- Cause of a move: 0/7 on BTC and gold, 0/2 on 156 other coins. Thin volume closed at 3 sigma. Forced selling not settled. Do not reuse the EURUSDT information label (carries the USDT premium).
- Decision: full-distribution layer 0/4 against C and the frozen twin. C stays champion; learn risk and costs only.
- Holdout: Track B scored the frozen BTC trend rule and buy-and-hold on 17 Nov - 23 Dec 2026; treat those weeks as seen.
