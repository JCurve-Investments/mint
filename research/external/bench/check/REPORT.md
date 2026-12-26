# Fact check of the outside benchmarks
24 December 2026. Details and links: `claims.csv` (22 claims), `benchmark_table.csv` (22 rows), `capability_gap.csv` (15 rows), `sharpe_needed.csv`.
**Limit.** Company, regulator and press sites refused direct reading. Apart from one paper and the Hyperliquid record, everything here rests on search extracts, so no company figure is "verified".

## The main correction
**The sentence "no documented system made 30% with falls below 1%" is too strong.** It holds for every fund and every product open to outsiders that we found. It does not safely hold for one company.

**Flow Traders**, a listed Dutch market maker, was recorded as publishing no loss days. That is wrong. It reported no day of trading loss in [2015](https://www.flowtraders.com/media/zonjnq1v/flow-traders-nv-annual-report-2015-1.pdf) or 2016, [38 months in a row by July 2017](https://etfexpress.com/2017/07/28/flow-traders-assets-reach-highest-level-record/), [one "small" loss day in late 2017](https://www.globenewswire.com/news-release/2018/02/09/1338267/0/en/flow-traders-reports-nti-24-growth-in-4q17-proposes-final-dividend-of-0-35-strong-start-to-2018.html), and [none in 2018](https://www.globenewswire.com/news-release/2019/02/08/1713848/0/en/flow-traders-reports-strong-finish-to-a-record-year-2018.html).

| Year | Profit after costs and tax, EUR m | Owners' money at year end, EUR m | Return on average owners' money (ours) |
|---|---|---|---|
| 2014 | 67.9 | 143 | not computed |
| 2015 | 97.3 | not found; 214 in September, so 214 to 270 assumed | 47 to 55% |
| 2016 | 91.9 | 270.1 | 34 to 38% |
| 2017 | 39.6 | 254.1 | 15% |
| 2018 | 160.9 | 341.1 | 54% |

That is about **31 to 35% a year for 2015 to 2017**. It passes the return half of our rule. The fall half is **not documented**: the size of the "small" loss day is not given, and loss days are counted before running costs. We estimate costs of about 0.2% of owners' money a day, so a fall below 1% is plausible, not shown. It is a company with staff, speed and exchange access. Much of the profit cannot be reinvested, and buyers of its shares did not receive this return.

**Virtu** is close but falls short: about 12%, 32% and 40% on owners' money in 2012 to 2014, or 27% a year (ours). Its one losing day in 1,485 [cost a seven-figure sum](https://www.bloomberg.com/news/features/2016-08-11/virtu-never-loses-well-almost-never-in-quest-to-upend-markets), about 0.1 to 2% of owners' money.

**Suggested wording:** "We found no fund or outside product with 30% a year and a daily fall below 1%. One fast trading company, Flow Traders, probably came near it in 2015 to 2018, by a method MINT cannot copy."

**How absence was checked.** Besides the 22 claims, we searched for audited market makers, trading firms, banks' loss-free quarters, crypto market-neutral funds, exchange vaults, Chinese and Indian fast funds, reinsurance, betting and lawsuit funding. Audited crypto neutral funds showed about 13 to 15%. The Lighter vault fell about 5.4% in one day. Lawsuit funding claims 30% but has no daily prices. **Not excluded:** private daily records of firms such as Jump, Tower, Hudson River, XTX, TGS and Medallion itself. Searching cannot prove absence.

## Other results
- **Kept: Jane Street's $15bn loss in July 2026.** [Reuters](https://www.investing.com/news/stock-market-news/exclusivejane-street-took-15-billion-hit-in-july-tied-to-situational-awareness-sources-say-4861577) cites two people of its own, and the Financial Times and [Fortune](https://fortune.com/2026/08/15/jane-street-loss-15-billion-situational-awareness-stake-ai-bets/) reported it too. The firm has not published the number. It had still earned over $40bn in trading revenue that year.
- **Confirmed by a second source:** Medallion's borrowing (12.9 times on average, Senate report), RIEF and RIDA in 2020, Citadel, Millennium, Virtu's day counts, HLP, Madoff, LTCM, and AQR's 38.8% fall.
- **One source repeated:** Medallion's returns and its 20% fall (one book), Princeton Newport (its manager), D. E. Shaw (one unnamed person), Swedish firm Sharpes (one paper).
- **Corrected:** Thorp's later fund ran from August 1994 at 18% after all fees. PDT reportedly made over 20% a year to 2010. The US high-speed average Sharpe of 9.2 or 10.2 is from early drafts; the later figure is 4.3 for the middle firm.
- **Not found:** Virtu loss days after 2014, any TGS return. TCI is one person's share picking, so it is left out.
- **Links to replace:** QuantVPS (borrowing), Livewire (August 2007) and All County Gazette (2020). Better ones are in `claims.csv`. We could not test whether links are dead, because the hosts are blocked here.

## Why three different Sharpe figures?
None is a mistake. They answer different questions, on daily closes.

| Source | Question asked | Answer |
|---|---|---|
| Round I | Even chance, 5.5 years, bell-shaped days, Sharpe counted above 3% cash | 7.9 |
| Funds | Same, but cash ignored | 8.7 for an even chance; a Sharpe of 8 works 19% of the time, 10 works 89% |
| Funds, big jumps allowed | Even chance, 5.5 years | 10.5 |
| Makers | 3 years, 30% added without compounding, which is 35% compounded | a Sharpe of 8 works 18% of the time, 10 works 84% |

The makers' 18% over three years becomes 43% with a true 30% a year. Looking ten times a day instead of once cuts that 43% to 12%.

**For a layman:** a Sharpe near 8 gives only a coin-flip chance of never falling 1% in calm textbook markets, about 10 makes it nine in ten, and with real-world jumps you need about 10 to 11 for the coin flip and about 15 for nine in ten. MINT has about 1.5.
