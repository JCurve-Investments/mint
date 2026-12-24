> **Correction, 24 December 2026 (second reviewer, see ../check/REPORT.md).** The finding holds for funds and products open to outsiders, not safely for every company: Flow Traders made about 31 to 35% a year on owners' money in 2015 to 2017 with no or one losing trading day. Medallion's average borrowing is 12.9 times (Senate report). Thorp's later fund made 18%. PDT reportedly made over 20% a year to 2010.

# Funds and firms: has anyone documented 30% a year with very small falls?
24 December 2026. 44 records in `systems.csv`, with every source link. Sums in `reverse.py`, `public_funds.py`.
**Limits of the evidence.** Most hosts were refused, so most figures are search extracts ("reported"). I read in full only the [paper that reprints Medallion's yearly table](https://arxiv.org/pdf/2405.10917). Daily falls of public funds are computed from Yahoo prices to 30 June 2025. No audited accounts were seen.

## Answers
**1. Documented 30% net with a very low fall? No, none of the 44.** Under our written rule (30% net for 3 years, and a daily worst fall below 1%), nothing passes. Medallion passes the first half and fails the second.

| System | Net a year | Worst fall, and how often measured | Word |
|---|---|---|---|
| Medallion 1988-2018 | [37.7%](https://blog.iese.edu/jestrada/files/2022/04/NHFNC.pdf) | [about 20% in days, August 2007](https://www.livewiremarkets.com/wires/the-frailty-of-the-world-s-greatest-investor) | reported |
| SAC 1992-2013 | [about 29-30%](https://www.pbs.org/wgbh/frontline/article/chart-of-the-day-the-sac-advantage) | [at least 19%, yearly](https://www.realclearmarkets.com/2010/03/29/steve_cohen039s_trade_secrets_99866.html) | reported |
| Citadel Wellington 1990-2025 | [19.2%](https://www.nbcchicago.com/news/business/money-report/billionaire-ken-griffins-hedge-funds-at-citadel-are-all-in-the-green-for-2025/3780143/) | [at least 55%, yearly](https://www.ibtimes.com/investors-earmark-1-billion-citadel-355580) | reported |
| Princeton Newport 1969-88 | [15.1%](https://thecobf.com/forum/topic/7421-efficient-market-hypothesis) | at least "under 1%", monthly | reported |
| D. E. Shaw Composite 2001-25 | [12.9%](https://whtc.com/2026/01/02/d-e-shaws-flagship-funds-trump-market-volatility-to-beat-sp-500-in-2025-source-says/) | at least 9.8% (2008) | reported |
| AQR Market Neutral 2014-25 | 7.7% | 38.8%, daily | verified |

**2. Sustained?** Only Medallion, for 31 years: 21 of 31 years at or above 30% net. It still had [17 losing months of 148](https://www.marketfolly.com/2010/06/renaissance-technologies-medallion-fund.html). Its size was capped near $10bn and profits paid out, so owners could not compound at that rate; one estimate is 31.8% before fees. The same firm's outside funds lost [19.9% and 31.9%](https://allcountygazette.com/renaissances-shrinking-hedge-funds/) in 2020, while Medallion [gained 76%](https://moneyscience.org/articles/medallion-fund.php).

**3. Mechanism?** The smooth ones collect a tiny profit very many times (Medallion, market makers) or hedge one price against a near twin (Princeton Newport). Trend followers earn from few large moves and fall 20 to 60%.

**4. What does it depend on?** Speed, cheap trading, borrowing and closed capital, all together. Remove one and Medallion becomes its ordinary sister funds.

**5. Capital and infrastructure?** Medallion used [$5bn to $10bn](https://arxiv.org/pdf/2405.10917), and Renaissance funds made [over 100,000 trades a day](https://www.hsgac.senate.gov/wp-content/uploads/imo/media/doc/STMT%20-%20Steve%20Rosenthal%20(Urban-Brookings)%20%20(July%2022%202014)1.pdf).

**6. Reproducible for MINT?** Not the result. The method of many small, different bets is, in part.

**7. Inaccessible, and why?** Medallion takes staff only. Market making needs exchange speed. The large multi-team funds need hundreds of traders.

**8. Substitutes?** See the last table. None is shown to reach 30% with a 1% fall.

## What the goal demands (ours, computed)
Sharpe is yearly return divided by yearly wobble. For 30% a year over 5.5 years, the typical worst daily fall is 16.6% at Sharpe 1.6, 4.0% at Sharpe 4, and 0.8% at Sharpe 10. With realistic fat tails even Sharpe 10 stays below 1% only 41% of the time. **The goal needs a Sharpe of about 10 to 12. Medallion's losing months imply about 4, its losing quarters about 3.**

## Reverse engineering
**Medallion.** A Sharpe of 4.2 with [about 51% winners](https://the7circles.uk/renaissance-too-good-to-be-true/) needs about 43,000 truly independent equal bets a year (77,000 at the often quoted 50.75%, which I could not confirm). That is 172 to 305 a day. Gross return averaged 76% in 2002-2018. At the reported [average of 12.5 times borrowed positions](https://www.quantvps.com/blog/jim-simons-trading-strategy), that is 6.1% a year per dollar of positions. Held 1.5 days, each round trip earned about **0.036%** after costs. Without borrowing and after its own fees, investors would have kept about 0.6% a year. A 1.6% move against the positions explains the 20% loss.

**Virtu (market maker).** [One losing day in 1,485](https://www.sec.gov/Archives/edgar/data/0001592386/000104746915002610/a2223212zs-1a.htm), 49% winners, 5.3 million trades a day, about $0.32 a trade. This implies a Sharpe near 50. It is company income before running costs, not a return on invested money. It is the only near-perfect daily record found, and it comes purely from count and speed.

**Princeton Newport.** Three losing months of 230 imply yearly wobble of about 1.8%. T-bills paid 7.5% then, so skill added 7.6% and the Sharpe over T-bills was about 4. Half of its return was the interest rate.

**LTCM, the warning.** [43% net in 1995 and about $30 of debt per $1](https://www.federalreservehistory.org/essays/ltcm-near-failure). That is about 2.1% per dollar of assets. A 3.6% fall in assets wipes out everything, and 1998 did.

| Part | What MINT has | Why it is missing | Small account, free data, slow orders? | Other route to the same benefit |
|---|---|---|---|---|
| Reward per bet | Large, from slow trends | Not missing | Yes | Keep it |
| Number of bets | Two markets, slow rules | No stock-level or fast data | Partly | More unrelated slow sources: trend in many markets, carry, hedged price gaps |
| Independence | Bitcoin and gold only | Few sources | Partly | Correlation sets the ceiling: endless streams of Sharpe 0.5 with correlation 0.1 reach only 1.6 |
| Borrowing | Little use | Falls grow with it | Possible, unsafe | Only after Sharpe rises |
| Costs | Retail fees | No exchange access | No | Trade rarely; a 0.036% edge would vanish in retail fees (assumed 0.1% or more a round trip) |
| Cash income | Reserve in T-bills | Rates are lower than in the 1970s | Yes | Same as Princeton Newport |

Cutting MINT's 12% fall to 1% by holding less gives about 4.8% a year (14% plan figure, assumed 4% cash).

## Too smooth: what Madoff looked like
Madoff's feeder fund reported [10.6% a year with 2.45% wobble](https://www.sfu.ca/~poitras/JD_Madoff_09.pdf) and [7 losing months in 14 years](https://www.sec.gov/files/news/studies/2009/oig-509/exhibit-0293.pdf). A real public fund using a similar strategy (Gateway) made 6.3% with 6.2% wobble, 56 losing months of 214, and a 21.5% daily fall. Princeton Newport was smoother than Madoff, so smoothness alone proves nothing. The test is whether the stated method can produce it and whether an outsider holds the assets. A claim of 30% with falls below 1% would be far smoother than Madoff's.

## Traps found
- Monthly figures hide falls: AQR Long-Short Equity fell 33.7% by month-ends, 39.2% by days.
- Start dates flatter: AQR Market Neutral made 22.8% a year from 2021, after three losing years; even then it fell 14%.
- "No losing year" (D. E. Shaw Oculus) says nothing about daily falls.
- Closed funds vanish from view. No usable returns were found for PDT or TGS, and no full history for the Barclay index.
