# V3-VOL: can MINT forecast Bitcoin and gold volatility better? (21 Dec 2026)

Pre-registration: `research/v3vol/PREREG.md` (V3-VOL). The main text was committed in 7bbddc07b, before any result.
Addenda A and B are in 8ee28ca3e, C and D in the next two commits (all before the outcomes they cover). Branch: `claude/project-thread-oy4oqu`.
Everything here uses development data only, up to 2025-06-30. The holdout was never read. It is research only, and
nothing was merged.

## Bottom line
- **No new volatility model beats the previous best, for either asset.**
  - For Bitcoin, the best model is still the V2 range-based HAR. It was found in V2-P1 and is not new here.
  - For gold, nothing beats current MINT's EWMA forecast.
- The ideas that the literature suggests all fail on next-day accuracy:
  - log-HAR on 5-minute realised volatility;
  - down-move (leverage) terms;
  - implied volatility on a log scale;
  - funding, open interest, volume and liquidity;
  - VIX and scheduled events.
  - A full model that combines all of them does worse than the best simple baseline.
- **Gold implied volatility (GVZ) is the only real lead, and it is not proven.**
  - It improves the log-HAR in every sub-period.
  - The formal pass relies on a GVZ close that comes after the gold settlement price.
  - Used one day later, as it would have to be in practice, the gain halves (+0.025, p 0.014) and fails the Holm correction.
  - On a separate window that no earlier test had scored (2009–2012), adding GVZ to the range-HAR also falls short (p 0.08).
- **News flow does not help.** GDELT attention and tone add nothing for Bitcoin and make gold forecasts worse, both on
  top of the simple model and on top of the full model (0/4 tests). MINT's own AI reader cannot be back-tested; its
  forward check found no link to bigger moves either.

## 1. What was tried (18 model configurations, 16 + 4 pre-registered tests; Holm 1.00 for every test except T6)
| Test | Comparison | Asset | QLIKE gain (+ = better) | raw p | Verdict |
|---|---|---|---|---|---|
| T1 | log-HAR (5-min RV) vs previous best (range-HAR) | BTC | −0.051 | 0.97 | fail |
| T2 | log-HAR (Parkinson) vs previous best | gold | −0.041 | 0.91 | fail |
| T3/T4 | + leverage (down moves) | BTC / gold | −0.007 / −0.003 | 0.77 / 0.96 | fail |
| T5 | + log DVOL | BTC | −0.012 | 0.83 | fail |
| T6 | + log GVZ | gold | +0.035 (lagged one day: +0.025, p 0.014, Holm 0.22) | <0.001 | formal pass (Holm <0.01), but timing-contaminated: see above |
| T7/T8 | + funding, OI, volume / gold volume | BTC / gold | +0.005 / −0.031 | 0.20 / 1.00 | fail |
| T9/T10 | + VIX, event day (+ GPR for gold) | BTC / gold | −0.015 / +0.004 | 0.96 / 0.13 | fail |
| T11/T12 | + news (GDELT attention, tone) | BTC / gold | +0.001 / −0.022 | 0.51 / 0.96 | fail |
| T13/T14 | news on top of full model C7 | BTC / gold | +0.004 / −0.023 | 0.29 / 0.94 | fail |
| T15/T16 | full model C7 vs best baseline | BTC / gold | −0.030 / −0.025 | 0.83 / 0.87 | fail |
| S1–S4 | stage 2, never-scored windows | | S1 +0.027 (p 0.08), S2 +0.046 (p 0.03), S3 −0.17, S4 +0.003 | | 0/4 after Holm |

QLIKE is scored against the next session's squared return.
- The bootstrap uses blocks of 20 sessions.
- Scoring runs from 2013 for gold and from 2020 for Bitcoin, or later where a term starts later.
- Holm p values are in `out/results.json` and `out/stage2.json`.

## 2. Why the "better" models lose
- **Log models smooth away spikes.** The QLIKE loss punishes under-forecasting a big day. Log-HAR forecasts are
  smoother and badly calibrated in level: the standard deviation of r/σ̂ is 1.21 for Bitcoin (too low on big days)
  and 0.83 for gold (too high), against an ideal of 1. The range-HAR reacts faster.
  - Log-HAR *does* rank calm against busy days slightly better. Its correlation of log forecast with log outcome is 0.26
    against 0.25 for the range-HAR on Bitcoin.
  - Its gold 21-day forecasts are also the best-correlated (0.60).
  - Its level calibration is worse, and calibration is what sizing uses.
- **Many terms lose on crash days.** This repeats the V2-P1 DVOL finding: terms help on a typical day but lose on rare
  large moves.
- **The horizon matters.** At 21 sessions, C7 is the best gold model in QLIKE terms (−8.292 against −8.284 for the
  range-HAR). That is only 144 non-overlapping windows, and it is descriptive, not a test. It is a lead for monthly sizing.

## 3. Current vs improved, for the comparison table
These are 1-session forecasts over 2020-01 to 2025-06 on the same rows, against the next-session r². They come from
`out/metrics.json`.

| Asset | Metric | Current MINT (EWMA20) | Improved (nominated) | Improvement |
|---|---|---|---|---|
| BTC | QLIKE (lower = better) | −5.845 | −5.896 (range-HAR) | +0.050, CI90 [0.018, 0.087], p 0.007 |
| BTC | corr(log forecast, log r²) | 0.222 | 0.246 | +0.024 |
| BTC | sd of r/σ̂ (ideal 1) | 1.078 | 1.095 | ≈ |
| gold | QLIKE | −8.123 | −8.123 (EWMA20, unchanged) | 0 |

The Bitcoin improvement is the V2-P1 finding, re-scored. In V2-P2, using it for sizing did not beat EWMA sizing in P&L.
For gold the range-HAR also scores better than EWMA over 2020–2025 (−8.142 vs −8.123), but it failed its own test in V2-P1
(Holm 0.22), so the rule keeps EWMA.

## 4. Does MINT's news intelligence improve volatility forecasts?
- **MINT's own AI reader (V2-R2) cannot be back-tested.**
  - It has existed only since November 2026, which is inside the locked holdout.
  - No LLM can run in the research container.
  - The reader thread's pre-registered check P4 found that its "new real event" headlines were **not** followed by
    bigger 24-hour moves (median 0.88 against 0.91 volatility units, p 0.95).
- **GDELT news flow** (attention and tone for the asset, plus theme attention) was tested historically as a generic
  proxy (2017-01 to 2025-06-14; GDELT returns nothing later in one call).
  - Bitcoin: own attention, tone, tone change. The regulation/hack theme queries never returned (addendum D).
  - Gold: own attention, tone, tone change, plus war, central-bank and inflation attention (keyword versions, addendum
    C), lagged one day because GDELT days end after the gold close.
  - Result: Bitcoin +0.001 alone (p 0.51) and +0.004 on top of the full model (p 0.29); gold −0.022 and −0.023 (worse).
    News flow carries no next-day volatility information beyond prices here.
- **Forward-only test (proposal).** Freeze the nominated model. Each day, add the reader's count of new, unscheduled,
  high-relevance events for the asset as one extra term. Compare out-of-sample QLIKE after at least 250 forward days.
  The bar is the same as here.

## 5. What would be worth trying next (not tested)
- A forward check of gold GVZ, lagged one day, at 5–21-day horizons. The magnitude thread saw the same lead at 5 days.
- Forecast combination weighted by recent loss, instead of equal weights. The equal-weight version (S3, S4) failed.
- Monthly-horizon vol targeting for gold using C7, which needs its own pre-registration.

## 6. Files
- `PREREG.md`: the pre-registration and its addenda.
- `study.py`: the 16 tests and the forecast export.
- `stage2.py`, `robust.py`, `metrics.py`.
- `binance_rv.py` and `gdelt_fetch_vol.py`: data fetchers.
- `data/`: the 5-minute RV daily file, GVZ, and the GDELT series.
- `out/`: the results.
- `../v3/vol/out/forecasts_<asset>.csv`: panel forecasts for the unified thread.
- `out/bugged_first_run/`: the first run, which had a scoring alignment error (addendum A). Do not quote it.

Sources: Corsi (2009) *J. Financial Econometrics*. Patton & Sheppard (2015) *REStat*. Bollerslev, Patton & Quaedvlieg
(2016) *J. Econometrics* 192 ([link](https://econpapers.repec.org/RePEc:eee:econom:v:192:y:2016:i:1:p:1-18)). Patton
(2011) *J. Econometrics*. Gold GVZ and HAR in *Finance Research Letters* 35 (2020)
([link](https://ideas.repec.org/a/eee/finlet/v35y2020ics1544612319305793.html)). Implied vol and jumps for gold futures
([link](https://scholars.ln.edu.hk/en/publications/the-information-content-of-implied-volatility-and-jumps-in-foreca/)).
Bitcoin HAR studies ([Nottingham](https://eprints.nottingham.ac.uk/57681),
[Pretoria](https://repository.up.ac.za/handle/2263/84189)). News and RV: Caporin & Poli (2017)
([link](https://www.research.unipd.it/retrieve/e14fb26a-3db7-3de1-e053-1705fe0ac030/2017_CaporinPoli_Econometrics.pdf)),
Rahimikia, Zohren & Poon ([arXiv 2108.00480](https://arxiv.org/pdf/2108.00480v5)), attention/sentiment HAR
([arXiv 2503.19767](https://arxiv.org/pdf/2503.19767)).
