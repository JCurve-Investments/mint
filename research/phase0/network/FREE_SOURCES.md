# Phase 0: free data sources approved by AP, reachability and history (probed 21 Dec 2026, 07:35 UTC)

Probe only (`probe.py` plus manual checks). Nothing paid, no accounts, no keys, nothing stored in the PIT store.

| source | reachable | what is there (free, no key) | history |
|---|---|---|---|
| **Deribit DVOL** (`www.deribit.com/api/v2/public/get_volatility_index_data`) | yes | BTC and ETH 30-day implied-vol index, OHLC, daily or hourly | **2021-03-24** to today (2026-12-21) |
| **Binance REST** (`fapi.binance.com`) | **no**: HTTP 451, "restricted location" (geo-block of this container's exit IP) | - | - |
| **Binance Vision bulk files** (`data.binance.vision`, listing via `s3-ap-northeast-1.amazonaws.com`) | yes | USDT-M BTCUSDT: funding rate (monthly files), daily `metrics` files with 5-min open interest, OI value, top-trader and global long/short ratios, taker buy/sell ratio; premium-index klines. COIN-M BTCUSD_PERP metrics and funding | funding and premium index **2020-01**; OI/long-short metrics **2020-09-01**; COIN-M metrics 2021-07-08, COIN-M funding files from 2022-07; latest file 2026-12-20 |
| **Bybit REST** (`api.bybit.com`) | **no**: HTTP 403, CloudFront country block | - | - |
| **Bybit bulk** (`public.bybit.com`) | not on the allowlist | not needed: Binance Vision covers the same funding/OI data with longer history | - |
| **ALFRED** (`alfred.stlouisfed.org/graph/alfredgraph.csv?id=<SERIES>&vintage_date=YYYY-MM-DD`) | yes | true point-in-time vintages of FRED series (checked CPIAUCSL, PAYEMS, GDPC1) | CPI vintages back to at least 1998; depth varies by series |
| **GPR index** (`www.matteoiacoviello.com/gpr_files/*.xls`) | yes | Caldara-Iacoviello geopolitical risk: daily GPRD, acts, threats, 7/30-day MA; monthly GPR with country splits | daily **1985-01-01 to 2026-12-14**; monthly 1900-01 to 2026-11 |
| **World Gold Council** (`www.gold.org`) | pages yes, **data files no** | ETF holdings/flows, official holdings, price averages | every `.xlsx` download redirects to "Sign in to download this file" (free account + captcha). Not automatable without an account; we must not create or store credentials |

## Caveats for later use
- **Point-in-time.** DVOL, Binance funding/OI and GPR are published once and not revised in practice, but GPR is a latest-vintage
  file (re-normalised over time) and updated weekly, so use it with at least a 7-day availability lag. ALFRED is the only true
  vintage source; FRED (already used) is latest vintage.
- **Binance timestamps** are UTC epoch ms; funding is settled every 8 h, available at the settlement time.
- **DVOL starts March 2021**: no implied-vol history before that, so any IV-based test has about 4.3 development years
  (2021-03 to 2025-06), fewer than the price-only tests.
- **WGC options**: AP could download the ETF-flows and central-bank xlsx files manually with a free WGC account and upload
  them; or skip WGC (ETF flows partly visible from GLD/IAU volume and shares outstanding).
