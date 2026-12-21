# Candidate data sources for MINT event intelligence

Prepared 2026-12-21. Nothing purchased. I tested reachability from this cloud session between 03:50 and 04:00 UTC, with one tiny request per host using `curl` and Python `urllib`.

**Reachable** means a valid data payload came back. **Blocked (proxy)** means this session's network allowlist refused the host. That says nothing about the source itself, and the host could be allowed on request. **Blocked (source)** means the source's own server refused us.

Prices and terms come from web searches on the same day. Many are third-party listings, so they are marked *unconfirmed* where no primary page was seen.

**Point-in-time (PIT)** asks whether we can know what a value was *as known at time t*. Ideally that means first-release values or vintages, plus a publication timestamp. Without PIT, a back-test silently uses revised or later-published data, which is look-ahead bias.

## 1. Verified reachable from this environment (free)

| Source | What it gives | History | Frequency | Point-in-time? | Cost / licence | Test result |
|---|---|---|---|---|---|---|
| **FRED graph CSV** (`fred.stlouisfed.org/graph/fredgraph.csv?id=…`) | Market series: 10y TIPS real yield (DFII10), 10y breakeven (T10YIE), broad dollar (DTWEXBGS), fed funds, VIX, plus macro series (CPI, payrolls). | DFII10 and T10YIE from 2003; DTWEXBGS from 2006; macro series decades | Daily (market) / monthly (macro) | **Market series: effectively yes** (not revised; but no intraday timestamps, so use the close and lag 1 day). **Macro series: no.** The graph CSV returns *latest revised* values. | Free; FRED terms (cite source; some series carry third-party copyright) | **Reachable only with Python-urllib's default User-Agent and only the bare `?id=` form.** curl's UA, browser UAs and any extra parameter (`cosd`, `vintage_date`) got **Akamai 403 (blocked by source)**. Existing `research/timemachine/data/pit.py` already handles this (`ua=False`). |
| **ALFRED vintages** (`alfred.stlouisfed.org`) | Real-time vintages of macro series (the value known on each date) | 1990s+ for major series | Per vintage | **Yes. This is the PIT source for macro data.** | Free | **Blocked (proxy).** `vintage_date` on the fred host is refused by the source. `api.stlouisfed.org` (needs a free API key) is also blocked (proxy). Needs an allowlist change plus a free key. |
| **CFTC Commitments of Traders** (`publicreporting.cftc.gov`, Socrata API) | Disaggregated COT for COMEX gold (managed money, swap dealers, producers); Traders in Financial Futures (TFF) for CME Bitcoin futures (leveraged funds, asset managers, dealers) | Gold disaggregated from **2006-06-13**; CME BTC TFF from **2018-04-10**; latest report 2026-12-16 | Weekly | **Partly.** Positions are *as of Tuesday*, released *Friday 15:30 ET*. A back-test must lag 3 days. Values are rarely revised. | Free, US public data | **Reachable (200).** Datasets `72hh-3qpy` (disaggregated) and `gpe5-46if` (TFF) confirmed. |
| **Kalshi API** (`api.elections.kalshi.com/trade-api/v2`) | Prediction-market prices for CPI, core CPI, payrolls, unemployment, GDP and Fed decisions: implied distribution of the release = consensus *and* uncertainty | Macro markets from about 2021–23 (varies by series); settled markets via `/historical/...` routes | Tick / candlesticks (minute and up); settlement value = official first release | **Yes.** Prices are timestamped trades, so the pre-event expectation is known exactly. Settlement records the *first-print* value, which doubles as a free first-release archive. | Free public market data; check the developer terms before redistribution. Rate-limited (429 seen after a few rapid calls). | **Reachable (200)** for settled CPI markets (e.g. `KXCPI-26NOV`, expiration value −0.1). Already used in MINT Stage 5. Literature support: Diercks, Katz & Wright (2026). |
| **Polymarket Gamma API** (`gamma-api.polymarket.com`) | Market metadata, outcome prices, volumes for Fed, CPI, geopolitical and crypto-regulation questions | About 2020+ | Snapshot | Market list yes; *historical price paths not obtained* | Free | **Reachable (200).** |
| **Polymarket CLOB** (`clob.polymarket.com`) | Order book / markets | — | Real-time | — | Free | `/markets` **reachable (200)**, but **`/prices-history` returned 410 Gone** for both archived and active markets. Historical price paths would need another route (e.g. on-chain trade logs or a third-party archive), not tested. |
| **Kraken Futures API** (`futures.kraken.com`) | PF_XBTUSD / PF_PAXGUSD tickers, trades, candles, funding | Candles per MINT stages (2024+ at 1 minute was obtained earlier) | 1 min+ | Yes (exchange timestamps) | Free | **Reachable (200).** **Funding-rate history endpoint returns only the last ~1 year** (8,847 hourly records, 2025-12-17 → 2026-12-21). Longer funding history must be stored going forward or sourced elsewhere. |
| **Yahoo Finance chart API** (`query1.finance.yahoo.com`) | Daily OHLC: BTC-USD (from 2014-10), GC=F (from 2000-09), DX-Y.NYB (from 1985), GLD (from 2004-11), ^TNX, ^VIX, SPY | As listed | Daily; intraday only for recent windows | Prices yes (not revised); no corporate-action PIT guarantees | Free, unofficial, Yahoo terms restrict redistribution | **Reachable with a browser User-Agent (200). Plain curl got 429.** Already used in Stage 4. |
| **GDELT DOC 2.0 API** (`api.gdeltproject.org`) | News volume ("timelinevol"), tone ("timelinetone"), article lists for keyword or theme queries across global online news | DOC API launched 2017; timeline modes cover the longer window, article lists cover a rolling recent window (per GDELT blog) | 15 min – daily | **Yes for volume and tone** (computed from crawl time). Article timestamps are GDELT *discovery* times, which are later than publication. | Free, no key; GDELT asks heavy users to use bulk files | **Reachable but unreliable:** one connection reset, then a **429 "limit requests to one every 5 seconds"** (proves reachability). MINT Stage 2 also saw resets. Throttle to ≥5 s per call. Another agent's code is in `research/intel/stage6/gdelt_fetch.py`. |
| **Hugging Face datasets** (`huggingface.co`) | Free news corpora: FNSPID (15.7M timestamped stock-news records 1999–2023, Dong et al. 2024), crypto news sets (e.g. `maryamfakhari/crypto-news-coindesk-2020-2025`), bitcoin news sets, GDELT GKG theme extracts (2020–2024) | Varies | Article-level | **Varies. Check each dataset's timestamp field.** Many community sets have scraped or approximate timestamps and survivorship gaps. | Per dataset (FNSPID listed as CC BY-NC 4.0 on a mirror: non-commercial) | **Reachable (200)** via `/api/datasets` search. Contents not audited. |

## 2. Candidate sources blocked from this environment

All of these were refused by **this session's proxy allowlist** unless noted. Costs are from web searches on 2026-12-21. *Unconfirmed* means no primary pricing page was seen.

| Source | What it gives | History / frequency | Point-in-time? | Cost / licence | Status here |
|---|---|---|---|---|---|
| **Farside Investors** (`farside.co.uk`) | Daily per-fund US spot-BTC ETF net flows | 2024-01-11 → present; daily | **Weak.** Flows for day *t* are published after the close or the next morning (issuer disclosure lag). The site does not archive *when* each number appeared, and values get corrected. Lag by ≥1 day. | Free to view; no published redistribution licence found; disclaimer says tables are auto-generated and may contain errors | Blocked (proxy). Literature: flows *follow* price (Oefele 2025), so lead value is low. |
| **Glassnode** | On-chain metrics (exchange flows, SOPR, holder cohorts, etc.) | 2009+; daily (hourly on higher tiers) | **No by default.** Entity and exchange-address labelling is revised retroactively. Glassnode offers some "point-in-time" metric variants on higher tiers (*unconfirmed*). | Studio Advanced ≈ $49–99/mo; Professional ≈ $584–999/mo with API via add-on credits (*third-party listings, conflicting*). | Blocked (proxy). |
| **CryptoQuant** | Exchange reserves and flows, miner flows, funding, OI | 2011+ for some; daily (hourly on Premium) | **No** (same labelling-revision issue) | Basic free (market data only, 10k credits/mo); Advanced ≈ $29/mo; Professional ≈ $99/mo (on-chain, daily); Premium ≈ $799/mo (*third-party listings; confirm*) | Blocked (proxy). Hoang & Baur (2022) used CryptoQuant reserves. |
| **Coin Metrics Community API** | Free on-chain basics (active addresses, tx counts, fees) | 2009+; daily | Partly | Free community tier (non-commercial) | Blocked (proxy). |
| **Binance / Bybit funding and OI APIs** | Multi-year perpetual funding, OI, long/short ratios | 2019+; 8 h funding, 5 min OI (recent only for OI) | Yes (exchange timestamps) | Free | Blocked (proxy). Would fill the Kraken funding-history gap. |
| **Deribit public API** | BTC options, DVOL implied-volatility index (the best free *expected-move* measure) | DVOL from 2021; minute–daily | Yes | Free | Blocked (proxy). High value for event-risk forecasting. |
| **World Gold Council Goldhub** (`gold.org`) | Gold ETF holdings and flows by fund and region; central-bank purchases (Gold Demand Trends); COMEX positioning charts | ETF flows ~2004+ monthly/weekly; central banks quarterly | **No.** Central-bank figures are Metals Focus *estimates* with large revisions (Q1-2026 revised 244 t → 57 t). Back-tests must use the figure as first published. | Free with registration; terms prohibit copying, scraping or redistribution except as expressly permitted; research statistics may be cited with attribution | Blocked (proxy). |
| **Caldara–Iacoviello GPR index** (`matteoiacoviello.com`) | Geopolitical Risk index: monthly (1900+ historical, 1985+ recent), **daily recent index updated every Monday**; also threats vs acts sub-indices; separate AI-GPR daily index | Daily / monthly | **Partly.** Dated vintage files are archived on the site, so PIT reconstruction is possible. | Free; cite Caldara & Iacoviello (2022) and the download date | Blocked (proxy). Also on openICPSR (replication package). |
| **Economic Policy Uncertainty** (`policyuncertainty.com`) | Daily US EPU news index | 1985+ daily | Partly | Free | Blocked (proxy). |
| **CME FedWatch** | Fed-funds-futures-implied FOMC probabilities | Web tool: ~1 year history as Excel; API: CME says history "back to 2015", but Intraday API docs say from 2025-11-01 (conflict) | Yes (timestamped) | Web tool free; API "from $25/month" per CME marketing page (*tier details unconfirmed*) | Blocked (proxy). Kalshi Fed markets are a free substitute (Diercks et al. 2026). |
| **Financial Modeling Prep** economic calendar | Release schedule with actual / previous / **estimate (consensus)** | ~2000s+ (varies) | **Unclear.** Consensus values may be overwritten after release; no vintage archive documented. | Free tier 250 calls/day (calendar coverage on free tier unconfirmed); paid tiers ≈ $29–100+/mo (*unconfirmed*) | Blocked (proxy). |
| **Investing.com** calendar | Release schedule with consensus | Long | No archive of consensus vintages | No official API; terms restrict scraping | Blocked (proxy). Not recommended. |
| **Alpha Vantage NEWS_SENTIMENT** | Ticker-tagged news with sentiment | ~2022+ | Timestamped | Free key, low limits; premium paid | Blocked (proxy). |
| **Nasdaq Data Link (LBMA gold fix)** | LBMA AM/PM gold price | 1968+ daily | Yes | Free tier for some datasets; LBMA data licensing restrictions | Blocked (proxy). Yahoo GC=F and Kraken PAXG are substitutes. |
| **Google Trends** | Search attention | 2004+ weekly / daily (short windows) | **No.** Values are re-normalised per query and sampled. | Free, unofficial | Blocked (proxy). Literature: attention follows price (Urquhart 2018). |
| **Wikipedia pageviews** (`wikimedia.org`) | Attention proxy | 2015+ daily | Yes | Free | Blocked (proxy). |
| **SEC EDGAR / full-text search** | 8-Ks, ETF filings (e.g. spot ETF approvals), enforcement releases | 1994+ | **Yes** (accepted timestamp to the second) | Free | Blocked (proxy). A clean PIT source for US *regulatory* events. |
| **Fed / BLS / BEA release calendars** | Official schedule and release times | Long | Yes | Free | Blocked (proxy). The Kalshi market close times encode the same schedule. |
| **NY Fed, NBER, arXiv, RePEc, Fed Board sites** | Research papers | — | — | Free | Blocked (proxy) for fetch. Web *search* worked, which is how citations were verified. |

## 3. Point-in-time traps to design around

1. **Macro releases.** FRED graph values are revised. Use Kalshi settlement values (first print) or ALFRED vintages (blocked) for "what was announced", and Kalshi pre-release prices for "what was expected".
2. **COT.** As of Tuesday, public Friday 15:30 ET. Never align to Tuesday.
3. **ETF flows** (BTC and gold). Known after the close or next morning; corrections happen. Lag ≥ 1 trading day.
4. **WGC central-bank demand.** Quarterly, about 1 month after quarter end, heavily revised. Store first-published values only.
5. **On-chain vendor metrics.** Exchange-address labels are revised backwards. Back-tests on today's series overstate predictability.
6. **GDELT.** Discovery time is later than publication time. The usable timestamp is discovery time (that *is* when a crawler-based system could know).
7. **RSS and news timestamps.** MINT Stage 2 found RSS publication times unverifiable. Prefer sources with server-side first-seen logging, i.e. MINT's own detection log going forward.
8. **LLM outputs on historical events.** Not PIT unless the model's training cutoff precedes the event (see LITERATURE.md §D).

## 4. Recommended free stack (no purchase needed)

| Need | Source | Status |
|---|---|---|
| Expectations / consensus and uncertainty for CPI, NFP, unemployment, GDP, Fed | **Kalshi** (pre-release prices + first-print settlement) | Reachable |
| Real yields, breakevens, dollar, VIX (gold and BTC state) | **FRED graph CSV** via urllib default UA | Reachable |
| Positioning / crowding (gold managed money; CME BTC leveraged funds) | **CFTC COT** with a 3-day lag | Reachable |
| Funding, OI, prices for the traded instruments | **Kraken Futures** (archive funding locally; only 1 y retrievable) | Reachable |
| Long daily price history | **Yahoo** (browser UA) | Reachable |
| News intensity and tone, novelty proxies | **GDELT** timeline modes (≥5 s throttle) | Reachable, flaky |
| Event / question probabilities for geopolitics and regulation | **Polymarket Gamma** metadata (no free history route found) | Partly |

**Allowlist additions worth requesting (all free, no purchase):**
- `alfred.stlouisfed.org`: macro vintages.
- `www.deribit.com`: DVOL implied volatility, the best event-risk input.
- `www.matteoiacoviello.com`: GPR daily.
- `fapi.binance.com`: long funding and OI history.
- `www.sec.gov` / `efts.sec.gov`: timestamped regulatory events.
- `farside.co.uk`: ETF flows (low predictive value; confirmation only).

Paid on-chain data (Glassnode, CryptoQuant) is not justified by the literature reviewed: out-of-sample direction evidence is weak and the data is not point-in-time.
