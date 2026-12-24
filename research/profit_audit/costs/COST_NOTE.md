# Execution-cost note (24 Dec 2026)

**Source labels.** The session's network blocks exchange, broker and fund sites, so NO fee page could be opened: nothing about fees is VERIFIED. 
- OFFICIAL-SNIPPET = figure came from a search result quoting the official domain; page not opened. Treat as SECONDARY.
- SECONDARY = third party. UNVERIFIED = from general knowledge or judgement. 
- MEASURED = computed here from Binance archive data dated before 1 July 2025.
Fee schedules are today's, not those in force historically.

## Table
| Item | Assumed | Low | Central | High | Verdict | Source |
|---|---|---|---|---|---|---|
| Perp taker fee, per side | 0.05% | 0.03-0.035% | 0.05% global; 0.059% India incl. GST | 0.089% | Right globally; slightly low in India | 1-7 |
| Perp spread + slippage, $500-5,000 | about 0.09% | <0.001% | 0.01-0.04% | 0.05-0.10% (crash, thin venue) | Harsh for Binance; prudent for thin venues | MEASURED; thin venue UNVERIFIED |
| Perp all-in, per side | 0.14% | 0.07% | 0.10% | 0.20% | Conservative | derived |
| Spot, per side | not charged | 0.11% | 0.64% (India INR pair) | 0.80-1.20% | Omitted cost | 2, 8-10 |
| Entry+exit of 0.75 holding (both legs, % of Bitcoin half) | not charged | 0.27% | 1.11% | 1.80% | Omitted, but one-off | derived |
| Upkeep, % of Bitcoin half a year | 1.0% | 0.5-0.8% | 2.5% (India) | 4.5% | Fair globally; too low in India | MEASURED turnover x fees |
| Funding | 3% flat | 0-4% | 7.5% (2022-25H1); 13.5% (2020-25H1) | 30.6% (2021) | Low against history | MEASURED |
| Gold, per side | about 0.34% | 0.03-0.05% | 0.12% | 0.32% (digital gold far worse) | Harsh for ETFs | 11-15 |
| Gold annual cost | 0 | 0.10% | 0.40% GLD / 0.80% India | 1.0% | Generous: omitted | 11, 14 |
| Idle-cash yield, gold half | T-bill -0.25% | 0 | T-bill -0.25 to -0.50% | T-bill | Fair only if cash is actually swept | UNVERIFIED |

## 1. Perpetual fees, base tier (maker / taker)
- Kraken derivatives 0.02 / 0.05 (OFFICIAL-SNIPPET, page dated 17 Mar 2026). Binance USD-M 0.02 / 0.05, OKX 0.02 / 0.05 (SECONDARY). 
- Bybit 0.02 / 0.055, other tables say 0.01 / 0.06 (SECONDARY, conflict). 
- Deribit 0.015 / 0.035 (OFFICIAL-SNIPPET, undated); third parties say 0 / 0.05. 
- Coinbase Advanced perps outside US 0 / 0.03 introductory (OFFICIAL-SNIPPET); simple-app perps 0.25%.
- Delta Exchange India 0.02 / 0.05 + GST (SECONDARY). Mudrex 0.02 / 0.05 + 18% GST (OFFICIAL-SNIPPET). 
- CoinDCX 0.02 / 0.05 excluding GST in its announcement, 0.025 / 0.075 in a 2026 comparison (conflict). CoinSwitch 0.024 / 0.065 in its review, 0.02 / 0.05 elsewhere (conflict).
- 18% GST: 0.05% becomes 0.059%; 0.075% becomes 0.0885%. 
- FIU status: CoinDCX, CoinSwitch, Mudrex, Binance, Bybit, Delta reported registered (SECONDARY); 54 providers as of 9 Mar 2026 (SECONDARY). No official December 2026 list was seen. Registration is not a licence. Whether Binance futures are open to Indian residents: not established. Kraken was named in the FIU offshore block action; its present status was not established, so it should not be assumed usable from India.

## 2. Spot and upkeep
- Spot taker: Binance 0.10% (OFFICIAL-SNIPPET). Kraken Pro base 0.40 maker / 0.80 taker after the July 2026 change; an older official page still shows 0.25 / 0.40. Coinbase Advanced 0.60 / 1.20 (SECONDARY). CoinDCX 0.50% on INR pairs, 0.17% crypto pairs, plus GST (SECONDARY).
- A US-style account pays Kraken/Coinbase spot rates, so set A's 0.11% does not apply to it: use 0.40-0.80% spot (upkeep then resembles B or C).
- MEASURED with Binance daily prices, Aug 2017-Jun 2025, resetting 0.75 spot / 0.75 short to equity:

| Reset band | Spot turnover per yr (x Bitcoin half) | Cost/yr A | India 0.5%+GST | C | Lowest margin cushion if spot is not collateral |
|---|---|---|---|---|---|
| daily | 6.68 | 1.20% | 4.94% | 8.01% | 0.07 |
| 5% | 3.92 | 0.71% | 2.90% | 4.71% | 0.07 |
| 10% | 2.75 | 0.49% | 2.03% | 3.30% | 0.05 |
| 20% | 1.62 | 0.29% | 1.20% | 1.94% | -0.05 (liquidated) |

- Cushion = 0.25 cash less short losses since reset, in units of the half, at daily resets with intraday highs and before maintenance margin. The short's cash buffer is exhausted by a rise of about 33% without a transfer; 11% of 30-day windows rose more than that, and the largest 7-day rise was 69%. Without spot as collateral, transfers must be prompt or the short is liquidated. The simulation prices this at zero beyond the 1%.
- The table isolates the carry sleeve; trend trades may net some perp turnover, so it can overstate it. Set values add a judgemental 0.3-1.2% for transfers, drift and errors.
- Kraken BTC withdrawal 0.000015 BTC (OFFICIAL-SNIPPET): trivial at $10,000. 
- India's 1% TDS on spot sales is cash-flow/tax, not included here; it is material on rebalancing sales.

## 3. Spread and impact, MEASURED (Binance only)
Quoted half-spread (bookTicker, 1-second samples): 0.019bp on 2023-10-14; 0.024bp on 2023-08-17 (sharp fall), max 29bp; best-quote size exceeded $5,000 for 99% and 95% of seconds.

Effective half-spread of actual taker orders, $1,500-7,500, against last-trade mid (trade-weighted):
| Market/day | Mean | Median | 95th pct | Worst hour |
|---|---|---|---|---|
| Perp 2020-03-12 | 3.30bp | 1.94 | 11.99 | 6.8 |
| Perp 2022-11-09 | 0.19bp | 0.03 | 1.24 | 0.4 |
| Perp 2025-05-14 | 0.08bp | 0.00 | 0.50 | 0.1 |
| Spot 2018-06-13 | 2.27bp | 1.50 | 8.34 | 4.4 |
| Spot 2020-03-12 | 4.48bp | 2.12 | 17.92 | 11.2 |

- So 0.09% (9bp) is far above Binance cost except in crash tails. $20,000-100,000 orders cost 5.4bp on 2020-03-12 and 0.1-0.5bp on the other two perp days.
- Limits: few hand-picked days; Binance only, not Coinbase, Kraken or Indian books, which are thinner. Mid is a last-trade proxy. A first estimator (`measure.py`: next buys against next sells after random times) gave small negative spreads, a known-impossible result, so I discarded it. It was the only one run on 2021-05-19 and 2024-08-05, so there is no usable result for those two days.
- Delay between signal and fill adds variance, and a cost if signals chase momentum; not measured.
- Literature (SECONDARY): average cross-exchange spread cost 0.14% in 2016, 0.10% in 2017, 0.08% in 2018. Pre-2019 backtest years deserve a higher slippage than today's.

## 4. Gold
- US ETFs: GLDM 0.10%, IAU 0.25%, GLD 0.40% a year (SECONDARY). Spreads about 0.01-0.03% (UNVERIFIED). IBKR: $0.35 tiered / $1 fixed minimum, capped at 1% (OFFICIAL-SNIPPET): $0.35 is 0.09% of a $400 order.
- Indian gold ETF (Gold BeES): 0.69-0.81% a year (SECONDARY). STT does not apply and delivery brokerage is nil at Zerodha (OFFICIAL-SNIPPET); depository charge about Rs 15 per sale (SECONDARY); exchange about 0.003% and 0.015% buy stamp (SECONDARY for equity delivery; ETF treatment unverified). No 3% GST on ETF units (SECONDARY). 0.12% a side is my central estimate including spread.
- An Indian ETF follows rupee domestic gold including import duty, not COMEX. Duty rose to about 15% in May 2026 and local prices then stood at a deep discount to landed cost (SECONDARY, World Gold Council). That is basis risk, not modelled.
- PAXG: no storage fee; Paxos creation/redemption fees are separate (OFFICIAL-SNIPPET). Exchange fee applies: 0.10% to 0.80% a side. Kraken/Binance PAXG rates not confirmed.
- MCX lots: Petal 1g, Guinea 8g, Ten 10g, Mini 100g (SECONDARY). At about Rs 141,000 per 10g and Rs 94.65/USD, a $5,000 half is about 33g: Petal/Guinea/Ten fit, Mini (about $14,900) does not. Small contracts are thinly traded. Margin at least 6% plus 1% (SECONDARY).
- COMEX: 1OZ = 1 oz, MGC = 10 oz (OFFICIAL-SNIPPET). At CME's $5,000/oz example, one 1OZ equals the whole $5,000 half and MGC is ten times it; position scaling is impossible. LRS bars remittances for overseas margin trading (SECONDARY), so not a route for a resident Indian.
- Digital/physical gold: 3% GST plus 2-6% spread; 5-8% round trip (SECONDARY). Unusable for this strategy.
- **Verdict:** harsh per trade, generous on holding. Net effect = 0.34% x turnover saved down to 0.05-0.12%, less 0.10-0.80% x average holding. For India the assumption is too cheap overall when gold turnover (buys+sells / average holding) is below about 3.6x a year; for GLDM below about 0.35x.
- GC=F is a stitched front-month price. It approximates spot, so it is acceptable for an ETF holder. A futures holder would not earn the roll jumps.

## 5. Binance BTCUSDT funding, MEASURED (simple annualised)
| 2020 | 2021 | 2022 | 2023 | 2024 | 2025H1 | 2022-25H1 | all |
|---|---|---|---|---|---|---|---|
| 17.19% | 30.61% | 4.16% | 7.87% | 11.92% | 4.39% | 7.5% | 13.45% |

Shorts paid in 7-22% of intervals. 2016-2019 (BitMEX) could not be obtained. Because the strategy is net short whenever trend weight is below 0.75, higher actual funding HELPS it then, and hurts it when weight exceeds 0.75. The 3% flat rate is therefore probably conservative, but not provably: weight is likely high exactly when funding is high. Use the dated series (`binance_funding_daily.csv`), not an average.

## 6. Currency and operations
- USDT in India: usually 3-4% above USD/INR, about 8.5% in late June 2026 (SECONDARY). It is a cost only to the extent the premium shrinks between entry and exit; a fall from 8.5% to 3.5% loses about 4.6% of converted capital. Rupee-settled venues avoid the conversion but not the basis.
- Bank markup on LRS 1.0-3.5% each way at typical banks (SECONDARY); 20% TCS above a yearly threshold is a creditable cash-flow item. Banks reportedly refuse LRS for crypto. None of these one-off conversion costs is in sets A-C.
- Minimum size: Delta India 0.001 BTC per lot (OFFICIAL-SNIPPET), roughly $100 at mid-2025 prices. Kraken spot 0.00006-0.0001 BTC (conflict).
- Outage: BitMEX, 13 Mar 2020, about 25 minutes, 156 accounts had stops wrongly triggered. Partial fills are negligible at this size on Binance; missed orders in crashes are not priced by the simulation.

## Account size
- **$1,000:** orders of $40-100 are at or below one Delta lot; many would round to zero. IBKR minimum is about 0.9% of a $40 order. Not realistically executable as modelled in India.
- **$10,000:** executable, but $400-1,000 orders are only about 4-10 Delta lots, so weights are coarse.
- **$100,000:** percentages roughly unchanged; minimums vanish. $4,000-10,000 orders are small for Binance; unknown for Indian venues.

## Scale of the trend-trading cost
Illustration: 125 orders x $700 = 8.75x a $10,000 account. Yearly cost: assumed 0.14% = 1.2%; A 0.6%; B 0.9%; C 1.75%.

## Sets (cost_sets.json)
| | A efficient global | B India | C pessimistic |
|---|---|---|---|
| Perp per side | 0.07% | 0.10% | 0.20% |
| Spot per side | 0.11% | 0.64% | 1.00% |
| Funding | dated series (fallback 7.5%) | 5% when short / 7.5% when long | 0% received / 13.5% paid |
| Upkeep, Bitcoin half | 0.8% | 2.5% | 4.5% |
| Entry+exit, one-off, Bitcoin half | 0.27% | 1.11% | 1.80% |
| Gold per side | 0.05% (min $0.35) | 0.12% | 0.32% |
| Gold per year | 0.10% | 0.80% | 1.00% |
| Cash yield, gold half | T-bill -0.25% | T-bill -0.50% (USD proxy) | 0 |
Slippage on Indian venues, B/C funding, the upkeep add-ons and B/C cash yields are judgement. Upkeep already contains rebalancing trades: do not also charge spot rebalancing.

## Sources (searched 24 Dec 2026, pages not opened)
1 https://support.kraken.com/articles/360048917612 | 2 https://support.kraken.com/articles/cross-platform-fee-tier-changes ; https://www.kraken.com/help/fees | 3 https://support.deribit.com/hc/en-us/articles/25944746248989 | 4 https://www.coinbase.com/fr/perpetuals ; https://help.coinbase.com/en/coinbase/derivatives/derivatives-fees | 5 https://mudrex.com/fee | 6 https://www.zeebiz.com/branded/report-crypto-exchange-futures-fees-comparison-2026-396633 ; https://coindcx.com/blog/announcements/coindcx-futures-a-step-towards-smarter-more-affordable-trading/ ; https://coinswitch.co/switch/crypto/crypto-coinswitch-pro-review/ | 7 https://plisio.net/profiles/delta-exchange-india ; https://guides.delta.exchange/delta-exchange-india-user-guide/derivatives-guide/docs ; https://dev.to/nyxance/crypto-exchange-fee-comparison-2026-what-traders-actually-pay-2ojp ; https://www.bybit.com/en/help-center/article/FAQ-Goods-and-Services-Tax-GST-in-India
8 https://www.binance.com/en/support/faq/115000583311 | 9 https://brokerchooser.com/news/coinbase-vs-coindcx-which-exchange-works-better-for-indian-traders--bd4a7bfd | 10 https://stocktwits.com/news-articles/markets/cryptocurrency/coinbase-faces-criticism-for-fee-structure-again-nansen-ceo-calls-it-insane/cmUY2VlR49B
11 https://247wallst.com/investing/2026/06/17/forget-gld-the-same-gold-costs-75-less-in-this-fund/ | 12 https://www.interactivebrokers.com.au/en/pricing/commissions-home.php | 13 https://support.zerodha.com/category/account-opening/charges-at-zerodha/articles/stt-etfs | 14 https://sharpely.in/etfs/nippon-india-etf-gold-bees/4957 ; https://goldenpi.com/blog/?p=15886 | 15 https://select.finology.in/articles/broker/dp-charges-in-zerodha
Gold other: https://support.paxos.com/articles/2899561282-pax-gold-fees ; https://algotest.in/blog/gold-lot-size/ ; https://cmegroup.com/markets/metals/precious/1-ounce-gold.contractSpecs.html ; https://www.gold.org/goldhub/gold-focus/2026/05/india-gold-market-update-import-tightening
FIU: https://beincrypto.com/india-crypto-exchanges-aml-registration-fiu | USDT premium: https://theblock.co/post/406502/indias-usdt-premium-tops-8-5-as-crypto-remittance-crackdown-squeezes-stablecoin-supply-report | FX: https://razorpay.com/blog/wire-transfer-charges-india-fees-explained/ | LRS: https://upstox.com/learning-center/share-market/what-is-the-liberalised-remittance-scheme-lrs/article-1709/ | Outage: https://www.bitmex.com/blog/site-announcement/ddos-attack-13-march-2020 | Spread study: https://arxiv.org/html/2112.07386v7 (paper attribution inferred from search result)
Data: https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/ ; /futures/um/daily/{aggTrades,bookTicker}/BTCUSDT/ ; /spot/. About 1 GB downloaded, deleted. Scripts: funding.py, eff.py, measure.py, upkeep.py.
