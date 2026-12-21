# Point-in-time data store: coverage (fetched 2026-12-20)

Every row has `available_at`. Read data only via `pit.load(name, as_of)` or `pit.panel(...)` (daily 00:00 UTC decision clock). Leakage tests: `python3 -m pytest research/timemachine/data -q` (7 pass).

```
series             rows  first       last        source
c_gold_cot         1072  2006-06-13  2026-12-16  CFTC disaggregated futures-only (72hh-3qpy)
f_dfii10           5994  2003-01-02  2026-12-17  FRED fredgraph.csv
k_btc_funding_1h   8833  2025-12-17  2026-12-20  Kraken Futures historicalfundingrates
k_btc_index_1d     1734  2022-03-22  2026-12-19  Kraken Futures charts API
k_btc_oi_1d        1384  2023-03-07  2026-12-19  Kraken Futures analytics open-interest
k_btc_perp_1d      1733  2022-03-23  2026-12-19  Kraken Futures charts API
k_paxg_funding_1h   8834  2025-12-17  2026-12-20  Kraken Futures historicalfundingrates
k_paxg_index_1d    1222  2023-08-16  2026-12-19  Kraken Futures charts API
k_paxg_oi_1d       1222  2023-08-16  2026-12-19  Kraken Futures analytics open-interest
k_paxg_perp_1d     1222  2023-08-16  2026-12-19  Kraken Futures charts API
y_btc              4477  2014-09-17  2026-12-19  Yahoo Finance chart API
y_dxy              3262  2014-01-02  2026-12-18  Yahoo Finance chart API
y_gld              3261  2014-01-02  2026-12-18  Yahoo Finance chart API
y_gold_fut         3260  2014-01-02  2026-12-18  Yahoo Finance chart API
y_ibit              738  2024-01-11  2026-12-18  Yahoo Finance chart API
y_irx              3260  2014-01-02  2026-12-18  Yahoo Finance chart API
y_paxg             2642  2019-09-26  2026-12-19  Yahoo Finance chart API
y_spy              3261  2014-01-02  2026-12-18  Yahoo Finance chart API
y_tip              3261  2014-01-02  2026-12-18  Yahoo Finance chart API
y_tnx              3260  2014-01-02  2026-12-18  Yahoo Finance chart API
y_vix              3264  2014-01-02  2026-12-18  Yahoo Finance chart API
```

## Gaps and caveats
- **Kraken funding**: only about one year (API limit). The carry sleeve (T3) can only be tested on that year.
- **Kraken perp candles**: BTC from 2022-03, PAXG from 2023-08. Before that, simulations use Yahoo spot prices plus modelled costs, and say so.
- **FRED**: DFII10, DGS10 and T10YIE stored (FRED rate-limits browser-like clients; the fetcher retries). Latest vintage only (ALFRED unreachable); these Treasury series are rarely revised.
- **COT**: release timing modelled as Saturday 00:00 UTC after the Tuesday position (normal Friday 15:30 ET release), next Tuesday for holiday weeks. Conservative: data becomes usable on or after its real release.
- **Yahoo adjclose** is back-adjusted with later dividends: signals use `close` only.
- **Coin Metrics on-chain CSV** (ends 2026-05-23, revisable) deliberately not included yet; add only if T4 pre-registers an on-chain factor.
- **PAXG-USD** (Yahoo, 2019-09) and GC=F differ by basis and token liquidity; the gold model trades PAXG perp on Kraken, so its history before 2023-08 is proxied by GC=F returns with a liquidity penalty (T2).

## Gold long-history series (added 2026-12-21, `research/gold/data_gold.py`)
These are holdout-truncated: every row dated 2025-07-01 or later is dropped before saving. The existing series are untouched.

```
series                 rows  first       last        source
y_gold_fut_lh          6231  2000-08-29  2025-06-30  Yahoo GC=F (identical to y_gold_fut on the overlap)
y_dxy_lh               6441  2000-01-03  2025-06-30  Yahoo DX-Y.NYB
y_vix_lh               6411  2000-01-03  2025-06-30  Yahoo ^VIX
y_irx_lh               6405  2000-01-03  2025-06-30  Yahoo ^IRX
f_dfii10_lh            5627  2003-01-02  2025-06-30  FRED DFII10
c_gold_cot_legacy_lh   1870  1986-01-15  2025-06-24  CFTC legacy futures-only (non-commercial)
```

Gaps:
- No free daily gold futures before 2000-08.
- No DFII10 before 2003.
- COT before 2001 is given D+14 availability (conservative).

Tests: `python3 -m pytest research/gold -q` (7 pass).
