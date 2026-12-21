# Hybrid MINT: reconciliation of the two gap analyses (21 Dec 2026, HYB-0)

Sources:
- **Claude:** "MINT forward-prediction gap analysis and roadmap" (Claude Doc https://claude.ai/artifact/BxYPcJAmzr9JCmaKx2p3ed, 21 Dec 2026).
- **ChatGPT:** "MINT Predictive Intelligence Gap Analysis and Roadmap" (pasted by AP, 21 Dec 11:28 UTC; audit of main at 0d23f435).

## 1. Agreement
Both reports find that MINT explains moves after the fact and does not anticipate them; that news acquisition, not AI
processing, is the measured delay; and that MINT needs expectations, an economic anticipation layer and one unified
model per asset.

## 2. Latency: ChatGPT's figures checked independently (repo `data/seen_events.json` at main 2533f81)
| Measure | ChatGPT (320 timestamp-valid forecasts) | Claude check (417 events, first_seen minus earliest_report) |
|---|---|---|
| Bitcoin median news-to-detection | 10.08 min (to forecast) | **8.6 min** (p25 3.8, p75 98) |
| Gold median | 71.74 min | **136.6 min** (p25 11, p75 846) |
| Combined | 42.15 min | 40 min (Intelligence V2 audit: 0.67 h) |
| Processing after detection | 14.77 s | not re-measured (consistent with pipeline design) |

The two agree on the shape: Bitcoin is fast, gold is slow, processing is negligible. Differences come from the unit
(forecast vs event) and sample window.

**Why gold is slower (source-level lags, n = 554 gold / 312 BTC source sightings):**
1. **Bitcoin's speed comes from social and exchange feeds, not news.** whale_alert (3.5 min), Binance announcements
   (3.5 min) and WatcherGuru (4.3 min) supply most fast BTC detections. BTC *news* sites are still slow: CoinDesk 88 min,
   The Block 72 min, Decrypt 97 min, Reuters 129 min.
2. **Gold has almost no fast feed.** 82% of gold sightings come from news sites read through Google News RSS `site:`
   searches: Kitco 756 min, Reuters 549 min, CNBC 999 min, Bloomberg 305 min, WSJ 103 min; gold.org 763 min.
3. **The Google News `site:` search is the bottleneck.** `common.approved_site_entries` groups 7 sites per query with
   `when:Nd`; Google indexes and ranks these results late and by relevance, so many stories surface hours after
   publication. This is an infrastructure choice, fixable without new cost: read the outlets' own RSS feeds and primary
   sources (BLS, Fed, Treasury, WGC, CME notices) directly.

**Time profile (gold, by week of first_seen):** week 45 (launch, 50 events) median 1,866 min; weeks 46-50 median
60-105 min. The launch week carried a backlog plus the old once-a-day gold search (`gold_news_every_hours` = 24, since
set to 0 in decision.py:105, "once a day made gold ~1 day late"). So ChatGPT's suspicion about the gold interval is
right for November; since mid-November gold's remaining gap (about 1-1.5 h vs BTC's 9 min) is the Google News
`site:` search and the lack of fast gold feeds.

**How much would lower latency help?** Evidence so far: Stage 5 found that even 1-minute entry after scheduled surprises
loses 15-22 bp net, and Stage 2 found 13% of the 24-hour move done at the median detection. So lower latency is expected
to help **risk flags and the "already priced" measure**, not direction profits. Workstream WS-B measures this directly
(share of the absolute move remaining vs detection delay, per asset) instead of assuming it.

## 3. Duplicates removed from the Claude roadmap
| Item | Status |
|---|---|
| H5 log-scale DVOL | **Already tested** in V3-VOL (branch claude/project-thread-oy4oqu): log-DVOL fails. Dropped. |
| "Start BTC trend / carry" | Already in forward tests (BM, BC, SH-1). Reused as components, not re-tested. |
| Reader direction veto | Already running forward as SH-1; reused, not duplicated. |
| Volatility / magnitude baselines | Reuse V2 range-HAR (BTC), EWMA (gold), MAG-1 M1 / EWMA-normal. No re-fit of specs already judged. |
| GDELT attention/tone | Tested in V3-VOL (fail). Not repeated. |

Kept as genuinely new: crowding -> crash probability (H1), taker-flow imbalance 4-12 h (H2), announcement-day premium (H3),
release-hour variance (H4, intraday), regime-conditioned sizing (H6), independent nowcast vs market expectations (A-tests),
forward option-surface and Kalshi collectors.

## 4. ChatGPT report: reconciliation
| ChatGPT point | Status in the hybrid plan |
|---|---|
| Key new question: predict the **distribution of the surprise before release** and beat the market's expectation; the Kalshi study (Stage 5) only tested trading after publication | **Agreed, not previously tested.** No branch has a pre-release surprise forecast test. WS-C pilot: CPI first, frozen distributions at T-24 h and T-30 min, scored by log score / CRPS on fixed bins vs the frozen Kalshi distribution and a simple nowcast baseline; second stage maps the surprise distribution to BTC/gold returns by integrating over scenarios |
| Second question: residual moves after fresh asset-specific primary announcements (SEC, ETF decisions, exchange notices, gold-specific releases) | Added to WS-B as a forward shadow (matched time-of-day/volatility controls); not back-testable for LLM-read text |
| Timestamp ledger (published, first observable, received, parsed, forecast frozen, sim eligibility, quote times; record gaps) | Adopted as the WS-B log schema |
| Never use GitHub Actions as a sub-minute event clock; local machine or a $5-15/month VM | Agreed on the clock. A VM is a cost and needs AP's approval; not requested until WS-B shows what primary sources can actually deliver |
| Gold scout 24 h interval as a cause of gold delay | Confirmed for launch week only (section 2) |
| decision.py forces up/down; library includes MINT's own events; market.py already uses volume, trade pressure, order book, COT | Agreed; same as Intelligence V2 audit. Hybrid retires forced direction from its own decision path (original engine untouched) |
| Execution realism: quote-based fills, spreads, latency | Daily hybrid uses the existing sim costs; intraday quote fills are WS-B/forward only |
| Priority labels are research priority, not predictive value; three separate prediction moments | Same framing as Claude section 3; kept |
| ~32 scheduled releases a year; forward proof takes years | Same power conclusion |
| Do not unlock holdout, change production, buy data or enable orders | Same rules (see PREREG_HYB1 disclosure of the FWD-HYB dry run) |

No ChatGPT item duplicates a completed experiment except the generic "positioning" and "regime" rows, which WS-D has now
tested as H1/H6 (0/11 Holm, research/hybrid/quant on claude/project-thread-m0xnfl).
