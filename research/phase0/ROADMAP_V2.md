# Intelligence V2 roadmap, revised after Phase 0 (21 Dec 2026). For approval; nothing built yet.

## What changes from the 21 Dec report
The earlier plan made "no directional view" the default and treated direction as finished unless one test (news-filtered
momentum) rescued it. Phase 0 changed no verdict, but it showed two things: our data had errors that moved results in both
directions, and every negative result so far was underpowered (43–80 events per asset). So V2 now develops **three
capabilities side by side, each with its own data, models, scorecard and gate**. None is dropped because another is
stronger, and none is adopted without passing its own test.

| Track | Question | Best evidence today | Main gap |
|---|---|---|---|
| **D: Direction** | Which way over 1 day to 1 month? | BTC 1-month momentum alpha +20.5%/yr [+2.6, +37.9]; gold MA 50/200 positive in both samples (fails gate) | Small event samples; no slow-moving positioning or flow data |
| **M: Magnitude** | How big will the move be after an event or in the next N days? | Release days ≈1.7× BTC variance; high-impact news 1.64× in the first hour; context hint +11% (p 0.15) | Few labelled events; no implied volatility |
| **V: Volatility** | How volatile will the next day / week be? | Highly forecastable in literature and our HAR work | Release-day and news terms not yet significant over HAR |

## Shared foundations (built once, used by all three tracks)
1. **Point-in-time data, expanded with the free sources you approved** (no purchases). Each enters the store only with an
   `available_at` rule and a leakage test, like the Phase 0 fix.
   - Deribit DVOL (BTC implied volatility, 2021+): V and M.
   - Binance and Bybit funding and open interest (multi-year): D (crowding), V.
   - ALFRED first-release macro: D and M for gold.
   - GPR geopolitical risk index: D and V for gold.
   - World Gold Council ETF flows: D for gold.
   - GDELT attention and tone (once the rate limit allows): M and V; D for H7.
   - Reachability checked 21 Dec (research/phase0/network/FREE_SOURCES.md on claude/project-thread-2sv2g7): Deribit DVOL
     from 2021-03-24; Binance via bulk files (funding from 2020-01, open interest and long/short from 2020-09; REST API
     geo-blocked); Bybit geo-blocked (not needed); ALFRED vintages and GPR daily (1985+) work; WGC files need a free sign-in.
   - Bigger event calendar: Kalshi 2021+, FOMC, CPI, payrolls, plus crypto-specific events, to lift event counts.
2. **The AI as a reader, not a forecaster.** Turns each headline into a structured record: event type, source tier, novelty,
   numbers, scheduled or surprise, surprise vs consensus, move already done since publication. Gate: ≥ 90% correct on
   event type and novelty in a 200-headline hand check. Feeds all three tracks. Tested forward only on history after the
   model's training cut-off (memorisation risk).
3. **One scorecard per capability**, frozen at forecast time and shown against simple benchmarks:
   - D: hit rate and Brier score vs always-up, always-down and drift;
   - M: error of predicted absolute move vs a volatility-only forecast;
   - V: QLIKE and calibration vs HAR / EWMA.
   (A website display change needs your approval.)
4. **Research discipline unchanged:** pre-register each test, chronological walk-forward, development period only, Holm
   correction per track, holdout opened once at the end.

## Track V: Volatility (start first: strongest base)
- Baseline: HAR and EWMA per asset.
- Candidate terms, each admitted only by walk-forward QLIKE gain after Holm: calendar (release days, FOMC), DVOL (BTC),
  funding and open-interest changes, GDELT attention (H6), GPR (gold), reader-based news intensity.
- Output: calibrated probability of a move larger than X% within N hours; expected range.
- Gate: beats HAR out of sample; calibration slope 0.8–1.2.

## Track M: Magnitude
- Target: absolute move after a detected event, measured from detection (what MINT could actually trade), in units of the
  volatility forecast from Track V.
- Models: event-study table (event type × surprise size × market state), k-nearest-neighbour context matching (H8 retest
  with 3–5× more events), quantile regression.
- Gate: lower error than the volatility-only forecast, Holm-corrected; separate verdict per asset.

## Track D: Direction (kept alive, tested properly)
Pre-registered candidates, each a separate test:
1. **Trend core:** BTC 1-month momentum (already in forward test as BM); gold MA 50/200 retested on 2000–2019 plus dev with
   the corrected data.
2. **News-filtered momentum:** stay out of a trend when a novel, high-impact counter-event appears.
3. **Positioning and flow extremes:** funding/open-interest crowding (BTC), COT and ETF flows (gold), as contrarian or
   confirming signals, multi-day horizons.
4. **Surprise direction at slower horizons with bigger samples:** H1–H4/H7 re-run with the enlarged event calendar.
5. **Causal shock classification (added 21 Dec at your request).** The independent Causal Intelligence pilot found gold
   5-session accuracy 61.1% (+0.384% per trade) after FOMC days split into policy vs information shocks. An independent
   re-test (research/causal_pilot, branch claude/project-thread-kbd9og) reproduced it (63.9%) but it failed 2008–2014
   (50%, −0.57%), only worked at 4–5 day exits, and reversed with a one-day date shift. Kept as an unproven lead with a
   forward check on new FOMC events. The idea is widened with 10× more events: Fed, CPI and payroll days 2000–2025,
   classified by the joint reaction of stocks and 2-year yields, scored with fixed economic signs per asset
   (gold: real yields, dollar, safe haven; BTC: liquidity, risk appetite). Pre-registered in research/v2/PHASE1_PREREG.md.
6. **Fresh gold factor signs:** Phase 0 showed the pre-registered signs for "calm" and "VIX calm" losing money with intervals
   below zero. The opposite signs cannot be adopted after the fact; they become new pre-registered hypotheses, tested on
   the 2000–2019 sample first and then on dev.
- Gate per candidate: Brier skill > 0 vs drift and alpha CI > 0 after costs, Holm-corrected within the track.
- Default output stays "no view" for a situation until a candidate covering it has passed; that is a scored abstention, not
  an abandoned capability.

## Phases and gates
| Phase | What | Gate | Time |
|---|---|---|---|
| 0 (done except GDELT) | Date fix, audit, re-runs | Tests pass; verdicts recorded | — |
| 1 | Data additions, reader, the three tracks' models, offline on `chal` | Each data source: leakage test. Reader: ≥ 90%. Each track: its own walk-forward gate | 2–3 weeks |
| 2 | Time Machine: apply V and M to sizing and stops of trend and carry; D candidates as their own strategies; learning vs frozen twin | Sharpe and drawdown better than exposure-matched benchmarks, block-bootstrap CI > 0. Holdout used once at the end | 1–2 weeks |
| 3 | Forward paper, alongside the current system; new portfolios only, originals untouched | Pre-set per track: QLIKE beats HAR; magnitude error beats vol-only; direction Brier skill > 0 on ≥ 100 fresh forecasts | 8–12 weeks |
| 4 | Your decision on adoption, per track | You approve each track separately | — |

## Decisions for you
1. Approve this roadmap (or change it) before Phase 1 starts.
2. Approve "Merge claude/timemachine-datefix" to publish the corrected gold Time Machine run.
3. Later: website scorecard changes, and any new forward portfolio.
