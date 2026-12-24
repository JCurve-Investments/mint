# News team plan (20 ideas), written before any price outcome of the new panel was computed
**Finding before any test:** the "missing" coin headlines were not missing. Project 226 read the CoinDesk set page by page to its end: 2,292 pages, 229,158 headlines, October 2019 to 1 February 2025, all on disk. Only headlines about Bitcoin were ever scored for direction. About 102,000 headlines name another coin. (Counts of these headlines were used in NEWS-BURST, and the first hour after them in S3-SPEED. Their tone was never tested.) The blocked file would add nothing but the last pages.

**Seen before writing:** all old results; headline counts by coin and year; 778 coin headlines that I read with names and years hidden. No price or return of the new panel.

## Piles
- **New test (11):** READER-R2, HEADLINE-BALANCE, S6-H7, STALE-NEWS, WORD-MODEL, C5-NEWS, NEWS-RULES, NEWS-AI, FOLLOW-R4, GATES, MAG-NEWS.
- **Settled by reasoning, if the numbers allow (6):** V2-D1, CAUSAL, V2-M, MAG-EVENT, ANT-AFTER, ANT-WIDTH.
- **No new free evidence known (3):** HYBD-PREM, S5-KALSHI, ANT-TRADE. A power number is given.

## The new panel
- About 105 coins, dead ones kept. A headline counts for a coin if it names it and names at most three coins. Clue of a coin's day = headlines stamped between 23:00 and 23:00 UTC. Trade at the open of the next day (00:00), so at least one hour after the last stamp. Stamps of exactly 00:00:00 are dropped: they may be dates without a time.
- Prices: Binance perpetual futures, daily, with the funding really paid. Coin traded only after 30 days of prices. Outcome: return less the average coin of the panel that day, in units of the coin's own past 20-day swing.
- **The reader:** a word model taught only by readings (my 778 blind readings, my 2,665 Bitcoin readings, 28,599 machine labels of company headlines). It never saw an outcome. On held-out headlines it agrees with my reading at .53, word lists at .14. Two scores: *tone* (everything) and *news tone* (price talk removed).
- **Reserve:** coins ranked by number of headlines; every second coin (2nd, 4th, ...) is the reserve half. The first half is run first; the rules below stay as written, unless a coding fault is found; then the reserve is opened once. Errors: whole dates kept together in 28-day blocks.

## Rules, one line each (primary number = rank link in the reserve half, one-sided)
| Idea | Clue | Days held |
|---|---|---|
| READER-R2 | mean news tone of the coin's day | 1 |
| NEWS-AI | link of news tone minus link of word lists, same headlines | 1 |
| NEWS-RULES | good words minus bad words | 1 |
| HEADLINE-BALANCE | mean tone | 5 |
| S6-H7 | tone more than one normal deviation from the usual, followed | 5 |
| STALE-NEWS | the same story came 1 to 7 days earlier: bet against the last five days | 5 |
| WORD-MODEL | words learned on earlier years of first-half coins only | 5 |
| C5-NEWS | outlets weighted by past success (first-half coins, earlier years) against equal weights | 1 |
| FOLLOW-R4 | news tone against the last day's move; compared with days without news tone | 1 |
| GATES | only fresh stories (no similar one in 3 days) with news tone in the strongest third | 1 |
| MAG-NEWS | weightiest tenth of coin-days: size of next day's move beyond past swings and number of headlines | 1 |

**Money:** a market-neutral book of perpetuals: long above-average clue, short below, sized to equal risk, held as above; .05% a side, doubled .10%, plus funding; beside MINT at 20% of its risk (res.judge). Secondary: held 20 days. All coins together for the final estimate.

## How a status follows
- *Fair uses:* the coin book, the Bitcoin daily book (net reward for risk = (pooled link - link needed for costs) x root of bets a year, at .10% a side), and the original use. **Rejected needs every fair use to fail**: chance at most 5% both in points (PRIOR) and in reward for risk (PRIOR_SR), or an upper end worth at most +0.10 points even when perfectly sized (res.worth).
- *Supported* needs the reserve test after Holm, a profit at doubled costs and a chance of 95%.
- Otherwise status.settle on the best fair use: at least 30% within five years more of one named source = awaiting; if not = exhausted. Forward coin headlines grow the panel at the rate of 2024.
- *Reasoning pile:* rare events limit the prize. V2-D1 (about 35 releases a year) and CAUSAL (8 meetings): upper end of the pooled link x root of events a year, less costs, turned into points by res.worth. V2-M, MAG-EVENT, ANT-AFTER: the measured value of the better risk forecast in points a year. ANT-WIDTH: money of its use and the forecast.
- FOLLOW-R4, GATES, NEWS-AI: the forward log needed, from status.settle with the errors of the 2,665 readings.

## Amendments
1. (after running the first half once, before the reserve and before any corrected result) **A fault in the data itself was found: the headline stamps are not world time. They are Tehran time, 3.5 hours late (4.5 hours in Iran's summer time to 2022).** Bitcoin's move before a price headline stops dead exactly 210 minutes before the stamp, for every one of 28 outlets and every year; headlines on US inflation releases peak 3.5 to 4 hours after the true release, on Fed decisions 3.5 hours after. So every earlier replay of these headlines (Project 226, RESOLVE-153: 8,573 events, 2,665 blind readings) entered 3.5 to 4.5 hours too late. That is a wrong method, and it hides exactly the hours in which news should pay. All stamps are now corrected. Rules above stay the same. The first half, already run with late stamps, showed nothing for any idea (all links between -.036 and +.002); it is run again, then the reserve once. The "no headlines" comparison had a coding fault and is mended.
2. **New Bitcoin test, fixed now:** MINT's own event code and trade rules on the same events with corrected times, my 2,665 blind readings unchanged (they were frozen before any scoring). Primary numbers: FOLLOW-R4 link of the call with the next 24 hours, and the 24-hour netted book; GATES the same; NEWS-AI link of the reading less link of the keyword side. Never seen before: the first 3.5 hours after the true time. The other replay ideas (LIVE-A to D, C65, FOLLOW-0, R2, R3, R5, NEWS-FADE71) are not mine; their numbers are printed for the coordinator because their "loss" verdicts rest on the late entry.
3. In the PLAN's Bitcoin fair use, Project 226's Bitcoin links for daily clues are kept: a daily clue that is 3.5 hours old loses little, but the error is noted.
4. (after the first half with corrected stamps, before the hourly prices were looked at in either half, except one profile of price words on ten coins since 2022) With true times the fast version can be tested for the first time. For the five one-day ideas (READER-R2, NEWS-AI, NEWS-RULES, FOLLOW-R4, GATES) the confirmatory test becomes the hourly one: enter at the first full hour at least 10 minutes after the true stamp, hold 24 hours, hourly prices of the 72 most-named coins, same clues, same costs, same halves. The daily version is kept as a second reading. Holds of 1, 4 and 12 hours are secondary.
5. (after the reserve; labelled exploratory, written before it was run) My own Bitcoin readings may lean on memory of history. The word-model reader cannot. So it is scored on the 5,908 replayed Bitcoin events that I never read: link with the next 24 hours, all calls, and calls against the last day's move (FOLLOW-R4). If my readings are free of memory, the word-model should show the same sign, weaker in line with its .5 agreement.
