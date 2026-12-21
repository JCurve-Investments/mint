# AI news reader V2-R2: results, 21 Dec 2026

Pre-registration: `R2_PREREG.md` (commit f339b64f2, before any V2-R2 answer, label or price outcome existed).
Auditor labels frozen and pushed before scoring (commit b6057e6cd, hashes in `r2/FREEZE_R2.md`). Paper only; MINT's live
system, the original engine, the frozen trial and the portfolios are untouched. V2-R1 files are unchanged.

## 1. Verdicts
| Question | Result | Status |
|---|---|---|
| Gate: event type ≥ 90% and novelty ≥ 90% on 200 fresh headlines | 121 of 200 so far: event type **98.3%** (119/121, Wilson 94.2–99.5), novelty **97.5%** (118/121, 93.0–99.2) | **Interim**, on track. Cannot pass or fail until 200 (needs ~79 forward headlines from the shadow run) |
| PR-1: does better reading give better market calls and paper profit than MINT? | Reader 58.2% vs MINT 55.7% on the same 79 calls (24 h), McNemar p 0.79; reader paper trade +0.85% per trade net, CI [+0.02, +1.75], Holm p 0.13 | **Not shown** (success needed reader > MINT with Holm p < 0.05 **and** profit CI > 0) |

## 2. Gate detail (121 fresh development-pool headlines, 16 Nov–21 Dec)
| Field | Reader vs auditor consensus | Two auditors agree (kappa) | V2-R1 (different 200) |
|---|---|---|---|
| Event type | 98.3% | 97.5% (0.97) | 94.0% |
| Novelty | 97.5% | 100% (1.00) | 88.5% |
| Channel | 95.0% | 92.6% (0.91) | 88% |
| Sign | 100% (120; 1 excluded, all three auditors differed) | 96.7% (0.94) | 97.3% |
| Mechanism (channel and sign both right) | 95.0% | | 84% |

The six misses (`r2/misses_r2.csv`): two event-type boundary cases (ARK buying ETF shares: fund flows vs corporate; EU
sanctions banning KuCoin: geopolitical vs regulation), three novelty cases (two follow-ups judged repeat that the
auditors judged new, one new-week ETF outflow total judged new that they judged repeat), and channel choices on
non-directional items. No miss came from the context the reader could not see, which was the main V2-R1 failure.

Third auditor: A1 and A2 differed on 12 of 121 headlines (on any of the four fields); A3 settled every field but one sign.

## 3. Prediction and paper-trading test PR-1 (409 headlines 9 Nov–21 Dec; 405 with 24 h of prices, 111 price episodes)
Reader calls only when a headline is new, a real event (not price report, opinion or other) and has a clear sign: 79
calls (61 Bitcoin, 18 gold) in 49 independent episodes; it abstains on the other 326. MINT calls on almost everything.

| 24 h (primary) | Reader (79 calls) | MINT on the same 79 | MINT on all its calls (395) |
|---|---|---|---|
| Direction hit rate | 58.2% (CI 47–69%) | 55.7% | 56.2% |
| Mean net paper return per trade (0.18% cost) | +0.85% (CI +0.02 to +1.75) | | +0.45% (CI −0.04 to +1.01) |
| Paired reader minus MINT per trade | +0.36% (CI −0.05 to +0.81) | | |

Holm-adjusted (P1 hit vs 50%, P2 vs MINT, P3 profit): 0.29, 0.79, 0.13. None significant.
4 h: reader 57.0% vs MINT 54.4%. 72 h: reader 57.7% vs MINT **62.8%** (MINT ahead). P4: the reader's chosen events were
not followed by bigger moves than the rest (median 0.88 vs 0.91 volatility units, p 0.95).

Why the profit is not evidence of skill: this was one falling market. 67% of the reader's call events were followed by a
24 h fall, and about three quarters of its calls were "down" (hacks, outflows, hawkish Fed). Always calling down on the
same events would have hit 67%, better than the reader. The test has about 49 independent episodes; it can only detect
very large edges.

## 4. What this means
- Reading quality: the seven fixes worked on fresh headlines. Novelty, the V2-R1 failure, rose from 88.5% to 97.5%.
  The verdict waits for 200 headlines.
- Better reading has **not** turned into better market calls or profit in this sample. Understanding *what* happened and
  *through which channel* is measurably better than MINT; knowing *which way the price goes next* is not. This matches
  Phase 1 (shock classes match the mechanism on the day but not 5-day direction).
- The reader's most useful property for trading may be abstention and filtering (it rejects 57% of MINT's "events" as
  non-events and repeats), which the unified-strategy thread can test forward.

## 5. Limits (read before relying on any number)
- Reader and all three auditors are the same model family with the same written rules. Agreement can be inflated by
  shared habits; 100% auditor agreement on novelty suggests the rules are now clear but cannot rule this out.
  AP's 25-headline check sheet: `r2/audit_for_AP_r2.csv`.
- The production model (Groq gpt-oss-120b) is still untested; api.groq.com is blocked here.
- MINT's stored `prediction.direction` was in some cases re-judged after the event (its forecast note says so). That
  can only flatter MINT, so the comparison is conservative for the reader.
- Process note: a first scoring run used a shallow copy of the price history (278 events with prices) before the full
  history was fetched; it was discarded as a data error. No rule, horizon, cost or criterion was changed; that run
  also showed no significant result.
- Retrospective headlines are after the model's training cut-off, but the market regime was a single bearish one.

## 6. Shadow mode (running)
Scheduled task "MINT news reader shadow run", daily 03:17 UTC (08:47 India time), fresh session each time:
`r2/shadow/run_shadow.py prepare` reads MINT's live `seen_events.json` from main (read only), takes news events first seen
after 2026-12-21 07:58 UTC, runs the frozen reader and two blind auditors (third on disagreements), appends to
`r2/shadow/` and rescoring with `r2/score_r2.py`, commits to this branch only. Each answer is committed before its 24 h
price outcome exists. Forward reader records for other threads: `r2/data/reader_feed.csv` (retrospective) and
`r2/shadow/reader_feed.csv` (forward), keyed by publication time and asset, with the fixed call (+1, −1, 0 = abstain).

Next decision points: gate verdict at 200 fresh headlines (about 1–2 weeks at MINT's news rate); PR-1 rerun on forward
events once there are ≥ 100 forward reader calls, which also supplies the Phase 3 direction test.
