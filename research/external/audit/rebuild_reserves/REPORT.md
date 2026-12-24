# Independent rebuild of the two reserves (24 December 2026)
Written from the rules alone. First numbers were committed (5ffbd34b0) and the attacks too (5a48b6ed3) before any published figure was opened. All prices end 30 June 2025. "Extra" is points a year above T-bills. Brackets hold one block error (91 days). Run: `python3 reserves.py CACHE OUT.json`, then `python3 attack.py CACHE OUT2.json`.

## Result
| | Extra, all | Extra since 2022 | Worst fall | Time in trade | Double costs, all / since 2022 |
|---|---|---|---|---|---|
| Crypto, mine (Jan 2020 on) | **9.23** (2.92) | **1.60** (.95) | 1.05% | 56% | 8.52 / .96 |
| Crypto, published | 7.8 | 1.4 (.9) | 1.2% (stored series) | | |
| Regulated, mine (Dec 2017 on) | **1.41** (.35) | **.94** (.28) | 1.08% | 46% | .72 / .31 |
| Regulated, published | 1.41 (.40) | .83 (.28) | 1.2% | | .97 / .41 |

Extra by year. Crypto: 2020 17.9, 2021 29.2, 2022 .0, 2023 .7, 2024 4.9, half of 2025 .1. Regulated: 2018 .3, 2019 1.3, 2020 4.8, 2021 1.0, 2022 .0, 2023 1.4, 2024 1.5, half of 2025 .5.

**Regulated: reproduced** (gap .00 and .11). **Crypto: reproduced since 2022 (gap .2), not since 2020 (gap 1.4, limit .5).** I ran the project's own frozen program on my fresh data. It gives 9.28 and 1.67, so the two programs agree and the rule is reproduced. The project's stored BTC and ETH series (`frontier/income.json`) gives 8.71, because it resets the pair to size daily for free. I found no stored calculation that gives 7.8. A version that pays to reset every day gives 7.6 (simple average) and 1.2 since 2022, which is close, but that this is the source is my guess. The figure 7.8 should be corrected or its source shown. The error is on the careful side.

## Where the written rule was silent (all-period extra under each reading)
**Crypto, my choice 9.23.** Margin also earns T-bills 9.54. Cost charged on each leg 8.52. Drift measured on the margin instead of the coin 8.63. Drift of 25 points 9.60 (impossible: the margin would be gone first). Halves levelled daily 9.20. Midnight funding given to the day before 9.25. Compounded rate 9.20. One day later 9.15. T-bill known the same day 9.23.
**Regulated, my choice 1.41.** This rule leaves much more open:
- What happens at expiry. On the last Friday the file still shows the old contract at its London settlement price. I book nothing between expiry and the next session. Counting the new contract from expiry gives 1.69 (1.25 since 2022), and is what a real holder who sells on expiry day should get. Using the printed price as it stands gives 1.73. Leaving the coin unhedged over the weekend gives 5.22 with a fall of 8.5%. Chaining contracts as printed gives -.79.
- Gap on expiry day (zero days left): skipped 1.41, counted as one day 1.22.
- Trade at the signal's own close 1.27, two sessions later 1.42. No resize at contract change 1.44, free resize 1.48, no margin refill 1.50. Double trading costs but single coin cost .78.
- The hour must be 16:00 New York. At 17:00 the result is -.26 with a 7.1% fall, purely from clocks that do not match.

## Attacks
**(a) Tests.** 24 checks with scrambled later data: no look-ahead. A planted zero gap gives exactly zero extra. Planted funding of 21.9% gives 16.2 against 16.4 by hand. A planted 20% gap gives 10.0 against 11.1 by hand; the missing point is the expiry weekend above, and counting it gives 11.0.

**(b) Margin.** *Crypto at 25%:* the exchange's own mark price would have used up the short's margin on **6 days** (margin under 1%): BTC 26 Dec 2020; ETH 1 Aug 2020, 21 Nov 2020, 3 Jan 2021, 3 May 2021, 27 Nov 2024. On 38 coin-days it was under 5%. The published expected gain does not mention these past days. Each event moved the pair between -1.8% and +3.9% under my assumed fees, so the average harm is small but the hedge is lost at the worst moment. Resizing at 10% drift leaves 1 such day and costs .5 a year. A 60/40 split leaves none but cuts the extra to 7.1, and .93 since 2022. On last-trade prices ETH also shows 323 dollars on 13 March 2020 while the mark price was 139; that is a bad print. **The project's forward test stops as failed if "a day high uses up the margin", and it uses last-trade highs. Its own program raises that flag on 10 past days. The test is likely to end for this reason alone in a lively year.**
*Regulated at 50%:* margin never ran out; the lowest was 24% of contract value. Of 826 sessions, day highs broke a 40% requirement once, 50% 14 times, 60% 52 times and 100% 605 times. Resizing to stay above the requirement gives 1.65, 1.55, 1.45 and 1.12 (since 2022 1.16, 1.08, 1.02, .79). A strict broker lowers the gain but does not remove it.

**(c) T-bill income on margin.** The regulated extra depends on it. If the broker pays nothing on margin, the extra is .77 for all years and **-.25 since 2022**; with half the income it is 1.09 and .35. It is really earned only if the broker accepts T-bills as margin. For crypto the rule already counts nothing on margin; dollars there would add .4 since 2022. Stablecoin lending rates could not be compared: the free source was refused by the network and searches gave no yearly history.

**(d) Concentration.** Crypto: 89% of all extra came in 2020 and 2021, 54% in 2021 alone; the best tenth of days gave 74%. Outside those two years it is 1.5. Regulated: 56% came in 2020 and 2021; without them .83. Average funding fell from 31% (BTC) and 38% (ETH) in 2021 to 4 to 5% in 2025. **Honest expectation for the next year, before any loss event: crypto about +1 (range -1 to +5), regulated about +.7 (range -.3 to +2).** The four latest yearly blocks give means of 1.4 and .9 with 80% ranges of -2.6 to 5.3 and -.3 to 2.1. My central figures are set lower by judgement, because the latest funding is low.

**(e) Timing.** Crypto: always holding gives 9.17, and 1.38 since 2022. The rule adds .05 (.31), and .20 (.40) since 2022: no proven skill. It does beat all 200 random timings, but those are in the trade only half the time. Regulated: always holding gives .85, and .17 since 2022. The rule adds .53 (.36), and .73 (.44): likely useful, not proven.

**(f) Roll and size.** Rolling 5 sessions early gives 1.47 or 1.77, depending on how the unseen next contract is priced (assumed; the free file lacks it). Extra since 2022 after rounding down to whole contracts, against .91 unrounded (simple average):

| Account | $10k | $25k | $50k | $100k | $250k | $1m |
|---|---|---|---|---|---|---|
| Standard, 5 BTC | 0 | 0 | 0 | 0 | .05 | .70 |
| Micro, .1 BTC | .39 | .69 | .78 | .86 | .89 | .90 |
| Micro with $3.35 a side on top | .20 | .37 | .43 | .48 | .50 | .51 |
| .02 BTC (weekly contract, from 2024) | .78 | .86 | .89 | .89 | .90 | .91 |

At 107,000 dollars a coin, a 10,000 dollar account cannot sell even one micro, and a 1 million account cannot sell one standard. Contract sizes are reported ([CME comparison](https://www.cmegroup.com/markets/cryptocurrencies/files/bitcoin-product-comparison-guide.pdf), [weekly fact card](https://www.cmegroup.com/markets/cryptocurrencies/files/bitcoin-friday-futures-fact-card.pdf)). The .02 contract expires weekly, so its real cost would be higher than shown. A .01 contract could not be verified. The $3.35 is $.85 commission (reported, [IBKR](https://investors.interactivebrokers.com/en/pricing/commissions-futures.php), other pages say $2.25) plus $2.50 exchange fee (assumed). It is partly double counting with the .15%.

**(g) Yearly chance of loss that cancels the extra** (money exposed all year; total loss / half recovered). Crypto since 2022: 1.5% / 3.0%. Crypto since 2020: 8.2% / 16.5%. Regulated since 2022: .9% / 1.8%. At an expected +1, crypto breaks even at about 1 in 100.

**(h) Hourly.** Crypto worst fall 1.4% against 1.05% daily. Counting hours beside Binance spot outages it is 1.7%. A single coin's pair fell 2.3%. Regulated: free hourly futures prices do not reach back; session opens suggest 4.6%, but mostly from clocks that do not match, so I do not use it.

## Which conclusions rest on assumptions
Data: funding, prices, T-bills, the fall in the premium. Assumed: all costs, no exchange loss, no forced closing, T-bill income on margin, the next contract's price at a roll, exact simultaneous prices. Tax, real bid and ask prices, and real broker margin history are not checked.
