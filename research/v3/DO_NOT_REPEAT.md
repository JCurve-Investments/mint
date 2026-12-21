# MINT R&D Phase 3: do-not-repeat list (written 21 Dec 2026, before any Phase 3 test)

Purpose: every Phase 3 thread (direction, volatility, magnitude, news reader, unified strategy) reads this before
pre-registering anything. An idea on this list may be tried again **only with a named methodological change** that
answers the stated reason it failed, written into that thread's pre-registration. Sources: research/HANDOFF.md,
research/project/MINT_ALL_CONTEXT.md (Part E §10), research/v2/report/REPORT_2026-12-21.md, research/intel/stage6,
research/gold, research/causal_pilot (branch claude/project-thread-kbd9og), research/v2/reader (branch claude/project-thread-gk1a1j).

## A. Data already spent (state honestly in every result)
| Sample | How much it has been looked at | Status in Phase 3 |
|---|---|---|
| Dev 2020-01-01 .. 2025-06-30, both assets | Every study since Stage 1; Time Machine; V2 Phase 1-2 | **Seen.** Any result here is a historical (in-sample-for-the-project) finding, even when walk-forward. |
| Gold 2003-07 .. 2019-12 | Gold study sample A (13 tests); Stage 6, V2 Phase 1 events from 2000 | Seen for trend/MA/real-yield/dollar/COT/shock-class ideas; fresher for anything else |
| BTC 2014-09 .. 2019-12 | Stage 4 vol targeting; Time Machine warm-up; V2 Phase 1 events | Seen for trend/vol-targeting; fresher for anything else |
| Kraken 1-minute 2024-01 .. 2026-12 | Stages 3-5 (event minutes) | Seen for intraday event trading |
| Live MINT forecasts Nov-Dec 2026 | Audit (319), website audit, gate study, trade audit | Seen |
| **Holdout 2025-07-01 .. today** | Never used for design (one known exception: data-repair check of the 2025-07-03 gold bar) | **Locked.** Used once, for the final candidate, only after AP approves |
| Forward paper (after each thread's freeze) | — | Genuinely unseen |

## B. Direction: failed approaches (do not repeat as-is)
| # | Idea | Where | Result | Why it failed (working diagnosis) |
|---|---|---|---|---|
| D1 | Headline keyword rules → up/down | Live audit | 49.4% | Down-biased rules; no mechanism; stale news |
| D2 | Similar-headline library votes | Audit | 53%, trend echo | Library 73% MINT's own events; votes include pre-news drift |
| D3 | LLM forced up/down call (Groq) without context | Audit, Stages 2-3 | No skill at any latency (L=0: -18/-21 bp) | Direction priced before detection; model has no consensus/positioning |
| D4 | Agreement-based "probability" / higher confidence threshold (C65) | Audit, challengers | AUC 0.456; replay gain likely spurious | Probability not calibrated; threshold tuning on noise |
| D5 | Market-state classifiers, 6h-24h | Stage 1 | No model beats climatology (BSS ≈ 0) | Short-horizon returns ≈ noise; break-even hit rate 56-72% |
| D6 | News + market-state direction | Stage 2 | BSS +0.024, n.s. | 13% of move done at detection; abstention filter overfit |
| D7 | Speed-first trading on news (incl. zero delay) | Stage 3 | Negative at every latency | RSS latency; moves exist, sign does not |
| D8 | Market-implied surprise at 08:30 ET; reaction continuation | Stage 3 | Test -41 bp; 0/144 configs | Data-mined configs; placebo as good |
| D9 | Genuine Kalshi consensus surprise, trade after minute 1-5 | Stage 5 | -15 to -22 bp net | Surprise priced within the first minute |
| D10 | Slow drift after surprise; surprise × positioning; pre-event run-up reversal; day-0 continuation; GDELT tone; context k-NN | Stage 6 | 0/16, Holm 1.00 (H6/H7 gold untested) | No post-event drift at 1-10 days |
| D11 | Shock classes (2y yield × S&P event-day signs), real yields + dollar, cross-market logistic, per-release gold | V2 Phase 1 D1-D4 | 0/9 at 5 sessions (768 gold / 328 BTC events) | Mechanism right on the day, fully priced same day |
| D12 | FOMC policy vs information shock (gold 5-session 61.1%) | Causal pilot validation | Fails 2008-2014 OOS; horizon-fragile; flips with DST date bug | ~47 events; data-mined horizon |
| D13 | Gold trend / momentum 1/3/12m / MA / real-yield / dollar / COT contrarian / calm-vol / sign blends | Gold study | 0/13 (MA 50/200 positive both samples, failed Sharpe gate) | Gold trend weak post-2003; costs and lag |
| D14 | Time Machine learner (IC-weighted factors, quarterly checkpoints) | TM, V2 P2 | Learner − frozen CI includes 0; gain = higher beta | Learns long tilt, not timing |
| D15 | Threshold changes on any of the above | Everywhere | — | **Explicitly banned as a "new approach"** (AP, 21 Dec) |

Still alive for direction: **BTC 1-month time-series momentum long-flat** (alpha +19.8 to +20.5%/yr, 90% CI lower bound
+1.8 to +2.6; in forward test as BM since 21 Dec, verdict at 52 weeks). It is a known published anomaly, not MINT intelligence.

## C. Volatility: done and its status
| Idea | Result | Note |
|---|---|---|
| HAR on |r| (Stage 6 baseline) | Baseline | — |
| Range-based (Parkinson) HAR | **BTC passes** (Holm 0.008); gold +0.030 p 0.036, Holm 0.22 | New BTC baseline; do not re-test the same spec for gold |
| Event-day dummy (release days) | BTC/gold fail (+0.002/−0.000) | Release-day variance 1.7× is real, but HAR absorbs it |
| DVOL linear term | Fails (−0.185) | Helps median day (+0.15), blows up on crash days. **Log-scale DVOL untested** |
| Funding level | Fails | Change/abs-change, OI and liquidations untested |
| GPR daily (gold) | Fails | — |
| GDELT attention (H6/V6) | BTC fails; gold untested (GDELT blocked) | — |
| EWMA vol targeting vs V2 vol sizing | V2 sizing does not beat EWMA in P&L (G1 fails) | Better forecasts ≠ better P&L at daily rebalancing |

## D. Magnitude: done and its status
| Idea | Result |
|---|---|
| "AI high impact" → bigger first-hour move | 1.38-1.64× in first hour after publication, 0.81× after MINT detection |
| Event type / surprise size vs volatility-only forecast, 5 sessions (V2 M1-M4) | 0/4; equal or worse than vol-only |
| Context k-NN magnitude (Stage 6 H8) | n.s. (BTC +11%, p 0.15) |
| "How much is left after detection" | ≈ nothing at minute-to-hour scale (median 13% done at detection, opportunity gone) |
Untested: intraday windows (first hours after scheduled releases, which daily data cannot see); calibrated interval
coverage as the target (rather than point error); FOMC surprise size as an event-risk input.

## E. Trading / portfolio: done and its status
| Idea | Result |
|---|---|
| MINT A-D strategies (live) | All negative; payoff asymmetry; costs ~0.175% round trip |
| Gates (fresh, above-noise, relevance) | In-sample hint (n=14, Holm 0.27); relevance useless |
| Unified U/UB/UG ridge on forecast features | No stable edge; intercept −0.18 = "don't trade" |
| Event de-risking by trading around releases | Costs 24-45%/yr → rejected (zero-cost alternative: no new entries 30 min before releases) |
| Vol targeting vs exposure-matched hold | Helps gold buy-and-hold & TSMOM (Sharpe .97 vs .82), mixed elsewhere |
| BTC basis/funding carry | CAGR +4.8%, Sharpe 4.2, DD −1.2% (dev, Binance proxy); in forward test as BC |
| RLS learner, hedge bandit over sleeves | No genuine advantage (TM study) |
| V2 full (V2 vol + sleeves) vs plain | G1 fails both assets |

## F. News reader
- V2-R1 gate failed narrowly (novelty 88.5% < 90%); mechanism 84% vs current MINT 35%.
- **Cannot be back-tested:** archive starts Nov 2026 and older headlines are inside the LLM's training window (hindsight).
  Any claim that the reader improves direction/magnitude/vol must come from **forward** data after a freeze date.

## G. Rules that follow from the record (apply to every Phase 3 pre-registration)
1. Name the reason the closest listed failure failed, and the change that addresses it.
2. Count every configuration; Holm within a track; report the count.
3. Compare against the right baseline: direction vs climatology/up-share **and** vs BTC momentum; vol vs range-HAR (BTC) /
   HAR (gold); magnitude vs vol-only interval; strategies vs exposure-matched hold and vs the plain base rule.
4. Placebo/shuffle control for any event-conditioned result.
5. Results on 2020-01..2025-06 are labelled **historical**; only the holdout (once, approved) and forward paper are **unseen**.
6. No LLM output on headlines dated before the model's training cut-off may be used as a historical feature.
