# BARRIER-1, Track A (information). Written 1 January 2027 BEFORE any result
**Seen so far:** file formats, row counts, first and last dates, a few single margin readings, and a warning that every pool was used before for other questions. No link with a later price was looked at.
**Searched for earlier use (grep over research/ and the audit store):** no hit for combined-less-futures-only reports, option positions by trader group, Bitfinex pos.size, gold futures against spot minutes. Near neighbours: futures positions in 45 markets (level: nothing), one-week futures changes, open interest as a gold clue alone (EDGE-1, nothing), quoted activity and front-contract volume at breaks (C3, nothing; volume jumped at contract changes).
**Dropped from the list, with reasons:** (d) raw Bitcoin chain: coin age needs every input joined to its birth, 80 to 600 MB a day, about a terabyte; the ready series are not in the free CoinMetrics file. Stablecoin supply was tested twice. (e) liquidations: the free files start 25 May 2025 or later, 36 days before our last allowed day; no power. Replaced by T4.

Four tests. Returns are in units of the market's own 60-day swing, cut at 4. Nothing after 30 June 2025.

**T1 Option positions of trader groups.** Economic reason: an option buyer pays a premium, so has a stronger view or a stronger need; a group's options are where borrowing-limited views sit.
- Clue: P = (large speculators' long less short, futures AND options together) less (the same, futures only), over open contracts of futures. Legacy report, March 1995 on. dP = one-week change over its own past 52-week swing. Cut at 3.
- Public: Friday 15:30 New York for Tuesday. Used from the close of the first trading day at least 6 days after the Tuesday (Monday); delays of the 2013, 2018-19 and 2023 stoppages counted as 42 days.
- Main form: pooled link (rank) of dP with the next 5 days, in about 33 futures with Yahoo prices. Shown: 1 and 20 days; level of P against its past three years; managed money and leveraged funds from 2006; the link after taking out the past 5 and 20 day moves and the group's FUTURES change; gold alone.
- Breaks: last dP (and P) known at a 20-day break, in the break's direction, against the next 20 days in that direction. True against false.
- Develop 1995/2000 to 2012; exam 2013 to June 2025, opened once.
**T2 Bitfinex margin longs and shorts, Bitcoin.** Reason: large slow holders on borrowed money, seen minute by minute since November 2016, before perpetual data.
- Clue: M = longs less shorts. dM = 5-day change over its own past 180-day swing of such changes. Read at 23:59 UTC; trade from the 00:59 close of the next day's first hour.
- Main form: link with the next 5 days. Shown: 1, 20 days; longs alone; shorts alone; net of past price move; at 20-day breaks dM over the 20 days before.
- Develop to end 2020, exam 2021 to June 2025. Replication with ten other coins, weekly, own return less Bitcoin's.
**T3 Gold futures against spot at the same minute.** Reason: futures under spot plus interest means metal is scarce or futures sellers press; a wide premium means buyers press in futures.
- Clue: B = log(Yahoo front future close, which is the 13:30 New York settlement, over HistData spot at 13:30) less T-bill interest to an ESTIMATED last day of the front contract. Contract-change days dropped. Clue = 5-day mean of B less its 60-day median, over its past 250-day swing. Public the same day; traded at the next day's close.
- Main form: link with the next 5 days of GLD. Expected sign: none claimed, so two-sided. Shown: 1, 20 days, silver, breaks. Develop 2009 to 2016, exam 2017 to March 2025.
- First the clock: for each year the offset minute with the smallest spread of B must be 13:30 (or 13:25 for silver); otherwise the year is dropped.
**T4 Open contracts summed over ALL months at 20-day breaks.** C3 said this is what would reopen problem 4 (volume over all contracts). Substitute: weekly CFTC open contracts, all months, so no jump at contract changes. Reason: a break with new money in it (rising contracts) should last; a break made by closing should fail.
- Clue: change of log open contracts over the 4 weeks to the last report public at the break, over its own past swing. Second clue, shown: options' share (combined less futures-only open contracts), same change.
- Event: first close above/below the last 20 closes (none in the same direction in the 5 days before). Outcome: next 20 days in the break's direction.
- Develop to 2012, exam 2013 to June 2025.

**Error bars.** Shifted-time placebo: the clue of all markets moved together by 400 random lags (at least 26 weeks, wrapped inside the window); error = spread of those links. For breaks: bootstrap by calendar month, and the same lag placebo.
**Tries counted for Holm:** the main number of each of the four tests plus the break form of T1, T2 and T3: 7. Everything else is "shown".
**Pass mark of a clue:** exam link above two errors, same sign as development, Holm under .05. **Worth inside MINT** is only computed when the clue passes: E1 position times (1 + .5 x clue), at equal swing, against E1 and a smaller E1, costs 5 bp a side on Bitcoin, 2 on gold, then doubled. Needed: half a point a year above two errors.
**Power.** T1: 33 futures worth about 10 separate ones x 650 weeks: error near .012, so a link of .035 is seen. That is less than a usual cost (needs about .03 to .05). T2: 234 separate weeks in the exam: error .065, only .13 is seen; ten coins help. T3: 410 weeks: error .05, .10 is seen. T4: about 33 x 12 years x 9 breaks = 3,500: error near .025 to .03.
**After a failure:** cause, root, one different second design, written here before it is run, and counted in the ledger as its own try.

## Before the exam of T1 and T4 (development seen)
Development: T1 main -.012 (.007), at breaks -.018 (.013); T4 +.036 (.013). Forms unchanged. Expected signs for the exam: T1 minus, T1b minus, T4 plus. Money reading for T4 (t4m.py) fixed now: size 1.5 when dO is above zero, .5 when not, 20 days, equal swing, 3 and 6 bp a side; random sizes of the same spread beside it. T3 clock: the bar stamped 13:29 (gold) and 13:24 (silver) fits every year 2009 to 2024; 2025 does not fit and is dropped, so the T3 exam is 2017 to 2024.

## After the first exam (T1, T4 failed), written before the second designs run
- **T1 cause check (diagnosis, not a try):** the same link with no delay (from the Tuesday close itself). If also zero, the information is not there; if not zero, the three days kill it.
- **T1 second design (own try), T1s:** other payer, other speed. Producers and merchants who hold option protection pay for insurance, so the LEVEL of their option position (disaggregated report, over its past three years) should be followed by rises when they are more protected against falls (P low). Commodities only, next 20 days; expected link minus. Develop 2006 to 2012, exam 2013 to June 2025.
- **T4 cause:** the clue counts contracts opened before the break, not in it. **Second design (own try), T4s:** wait for the first report whose Tuesday is on or after the break; clue = one-week change of open contracts in that report over its past swing; enter when it is public; next 20 days in the break's direction; expected plus. These exam years were used once for the older clue, so a pass would be "promising" at most.
- **Gold in T4 (shown, chosen after seeing both parts):** loss saved 19% in both halves needs the random-size check of Amendment 1.
Tries for Holm now 9.

## T3, measured before any link (only the premium itself was looked at)
Yahoo's gold front changes on the first trading day of February, April, June, August and December and its premium falls to about 0 on the last day before. So interest runs to the last business day before the next of these months (silver: March, May, July, September, December). The first day of each contract is dropped. In 2023 the gold premium follows T-bills to within a few hundredths of a per cent. Development 2009 to 2016, exam 2017 to 2024, one opening.

## After T3 failed (gold -.034 (.045), break form +.174 (.091) against -.018 in development)
Cause: the premium is pinned to interest within a few hundredths of a per cent; what is left is mostly broker quote noise and lasts a day or less. **Second design T3s (own try):** no delay and a shock instead of a level. Clue = one-day change of the premium over its past 250-day swing, known 13:30; enter the gold fund at its 16:00 close the same day, hold one day; expected minus (futures pushed too far). Development 2009 to 2016 on HistData; exam 2017 to June 2025 on a second, independent spot source (Dukascopy bid and ask, UTC clock). Tries for Holm now 10.

## Two new sources found while cataloguing (written before any link; only formats and first dates seen)
**T5 Old Bitcoins waking up.** Source: Open Bitcoin Metrics (arXiv 2607.03124, GitHub, CC BY), computed from a full node, so the values follow from the chain and are not rewritten. It removes the barrier "raw chain only" of CAUSES idea 5, which was never tested. Reason: holders of more than a year who move coins are mostly preparing to sell.
- Clue W = log of Bitcoins spent that were at least 365 days old, sum of 7 days, over supply; less its past 365-day mean, over its past 365-day swing, cut at 3. A UTC day is complete at midnight; the trade is a full day later. Price: CoinMetrics daily close.
- Main: link with the next 5 days AFTER removing the past 30-day move and the same clue for young coins (under 155 days). Expected minus. Breaks: W at an UP break against the next 20 days, expected minus. Shown: 1, 20 days, raw link, coin-days destroyed.
- Develop 2013 to 2018, exam 2019 to June 2025.
**T6 Squeeze breaks.** Source: Bitfinex liquidation records, about 2019/2020 on, each forced trade with side and price, free and still served. Earlier studies had Kraken and Binance coin contracts and asked if forced FALLS rebound; nobody asked whether a BREAK made by forced trades is false. Reason: a rise made by short sellers forced to buy has no new owner behind it.
- Coins with Binance daily prices and at least 200 days with forced trades. At a 20-day break: N = (forced trades in the break's direction less against it) over (both), in dollars, break day and day before; needs a forced trade in these days.
- Main: link of N with the next 20 days in the break's direction, expected minus; coins pooled; bootstrap by month. Shown: 5 days, ups, downs, Bitcoin, less Bitcoin's move; forced selling yesterday against Bitcoin's next 1 and 5 days.
- Develop to end 2022, exam 2023 to June 2025.
**T2 stays as written.** Tries for Holm now 13 (T1, T1b, T1s, T2, T2b, T3, T3b, T3s, T4, T4s, T5, T5b, T6), and any later second design adds one.

## Before the exam of T5
Development went AGAINST the written sign: +.114 (.047), breaks +.229 (.143). The written reason (holders sell, price falls) is therefore already not supported. The exam is opened once all the same, unchanged, two-sided; a pass now needs PLUS above two errors. Added to the exam as shown, because old coins move in rises: the same net of past 5, 20, 30, 60 and 120 day moves, and coin trend (E1 position).

## T5 exam opened: +.104 (.037), development +.114 (.047), breaks +.181 (.113). Checks and worth, fixed before they are run
The sign is the opposite of the reason first written, so the reason must be replaced. Candidate, known from shares (disposition effect): owners with gains sell too early, which slows the rise, so the rise goes on. It predicts: (i) the link lives in coins with gains, in rising markets; (ii) it is not just trading activity (young coins) or swing; (iii) it fades within weeks.
- **Checks for error:** price from Coinbase hours instead of CoinMetrics; clue one and two days older; own circular blocks of 90 days for the error; each year; 7-day window replaced by 3, 14, 30 and the yardstick year by half a year and two years; swing and dollar volume as further controls; largest 2% of old-coin days set aside.
- **Worth in E1 (one form):** Bitcoin-half position times clip(1 + .5 x W, 0, 2), clue known a full day before; 5 bp a side on added trading, then 10; equal swing; then no borrowing (position at most 1); also against a smaller E1 at equal fall. 2015-10 to 2018 and 2019 to June 2025 apart; blocks of 60 days. Needed: half a point a year above two errors in 2019-2025.

## After T5's worth in E1 was not shown (+1.9 (3.4) points on the Bitcoin half 2019-25, -8.9 (5.5) before)
Cause: E1 is mostly flat or small outside rises, and inside its trades the clue mainly repeats "the rise is young"; sizing by it also adds trading. **Second design T5s (own try, same years already seen, so at most "promising"):** the clue as its own small book beside E1. Position = mean of the last 5 daily values of clip(W/2, -1, 1), over the past 60-day swing (40% a year target, at most 1 either way), 5 bp a side and .01% a day on shorts and longs for funding; clue a full day old. Shown: own Sharpe after costs in 2013-18 and 2019-25, long and short sides, the same less plain holding at the same average exposure, and a quarter of the swing put into it beside E1 at equal total swing, 60-day blocks, plus time-shifted clues.
Tries for Holm now 14.

## T6 narrowed before any result (the archive allows about 10 calls a minute; the whole needs days)
Only the days on which Bitcoin itself makes a 20-day break (first in five days, UTC close) are collected, one day each, all markets. Coins that break on the same day, same direction, are pooled. Main clue and outcome unchanged, one day instead of two. Power: about 100 days in all, so only a link of about .25 on Bitcoin is seen; the pool adds little because the days are the same. Likely verdict "cannot tell".

## After T2 failed (-.030 (.045), breaks -.052 (.103))
Cause: longs grew from 1,500-to-1 over shorts while lending rates were near zero: most are hedged against futures (financing trades), so they carry no view. **Second design T2s (own try):** coins without such a large financing trade, and the coin's move LESS Bitcoin's, so the common hedge drops out. Ether, XRP, Litecoin; weekly reading Sunday midnight; clue = one-week change of longs less shorts over its past 52-week swing; next week's return less Bitcoin's, from the close one day later; expected minus (crowd on credit is late). To 2020, then 2021 to June 2025; all coins shifted together for the error. Tries for Holm 15.

## After T6 (pooled -.019 (.091), no; Bitcoin alone -.263 (.130) after -.137 (.116), shown only)
Cause: Bitfinex is small, two thirds of breaks have no forced trade there. **Second design T6s (own try):** the whole market's trace of a squeeze: open contracts that FALL on the break day (short sellers leaving), Binance, up to 243 coins, December 2021 on. INTEL-1 looked at ten coins with 30-day breaks and 3-day changes and a seven-day outcome; breadth, event day and outcome differ here. Clue = log change of open contracts in COINS over the break day (UTC close to close) over its past 60-day swing, signed by nothing; outcome next 20 days in the break's direction; expected plus. Develop to June 2023, exam July 2023 to June 2025; month blocks. Tries for Holm 16.
