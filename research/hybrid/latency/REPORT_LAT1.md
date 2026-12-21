# LAT-1 report: why gold news is detected late, what fixes it, and what speed is worth (WS-B, 21 Dec 2026)

Pre-registration: PREREG_LAT1.md (b6646692f, amendment A1 802844f13), pushed before every result below.
Branch `claude/project-thread-tjn2iv`. Paper research only; nothing on main or in live settings was changed.
Historical results use 2020-01 .. 2025-06 (already-seen development data); holdout untouched; forward items are unseen.

## 1. Diagnosis (main@0773063 `data/seen_events.json`, 417 events, 9 Nov - 21 Dec 2026)
| Event delay (first_seen - earliest_report) | n | median | p75 | share <= 15 min |
|---|---|---|---|---|
| Bitcoin, all | 174 | 8.6 min | 97 | 60% |
| Gold, before 17 Nov 11:50 UTC | 58 | **1,357 min** | 5,619 | 10% |
| Gold, after 17 Nov | 185 | **71.5 min** | 271 | 30% |
| Gold after 17 Nov, stories < 24 h old | 170 | 57.6 min | 186 | — |

Candidate causes (pre-specified):
- **(a) Once-a-day gold search: supported, already fixed.** Until 17 Nov the cloud ran the gold news search every 24 h
  (`gold_news_every_hours` default 24); commit 9ac0ffaf3 set it to 0 (every run). The lead's 137 min and the launch-week
  1,866 min mix this period in. ChatGPT's 71.7 min matches the post-fix figure (71.5 min).
- **(b) Gold searches use a 7-day window: supported.** Gold queries run with `when:7d` and a 168 h age limit (the code path
  is the weekly summary), Bitcoin with `when:1d` / 24 h. The same outlets are 1.5-27x slower for gold than for Bitcoin
  (Bloomberg 178 vs 71 min, Reuters 217 vs 129, CNBC 700 vs 26, WSJ 81 vs 13). 23% of gold Google sightings are > 24 h
  old (Bitcoin 0%). Forward check, first 2 hours (interim): of 14 fresh (< 24 h) items returned by the bot's own gold
  queries with `when:1d`, **0** were returned by the identical query with `when:7d` (week-old and evergreen pages,
  e.g. 2017 MarketWatch fund pages, fill the 100-item feed).
- **(c) Google indexing lag per outlet: supported.** Even inside 24 h the gold Google path's median is 133 min; Bitcoin's
  Google path is also slow (79 min). Google News is the slow link for both assets.
- **(d) No fast gold feed: supported.** Bitcoin's 8.6 min comes from whale_alert / Binance / WatcherGuru (median 3.6 min);
  52 of 137 Bitcoin events were first seen there. Gold has only Fed Bluesky, Truth Social and WatcherGuru: 37 of 184
  gold events; 147 came first from Google (Kitco 147 sightings, median 279 min).
- **(e) Event definition: minor.** Late merges of old stories into an event inflate p75, not the median.

## 2. Direct feeds prototyped (collect.py, read-only, free; running every minute from 21 Dec 11:14 UTC)
Working from the research environment: **Kitco digest page** (Kitco News, Kitco NewsWire, Reuters "off the wire",
street talk; no official RSS, read from the page's embedded JSON), Federal Reserve press + speeches RSS, Treasury OFAC
RSS, World Gold Council RSS, ECB press RSS, mining.com RSS, and the bot's own Google gold queries in both windows.
Blocked by the sites themselves: CNBC and FXStreet RSS (HTTP 403 to cloud IPs), BLS (403; BLS release times are
known from its calendar, so the value is captured at the scheduled time). MarketWatch moved to a Dow Jones host (not
requested). Ledger per amendment A1: forward/event_log.csv (unavailable fields blank, listed in `gaps`).
Release watcher (1-second polling, FL-2) scheduled for BEA GDP + PCE, 23 Dec 13:30 UTC.

## 3. What speed is worth (scheduled releases, 1-minute Binance data; PAXGUSDT as the gold proxy)
ER(d) = share of a release's **excess** variance (event minus same-clock control weeks) still ahead after delay d.
CPI, NFP and FOMC 2020-01 .. 2025-06: 175 BTC events, 152 gold events (gold from Sep 2020). 90% bootstrap CIs.

| Delay | BTC ER 24 h | BTC ER 4 h | Gold ER 24 h | Gold ER 4 h |
|---|---|---|---|---|
| 1 min | 0.98 | 0.95 | 0.99 | 0.97 |
| 9 min (BTC today) | 0.92 [0.73, 0.96] | 0.79 | 0.91 | 0.80 |
| 30 min | 0.86 | 0.64 | 0.85 | 0.66 |
| 60 min | 0.80 | 0.46 | 0.79 | 0.50 |
| 137 min (gold, lead's figure) | 0.69 | 0.19 | 0.67 [0.15, 0.80] | **0.20** [0.10, 0.27] |

Pre-registered tests (24 h horizon, Holm over 4): **all pass.** L1-gold: moving gold from 137 to 1 minute recovers
32% of the release's 24 h excess variance (90% CI lower bound 0.19, Holm p 0.024); on the 4-hour horizon it recovers
77%. L1-btc: 9 -> 1 minute recovers 6% (24 h) / 16% (4 h). L2: risk is still ahead at today's delays for both assets.
Placebo (non-release weeks) is centred near 1 with wide CIs: no artefact found.

**Reading:** a gold event detected at 71-137 minutes has already released most of its first-hours risk; detected within
~10 minutes, about 80% of it is still ahead. That is the value for **risk flags, sizing and the "already priced" measure**.
It is not a direction result: D7-D9 showed the sign is priced inside the first minute, and LAT-1 did not test direction.
Caveat: the curve comes from scheduled macro releases; unscheduled gold stories may decay differently (FL-3 forward).

## 4. Walk-forward component (out/forecasts_<asset>.csv, models `lat_er` and `lat_er_frozen`)
`done_frac` for the release in the 24 h before each 00:00 UTC decision. **Gate L3 fails on the primary 24 h horizon for
both assets** (yearly curve error BTC 0.14, gold 1.51 vs 0.10 limit; the 24 h excess variance is too small and noisy per
year). Secondary 4 h curve: gold passes (0.088), BTC fails (0.24) — exploratory only. So HYB-1 should not use
`done_frac` as a daily input; the latency value enters as an intraday risk rule (section 5), not a daily feature.

## 5. Recommendations (need AP's approval before anything changes on main)
1. **Gold breaking-news search on a 24-hour window** like Bitcoin (`when:1d`, 24 h age), keeping the 7-day search only for
   the weekly summary. Expected effect: removes the stale-page crowd-out; free; one-line change in gold_scout/pipeline.
2. **Add direct gold feeds to the live bot:** Kitco digest (includes the Reuters wire), Fed, Treasury, WGC, ECB,
   mining.com. These bypass Google's indexing lag. With the bot's 5-minute Actions cadence the expected detection delay
   is ~5-10 minutes (ER 4 h ~0.8 instead of ~0.2). FL-1 measures this forward before any claim.
3. **No VM needed now.** Most of the value is in going from hours to minutes, which the existing free 5-minute schedule
   achieves with direct feeds. Sub-minute capture (FL-2) matters only for scheduled releases and is measured on 23 Dec
   from a scheduled cloud session; revisit the $5-15/month VM only if FL-2 and FL-1 show a gap that 5 minutes cannot close.

## 6. Forward schedule
- Collector: daily scheduled task 12:47 UTC, ~3 hours (covers 08:30 ET releases and the US gold session), until
  31 Jan 2027; plus this session's continuous run while it lasts. FL-1 verdict at 30 matched gold stories or 31 Jan 2027.
- FL-2: BEA 23 Dec 13:30 UTC; CPI/NFP/FOMC dates added as the calendar reaches them.

Files: diagnose.py, collect.py, release_watch.py, value.py, analyse_forward.py; out/ (diag_*, er_curve_*, tests*,
curve_*, L3_*, forecasts_*, events_*, fl1_interim.json); forward/ (items, polls, runs/, releases/, event_log.csv, RUNBOOK.md).
