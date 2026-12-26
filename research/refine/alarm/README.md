# Price alarm, warning only
Decision 22, approved by AP on 26 December 2026. It answers one question: **was a price that MINT used really the market's price at that moment?** It changes no test and no program, places no order and gives no price to anybody. It writes only `log/checks.csv`; other branches are read into a temporary folder.

| Price checked | Used by | Compared with |
|---|---|---|
| Bitcoin at 00, 06, 12, 18 UTC (Coinbase) | Best MINT's paper test, the 200-day paper test | Kraken, Deribit, Hyperliquid |
| Gold future's daily close (Yahoo) | the same two | its move since the session before (at 14:00 New York), against two different gold tokens (PAXG, XAUT), Kraken's gold contract and the fund GLD |
| Bitcoin and gold (CoinGecko), the price saved nearest to each 6-hour mark | the live program | Kraken, Deribit, Hyperliquid; PAXG on three markets (one voice), XAUT, Kraken's gold contract. CoinGecko's gold price is itself PAXG |

The other paper tests read these two logs or have their own check (FWD-REFINED compares Coinbase with Kraken). The live program's own check of 26 December drops single spikes inside CoinGecko's file; it can't see a price that stays wrong. The daily check looks for jumps over 25% inside one file. Neither compares companies, so nothing is done twice.

**Rule.** Middle of the sources, then of those within 2% of that middle. More than 2% away from it: WARNING. No two sources (or no majority) agree: UNCLEAR. Fewer than two answer: asked again for two days, then NOT CHECKED. No live price saved within 10 minutes of a mark: MISSING. A price of any user that stops coming: STOPPED (Bitcoin after 2 days, gold after 6). A crash of the alarm: ALARM FAILED. The same trouble is said once, and once when it is over.

**Runs** at 00:31 and 12:31 UTC; every 6-hour price not yet checked is checked; the outside sources reach about 12 days back.

**Tried before the start.** On the real prices of 15 to 26 December 130 of 130 were fine; the largest gap was .65%. Thirteen tests with planted faults (`test_alarm.py`), among them a wrong price, a price that is no number, a true 40% crash (silent, as it should be), a wrong or silent outside source, a gold token that leaves gold, odd rows and a cut log line. An independent reviewer found ten faults in the first version; all were mended, but the reviewer hasn't seen the mended version.

**Limits.** It warns up to 12 hours late and repairs nothing. An error under 2% passes unseen. Three sources wrong alike would deceive it. Yahoo's Bitcoin price is not used, because it often equals Coinbase's to the cent. After a wrong gold close the next close is warned about too, because moves are compared. From gold closes of 2015 to June 2025: GLD alone moved over 2 points differently on 9 of 2,635 days; the majority is there to prevent such false warnings. The live program saves a price every 5 minutes; only four a day are checked.

The simpler rule replaces the planned one (`safe2/guard`), which kept a memory, failed one of its 13 tests, and compared sources with each other instead of with the price MINT used.
