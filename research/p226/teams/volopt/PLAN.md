# Plan of the volatility and options team. Written before any outcome was computed (24 Dec 2026)
## Shared definitions, fixed now
- **Volatility of a day.** Bitcoin, Ethereum: sum of squared hourly moves of the UTC day (Coinbase to Aug 2017, Binance after). Gold (GLD, close 16:00 New York) and all other markets: overnight move squared + high-low range estimate. GLD's close is after the 14:00 Fed statement, so the old gold timing fault is gone.
- **Base forecast (HAR).** Line on log volatility of 1, 5 and 22 days, refitted every 21 rows on the past only (500 rows first), level corrected on the past. "+ term" = the same line with the term added. "Today" = MINT's own average (half-life 20 days).
- **Forecast score.** QLIKE loss (truth/forecast - log(truth/forecast) - 1); gain = base loss - new loss; error by blocks of 60 rows; by period and on other markets.
- **Money of a forecast.** MINT's holding x (base risk / new risk), kept in 0 to 2 and under the .85 cap: only what the TERM adds, except S4-VOLTGT where the whole forecast replaces today's. Bitcoin acts the next day; gold decision is booked 3 days after the clue (next close, booked a day later). Release dates are known years ahead, so they act on the day itself. Compared with MINT (primary) and with the same average size (evaluate's twin). Series saved.
- **Risk use, reported for each forecast:** monthly risk miss against target, 95/99% loss-limit breaches and score with each forecast's own past shape, worst fall.
- **Other markets.** Up to 17 option-implied indexes on 17 funds and shares; about 150 non-share markets since 1985-2005 (tech1). No market is chosen after its result.
- **Option prices.** Hourly TRADED prices of expired Deribit options (free): one-month 2018-2025, one-day 2020-2025, Bitcoin and Ethereum. No quotes exist. Cost = effective half-spread, measured as |trade price - exchange mark| on side-marked trades 21 Nov 2024 to 30 June 2025 (project tar for Bitcoin, free download for Ethereum; median by leg type), plus Deribit fees (.03% of the coin, at most 12.5% of the option). Earlier years get the same cost in volatility points: an assumption. Shown at half, 1 and 2 times. All option results are **estimates**.
- **Income streams:** add_stream (20% of MINT's risk), marked daily, collateral earns bills so no bill charge; hedges .05% a trade.
- **Laboratories.** LP = lab_price with the real rule. LC = lab_clue with the measured link. LV = my extension: MINT's rule on the bench's exam worlds with sizing from a hidden volatility clue of rising quality up to perfect. LO = my extension: covered option selling on the bench's exam worlds with an option price that is too dear by 0, 5, 10, 20, 30%.
## One primary test for each entry
| Code | Primary test | Second evidence | Lab |
|---|---|---|---|
| S4-VOLTGT | MINT, both halves, today's average replaced by HAR (Bitcoin from hourly prices 2015 on, GLD from 2004) | Holding about 150 markets at target risk against the same average size, 1985-2025; the value of the scaling MINT already has | LP |
| S6-H5 | HAR + "release tomorrow" (CPI, jobs, Fed): next-day score on Bitcoin and gold; both halves smaller on the day itself | S&P 500, bonds, silver, euro, yen | LV |
| GOLD-CALM | MINT's gold half out when 20-day average volatility is not below its one-year median (rule G6) | Same filter on holding about 150 markets | LP |
| V2-M | 5-day volatility after a release: HAR + size of the event-day move / normal move + type of release; events only; money in the 5 days after, both halves | Same five other markets | LV |
| V2-V4V5 | Next day: Bitcoin HAR + size and 7-day change of funding; gold HAR + war-risk index against its past 90 days (as published). Both halves | War risk on oil, S&P 500 | LV |
| DIR-H4 | z(implied² - actual² of 30 days) calls next day's Bitcoin, own long/short. Implied = traded 25-day option price from April 2019 | Same on 17 index markets, implied one day late | LC direction, 1 day |
| MAG-EVENT | Event-day range x past event ratio: range (pinball) score on event days, Bitcoin + GLD; money = holding / ratio on event days | Five other markets; coverage of 90% range | LV |
| MAG-POST | As MAG-EVENT for the 5 days after | Same | LV |
| MAG-GVZ | Gold, next 5 days: HAR + log GVZ one day late; money gold half | 16 other index markets | LV |
| MAG-BTCOPT | Bitcoin, next 5 days: HAR + log 25-day traded option volatility, from 2019; money Bitcoin half | Trading volume term; Ethereum | LV |
| VV-GVZ | Gold, next day: HAR + log GVZ one day late; money gold half | 16 other index markets | LV |
| VV-AVG | Log average of four models (today's average, 5-day average, HAR, HAR on plain variance) against the best single one so far; both halves | About 150 markets | LV |
| HYBD-TYPE | Release hour volatility on Bitcoin, all releases since Aug 2015: one ratio per type against one ratio for all; money = on release days, one-ratio risk / type-ratio risk, both halves | Daily GLD, S&P 500, bonds | LV |
| ANT-AFTER | 5-day volatility after a release: HAR + size of the surprise. Surprise = move of the 2-year yield that day (a market stand-in; no free forecast archive), 2000 on; both halves | The original's own surprise numbers from 2014; five other markets | LV |
| OPT-DIR | Next day against (dealers long) or with (dealers short) yesterday's move, by the 28-day signed option flow, Bitcoin AND Ethereum, Dec 2024 to June 2025 | Bitcoin alone; next-day volatility | LC direction, 1 day |
| VO-BUY | Buy the one-day at-the-money call and put at midnight when the price-based forecast is above the option's volatility plus cost, Bitcoin 2020-25 | Ethereum; every day; hedged at midnight | LO (sign reversed) |
| VO-FCST | Price-based forecast of the next 32 hours against the option price as forecast, Bitcoin 2020-25; money: buy when cheap, sell covered (10% wings) when dear | Ethereum | LO |
| VO-DVOL | Buy the one-month at-the-money pair, hedged daily, when the HAR 21-day forecast is above implied, Bitcoin 2018-25 real traded prices | Ethereum; 17 indexes at index level | LO (sign reversed) |
| VO-SELL | Sell the covered one-month pair (wings at 2 x its price), no hedging, skipped when HAR forecast is above implied; Bitcoin + Ethereum | Always selling | LO |
| VO-1DAY | Next day Bitcoin: HAR + weekend days, then + one-day option volatility read at midnight, 2019-25; money Bitcoin half | Ethereum | LV |
| SPIKE-CUT | Out while 5-day average volatility is above 1.8 x the 60-day one (frozen COINS-1 rule), both halves | About 150 markets; 131 coins (old number) | LP |
| MI1-D1 | Sell the covered one-month Bitcoin pair every month, hedged daily (old construction), at measured costs | Ethereum; old cost guess | LO |
| MI1-D2 | The same with the frozen veto (forecast above implied: skip) on ETHEREUM, never used for this question; money of the vetoed Ethereum book | Vetoed minus always, Bitcoin, Ethereum | LO |
| MI1-D4 | Sell covered one-month gold volatility: index-based estimate, GLD, at-the-money volatility = .95 x GVZ, wings at 2 x the pair, hedged daily, costs .5 and 1 volatility point a leg, a new 1/21 part each day, 2008-25 | 16 other indexes; the old variance form | LO |
| MI1-E-CONF | Size from the self-correcting 5% loss quantile of 5-day results (old constants), both halves | - | LP |
| MI1-E-REGIME | Half size while 20-day average volatility is above its one-year median, both halves | - | LP |
| POKER-BTC | EIGHT-1's bluff score: half size when a trade starts with a score below 0, full from the first day at 0 or above; Bitcoin half | Link with 5-day return | LC size |
| POKER-TRUE | RECOVERY-1's frozen recipe on true Bitcoin breakouts, and the same skew recipe on ETHEREUM breakouts; money: size by the recipe for the breakout's life | - | LC size, sparse |
| HAKI-DIR | EIGHT-1's walk-forward model with option clues, 5-day direction; money: long/short on its chance minus the plain model's | Ethereum | LC direction |
| HAKI-CONT | The same, "trend goes on 10 days"; money: holding sized by it (size) | Ethereum | LC size |
| WARNING-CUT | Half size when the 5-day HAR forecast is in the top tenth of its own past, Bitcoin half, 2016 on | With option prices from 2020; gold | LP |
| VIX-ROLL | Short VIXY when VIX is below its 3-month index (frozen CONF-1 rule), 2011-25, as an income stream; plain share risk is also taken out | With the share part hedged by SPY | LC stream |
| DEAR-OPTIONS | INTEL-1's frozen finalist (sell when implied is above forecast, 10% wings, every day), Bitcoin + Ethereum equally, 2020-25, at MEASURED costs | Each coin; old cost guess; half cost (patient orders) | LO |
Out of reach on purpose: anything dated 1 July 2025 or later; the file HOLDOUT_UNOPENED.
## Amendments
1. (after seeing the first run of the one-month books, before any one-day book) Three faults of mine, fixed so that the tests are the registered ones: (a) hedges must use the entry volatility, as in the old construction, not the day's; (b) the veto must use the frozen model of the old study (range-HAR, 21 days, read at the start of entry day). My HAR forecast was the root of expected VARIANCE, which sits above expected volatility and vetoed 75 of 87 months. The rebuilt model now equals the stored forecasts (link 1.0000) and gives the same 32 vetoes on the same 72 months; the one-day forecast is likewise expected volatility, as in INTEL-1; (c) bench.add_stream sizes a mostly idle book from its idle days (jumps to the cap, drops flat days). Option and roll books are sized from the risk of the same book held all the time.
2. Pooled other-market forecast gains cap a day's loss difference at 3 either way: some of the 160 series hold broken high/low prints.
3. Veto delay ("one day late") shifts the forecast, not the option trade.
4. HAKI entries: the clue is the chance difference divided by its own past spread, without taking its average away, so its sign is kept. Fixed before the run.
5. VIX-ROLL first ran with the option laboratory only; the registered stream laboratory was added. "Perfect" and "strong" are the LV steps; an entry's own LV value is read off between them, not simulated.
6. POKER-BTC acts once a day on MINT's combined Bitcoin holding, not on each of the four hourly books.
7. The checks in clues.py `uses` and `bluff`, and DIR-H4 in 19 markets, were chosen after looking.
