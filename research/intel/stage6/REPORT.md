# Stage 6: does event information predict BTC and gold over 1-10 days, beyond price-only models?

Paper research, free data, development period only (nothing dated 2025-07-01 or later). The design was fixed in `PREREG.md` before
any outcome was computed. Code: `events.py` (point-in-time surprise table), `gdelt_fetch.py`, `stage6.py`. Numbers: `results.json`.

## Plain-English summary
- **Nothing passed.** 16 pre-registered primary tests could be run. None is significant even before correcting for multiple
  tests: the smallest raw p is 0.15, and every Holm-adjusted p is 1.00.
- **Slow direction after genuine surprises (H1-H4): no.** None of these improves 1-10 day return forecasts over a trend +
  volatility model: the Kalshi-consensus surprise, positioning, the pre-event run-up, or the release-day reaction. Hit rates are
  40-55%, against baselines of 40-60%. With 43 events, all of this is within chance. Stage 5 found the surprise is priced within a
  minute; Stage 6 finds no slow drift afterwards either.
- **Event-day risk (H5): real, but not shown to beat a standard volatility model.** On BTC release days, realised variance was
  about 1.7× the HAR forecast (median ratio 0.99, against 0.31 on other days). Adding a release-day term still did not improve
  out-of-sample QLIKE significantly (p = 0.28). Gold release days were *not* more volatile than HAR expected.
- **News attention and tone (H6, H7; BTC only): no.** Abnormal "bitcoin" news volume does not improve next-day variance forecasts.
  Abnormal tone does not predict 1-10 day returns: hit rate 50.0% against a 51.2% baseline, and the trading rule loses 21 bp net
  per trade.
- **Context matching vs headline matching (H8): no shown advantage.** k-nearest neighbours on a context vector did not beat
  category averages. Direction: BTC −4%, gold −13% relative MSE. Magnitude: BTC +11% (p = 0.15, not significant), gold −2%.
  Neither method reliably beat the plain drift or price-only magnitude baselines. Directional rules from both lose money after costs.
- **Data bug in the shared point-in-time store (matters beyond this study):** Yahoo GC=F and DX-Y.NYB bars (`y_gold_fut`,
  `y_gold_fut_lh`, `y_dxy`, `y_dxy_lh`) are dated **one day early during US daylight-saving time**. The fetcher applied the
  fetch-time EST offset to 00:00 New York timestamps. As a result, Sunday bars appear, about two-thirds of Fridays are missing, and
  each summer bar becomes "available" about 21 h before its real close. That is a look-ahead leak. Daily-return correlation with
  GLD is 0.49 with the stored dates and 0.90 after the fix. Stage 6 corrects this locally (`dst_fix` in `stage6.py`). `pit.py`,
  `research/gold` and the Time Machine gold/DXY results are **not** corrected and should be re-run after a fix.

## Data used, and gaps
| Item | Status |
|---|---|
| Macro events | 86 development release days (41 inflation, 27 payrolls, 18 FOMC), 2022-02-10 to 2025-06-18. Matched to BTC: 86; gold: 85. Later half (from 2024-03-08): 43 per asset. |
| Prices | Yahoo BTC-USD (UTC days); Yahoo GC=F long history with the DST date fix. |
| Positioning | Binance funding proxy (from 2021-05); CFTC managed-money COT (dated by release time). |
| GDELT | Only `bitcoin` volume and tone were obtained (2017-01-01 to 2025-06-30, 20 missing days). From about 03:55 to 06:25 UTC on 2026-12-21, with requests spaced at least 10 minutes apart for the last 1.5 hours, the API answered only HTTP 429 or TLS connection resets, which looks like an IP-level block on the shared egress. **Not obtained:** btc_reg, btc_etf, btc_hack, gold, geo, cb, infl. |
| Consequences | H6 gold and H7 gold were **not tested**. H6/H7/H8 for BTC use the single `bitcoin` query instead of the pre-registered 4-query composite (a deviation). H8 gold uses macro events only. Tone series for queries other than `bitcoin` were not requested because no test uses them. |

## Primary results (later half, out-of-sample walk-forward; one-sided block bootstrap, 20-day blocks)
"Gain" = baseline loss minus model loss, as % of the baseline MSE (positive = model better); for H5/H6 it is the QLIKE difference.
The 95% CI is for the absolute gain.

| Test | n | Gain | 95% CI (abs.) | Hit model / base | raw p | Holm |
|---|---|---|---|---|---|---|
| H1 surprise → 5d return, BTC | 43 | +0.7% | [−1.5e-4, +2.4e-4] | 49% / 51% | 0.40 | 1.00 |
| H1 Gold | 43 | −0.8% | [−9e-6, −1e-6] | 40% / 47% | 0.99 | 1.00 |
| H2 surprise × positioning, BTC (vs H1) | 43 | −0.3% | [−2.2e-5, −1e-6] | 47% / 49% | 0.98 | 1.00 |
| H2 Gold | 43 | −1.9% | [−4.1e-5, +8e-6] | 42% / 40% | 0.82 | 1.00 |
| H3 pre-event run-up (vs generic reversal), BTC | 43 | −0.6% | [−7.9e-5, +2.5e-5] | 42% / 49% | 0.83 | 1.00 |
| H3 Gold | 43 | −1.7% | [−3.3e-5, +5.7e-6] | 51% / 42% | 0.85 | 1.00 |
| H4 day-0 reaction continuation (vs generic), BTC | 43 | −0.3% | [−2.0e-4, +1.9e-4] | 51% / 53% | 0.54 | 1.00 |
| H4 Gold | 43 | +2.1% | [−1.2e-5, +4.9e-5] | 53% / 53% | 0.18 | 1.00 |
| H5 release-day term in HAR, BTC (QLIKE) | 479 days | +0.0075 | [−0.017, +0.035] | – | 0.28 | 1.00 |
| H5 Gold | 328 days | −0.0036 | [−0.010, +0.004] | – | 0.85 | 1.00 |
| H6 GDELT attention in HAR, BTC (QLIKE) | 1551 days | −0.0005 | [−0.0018, +0.0008] | – | 0.75 | 1.00 |
| H6 Gold | – | not tested (no data) | | | | |
| H7 abnormal `bitcoin` tone → 5d BTC return | 1535 days | −0.2% | [−4.2e-5, +1.7e-5] | 50.0% / 51.2% | 0.76 | 1.00 |
| H7 Gold (geo attention) | – | not tested (no data) | | | | |
| H8 k-NN vs headline, BTC direction | 80 events | −4.1% | [−8.7e-4, +6.0e-4] | 48% / 43% | 0.69 | 1.00 |
| H8 BTC magnitude | 80 | +11.0% | [−1.8e-4, +7.8e-4] | – | 0.15 | 1.00 |
| H8 Gold direction | 43 | −13.3% | [−2.0e-4, +8e-6] | 33% / 40% | 0.96 | 1.00 |
| H8 Gold magnitude | 43 | −2.0% | [−8.2e-5, +5.4e-5] | – | 0.59 | 1.00 |

Holm correction across the 16 tested primaries. **PASS: none.** (`results.json` lists H6 gold and H7 gold under `not_tested`.)

## Secondary and diagnostic results (exploratory, not evidence)
- **Other horizons and lag robustness.** This covers horizons of 1, 3 and 10 days for H1-H4 and H7, plus the GDELT versions with
  one extra day of lag. Only 1 of more than 30 tests has raw p < 0.05: H2 BTC at 10 days, with a +9.2% MSE gain (raw p = 0.016,
  Holm-adjusted within the secondary family 0.53). That is consistent with chance.
- **H1 matched placebo.** Each event's forecast was applied to a random non-event day within ±30 days (500 draws). The observed BTC
  gain beats 74% of placebos (not significant); the observed gold gain beats only 6%.
- **Per category.** Correlation of the surprise with the 5-day residual (later half): BTC inflation −0.29 (n = 16), payrolls −0.10,
  FOMC −0.08; gold FOMC −0.34 (n = 10). The signs agree with the instant reaction, but n is far too small and nothing survives testing.
- **Brier skill vs baseline:** −0.04 to +0.02 for every event model, i.e. no probabilistic skill.
- **5-day variance (H5, H6):** no gain (QLIKE differences ≈ 0, p ≥ 0.44).
- **Value for volatility sizing:** std of r/σ̂ went from 1.084 to 1.078 (BTC, H5); no material change elsewhere.
- **In-sample correlation, NOT evidence:** surprise vs 5-day residual over all 86 events is −0.16 for BTC and −0.11 for gold.

## Tradable rules (later half, net of costs: BTC 0.10% per side, gold 0.12% per side, 5-day hold)
| Rule | n | Net bp/trade | 95% CI |
|---|---|---|---|
| H1 BTC (trade sign of β̂z, \|z\| ≥ 0.25) | 27 | −16 | [−208, +176] |
| H1 Gold | 27 | **−135** | [−190, −78] |
| H3 BTC / Gold | 43 / 43 | +24 / −49 | [−135, +167] / [−129, +31] |
| H4 BTC / Gold | 43 / 43 | +26 / −3 | [−198, +240] / [−66, +66] |
| H7 BTC (tone, non-overlapping trades) | 109 | −21 | [−164, +125] |
| H8 k-NN direction BTC / Gold | 80 / 43 | −81 / −84 | [−224, +54] / [−150, −14] |

Why gold H1 lost: the walk-forward β learned in 2022-23 that hawkish surprises push gold down over 5 days. It then met the 2024-25
gold bull market, in which gold rose after hawkish and dovish surprises alike. That is a regime and drift effect, not a reversal to
exploit. Flipping the sign after seeing this result would be in-sample fitting.

## Interpretation for MINT
1. **Will an event move the market?** Partly predictable. BTC release days carry clearly more realised variance than normal days
   (median realised/forecast ratio about 1.0, against about 0.3). But a release-day term did not beat HAR significantly
   out-of-sample on 43 events. Its gain over a good volatility model is unproven, even though scheduled-event risk remains the most
   plausible use of event information.
2. **Direction:** not predictable at 1-10 days on this data, whether from the surprise, positioning, the run-up, the day-0 reaction,
   news tone or context matching. Together with Stages 2 and 5 (instant pricing), this means MINT should not issue forced
   directional calls on events.
3. **Magnitude and duration:** the only hints are H8 BTC magnitude (+11%, not significant) and the release-day variance ratio.
   Both are worth a larger test on a longer event calendar, not a build.
4. **Opportunity left after detection:** for direction at daily horizons, essentially none after costs.
5. **Context vs headline matching:** richer context did not beat headline matching on this sample. With 43-80 test events, only
   large effects could pass, so the right reading is "no large effect", not "no effect".

## Completing the GDELT part later
The pipeline can be re-run. `python3 research/intel/stage6/gdelt_fetch.py` fetches only the missing files (≥ 30 s between calls,
then 10 min between retries). After that, `python3 research/intel/stage6/stage6.py` runs every pre-registered test, H6 gold and
H7 gold included, with no code changes. Holm must then be applied across all 18 primaries.

## Limits
- Power: 43 later-half macro events per asset, so only effects around a correlation of 0.35 or more were detectable.
- GDELT coverage is incomplete (7 of 8 queries missing), so the gold news hypotheses are untested. GDELT timelines are not true vintages.
- Gold entries at the GC=F close only approximate PAXG/perp execution, and the costs are assumptions.
- The Kalshi consensus uses hourly candles (it can be up to an hour stale), and the calendar starts in 2022.
