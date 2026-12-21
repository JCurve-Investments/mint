# Hybrid MINT: reconciliation of the two gap analyses (21 Dec 2026, HYB-0)

Sources:
- **Claude:** "MINT forward-prediction gap analysis and roadmap" (Claude Doc https://claude.ai/artifact/BxYPcJAmzr9JCmaKx2p3ed, 21 Dec 2026).
- **ChatGPT:** `MINT_Predictive_Intelligence_Gap_Analysis.md` (AP's upload). **Not yet received in this project.** Its
  numbers below are as AP quoted them on 21 Dec 11:03 UTC. Section 4 is filled in when the file arrives.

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

## 4. ChatGPT-only items (to fill when the file arrives)
- Independent economic anticipation engine: adopted as workstream WS-C (see ARCHITECTURE.md).
- Other recommendations: pending the file.
