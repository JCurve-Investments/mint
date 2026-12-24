# RESTING-1: are resting orders really cheaper for MINT? (fixed 24 Dec 2026, before any fill was simulated)
Track 3 of AP's brief of 24 Dec 2026 09:18 UTC. Paper research. Nothing dated 2025-07-01 or later is used. FWD-ORDERS, FWD-V1 and every frozen file stay untouched.

**Why earlier work stayed open.** CARRY-K1K4 used daily prices and assumed that every resting order is filled one day later. The fill cost it borrowed (.014% an order, 5% missed) came from single Bitcoin trades, where a missed order chases a running price. The funding trade is a pair (coins against a perpetual): if the pair is not resized for an hour, price moves cancel and only the gap between the two legs moves. That was never measured. No fill in either idea was checked against an exchange's real order book.

**Data.** Kraken futures one-minute order book (best bid, best ask, depth) and one-minute trades, from the first available day of 2023 to 30 June 2025 (new). Kraken futures one-minute trades before that (new). Coinbase BTC-USD one-minute trades, 2020-07 to 2025-06, standing in for Kraken's coin market, whose history is blocked here (new). Binance coin-margined BTCUSD perpetual, every change of best bid and ask with sizes, plus all trades, 24 days spread over May 2023 to March 2024 (new contract; EDGE-1 used the dollar-margined one). Tardis full order books: tried, the free quota is used up until mid January; not worked around.

**Fill rule (minutes).** Order arrives at the start of the next minute after the decision. A resting order is filled only in a minute with a trade strictly beyond its price; trades at the price do not count (back of the queue). The other leg is then traded immediately at the price of the END of that minute, worse than reality.

**Main tests (Holm over 3, one-sided, blocks of 4 weeks).**
- P1 funding pair: every day 00:00 UTC from July 2020; direction sell coins and buy back perpetual if Bitcoin rose over the last 7 days, else the reverse (that is when a resize happens). Coins rest at the best price up to 60 min, the perpetual is traded immediately after the fill; unfilled: both immediately. Measured: pair cost against trading both at once, before fees. Pass: at least half of a fee gap of .15% survives (lower 90% limit).
- P2 trend orders on Kraken's real book: decision hours 00, 06, 12, 18 UTC from 2023, side of the last 24 h move, rest 30 min, then immediate. Saving after Kraken fees .02%/.05%. Pass: above 0, Holm p < .05, above 0 in both halves.
- P3 same as P2 for Ethereum (does it reach beyond Bitcoin).

**Shown, not tested:** waits 5, 15, 60, 240 min; re-pricing every minute; both legs resting; perpetual leg first; MINT's actual resize days; stormy against calm days; the 10 worst cases; queue rules on Binance ticks (nobody cancels; cancellations in proportion; only trades beyond the price) to see how far the minute rule errs; fee lists of different exchanges; width of the resize band.
**Money.** The saving goes into MINT's own funding part on its real resize days, compared with the best MINT at equal risk (Project 226 bench), against two starting points: MINT as recorded (flat 1% a year) and MINT with the simulated market-order cost. Doubled bad fills and doubled costs shown.
**Funding received (for FUNDING-PARK).** Kraken's funding rebuilt from its published formula and the gap between perpetual and index, 2022 or 2023 to June 2025, as a share of Binance's over the same days. Break-even for parking is about 65%.
**Final status words:** supported, rejected, research exhausted, awaiting specific evidence.
