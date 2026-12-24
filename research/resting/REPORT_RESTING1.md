# RESTING-1: final result (24 Dec 2026, after the test on Kraken's own coin market)
This part replaces the funding-pair numbers in the first report below, which used Coinbase as a stand-in. Points = extra return a year at MINT's risk, against MINT as recorded.

**Answer.** Resting orders do not add profit to recorded MINT. At Kraken's entry-level fees they cut a loss that MINT's record does not show: from -0.55 to -0.21 points a year on the funding trade. The choice of exchange matters more.

| Fees for coins, immediate / resting | Funding trade, immediate | Funding trade, coin order rests | Plus resting trend orders (Kraken futures) |
|---|---|---|---|
| **Kraken entry level, .80 / .40% (base case)** | -0.55 | -0.21 | -0.11 |
| Kraken with $20,000 held, .38 / .22% | -0.07 | +0.01 | +0.11 |
| MINT's assumption, .40 / .25% | -0.09 | -0.03 | +0.08 |
| Coinbase Advanced entry, .60 / .40% | -0.32 | -0.20 | -0.10 |
| Binance entry, .10 / .10% | +0.25 | +0.16 | +0.26 |
| Deribit planned, .05 / .02% | +0.33 | +0.26 | +0.36 |

- **Kraken coin trades** (344 day windows, order of 00:01 UTC): 93 to 95% filled within the hour, half within 36 seconds. Price lost to bad fills: .047% (.010) on the sample of 228 days, .109% (.041) on MINT's own 116 days, against .031% with Coinbase. Kraken's coin price follows the wider market with a delay, so resting orders there are hit when the price has already moved.
- **The planned test** passed only just on the sample (61% of a .15% fee gap kept, lower limit 50.1%) and fails on MINT's own days (22%, lower limit below 0).
- **A faster hedge helps but does not rescue it** (after looking; hedge priced with Binance seconds): .073% (.013) on MINT's own days when the hedge comes 2 seconds after the fill.
- **Rule of thumb:** resting the coin order pays only where its fee is lower by more than about .05 to .08%. At Binance's or Deribit's entry fees, trading at once is cheaper, if fills there are as bad as at Kraken.
- **The funding trade itself:** in MINT's record it adds 0.63 points. Traded at once at Kraken's entry fees, about 0.08 is left; with resting orders about 0.42.

**Status.** CARRY-K1K4: rejected as extra profit, by the rule fixed before the test; keep it as the way to trade if the coins are bought at Kraken. ORDERS-PATIENT: supported on Kraken futures (+0.10). FUNDING-PARK: awaiting Kraken's real funding.
**Fees.** .80 / .40% is on Kraken's own fee page according to a search extract; the page itself could not be opened. The other lists come from third parties. The Devil's Advocate reviewed the first report, not this addition.

---

# First report: before the Kraken coin test (funding-pair figures superseded)
Paper research on data to 30 June 2025. MINT, its paper tests and FWD-ORDERS are unchanged. "Points" = extra return a year at MINT's risk. Error or 90% range in brackets.

**Answer.** Resting orders are a small, real cost saving, not a new source of profit. At the fees MINT assumes they are worth about +0.29 points against trading at once, but only about +0.18 against MINT's recorded result, because the record already assumes cheaper trading than MINT would really get. Which exchange and fee level is used matters more than the order type.

| | Against immediate orders | Against MINT as recorded | Status |
|---|---|---|---|
| Funding pair, coin order rests (CARRY-K1K4) | +0.19, range +0.03 to +0.19 | +0.07 (p .08), range -0.03 to +0.19 | awaiting specific evidence |
| Bitcoin trend orders rest 30 min (ORDERS-PATIENT) | +0.10 (range +0.04 to +0.13) | same | supported on Kraken futures at a .03% fee gap |
| Both | +0.29 | +0.18, cautious case +0.08 | |
| Fewer switches of the funding trade | nothing | nothing | rejected |
| Gold | at most +0.003 | | research exhausted: the fund's price gap is already tiny |

## What was measured
- **Kraken futures, real order book.** 1.1 million minutes from June 2023 to June 2025, 3,040 decisions per market. A Bitcoin order that rests 30 minutes is filled 94% of the time. Before fees it LOSES .013% (.002): the 6% that are missed cost .29% each. Kraken's fee gap of .03% turns that into a saving of .015% (.002). Ethereum .009% (.003). Both pass after correcting for three tests (Bitcoin p below .0001, Ethereum p .003), and both halves of the period are above 0.
- **Place in the queue.** Every price change on 24 days of Binance ticks, 6,720 orders. Filled within 30 minutes: 91% if nobody in front cancels, 93% if cancellations are spread evenly. Queue rules change the cost by only .003%. One second after a fill the price is .010% worse than the limit, after a minute .020%: that is adverse selection. Before fees the loss there is .021% on orders with the move, so on an exchange with a very narrow gap a .02% fee gap is not enough.
- **Funding pair.** The two legs offset each other, so waiting is nearly free: cost .012% (.004) over 1,818 days. This is why earlier work, which borrowed the cost of single orders, stayed open. On MINT's own 116 resize days it is .031% (.038), almost all from 13 May 2021. If the hedge comes a minute late it is .12%, so the second order must be automatic.
- **Both legs resting** costs .040% instead of .012% and leaves one leg open for 6 minutes on average. Not worth it.
- **Re-pricing every minute** fills 99.7% and does as well as waiting (.016% against .015%).

## Fees decide (yearly points against MINT as recorded, funding pair only)
| Fee list for coins, immediate / resting | Immediate | Resting |
|---|---|---|
| MINT's assumption, .40 / .25% | -0.12 | +0.07 |
| Kraken entry level since 9 July 2026, .80 / .40% (reported) | -0.58 | -0.10 |
| Kraken with $20,000 held, .38 / .22% (reported) | -0.10 | +0.11 |
| Coinbase Advanced entry, .60 / .40% (reported) | -0.35 | -0.10 |
| Binance entry, .10 / .10% (reported) | +0.23 | +0.25 |
| Deribit planned, .05 / .02% (reported) | +0.30 | +0.36 |

"Reported" means from search extracts; Kraken's and Coinbase's fee pages could not be opened here, and sources disagree. MINT's record charges a flat 1% a year for the pair. Real resizing costs 1.25% at MINT's assumed fees and 2.2% at the reported new ones.

## What is proven, and what is not
- Every resting method loses before fees. The tests pass because the exchange charges less for resting. No forecasting skill is shown.
- The pair passed its planned test on all days (91% of a .15% fee gap kept). On MINT's own 116 days alone 79% is kept, but the lower limit is 38%, so that smaller sample would not pass.
- Coinbase stands in for Kraken's coin market. If prices had to go .05% beyond the limit, the pair's gain falls to +0.11 against immediate orders and to 0 against the record.
- **Can be settled without waiting:** fills on Kraken's own coin market for the 117 resize days, from Kraken's public trade history (api.kraken.com, blocked here).
- **Needs a live log:** the time between a fill and the hedge, refused orders, and the fee level of AP's account. FWD-ORDERS continues for Deribit until 23 March 2027.
- **FUNDING-PARK stays open.** Kraken publishes only one year of funding. A rebuild from price gaps failed its check against Kraken's published rates, so it was not used.
- **Idea seen after looking, not a result:** resizing the pair at 15% instead of 10% drift saves about +0.17 at immediate orders, but raises the coins' share of the pair's money from 82% to 86% and so thins the margin.

## Corrections and limits
- The Devil's Advocate found that Kraken's one-minute candles open at the previous close, which counted some fills without a new trade. Repaired: Bitcoin saving .020% became .015%, Ethereum .018% became .009%. Both versions are in `out/`.
- Clock of Kraken's book history: a ten-minute check against the live book was too short to settle it. Two other checks support it: over two years its rows match Binance best with no delay, and a version that never uses the book for the order's price gives a saving of .017% to .020%, not less than the .015% quoted.
- Tardis full order books could not be used: the free download limit is spent until mid January 2027.
- Checking the funding formula read Kraken funding, prices and books of 23 and 24 December 2026, and one probe showed two funding rates of 17 December 2025. No test used them.
- Code: `fetch.py`, `fills.py`, `queue_ticks.py`, `robust_trend.py`, `sleeve.py`, `money.py`; review in `devil/REVIEW.md`.
