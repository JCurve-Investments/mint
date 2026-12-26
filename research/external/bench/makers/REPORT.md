> **Correction, 24 December 2026 (second reviewer, see ../check/REPORT.md).** Flow Traders did publish loss days: none in 2015, 2016 and 2018 and one small one in 2017, with about 31 to 35% a year on owners' money in 2015 to 2017 (reported, our arithmetic; size of the loss day unknown). The US high-speed Sharpe is 4.3 for the middle firm. The 18% chance at a Sharpe of 8 becomes 43% with a true 30% a year.

# Trading businesses outside hedge funds: does anyone earn 30% a year with falls under 1%?
**Answer: no system we could check meets the written rule** (30% a year net for three years, and a daily worst fall below 1%). Virtu documents days without losses but we found no net return on its capital. Others document high profit but no daily falls. The nearest system open to outsiders is the Hyperliquid HLP vault: about 24% a year since January 2024, with a known fall of about 6% inside one day.

*Reading limits.* Company, regulator and paper sites refused direct reading. Unless marked verified, numbers come from search extracts and are "reported". "Our arithmetic" is marked. All 29 rows and links are in systems.csv.

## What the evidence shows
| System | Return | Falls | Word |
|---|---|---|---|
| [Virtu](https://www.sec.gov/Archives/edgar/data/1592386/000104746915001003/a2219372zs-1a.htm) | $435m trading income in 2014 | 1 losing day in 1,238, then 1 in 1,485 | reported |
| [Flow Traders](https://www.globenewswire.com/news-release/2026/02/12/3236867/0/en/Flow-Traders-4Q-and-FY-2025-Results.html) | 53 to 69% on trading capital before costs; about 25%, 6% and 24% on owners' money in 2022 to 2024 (our arithmetic) | none published | reported |
| [Jane Street](https://fortune.com/2026/08/15/jane-street-loss-15-billion-situational-awareness-stake-ai-bets/) | $39.6bn trading revenue in 2025 | about $15bn lost in July 2026, a third of end-2025 equity | reported |
| HLP vault ([public record](https://api.hyperliquid.xyz/info)) | 63% in 2024, 17% in 2025, 10% in 2026 | at least 0.9% since 2024 on points one to three weeks apart | verified, our arithmetic |
| [AQR market neutral](https://finance.yahoo.com/quote/QMNIX/performance/) | 22.7% a year 2021 to 2025, but 7.3% a year from 2018 | at least 37% over 2018 to 2020 | reported |
| [Cat bond index](https://www.artemis.bm/news/swiss-re-global-cat-bond-performance-index-returns-11-40-for-2025/) | 16.1% a year 2023 to 2025 before fund fees | hit by Hurricane Ian in 2022 | reported |

**Four patterns repeat.**
1. *Smooth trading income is not owner return.* Virtu's day count is before company costs. Flow Traders keeps a third or less of its gross return for its owners.
2. *The average fast firm is ordinary.* In Swedish shares the middle high-speed firm had a Sharpe of [1.61, against 11.14 for a top firm](https://www.cb.cityu.edu.hk/ef/doc/GRU/HFT%202017/Brogaard_HFT_risk_return_20170825.pdf). MINT's simulated figure is about 1.5. Being faster than rivals decides who earns.
3. *Published edges shrink.* Returns fell [58% after publication](https://law-journals-books.vlex.com/vid/does-academic-research-destroy-855658380). A well-known share method went from a Sharpe of [1.44 to 0.9](https://math.nyu.edu/~avellane/AvellanedaLeeStatArb071008.pdf). Simple pairs [mostly stopped paying after 2002](https://onlinelibrary.wiley.com/doi/10.1111/j.1475-6803.2012.01317.x).
4. *Smooth records often hide a rare large loss.* LJM lost [about 80% in two days](https://finance.yahoo.com/news/u-ljm-fund-lost-most-152828038.html). Allianz funds lost [49 to 97%](https://www.claimsjournal.com/news/international/2022/03/11/309154.htm). Trade finance funds hid bad loans. Private credit is priced by estimate, so its small falls prove little.

For small traders the population evidence is poor: [under 1%](https://econpapers.repec.org/RePEc:eee:finmar:v:18:y:2014:i:c:p:1-24) of Taiwan's day traders were reliably profitable. Contest winners report 491% and 532%, but these are the best of many, for one year, with no falls shown.

## Working back from Virtu
In 2014 Virtu made $1.73m a day from [5.3 million trades a day](https://test.elitetrader.com/et/threads/virtu-celebrates-another-year-without-a-single-day-of-losses.289802/). That is **33 cents a trade**, and about half of its trades made nothing. The strength is the count, not the quality of a trade.

A Sharpe ratio is roughly the edge of one bet, divided by its noise, times the square root of the number of *independent* bets a year.

| Independent bets a year | Edge per bet, as a share of its noise, for a Sharpe of 8 |
|---|---|
| 16 (MINT's trade count) | 2.00, which would almost never lose |
| 455 | 0.375, the edge MINT has now |
| 2,500 | 0.16 |
| 25,600 (about 100 a day) | 0.05 |

So MINT needs about 28 times more bets of its present quality, and they must be unrelated. If bets share an average link of 0.05, endless extra bets multiply the Sharpe by at most 4.5. At a link of 0.10 the limit is 3.2. These sums assume normal, independent results.

Even 8 may be too low. In our simulated normal markets with 30% growth, a Sharpe of 8 kept the three-year worst fall under 1% in only 18% of runs. A Sharpe of 10 did so in 83%. Real markets jump, so reality is harder.

## Which parts could a small, slow, free-data system copy?
| Part | Copy? | Why |
|---|---|---|
| Speed, queue position, exchange rebates | No | Pay goes to the fastest, and rebates to large volume |
| Millions of trades | No | A normal account's costs are far above a 33-cent edge |
| Seeing customer orders first | No | It is bought by contract |
| Holding almost no stock overnight | Partly | Hedging copies the low risk, not the income |
| Many unrelated small edges | Partly | The best route, but MINT has tested many and few survived |
| Being paid to take what others must drop | Yes, by owning a share | HLP does the fast work and shares the profit |
| Being paid to lend or insure | Yes | Slow is fine, but rare large losses come with it |

## The HLP vault in detail
It quotes prices and takes over the positions of failing traders. From January 2024 to June 2025 it made about 34% a year (30 to 40% by method). To December 2026 the figure is about 24% (21 to 27%). The first two weeks of October 2025 gave $41m, or 8.8%. One fortnight in early 2026 gave 6.7%. Without fortnights above 5%, the return since January 2025 is only **5.4% a year**, close to cash. It is a crash collector, not a steady earner.

The fortnightly record also hides pain. On 26 March 2025 the paper loss peaked near [$13.5m](https://thedefiant.io/news/defi/hyperliquid-token-tanks-as-another-vault-attack-sparks-controversy) on a [$230m](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis) vault, about 5.9%. Validators then set a kinder closing price. A total loss is possible if the exchange fails.

This also suggests why MINT's own tests of buying after forced selling found nothing. The pay may go to whoever takes the position at the forced price, and be gone an hour later. That is our reading, not a proven cause.

## Not found
Virtu's later loss-day tables, its return on capital, any income figures for Jump, Tower, Susquehanna or DRW, Flow Traders' loss days, and audited small-account records with daily falls. Yahoo refused daily fund prices (error 429), so fund falls are "at least" figures. Files: arithmetic.py, hlp_record.py, hlp_fortnightly.csv.
