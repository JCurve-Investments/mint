# Execution and capital (tracks D and C). Plan, 29 December 2026, written before any result of this study
Seen before: BRIEF, rules4, base, eng, FUNDING.md, fusion plan and report; so E1/X0/X1 headline figures and "a point of funding is worth .27 to .29" are known. Nothing dated 1 July 2025 or later is read. Paper only.
**Data.** Engine prices (hourly). One-minute Bitcoin/USDT from data.binance.vision, August 2017 to June 2025 (95 monthly files, tested reachable). Before that hourly only, so delays under 60 minutes are measured from August 2017. Gold: daily closes only; delay for gold = next session.
**Instrument.** Copy of the exchange ledger with an order log, a book of every dollar's place and every profit source. Must equal E1 to 1e-12 with switches off, sources must add up to the change of the account.

## D. Main measure: shortfall in points of the account a year, buys and sells signed so that plus = cost
D1. All net Bitcoin orders since Oct 2015 and Jan 2020: fee, slip and spread as modelled, delay 1, 5, 15, 30, 60, 360 min; error by 91-day blocks. Also delay less the ordinary drift of Bitcoin times signed order, so that "Bitcoin rose anyway" is not called momentum.
D2. Impact: Y=1 x day swing x (order / day's Binance spot dollar volume)^.5 for accounts fixed at 10 thousand, 1 million, 100 million dollars. Before Aug 2017 volume is an assumption (10 million a day). Gold: volume of the gold fund.
D3. Missed: whole ledger run again with every order 1 h, 6 h, 12 h late, with 5% / 10% of decisions missed at random (20 draws), with the exchange down for 6 and 24 h after the 20 wildest hours.
D4. Rules on the netted target, for Bitcoin: band .02,.05,.10 to centre; the same to the edge; full exit always when target is 0. Slices over 2, 3, 6 h. Confirmation: an order goes out only if the target has stood on the same side for 4 decisions (one day); hindsight figure of orders that reverse within a day as ceiling.
  Judged: return less E1 scaled to the same swing, and to the same worst fall; split into cost saved (nearly certain) and timing (luck). Error 91-day blocks. **Real** = cost saved is over 0 AND total at equal swing is not below zero by one error in either window AND it holds in most training worlds' mechanisms (bank 31001, first histories, two errors). With about 11 rules tried, the best of them is expected about 1.6 errors up by luck alone.
D5. E1, X1, X0 and rules at costs x1, x2, x4.
Expectation: one-way orders; delay cost small (<.3 a year at 60 min), positive (it buys strength). Band .02 to centre saves under .3. Edge better than centre in cost, worse in tracking.

## C. Main measure: points a year by source, share of dollars by place (mean, peak), least cover
C1. Places by day: coins at exchange, coins at keepers, exchange dollars above / below zero, gold fund, crash dollars, T-bills. Sources: price of coins, short, funding, gold, T-bills, crash orders, interest owed, fees.
C2. Counted twice: hours where T-bill cash is under zero, and crash dollars standing when the exchange waits for a refill or gold is unpaid; worst 20 days.
C3. Safety: least (0.95 x coins + dollars) / short by hour, price multiple that closes the short, with crash dollars taken as lost.
C4. Candidates: crash share 0/5/10/15%; exchange dollars swept above 1%/2% (24 h and 72 h delay) instead of 5%; gold contract + T-bills with financing T-bill +.25/+.5/+1.0 (money market yield is T-bill -.25) and 10% margin without interest; coin share .25/.30/.375/.45 at funding 0, 3%, actual. Rival: E1 at equal swing. Accept only gains that come from arithmetic (interest, fee), not from past prices.
At most two candidates go on. Training worlds only; exam banks stay shut.
