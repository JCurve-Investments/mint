# HYB-2 options forward shadow (OPT-FWD): pre-registration, frozen 21 Dec 2026 before the first forward snapshot is scored

Why forward: the historical test (PREREG_HYB2_OPT.md, results in RESULTS.md) had no free open-interest history and used a
trade-flow proxy for dealer positions over only 194 days. True per-instrument open interest exists only live.

- **Data:** daily Deribit snapshots at ~00:07 UTC (research/hybrid/anticipation collector) and ~06:55 UTC
  (collect_0655.py, this folder); option trades downloaded later from history.deribit.com (it keeps ~2 years).
- **Features (frozen):** dealer sign per instrument from assumption A1 (sign of minus the 28-day signed taker flow);
  GEX_OI = sum over instruments <= 35 days to expiry of sign_i x OI_i x gamma_i x S x 0.01 (mark_iv from the snapshot);
  GEX_OI_exp = the same for instruments expiring that day at 08:00 with |K/S-1| <= 5%, from the 06:55 snapshot.
  Also reported: the trade-flow GEX of PREREG_HYB2_OPT.md, unchanged.
- **Tests:** T1-T4 of PREREG_HYB2_OPT.md, identical statistics, controls, costs and pass rules, with GEX_OI in place of GEX.
  Prices from Binance Vision BTCUSDT 1-minute (or Kraken if Binance Vision lags by more than 2 months).
- **Period:** first decision 2026-12-22, verdict 2027-12-21 (about 365 days and expiries). No interim tuning; a quarterly
  look reports counts and data health only, never test statistics.
- **Power:** n ~ 365 gives a minimum detectable hit-rate edge of ~6.5 pp (T2) and ~9 bp (T3): still large; a fail means
  "no effect large enough to matter for MINT", not "no effect".
- **Paper only.** Nothing here changes FWD-HYB, SH-1, SH-2 or the live bot.
