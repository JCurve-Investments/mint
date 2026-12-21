# FOMC "causal intelligence" pilot: independent validation
21 Dec 2026. Research only, paper only. Branch `claude/project-thread-kbd9og` (from `chal`). Holdout (>= 2025-07-01) never downloaded or scored.
Pre-registration: `PREREG.md` (FOMC-CAUSAL-VAL-1), committed and pushed before sections B and C were run.

## Verdict
**Not validated.** The pilot's own careful conclusion holds, and the one candidate it kept (gold, 5 sessions) does not survive checking:
- It fails in an earlier, unstudied era (2008–2014): split Brier .2637 vs market-only .2483, 50% hit rate, −0.57% per trade. H-C1 fails (Holm p = 0.83).
- It only works at exit horizons of 4–5 sessions. At 3, 6 and 7 sessions the split model is as good or worse than the simpler ones.
- Shifting gold dates by one day (the pit.py DST bug) flips it: split .2599 vs market .2479.
- 16% of random policy/information relabelings do as well as the real split (placebo test), so the split adds nothing measurable beyond noise.
- No test passes the pilot's gate (beat both raw-news and market-only with an interval excluding zero) after Holm.

## A. Replication (pilot protocol, written from its text alone)
| Test | Train/Test | Market Brier | Raw Brier | Split Brier | Split hit | Net/trade | Holm p |
|---|---|---:|---:|---:|---:|---:|---:|
| BTC 1 session | 47/36 | .26759 | .25734 | .26846 | 41.7% | −0.29% | 1.00 |
| BTC 5 sessions | 47/36 | .26829 | .27243 | .27759 | 38.9% | −0.36% | 1.00 |
| Gold 1 session | 47/36 | .27282 | .27465 | .27151 | 47.2% | −0.31% | 1.00 |
| Gold 5 sessions | 47/36 | .23617 | .23583 | .23201 | 63.9% | +0.37% | 1.00 |
| BTC 24h (Kraken) | 14/12 | .28096 | .27311 | .29377 | 50.0% | +0.01% | 1.00 |
| BTC 5h (Kraken) | 14/12 | .24294 | .23572 | .23068 | 50.0% | −0.20% | 0.05 |

- Event counts match the pilot (47 train, 36 test). JK labels the 3 Mar 2020 emergency cut "Scheduled"; it was dropped.
- The hourly BTC rows match the pilot almost exactly. The daily rows match in sign and ranking but not to the 3rd decimal, because the pilot leaves the feature date and volatility definition open. Same conclusion either way.
- BTC 5h is the only row near significance: 12 events, all models made the same trades, and it lost money. Not meaningful.
- Gold hourly: 3 training events, so no model (same as the pilot).

## B. Robustness of the gold 5-session candidate
| Variant | Market | Raw | Split | Hit | Net/trade |
|---|---:|---:|---:|---:|---:|
| Baseline | .2362 | .2358 | .2320 | 63.9% | +0.37% |
| Features from the day before | .2504 | .2513 | .2457 | 55.6% | +0.27% |
| C = 0.01 | .2463 | .2465 | .2457 | 52.8% | −0.18% |
| C = 1.0 | .2327 | .2312 | .2228 | 72.2% | +0.59% |
| pit.py DST-bug dating | .2479 | .2463 | .2599 | 55.6% | +0.05% |
| Exit 3 sessions | .2759 | .2817 | .2817 | 38.9% | −0.43% |
| Exit 4 sessions | .2402 | .2322 | .2284 | 58.3% | +0.10% |
| Exit 6 sessions | .2493 | .2495 | .2632 | 50.0% | −0.08% |
| Exit 7 sessions | .2405 | .2478 | .2597 | 54.3% | +0.14% |
No variant gives an interval that excludes zero against both baselines.

## C. Earlier-era out-of-sample (train 2001–2007, test 2008–2014, 56/56 events)
| Test | Market | Raw | Split | Hit | Net/trade | Holm p |
|---|---:|---:|---:|---:|---:|---:|
| Gold 5 sessions (H-C1) | .2483 | .2630 | .2637 | 50.0% | −0.57% | 0.83 |
| Gold 1 session (H-C2) | .2437 | .2443 | .2419 | 55.4% | −0.07% | 0.60 |
Caveat: 2009–2014 was the zero-lower-bound era, when short-rate surprises were small. That weakens, but does not rescue, the candidate.

## Data-dating check (pit.py bug)
The pilot does not use pit.py and dates gold in New York time, which is correct. This replication does the same from Yahoo's `exchangeTimezoneName`. The bug does matter if anyone re-runs this through pit.py: it changes the gold 5-session answer from "best" to "worst" (table B).

## Potential
- **As a direction predictor: low.** Eight scheduled FOMC meetings a year is too few. The bootstrap spread here implies roughly 125 test events (about 16 years of meetings) to confirm a Brier gain of 0.004. A forward test on new events cannot answer the question in a useful time.
- **Still worth a look, untested here:** use FOMC surprise size as a *risk/volatility* input (expected move size after the event, position scaling, abstaining), which fits the Intelligence V2 "event-risk" direction. The immediate announcement-window reaction (minutes to hours) is also a different and better-documented effect than the slow multi-day drift tested here. Both need their own pre-registration.
- Recommendation: do not freeze the gold 5-session candidate for forward testing; archive it as "not confirmed".

## Files
`fetch.py` (free data, truncated at 2025-06-30), `replicate.py` (section A), `robustness.py` (B, C), `out/*.json`, `out/test_*.csv`, `data/` (raw inputs; JK data CC BY 4.0).
