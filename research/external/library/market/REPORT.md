# Market information library: what is reachable, when it was public, and whether it is new (24 December 2026)
**Short answer.** Seven loader groups work and store the time each value became public. Most of the 25 weekly series are not a copy of the Bitcoin price, but many are copies of each other. New does not mean useful: noise is also new, and no profit was tested. Evidence word is "verified" unless stated. Sources and links are in `catalogue.csv`, checks in `verify.json`.

## Three findings that touch MINT's earlier work
1. **Old open-interest files were read in the wrong order.** From January 2024 most Binance "metrics" files are not in time order. The last line is not the latest reading in 459 of 546 files from January 2024 to 29 June 2025. EIGHT-1's saved open interest is wrong in 848 of 1,097 six-hour blocks in 2024 and in 513 of 537 in 2025 (usually by about 0.2%, last block of each day left out). INTEL-1 and the "early" team of P226 use the same last-line step; 18 of 20 days looked at in the saved AAVE file are wrong. The error stays inside the same day, so it does not show the future. It adds noise. Their results were not rerun.
2. **History is rewritten.** More than half of the Binance metrics files were written again in March and November 2026. Only 14% of our rows carry a first-publication time. CoinMetrics recomputed all exchange flows from 2020 to 2025 in April 2026 and still marks them "flash". A past flow value is therefore not what a reader saw on the day.
3. **CFTC positions can be very late.** The CFTC database records when each row was added. The normal time is Friday 15:30 in New York, met within 80 seconds. A midweek holiday moves it to Monday. Our rule matched 139 of 146 recorded weeks; the 7 misses are all February and March 2023, when reports came up to 25 days late. After the 2025 shutdown the 30 September report came on 19 November, 51 days later. Before September 2022 there is no recorded time: the 2019 catch-up (first report 1 February, current again 8 March) and the 2013 one (from 25 October to 8 November) come from search extracts of [CFTC 7864-19](https://www.cftc.gov/PressRoom/PressReleases/7864-19) and [6745-13](https://www.cftc.gov/PressRoom/PressReleases/6745-13) (reported), and the days in between are our reading.

## What works
| Loader | From | Public delay | Second check: values, misses |
|---|---|---|---|
| Binance open interest and long/short ratios | Sept 2020 | next-day file, 7 h median, 33 h slow case | 8,063, 209 |
| Funding: Binance, Deribit, KuCoin, Hyperliquid | 2019 to 2023 | none; Binance file monthly | 270, 8 (Binance); 480, 0 (Hyperliquid) |
| CFTC, Bitcoin and gold, true release times | 2018, 2006 | 3.8 days, often more | 377, 0 and 994, 0 |
| GLD ounces from the issuer | Nov 2004 | next morning (inferred) | 5,184, 24 |
| Deribit volatility index | March 2021 | none | 696, 1 |
| Order book and liquidations: Kraken by minute, Binance | 2022 to 2023 | end of bar; next-day file | flows 97, 0; book has no true second source |
| Minutes around releases: Bitcoin, gold token | 2019, Aug 2020 | end of bar | 364, 0 and 114, 5 |

Exchange flows, chain activity and stablecoins also load, but they do **not** pass the library rule: past flows are later versions, chain activity has no second source, and stablecoin totals differ from CoinMetrics by more than 3% on 952 of 2,007 days. KuCoin and Deribit funding and both order books were checked only against themselves or another exchange, so they do not fully pass either.

**Traps the loaders handle.** Repeated rows (263 metrics files; every row in the 3 liquidation files looked at). Zero open interest during outages. Kraken labels a bar by its start but gives the book at its end, one bar of hidden future if read naively. Binance spot files change from milliseconds to microseconds on 1 January 2025. Planted late rows, repeated rows and unit changes are all caught (`test_loaders.py`, 7 tests).

## New information or price repeated?
Method, fixed first in `PLAN_REDUNDANCY.md`: weekly surprises of each series, compared with Bitcoin's return and volatility in the same and two earlier weeks. A planted price copy was labelled price and planted noise was labelled new.

| Share explained by Bitcoin price | Series (main window 2021 to 2025; * = from June 2023, 102 weeks) |
|---|---|
| 0.33 to 0.49 | liquidations* 0.49, taker ratio 0.41, Deribit volatility 0.37, long/short accounts 0.33 |
| 0.15 to 0.28 | gross exchange flow 0.28, buyers minus sellers* 0.25, accounts long on Kraken* 0.23, funding 0.15 to 0.23, open interest 0.21 |
| under 0.13 | asset managers 0.12, book depth* 0.12, VIX 0.11, addresses 0.09, top traders* 0.06, gold volatility 0.05, hash rate 0.05, stablecoins 0.04, gold funds 0.04, book tilt* 0.03, net exchange flow 0.03, hedge funds 0.02, GLD ounces 0 |

- **How many separate things?** The 18 main series behave like about 13 unrelated ones (18 pure-noise series would score 16.6). Eleven directions hold 80% of the variation. With 25 series on the shorter window the number is only 14. Seven more series added about one.
- **Funding is one thing, not four.** Exchanges agree 0.42 to 0.72 with each other.
- **Gold positions follow gold.** Gold's own price explains 0.38 of the CFTC gold funds and 0.11 of GLD ounces.
- **Levels tell a harder story.** Past Bitcoin returns and volatility explain 0.72 of the level of Deribit volatility, 0.53 of the taker ratio and 0.29 to 0.42 of funding, all above luck. This check was added after the first run.
- **No series reached the "price repeated" mark (0.50).** Straight-line links only; other links could hide more overlap. Several low scores may simply be noise, above all net flow and book tilt. EDGE-1 and EIGHT-1 already found no profit in flows, chain data and depth.

## Ranked roadmap
**Free now.** (1) Replace the old open-interest copies with the ordered ones and rerun what used them. (2) Use recorded CFTC times everywhere. (3) GLD ounces since 2004, which MINT held only from December 2026. (4) Deribit volatility index. (5) Save Kraken funding now: the page starts on 17 December 2025, so older rates seem to drop off. (6) Kraken buyers, sellers and accounts. (7) Gold token minutes for weekends. (8) Ether option trades from 21 November 2024, the oldest day still served.
**One host allowed.** www.cftc.gov (original shutdown schedules), then one of BitMEX, Bitfinex, OKX or Bybit (longer funding, margin positions, liquidations; contents assumed, not checked), then cdn.cboe.com.
**Waiting.** Exchange flows as first published and IBIT share counts exist only from MINT's collectors, since December 2026. The XAUUSDT perpetual starts 11 December 2025, all inside the locked period.
**Paid, not bought.** Point-in-time exchange flows, tick order books and full option history. Prices were not looked up.

## Limits
Terms of use were read only for GLD and iShares. GLD ounces were checked through implied value, not a second count of ounces. While testing pages, a few values after 1 July 2025 appeared on screen: one Solana price, IBIT's value and coins for 23 December 2026, and some funding and flow rows. The GLD workbook is also read whole and then cut. None entered a file, table or result; the loaders drop such rows and the shared schema refuses them.
