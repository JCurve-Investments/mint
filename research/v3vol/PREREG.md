# V3-VOL pre-registration: improving Bitcoin and gold volatility forecasts (written 21 Dec 2026, before any outcome)

Owner: thread "Improve volatility prediction". Branch `claude/project-thread-oy4oqu` (from `claude/project-thread-1d7oe9`).
Hard rules: paper only, free data only, development data only (everything dated 2025-07-01 or later is locked and never
read), Holm correction, no change to the engine, the frozen trial or the portfolios.

## 0. What is already known (research/v3/DO_NOT_REPEAT.md section C, research/v2/p1/out/vol.json)
- V2-P1 baseline HAR on |r| (linear, levels). Range-based (Parkinson) HAR passes for BTC (Holm 0.008), not for gold
  (raw p 0.036, Holm 0.22). It is the **previous best** model and is not re-tested as such.
- Failed: event-day dummy, DVOL **linear** term (blows up on crash days), funding level, GPR, GDELT attention for BTC
  (Stage 6 H6). Untested: log-scale implied vol, OI, volume/liquidity, funding changes, gold implied vol (GVZ), gold news.
- Better forecasts did not improve P&L against EWMA sizing (V2-P2 G1). This study is about forecast accuracy; P&L use is
  the unified thread's job.

## 1. Literature that motivates the design (summary; sources in REPORT.md)
- Corsi (2009) HAR-RV; log-HAR is the standard robust variant. Patton & Sheppard (2015) semivariances / leverage
  (Corsi & Renò 2012). Bollerslev, Patton & Quaedvlieg (2016) HARQ. HAR on realised measures beats daily GARCH, mostly at
  short horizons.
- Implied vol carries information beyond HAR for gold (GVZ studies on gold futures, e.g. Finance Research Letters 2020) and
  for Bitcoin (jump/implied-vol HAR studies).
- News attention/sentiment adds to RV forecasts in several equity studies (Caporin & Poli 2017; Rahimikia, Zohren & Poon
  2021), with mixed evidence for news **volume** alone.
- Patton (2011): QLIKE is robust to a noisy but unbiased variance proxy, so r² is a valid target.

## 2. Data (all free; point-in-time rules)
| Series | Source | Start | Known for forecasting the session after day t |
|---|---|---|---|
| BTC daily OHLC | store `y_btc` (Yahoo, UTC day) | 2014-09 | close of t |
| BTC 5-minute realised variance, semivariances, quarticity, volume, taker-buy volume | Binance Vision spot klines BTCUSDT (`binance_rv.py` → `data/btc_rv_daily.csv`) | 2017-08-17 | UTC day t |
| Gold futures OHLC | store `y_gold_fut_lh` (Yahoo GC=F, DST-fixed) | 2000-08 | close of t |
| DVOL | store `d_btc_dvol_1d` | 2021-03-24 | close of t (00:00 UTC) |
| GVZ (CBOE gold ETF vol index) | Yahoo ^GVZ (`data/gvz_daily.csv`) | 2008-06-03 | close of t (16:15 NY, before the GC=F close) |
| VIX | store `y_vix_lh` | 2000 | close of t |
| Funding (8h), OI | store `b_btc_funding_8h_v`, `b_btc_oi_1d` (Binance Vision) | 2020-01 / 2020-09 | day t, per `available_at` |
| FOMC/CPI/NFP dates | store `e_*_release` | 2000 | known in advance |
| GPR daily | store `g_gpr_1d` | 1985 | per `available_at` |
| GDELT DOC 2.0 attention (% of monitored articles) and tone | `gdelt_fetch_vol.py` (Stage 6 queries + gold tone) | 2017-01 | BTC: UTC day t. **Gold: UTC day t−1** (GDELT day t runs to 24:00 UTC, after the gold close) |

## 3. Targets, losses, statistics
- **Session return** r_{t+1} = log close-to-close return of the next session (BTC: UTC days; gold: GC=F sessions).
- **Primary target**: r²_{t+1}; **loss** QLIKE = log h + r²/h (h = forecast variance). Secondary (reported, not tested):
  BTC QLIKE against the 5-minute RV, MSE, Mincer–Zarnowitz slope and R² (calibration), 5- and 21-session horizons.
- **Test**: paired loss differential (base − candidate), moving-block bootstrap (block 20, 5,000 resamples, seed
  20261221), one-sided p = share of resampled means ≤ 0 (`research/v2/p1/common.block_boot_p`). **Holm across all 16 tests
  in section 5.** Pass = Holm p < 0.05.
- **Fitting**: walk-forward, expanding window, refit every day (OLS), first forecast after 250 usable rows. A model with a
  term that starts later than the prices is compared with its base fitted **on the same rows** (as in V2-P1).
- **Scoring windows**: gold from 2013-01-02, BTC from 2020-01-01 (or later where a term starts later), to 2025-06-30.

## 4. Models
Realised measure m_t: **BTC** = 5-minute RV (Yahoo Parkinson variance on the rare days with fewer than 200 bars);
**gold** = Parkinson variance ln(H/L)²/(4 ln 2); on invalid days (H ≤ L or missing) the median of the previous 22 valid
values.

**Baselines**
- B0 **Current MINT**: EWMA, half-life 20 sessions (`sim.ewvol`), h = EWMA variance.
- B1 HAR-abs (V2-P1 baseline). B2 **previous best**: V2-P1 range HAR (Parkinson, linear, |r| units, h = f²·π/2).
- B3 GARCH(1,1) and B4 GJR-GARCH(1,1), Student-t, zero mean, MLE refit every 22 sessions on the expanding window.

**Candidates** (log-HAR family; regression of log m_{t+1} on the terms below, OLS)
- C1 **log-HAR**: [1, log m_t, log mean5 m, log mean22 m].
- C2 C1 + leverage: [min(r_t, 0)/σ̄_t, mean of the last 5 values of min(r, 0)/σ̄], σ̄_t = √(mean22 m).
- C3 C1 + implied variance: BTC log((DVOL/100)²/365); gold log((GVZ/100)²/252).
- C4 C1 + positioning and liquidity. BTC: |funding| (day-t mean of 8h rates, % per year), |funding_t − funding_{t−7}|,
  log(OI_t/OI_{t−7}), log(quote volume_t / mean22 quote volume), |taker-buy share_t − 0.5|. Gold: log(volume_t / mean22
  volume) (zero volume → missing).
- C5 C1 + macro/cross-asset: log((VIX/100)²/252), scheduled event on the forecast day (FOMC/CPI/NFP), gold also GPR
  abnormal level (as V2-P1 V5).
- C7 **full conventional**: C1 + C2 + C3 + C4 + C5 terms together.
- N **news** (GDELT): own-asset attention abnormal log((a_t+0.001)/(mean90 a+0.001)), own-asset tone, tone minus its
  90-day mean; theme attention abnormal (same formula) — gold: armed conflict, central bank, inflation; BTC: regulation,
  hack. Gold uses day t−1 values (section 2).
- **Back-transform** of every log model: m̂ = exp(fit + s²/2), s² = training residual variance; forecast of r² is
  h = k·m̂ with k = Σ r²_{s+1} / Σ m̂_{s+1} over training rows (expanding ratio; converts the realised measure to the
  close-to-close scale). The same k-scaling applies to every log model.
- Multi-session forecasts (5, 21): the same regressions with target log mean m over the next h sessions (direct), only
  pairs whose window ended by t enter the fit. EWMA is flat; GARCH iterates its recursion.

## 5. Tests (family V3, 16 tests, Holm)
| # | Comparison | Asset | Question |
|---|---|---|---|
| T1/T2 | C1 vs B2 | BTC / gold | Does log-HAR on the best realised measure beat the previous best? |
| T3/T4 | C2 vs C1 | BTC / gold | Leverage (down moves raise vol) |
| T5/T6 | C3 vs C1 | BTC (DVOL era) / gold (GVZ) | Implied vol, log scale |
| T7/T8 | C4 vs C1 | BTC (OI era) / gold | Positioning and liquidity |
| T9/T10 | C5 vs C1 | BTC / gold | VIX, scheduled events, GPR |
| T11/T12 | C1+N vs C1 | BTC / gold (GDELT era) | Does news flow carry volatility information at all? |
| T13/T14 | C7+N vs C7 | BTC / gold (GDELT and all-term era) | Does news add **beyond** the full conventional model? |
| T15/T16 | C7 vs best baseline | BTC / gold | Best baseline = lowest QLIKE among B0–B4 on the same rows (chosen after scoring, which only makes the test harder) |

## 6. What gets nominated (rule fixed now)
Per asset: if T15/T16 passes → nominated = C7, plus N if T13/T14 also passes. Else if T1/T2 passes → C1. Else the
previous best (BTC: B2; gold: B0 EWMA). An "IMV-selected" model (C1 + only the groups that passed) is reported
descriptively and is **not** a claim, because its selection used the same data.

## 7. MINT's own AI news reader
The V2 reader is an LLM pipeline that cannot run in this container and has no archive of historical headlines scored by it,
so it cannot be back-tested for volatility here. GDELT is a generic **news-flow** proxy, not MINT's reader. A verdict on
GDELT is therefore not a verdict on the reader; the report states this and proposes a forward-only test.

## 8. Deliverables (research/v3/INTERFACE.md)
`research/v3/vol/out/forecasts_<asset>.csv` on the sim.py panel clock: vol_1d, vol_5d, vol_21d (annualised; BTC ×365,
gold ×252) for EWMA20, HAR-abs, previous best (B2), GARCH, nominated model and its `_frozen` twin (fitted once to
2019-12-31; for terms that start later, fitted once on the first 365 rows where the term exists, stated in the file).
Panel day d uses the forecast made at the close `sim.Data.close_date[d]`.

No threshold, term, window or rule above may change after outcomes are seen; any change needs a new name and the old
result stays in the record.

---
## Addendum A (21 Dec 2026, ~09:20 UTC): scoring bug found and fixed before any result was reported
The first run of `study.py` scored each forecast (stored at the row of the close where it is made) against r² of the
**same** row instead of the next session. That leaks the day's own move into the score. It was caught by the
robustness script (whose horizon tables were aligned correctly and disagreed). `score()` now uses r²_{t+1}. Nothing in
sections 1–8 changed. The misaligned output is kept in `out/bugged_first_run/` for the record and must not be quoted.

## Addendum B: stage 2 (written after the corrected stage-1 results, before any stage-2 outcome)
Stage 1 (corrected) found: log-HAR (C1) is worse than the previous-best range HAR (B2) for both assets; the only clear
gain is gold implied vol (GVZ) added to C1. Stage 2 asks two follow-up questions **suggested by those outcomes**, so it is
scored only on windows that no earlier V2/V3 test scored (fits may use earlier data, as always walk-forward):
gold 2009-07-01..2012-12-31 (GVZ starts 2008-06), BTC 2018-06-01..2019-12-31 (5-minute RV starts 2017-08).
| # | Comparison | Asset |
|---|---|---|
| S1 | B2 + GVZ term vs B2. GVZ enters the linear |r|-unit HAR as GVZ/100/√252 (same units as the regressors) | gold |
| S2 | B2 + GVZ vs B0 EWMA20 (current MINT) | gold |
| S3 | Equal-weight average of the B2 and C1 variance forecasts vs B2 | BTC |
| S4 | Equal-weight average of the B2 and C3 (C1 + log GVZ) variance forecasts vs B2 | gold |
Same loss, bootstrap and gate as section 3; **Holm across these 4 only** (a separate, exploratory family). A stage-2 pass
is a lead that needs forward confirmation; it does not change the stage-1 nomination rule (section 6).

## Addendum C (21 Dec 2026, ~09:55 UTC, before any news-test outcome)
GDELT's theme queries (theme:ARMEDCONFLICT, theme:ECON_CENTRALBANK, theme:ECON_INFLATION) time out: about 10 minutes
per calendar year with rate-limit retries, i.e. several hours. The gold theme attention terms therefore use the
**fallback keyword queries already pre-specified in Stage 6** (`research/intel/stage6/gdelt_fetch.py`):
`(war OR invasion OR airstrike OR missile)`, `"central bank"`, `inflation`. Everything else in the N group is unchanged.
No news test had been run when this was written.

## Addendum D (21 Dec 2026, ~10:25 UTC, before any Bitcoin news-test outcome)
The two Bitcoin theme queries (`(bitcoin OR cryptocurrency) (regulation OR SEC OR ban)` and `... (hack OR hacked OR
exploit)`) time out at GDELT even one calendar year at a time (40+ minutes of retries without one answer; Stage 6 never
obtained them either). For Bitcoin, N is therefore own-asset attention abnormal, tone, and tone deviation only (3 terms).
The gold news tests (T12, T14) had already been run under addendum C and both failed; that outcome does not bear on this
Bitcoin-only change, which is forced by data availability.
