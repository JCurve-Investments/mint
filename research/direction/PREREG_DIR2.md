# Direction round 2 pre-registration DIR-2: are the two DIR-1 leads real across many markets? (21 Dec 2026)

Written after DIR-1 (RESULTS.md) and before any DIR-2 data was downloaded or any return was read. Approved
direction of work: AP, 21 Dec 10:41 UTC ("Continue investigating novel approaches to directional prediction, but
avoid repeating previously failed experiments"). Paper/research only; holdout (≥ 2025-07-01) not read.

## 1. Why this, and why it is not a repeat
DIR-1 found two leads that were positive in both segments but too small to confirm on one asset: BTC trend (H1,
EH +1.3 pp, p 0.13) and gold flight to safety (H8, EH +0.9 pp, p 0.17). One asset cannot supply the ~3,300+ calls
such effects need (DIAGNOSIS §2.4). The methodological change is **breadth**: apply the *identical, already
frozen* score and abstention rule to many other markets and test the pooled effect. This is how trend and
safe-haven effects are established in the literature (Moskowitz, Ooi & Pedersen 2012, 58 markets; Baur & Lucey
2010; Ranaldo & Söderlind 2010 for yen/franc). No parameter, threshold or sign is changed from DIR-1 (D15
respected). BTC and gold themselves are excluded from the panels, so the panel result is independent evidence.

## 2. Universe (fixed now; Yahoo daily, free)
- **Trend panel (T1), 22 markets:** equity indices ^GSPC, ^IXIC, ^N225, ^FTSE, ^GDAXI, ^HSI; Treasury futures ZN=F,
  ZB=F; FX EURUSD=X, GBPUSD=X, AUDUSD=X, JPY=X, CHF=X; commodities SI=F, HG=F, PL=F, CL=F, NG=F, ZC=F, ZW=F, ZS=F;
  crypto ETH-USD.
- **Safe-haven panel (T2), 4 havens:** ZN=F, ZB=F (price up = haven up), yen and Swiss franc (haven up = USD/JPY
  and USD/CHF *down*, i.e. the return of 1/JPY=X and 1/CHF=X).
- A market with fewer than 500 decisions in the window is dropped (reported). Data stored under
  `research/direction/data/` (not the Time Machine store), rows dated 2025-07-01 or later dropped at download.

## 3. Clock and target
Same as DIR-1 / sim.py: decision at 00:00 UTC on each day a new close is known; Yahoo bar D available D+1 00:00 UTC;
executed next-session return with lag 1 (fill at next close) for all exchange-traded markets and FX, lag 0 for
ETH-USD (24/7, like BTC). Window 2004-01-01 .. 2025-06-30. Segments: before 2020 / 2020-01 .. 2025-06.

## 4. Scores (frozen from DIR-1)
- **T1 trend** = DIR-1 H1: mean over k of clip(log(C/C₋ₖ)/(σ60·√k), ±3), k = 28/91/182 observations for ETH
  (daily) and 20/63/126 sessions for the others (the same calendar spans), σ60 = sd of last 60 log returns.
- **T2 flight to safety** = DIR-1 H8: mean of { − z(S&P 5-session log return), + z(VIX 5-session log change) }
  (`y_spx_lh`, `y_vix_lh`, z over the previous 730 days, ≥ 250 values, clip ±3); call = haven up / down.
- Abstention = DIR-1 §4 (median |s| of previous 365 days, ≥ 120 values).

## 5. Statistic, gate, consequences
- Per market: EH as DIR-1. **Pooled EH** = calls-weighted mean of the per-market EH.
- **p-value:** common-date circular shift. Calls of all markets are shifted together by the same number of calendar
  days (offsets 30 .. N − 30 in steps of 5), which keeps cross-market correlation and autocorrelation; one-sided.
- **Holm** over 12 tests: DIR-1's 10 p-values plus T1 and T2.
- **Pass** requires all of: Holm p < 0.05; pooled EH > 0 in both segments; per-market EH > 0 in at least 60% of
  the panel's markets.
- **Reported, not gating:** per-market table; pooled EH at h = 5 and 21 sessions; BTC/gold DIR-1 EH next to the
  panel distribution.
- **Consequences (fixed now):** a pass does **not** make BTC H1 or gold H8 pass their own gate. It makes them
  candidates for a forward shadow confirmation (paper only, needs AP's approval; holdout untouched). A fail closes
  daily trend and safe-haven direction calls for BTC and gold as a research line.

## 6. Outputs
`dir2.py`, `dir2_data.py`, `out/dir2.json`, `RESULTS_DIR2.md`, HANDOFF entry.
