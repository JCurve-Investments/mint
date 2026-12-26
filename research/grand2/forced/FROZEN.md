# Frozen rule, 24 December 2026, before any 2024-01 to 2025-06 figure was computed
Seen until now: design 2020-02 to 2022-12 and 2023 for about 280 order/exit/gate cells (long and short) in `sweep.py` and `sweep2.py`, plus 60 sizing, layer and queue cells. Nothing of the final block except that its files arrived.

**Cause found (design years).** Orders tied to the index (B) did not beat orders under the last price (A): hypothesis H1 failed. What pays is H2, a fall of the whole market at once; lone falls, mostly after a pump, pay little or nothing. The gain is the coin's own price coming back, not the gap between contract and index closing. The -70 to -99% fills were LUNA in May 2022, already down 40% within the day.

**Rule F (registered test, one-sided, mean daily account return above zero).**
1. Universe: the 100 most traded Binance USDT contracts of the previous month (rank by volume).
2. Each minute, with data to the end of the minute before: *market gate* = at least 25% of those contracts are down more than 2% over 15 minutes; *living* = the contract is not down more than 40% over 24 hours.
3. Trigger: gate and living hold, and the contract's low in the minute trades .1% through the level 5% under its last finished 5-minute close.
4. Buy at the next minute's open as a taker, .5% of the account a contract, at most 10% of the account together, most traded contracts first when several trigger in the same minute; one position per contract. Sell the same money of Bitcoin contract at the same open.
5. Close both at the first minute open after the contract has closed at or above halfway between the trigger level and that 5-minute close; at the latest 4 hours after entry.
6. Costs: .05% fee + .15% half spread and slippage a side for the coin contract, .06% a side for Bitcoin (.52% a round trip in all). Doubled: 1.04%. Measured half spreads in 32 crash episodes of 2023 were .04% in the five minutes of the fall and .02% an hour later, so this is on the hard side.

Why a taker and not a resting order: resting orders earned more in design (5.1 against 3.9 points) but 100 resting orders can fill together before they can be cancelled (up to 48% of the account, worst day -1.8%). Buying a minute later keeps the cap exact and hardly gives anything up besides the fee.
Chosen by the t value in design (t 7.1 by day; 2023: 3.1; above zero at double costs in both).

**Pass marks.** p < .05 (by day, and by month as a check); above zero at double costs; better than random-time copies and than Bitcoin bought at the same moments; above zero without the best 5 days; worst day above -1%.
**Reported beside it, not tested:** the resting-order version, no hedge, late hedge, missed fills, 5% cap, neighbouring exits and depths, the mirror (selling squeezes), a skill-free copy.

## Pair rules, frozen the same day (design 2021-22, 2023 seen; 12 large coins, real coin and contract minutes)
**T, timing:** to open a pair, wait up to 24 h for the first minute whose premium is in the top 5% of the past week, to close, the bottom 5%; act at the next minute's open. Compared with acting at 00:01 UTC, funding while waiting included. Design +4.6 (open) and +6.3 bp (close), 2023 +2.7 and +3.5; with two minutes of delay a third to a half less.
**S, stepping out:** a pair holder closes both legs at the next open when the contract is 1% or more under its normal premium (median of the past day) and reopens at the first open after the gap is below .1%, at the latest after 48 h. Cost .34% for the round trip. Design +23 points a year on the pair's money (error 11), 2023 +6.3 (2.0); nearly gone after a delay of 5 minutes, thin without the best 5 days.
Both are looked at once in the final block as secondary questions, S as a second registered test (one-sided, by day): counts for Holm are F and S.
