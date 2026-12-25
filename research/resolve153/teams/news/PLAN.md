# News team plan (29 ideas), written and committed before any new outcome was computed
**Seen before writing:** all Project 226 numbers, MINT's live code (decision.py, forecast.py, library.py), sizes and dates of the new data, 25 sample share headlines with labels. No link, return or hit rate of any new test.

## What MINT's missing votes can do (from the live code)
- AI vote: it sets the direction whenever it answers, except when at least 3 similar past events moved clearly and at most a third went the AI's way. So the AI vote is nearly the whole direction. The keyword replay was a real stand-in.
- Order-book vote: it never sets a news direction. It is one of three parts of one market lens and can move the stated probability by at most about 8 points. It only decides which calls are taken.

## New evidence
- **N1, the AI vote, rebuilt**: I (Claude) read headlines of MINT's own 8,573 replayed Bitcoin events: all 1,665 alerts and 1,000 other events drawn at random (seed 153). Blind: shuffled, years and prices masked, no dates, no outcomes, answers frozen and committed before scoring. Forced up or down, as MINT's prompt demands, and "important or not". MINT's veto rule is then applied. Risk: I may remember history. That can only flatter the reader, so it is a fair upper estimate when the answer is "cannot pay", and no proof when the answer is "pays".
- **N2, shares with their own headlines**: public set of 200,998 dated headlines of US-listed companies 2009 to 2020 with a machine reader's label (origin undocumented), and a second set sorted by company with the publisher's name. As many pages as the public viewer gives in the time. Never used in any MINT study. Prices from Yahoo; companies without a price today are missing. Known at the time stamp; entry at the next session's open; result against the average share of the panel that day. Error: whole dates kept together, in 28-day blocks. Cost .05% a side.
- **N3, releases**: inflation and jobs days 1978 to July 2000 (ALFRED dates; two-year yield since 1976) on 8 currencies, ten-year Treasuries, share indexes and gold miners; and markets of 2000 to 2025 that S6-H1 did not use.
- **N4**: Cleveland Fed nowcast against the first printed inflation number, August 2017 to January 2022 (before Kalshi), Bitcoin minutes; and other coins on the Kalshi days.

## The question put as equivalence
Needed link = res.needed_link with Bitcoin's cost and spread, for a daily book (T1, cheapest registered translation). For single trades: needed right-rate = one half plus round-trip cost over twice the average move. Evidence is pooled by inverse variance; evidence from other markets gets an extra spread equal to .15 of yearly reward for risk (as a link: .15 / sqrt(365/h)). Answered "cannot pay" only if the 90% range of the pooled link ends below the need and Bitcoin's own number is within two errors.

## One line per idea (primary test first)
| Idea | Question and payer | Primary test (NEW part) | Translation | Need |
|---|---|---|---|---|
| LIVE-A ride | Slow readers pay if news moves go on | N1: same trade rules with the AI's side on alerts; link of the AI side with the next 24 hours; N2 strong labels, next day | original + T1 | trade: right-rate; T1: link |
| LIVE-B confirm | Price agreement marks real news | N1 same rules; N2: labels that agree with the same-session move, next day | original + T1 | same |
| LIVE-C overdone | Panic sellers pay | N1 same rules; N2: move over 1.5 times the usual size for that label, bet against it, next day | original + T1 | same |
| LIVE-D switch | Context picks the style | N1 same rules, against the best single style | original | comparison |
| FOLLOW-0 | Every call pays | N1 all read events, standard trade | original + T1 | right-rate, link |
| FOLLOW-R2, R5 | Exits create profit | N1 same rules; comparison with FOLLOW-0's trades | original | comparison |
| FOLLOW-R3 | Fresh news is unpriced | N1 calls at most 60 minutes old | original | comparison |
| FOLLOW-R4 | Calls against the last day are better | N1 calls against the last 24 hours, held to the end; N2 the same | original + T1 | link |
| GATES | Filters turn losers into winners | N1 fresh and above noise | original | right-rate |
| C65 | Stated confidence sorts trades | N1, probability .65 or more; book vote at its two extremes | original | right-rate |
| NEWS-FADE71 | Calls against the move so far win | N1 calls against a pre-move over a quarter of a normal day, 24 h; N2 labels against the same-session move | T1 | right-rate, link |
| NEWS-DIR | Combined call beats always-down | N1 final side (AI + veto), next 24 h | T1 | link |
| NEWS-AI | The AI adds to the rules | N1 AI side minus rule side on the same events | comparison | above 0 |
| NEWS-RULES | Word rules know the side | N2 the good and bad word lists of Project 226, next day | T1 | link |
| NEWS-LIB | Similar past events repeat | N2 mean result of the 6 most similar earlier headlines, next day | T1 | link |
| READER-R2 | A better reader pays | N1 AI side averaged by day, next day; N2 machine labels, next day | T1 | link |
| HEADLINE-BALANCE | Good news lifts prices for days | N2 mean label of the day, next 5 sessions | T1 | link |
| STALE-NEWS | Repeats are overreaction | N2 second set: repeats within 1 to 7 days, bet on reversal, 5 sessions | T1 | link |
| WORD-MODEL | Words carry unpriced meaning | N2 ridge on words, earlier years only, tested 2013 on, next 5 sessions | T1 | link |
| S2-NEWSMKT | News adds to market features | N2 market model with and without news features, earlier years only, next day | comparison | above 0 |
| S6-H7 | Extreme tone | N2 label mean of a company day beyond one normal deviation, followed (registered sign), 5 sessions | T1 | link |
| C5-NEWS | Learned trust per outlet | N2 second set: publisher weights learned on the past against equal weights, next day | comparison | above 0 |
| MAG-NEWS | Important news precedes bigger moves | N1 my "important" mark, N2 strong labels: size of next day's move beyond past volatility | risk forecast | better than baseline |
| S6-H1 | Release surprises drift | N3, same rule | T1 | link, h 5 |
| V2-D1 | Shock type tells the drift | N3, prior signs unchanged, 1978 to 2000 and unused markets | T1 | link, h 5 |
| CAUSAL | Policy and information parts differ | Same split model, refitted yearly, on silver, platinum, palladium, dollar, currencies, Treasuries; and gold miners from 1994 | T1 | link, h 5 |
| S5-KALSHI | Surprise drifts after minute 5 | N4 | original | 20 basis points a trade |
| DIR-H7 | War risk lifts gold | War-risk index as published (13 days late) on silver, platinum, palladium, franc, and gold miners from 1984 | T1 | link, h 1 |

Money on MINT's days: res.judge or the original trade account, with the AI's side where the idea uses it, else Project 226's saved account (said in the entry). T2 and T3 of the daily AI clue are secondary. **Reserve:** the share set's "test" pages are not fetched unless a frozen rule passes; then opened once.
**Class rules in play:** 4(b) and 4(c) for ideas that fail, 3 for MAG-NEWS, 5 where the range still reaches the need.

## Amendments
1. (before scoring) After 1,070 shuffled cards I read only the 971 alerts still unread, so all 1,665 alerts and about 376 random other events are covered (2,041 in all) instead of 2,665. Reason: length. Tests on "every call" weight the random other events up to their true share.
2. (before scoring) The share headlines come through the public viewer page by page, because the bulk file sits on a host this session may not reach. The first pages in order are used (the set is shuffled), so the sample is random.
3. (after scoring the first 2,041) I go back and read the 624 other events of the original random draw that amendment 1 had dropped, to finish the plan as first written. They are scored on their own first, because I had by then seen the overall result (AI side alone +.082, error .041; with MINT's veto +.023, error .040).
4. (before scoring N2) The share sample was frozen at 541 pages of the first set and 180 of the second. Prices were fetched for the 2,308 most-mentioned companies; 1,311 have one. The panel holds 28,599 and 10,603 headlines.
5. (after looking) Added: the true inflation surprise as a check on the two-year yield used in S6-H1; the 24-hour netted book of each group of calls; twelve random order-book draws.
