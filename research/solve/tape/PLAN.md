# TAPE: signed orders by size on the whole Binance tape (barrier 16; problems 1 and 4). Written 2 January 2027, before any return was joined
Read: BRIEF3, CRITERIA, who2 (report, plans, programs, ledger), devil/SIGNOFF, barrier/BRIEF, doors/BRIEF2, six/STANDARDS.
## What is new
Earlier tries with signed trades in this programme, found by search (13 families): HYBD-TAKER (next hours, rejected); FG-BTCFLOW and FG-XCOIN (weekly, all sizes, inconclusive / rejected; its blend link .065 fell to -.001 when 2020-22 was added); BYAKUGAN with EIGHT P1 and B1 and RECOVERY R2 (taker share at buys, inconclusive); FILTER-1 clue 12 (taker share); edge1/inv4 (1 and 4 hours, lead only); bottle2 I2/F3 (withdrawn) and I3 (-.012 (.012), rejected); grand2 intraday FLOW; resolve153 taker buying on 40 coins; barrier CNBREAK (Chinese futures); who2 W2-T1 (Coinbase, by size, sampled: -.039 (.035)). bottleneck and six hold none; next1/audit only lists the above.
**New:** every trade on the largest exchange, not a sample; split by size of ORDER; from August 2017. Not new: the prices, seen many times. So "promising" is the best word.
## Data and time
52.3 GB zipped, 95 months. January 2021 (1.0 GB, 65 million lines): 37 s to load, 32 s to reduce, so about one hour in all; one raw file at a time, free disk 29 GB. No sampling needed. Each file is checked against the published sha256. 
**Order** = neighbouring prints, same taker side, same millisecond (2025 stamps are cut to milliseconds); sizes added. Hourly net and gross volume in 200 size steps are kept, no price.
## Zero fees and wash trading (fixed now)
BTCUSDT had no fee from 8 July 2022 to 21 March 2023 (the files swell 3 to 6 times). These 257 days are **taken out of everything**: no clue on them, and limits, means and swings are formed from the other days only. Shown beside: kept in; and alone. Wash trades in other years can't be told from real ones here; if they have no lean they only weaken the clue.
## Main test, one look
Clue as in who2, unchanged but for volume in place of the number of orders. Large = at or above the 95th percentile of order sizes of the past 30 days, small = below the 75th. I = (bought - sold) / all volume of the class, over 7 UTC days. Each less its past 365-day mean, over its past 365-day swing (300 days at least). Clue = large less small, cut at 3.
Partial rank link of the clue of day D-1 with the move from the close of D to D+5 over its 60-day swing, holding what MINT already knows: 5-, 30-, 90-day moves, distance from the 200-day average, 60-day swing. Error: larger of time shifts and 60-day blocks. All days with a clue, mid 2018 to 30 June 2025. Early = to 2021, late = from 2022.
**Expected side: plus.** Who must buy big cuts the order up and goes on for days; small buyers react to the price. Against it, stated now: Coinbase gave -.039, and small buyers alone +.057, on many of the same days.
**Pass:** +.06 or more, above two errors, both parts plus. **Lead:** above two errors, both parts plus, under .06. Either one opens ETHUSDT (same program, no change, zero-fee days not taken out there, as ETHUSDT paid fees). Anything else: ETHUSDT stays unread.
**Power:** about 2,250 days; error near .045. A true .10 passes two errors 6 times in 10, .06 1 in 4 to 3 in 10. So a failure excludes .06 only if value + 1.645 errors is under .06.
**Holm:** my one try; and with the 13 families above, 14 tries: p must be under .0036. I give both.
## Shown, no tries
Each class alone with both parts; by number of orders; largest .5%; no delay; 1- and 20-day sums; next 1 and 20 days; raw; MINT's holding held equal too; by year. Causes: flow with the same week's price, with its own next week, hour by hour.
**MINT's Bitcoin half:** size x (1 + .15 x clue), at equal swing, 5 and 10 points of .01% a side; .30 beside it.
**Breakouts (problem 4):** each holding spell of the Bitcoin half above 5%: size x (1 + .5 x clue at its start), 0 to 2, never above 1. Marks: false-rise loss a tenth smaller, 90% of the ten best kept, two errors better than 1,000 random shuffles of the same sizes, result not lower. Also fresh 20-day highs against the next 20 days.
## If it fails
Cause by the lines under "Causes". Barrier 16 may be signed off for free data only if (a) the upper bound is under .06, or (b) it is said plainly that .06 is not excluded and how many years would be needed.
No day from 1 July 2025 on is asked for.
## Checks before the seal, no return used
run.py was run on mixed-up returns with a planted link, on the months then loaded: it found the plant (+.24 (.06)); hourly and money parts were run with the clue moved 5,000 hours / 200 days out of place. The program's sha256 is sealed with this plan.
Whole tape loaded: 95 months, 5.09 billion trades, 2.09 billion orders; day volume and bought volume agree with Binance's own day file to 1e-7. Clue on 2,283 days from July 2018. Odd and even hours agree .77 (large .69, small .89), so thin sampling is gone. But Binance and Coinbase do NOT agree: weekly large -.08, small -.05, all .00, clue -.05. Noted before the look: who starts trades on one exchange is not who starts them on another. Nothing was changed for it.
