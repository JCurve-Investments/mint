# News team: plan written before any outcome (24 Dec 2026)
Seen before writing: the old reports, headline counts, column names, the matrix. No result of any test below was computed.
## Shared parts
- **MINT replay (Bitcoin).** Headlines Nov 2019 to the end of the archive we can get before 1 July 2025 (2019-2023 already used for other clues; 2024 on used only at NEWS-1's buys, so close to new). MINT's own code sorts them into factors B1 (bans, lawsuits), B2 (hacks, collapses), B4 (fund flows), joins copies (48 h), and makes the call (`predict.py`, `library.py`, `forecast.py`), with its own growing library, volume and buyer/seller votes from hourly Binance bars. The order-book vote and the AI vote cannot be rebuilt: left out, said so.
- **Lateness.** Decision = first headline + a random delay with MINT's measured spread (half within 9 minutes, three quarters within 97; none over 24 h), fixed seed 226.
- **Trades.** Minute closes (no highs and lows: stops and targets are seen at minute closes). Alerts = B1/B2, no old-event words, probability .55+. The engine's sizes: 1% of equity at the stop, at most half the account a trade, two open positions. Cost .10% a side, real funding. Daily marked result, added with `add_stream`.
- **MINT replay (gold).** Dated gold headlines 2000-2019 (day only), GLD daily bars from Nov 2004. Call at the end of the headline's day, entry at the next session's open. Money only July 2015 to Feb 2019.
- Real AI labels: Reader A (Claude) of NEWS-1, 670 cards of 2019-2024, K = recognised event. Position taken at the end of the card's 12-hour slot.
- Controls: random side on the same moments; same trades one day late. Return by Death: worst losses of the first half give one fixed skip rule from the list {news older than 60 minutes; against the 24 h trend; forecast under one normal swing; wildest fifth of days}, judged on the other trades. Shikamaru: ride / confirm / fade / adaptive / hold / wait 1 h / wait 6 h / skip by expected value.
- Lab: `lab_clue` in the same format; news trades use h=1, half-life half a day, the real share of active days. as_measured = the entry's link.
## One primary test an entry
| Code | Primary test (rule, data, window, bench function) | Lab |
|---|---|---|
| LIVE-A | Replay, ride: enter now; target = forecast, stop = larger of target and one swing, out at window end. add_stream | stream |
| LIVE-B | Replay, confirm: enter after 25% of the move within 34% of the window, target the rest. add_stream | stream |
| LIVE-C | Replay, fade: move above 1.5 times the forecast, bet on half the excess coming back. add_stream | stream |
| LIVE-D | Replay, adaptive table of selector.py. add_stream | stream |
| NEWS-DIR | Replay's combined call (rules + library), averaged by day, own lean removed (`standard`). apply_clue direction, Bitcoin | direction |
| NEWS-RULES | Same with `predict.py` alone | direction |
| NEWS-LIB | Same with library votes alone (rule weight 0) | direction |
| NEWS-AI | Reader A forced to choose: real good cause = up, everything else = down; lean removed; next day. apply_clue direction, Bitcoin | direction |
| C65 | Average of the four LIVE accounts, only trades with stated probability .65+; twin = all trades. add_stream | stream |
| FOLLOW-0 | Every replay call (all factors), standard trade of gates.py. add_stream | stream |
| FOLLOW-R2 | Same calls, held to the window end. add_stream | stream |
| FOLLOW-R4 | In the code "reversal" means a call against the last 24 h, not a changed mind. Gold replay, such calls only, held to the end. add_stream; trades from 2004 | stream, gold |
| FOLLOW-R3 | FOLLOW-0, news at most 60 minutes old | stream |
| FOLLOW-R5 | FOLLOW-0, stop kept, target dropped | stream |
| GATES | FOLLOW-0 with the two gates of the old best pair: fresh and above noise; twin = all calls | stream |
| S2-NEWSMKT | Logistic (C .1), market + news features at each call, 24 h, yearly refits from 2021; clue = its probability, lean removed. apply_clue direction | direction |
| S2-ABSTAIN | Same model, only the surest third (by the past) | direction, active .33 |
| S3-MKTSURP | The rule chosen in Stage 3: Bitcoin's first 5 minutes after 08:30 New York in the top 10% of the past, trade the reversal 1 minute later for 240 minutes. Nov 2019 to June 2025. add_stream | stream |
| S5-KALSHI | Kalshi surprise (hot = down, fixed sign), enter minute 6, 60 minutes, Bitcoin, Feb 2022 to June 2025. add_stream | stream |
| S5-24H | Surprise = change of the 2-year yield on CPI, jobs and Fed days (known at that day's close), size over its past; Bitcoin (from 2015) and gold, next day. add_stream | stream |
| S6-H1 | Same surprise, 5 days, about 35 futures, currencies and funds, each in the direction of its own past release-day reaction, one session late. add_stream | stream, 12 markets |
| S6-H7 | GDELT, 2017 to June 2025: Bitcoin tone (same sign, as registered) and war news volume for gold (more = up, never tested before); beyond 1 deviation, 5 days, half each. add_stream | direction |
| DIR-H2 | Trading-volume attention (7 against 182 days) on the 20 largest coins of the time, dead ones kept, next day, equal risk. add_stream | stream, 5 markets |
| DIR-H7 | War-risk index 7 against 182 days, 14 days late as published, gold next day. apply_clue direction | direction, gold |
| MAG-NEWS | Importance = most separate outlets on one new story that day against its 60 days; next day's size of move beyond past volatility; money: MINT's Bitcoin holding halved when z > 1. apply_clue derisk | derisk |
| VV-NEWS | GDELT volume and tone added to a 1-5-22 day volatility forecast, both assets, yearly refits from 2019; money: holdings times old forecast / new forecast. multiply | size |
| CAUSAL | Same split logistic (C .1), all scheduled Fed meetings, yearly refits, gold tested 2008 to June 2025, 5 sessions, one session late. add_stream | stream, gold |
| READER-R1 | Does Claude's reading match the market's own move over the same 24 h of headlines, better than the word list? (a check that needs no model-made labels); future link reported apart | none |
| READER-R2 | Reader A with no-call allowed and recognised events removed; lean removed; next day. apply_clue direction | direction |
| VO-EWMA | Buy a 1-day straddle at the Bitcoin 1-day option volatility (2019 to June 2025) when the 1-5-22 day forecast plus headline count exceeds it; twin = gate with the slow average. Stand-in price: no bid and ask. add_stream | stream |
| LIVE-CONFIDENCE | Stated probability of all replay calls: does it rank right and wrong; money: FOLLOW-0 with sizes 0, 1, 2 by past thirds; twin = equal sizes | stream |
| HEADLINE-BALANCE | Good minus bad headlines of the day (CONF-1 lists), against its 90 days. apply_clue size, Bitcoin | size |
| STALE-NEWS | Good minus bad among repeated stories (first seen 1 to 7 days before), sign turned as registered. apply_clue size | size |
| WORD-MODEL | Ridge on words, months, years, numbers and coin names removed, target = 5-day move beyond past prices; past-only yearly refits from 2021. apply_clue size | size |
| NEWS-BURST | INTEL-1 rule, both signs, Bitcoin's move hedged, all its 48 coins, to the end of the archive. add_stream | stream, 5 markets |
| VIEWS-BTC | Wikipedia views 7 against the 28 days before, two days late, about 20 coins' own articles, 5-day smoothing, equal risk. add_stream | stream, 5 markets |
Neighbours and other uses of a clue (all five formats) are shown as secondary, chosen after looking. Forecast = rank link of the clue with what follows, by day, split into old years and 2024 on (or into halves).
## Amendments (written while running, with reasons)
1. `add_stream` fills the days after a clue's last day with zeros up to June 2025. All streams and the direction format are cut at the clue's last day instead (`common_out.stream`), else the window and the gain are wrong.
2. The first run of the live-rule scripts linked calls with the trade's own exit result, which stops and targets distort. The forecast link now uses the next 24 hours' return. Gains were not affected.
3. The headline archive ends on 1 February 2025; missing pages of 2024 were fetched during the work and every headline test was run again on the full set. The first runs on partial data were looked at; no rule was changed because of them, only the forecast link of point 2.
4. S5-24H gold is bought at the next open and sold at that close (the planned "next day" for a fund that trades by session).
5. Coin prices come from the income team's daily file of all Binance dollar coins (dead ones kept), because the shared file was not there. Coins that pay a fixed price and leveraged coins are left out.
6. VO-EWMA got fixed costs of .16% of the coin's price a day, as no quotes exist for free.
7. READER-R1 has no money test: the move it is checked against is already over.
8. Rises only and large coins only in NEWS-BURST were chosen after looking and are marked secondary.
