# ROUND4 fulltrend: plan, written before any outcome (25 December 2026)
Candidate: "full trend + crash orders". All prices end 30 June 2025, cut on load and asserted. Window of the main figures: 1 January 2020 to 26 June 2025; long window from October 2015.
**Seen before this plan:** all reports of refine/ and grand3/, the old series (26.62 / 9.41 recomputed), the code of both old ledgers (so my ledger is a second reading, not blind), the yearly sums of the crash series. **Not seen:** free cash of the candidate, any 200-day figure on other coins or markets, any figure of the mechanisms in part 7.

## Fault suspected at the start (arithmetic)
The old series is `GROWTH refined + .1 x (trend - T-bills)`. It takes the T-bill interest of the crash dollars off once, so interest is not counted twice. But it never asks whether the tenth is there: coins .375 (up to .41), gold up to .425 (up to .445) and dollars won at the exchange can leave less than .10. It also rests on version 1 of the safe form, which bought coins on credit. I rebuild on version 2.

## 1. Ledger (kind: arithmetic)
Own hourly ledger, places apart: T-bills and cash, dollars at exchanges, coins at exchanges, coins at keepers, contract, gold, **crash dollars (three exchanges, no interest, never margin)**. Rules of SPEC_V2; gold at the gold fund's closes. Check: version 2 without crash dollars must give 26.6 / 11.9 (Jan 2020) and 31.0 / 15.3 (Oct 2015) within .1.
Free cash = T-bills + crash dollars - dollars owed to exchanges. Reported per hour and per day: share of time with less than 10%, lowest value, and hours with T-bills under zero when the tenth is kept by force.
**Corrected rule, fixed now:** each day at 00:00 crash dollars = the smaller of 10% of E and free cash less 1% of E, where a gold purchase already decided for the coming close, a coin purchase and a refill of the exchange come first. A change is carried out only when it is over 1% of E, arrives 24 hours later when money comes in, at once when it is called back. Crash income per crash dollar = the reviewers' cautious daily series / .10.
Main number: return and fall of the corrected form, funding 3%; real funding beside it.

## 2. Where return and fall come from (description, no test)
Shapley values over all 2^9 = 512 combinations for: Bitcoin trend, gold trend, smaller Bitcoin size (constant multiplier with the rule's own average holding), better timing (the rule instead of that constant), crash orders, cheap gold fund, coins as collateral (else .125 E of idle dollars), 2% reset zone, brake. Value = growth and worst fall at closes; order-dependent range beside it.
**200-day rule on Bitcoin (paired, 2015 to 2025 and 2015 to 2019):** against the constant twin, 1,000 copies shifted in time by at least 200 days, and 1,000 copies with the same halving spells laid at random. Falls: list of the falls, the fall difference with each single episode neutralised, and 91-day-block histories of the fall difference.
**200-day rule on markets not used for it (new skill, registered).** The published text of the first study (TRACK-3) is not in this repository, so I can't prove which coins it saw; no report names any. Book: MINT's Bitcoin book once a day (30-day trend, 40% risk, band .2, cap .85, brake), costs .15% a side for coins; other markets 21-session trend, 12% risk, 200-session average, one session late, .05%.
- H1 coins: every Binance USDT pair with 400 days or more, dead ones in, without Bitcoin, stable and currency tokens, 2018 to June 2025.
- H2 old time: Coin Metrics prices of ether, litecoin, dogecoin, monero, dash, zcash, decred, ether classic, bitcoin cash, 2014 to 2019.
- H3 other markets: all funds, futures and currencies in the bench panel (no gold, no shares), 2005 to June 2025.
Main number of each: average over markets of (rule - constant twin of equal average holding), points a year per book, errors from 91-day blocks, one-sided. Beside it: at equal swing, share of markets with a smaller worst fall than the twin, random-spell copies.
**Power (rough, from the swing of a book, not from outcomes).** Difference series of the pooled coins about 5% a year, 7.5 years: error 1.8; an effect of 1.5 is found 1 time in 5. H2: error about 5, exploratory. H3: error about .2; an effect of .4 is found in two of three cases.

## 3. When the parts pay (description)
Links by day, week, month; inside the five worst falls; on crash days (days with fills), and the state table bull / side / bear.

## 4. Attacks (all on the corrected form)
Double costs; orders 6 hours late; half of the winning crash fills missed (losers all kept); one filled coin a year that goes to zero (size .5% of the account in form C); real funding; one exchange fails on a crash day with the crash book full (each past crash day); start on every quarter; from 2022; averages of 150, 200, 250 days with half or zero below; four hour-books apart.

## 5. Fair comparison
Best MINT and refined, CORE and refined, GROWTH and refined, smaller refined MINT with T-bills, candidate without crash orders, without the 200-day rule. (a) same swing, (b) same typical fall: median worst fall of 2,000 histories of 2,000 days from 91-day blocks, the same draws for all. Gain with 91-day errors.

## 6. Falls
At closes. Inside the day: hourly, Bitcoin at the hour's low, gold by the hourly gold token PAXG tied to the fund's closes (before it exists: the day's low of the gold future at Bitcoin's worst hour), crash orders marked by my own rebuild of form C from Binance minute bars for the 30 crash days with the deepest account level or worst Bitcoin hour; on all other crash days the crash book's worst past mark is charged. Stressed: Bitcoin -20, -30, -50% in a day at the average and largest position; -40% with gold -15%; crash book filled and halved without a rebound; all together; short closed at -25%.

## 7. Mechanisms, four, fixed before any figure
- **M1 smooth rule (new handling of the same clue).** Cause aimed at: a hard switch trades half the holding on a 1-cent crossing. Size multiplier = .5 at 10% or more below the 200-day average, 1 at 10% or more above, straight line between. No other width will be chosen; 5 and 20% are shown. Main: H1 and H3 markets, smooth - hard at equal swing.
- **M2 crash dollars from the hedged pair, not from T-bills (arithmetic).** Cause: the tenth is missing exactly when gold and dollars won are large. Coins held for the pair go from .375 to .275 E; .24 at exchanges stays, keepers .035. Main: hours with a missing tenth, return at 3% and at real funding, stress and company losses.
- **M3 no two brakes at once.** Cause: rule and brake together quarter a book and lock it out (review B). Multiplier = the smaller of the two, never the product. Main: H1 and H3 markets, at equal swing.
- **M4 no calendar reset (arithmetic and paired).** Net bet and gold are resized only when a book trades or when off by more than 5 points instead of 2. Main: costs saved, change in fall, paired difference with error.
Resting limit orders for the trend's own trades were already settled (they pay only if the fee is lower by .014 to .033%); I only put that arithmetic on the candidate's turnover.
**Family for Holm: H1, H2, H3, M1 on coins, M1 on others, M3 on coins, M3 on others = 7 one-sided tests.** Pass mark: Holm p under .05, and above zero at double cost. A mechanism enters the final candidate only if it is arithmetic with a gain or lower danger, or passes on both market groups. Bitcoin and gold results are shown and decide nothing.

## Method checks
Made-up markets: (a) random walk with the coins' volatility: timing gain must be zero; (b) slow regimes with a drift below the average of -60% a year: must be found. Later prices changed: earlier holdings must not move.
## Amendments
**A1 (after the first run of the market tests).** Three faults of mine. (1) The planted market had hidden regimes, not a drift that depends on the state of the average, as the plan says; the test missed it (.10 (.29)). It is now planted as written. (2) p came from 91-day blocks that leave out the first days while the points used all days, so signs could differ. Error now from 1,000 block draws, t = points / error, p from Student's t. (3) On other markets the band of .20 is as wide as the halved position, so the plain book often cannot enter and the twin's multiplier explodes (average 1.46). Beside the registered form I show a band of .05 for all markets and drop markets whose plain book holds under .05 on average. The registered form decides.
**A2.** Question 1 is answered: the tenth is there on every day since 2020 (lowest free cash 12.4%), so the suspected fault does not exist. M2 stays as a stress and company question only.
