# Team trend: plan for 37 entries, written 24 Dec 2026 before any outcome was computed
Seen before writing: the old reports of these entries (so signs and rough sizes of the old results are known), and a check that my book simulator reproduces MINT's Bitcoin half (link .999) and gold half (link .86; the engine uses futures and its own calendar, mine uses GLD).
## Common design
- **Money** = best MINT + half of (Bitcoin book with the rule - Bitcoin book without) + half of the same for gold, judged by `evaluate`, 20 July 2015 to June 2025 unless stated. Bitcoin: MINT's four 6-hour books, each deciding once a day (signal, 40% risk target, .2 trade band, .85 cap, fall brake, engine costs). Gold: GLD, 50/200-day rule, 12% target, filled at the next close. A change of the rule's state always trades. Exposure freed in the gold half earns T-bills, as in MINT. x2 = costs of the change doubled; late = the rule acts one day later; twin = MINT at the rule's average holding.
- **M** = a normal 10-day move: 60-day daily volatility x sqrt(10), measured at entry. "Decision" = one daily look of a book.
- **Other evidence** (forecast field): the same rule against MINT's rule, 10% risk, whole months redrawn, on (a) gold futures 2001 to mid-2015, (b) 54 practice markets and (c) 98 exam markets of TECH-1, each before and after 2015, (d) other coins with the 30-day rule. Money on Bitcoin and gold is always "estimated".
- **Lab**: `lab_price` (same rule code on made-up prices) for price rules; `lab_clue` with the measured link for event and forecast clues; rules inside the day use a made-up hourly market of my own (random volatility, fat tails, slow drift) because the bench has daily bars only.
- **Methods**: trade table of MINT's own trades (Bitcoin 00:00 book and gold) under every rule = Shikamaru (expected value of enter, wait, scale, hold, exit) and Poker; Return by Death = MINT's 10 worst trades, one fixed change each, tested on all other losing trades and on the winners.
- **Already inside MINT**: real shows 0 extra (series = MINT) and `ablation` = MINT against MINT without the part.
- Uses other than the primary one are secondary, chosen after looking.
## Primary tests (rule; settings; market and window; bench; lab)
| Code | Primary test | Neighbours |
|---|---|---|
| BE-STOP | after a gain of 1 M, sell if the close is back at the entry price; wait for the next signal. Both halves. lab_price | arm at .5, 2 M |
| EXITS | each January each half takes the one of 7 exits (stop 1 M, stop 2 M, target 1.5 M, target 3 M, breakeven, 10 decisions, 30 decisions) with the best past equal-risk gain over the signal exit if above 0 (at least 2 past years), else the signal exit. lab_price for the single exits | each of the 7 alone |
| S1-STATE | logistic model (ridge C .1, refit each quarter, purged) on the 9 price features at 00:00 UTC for the next 24 h, Bitcoin hourly from 2015; gold the 8 daily features, next session, GLD; (p - training average)/training spread; format direction, half each. lab_clue direction, h 1 | 6 h, 48 h |
| S4-DERISK | buys that would first be held over a CPI, payroll or Fed release within the next 24 h wait until after it; nothing is sold. Both halves. lab_clue derisk, active days | original form on true release days: half size 24 h before, restored after |
| S6-H4 | sign and size of the release-day move (move / 20-day volatility, clip 2.5) held 5 sessions from the next session; gold by GLD close (Fed days timed right); format direction, half each. lab_clue direction, active days | 3, 10 sessions |
| GOLD-MOM1, GOLD-MOM3, GOLD-MOM12 | gold half: 21-, 63-, 252-session return above 0 in place of the 50/200 rule. lab_price gold | 2/3 and 3/2 of the length; long-short |
| GOLD-MA | already inside (50/200). Ablation: gold always held, same risk sizing | 10-month average |
| TM-BTC1M | already inside. Ablation: Bitcoin always held, same risk sizing | 20, 45 days |
| TM-BTCOTH | Bitcoin half: equal vote of 30, 91, 365 days and 50/200 average (size = share of votes) in place of 30 days. lab_price | each speed alone |
| V2-D1 | shock class (2-year yield, S&P) with the prior signs, held 5 sessions from the close after the event day; gold and Bitcoin half each; direction | hold 3, 10 |
| V2-D2 | two drivers agree (gold: real yield, dollar; Bitcoin: S&P, dollar), same holding | hold 3, 10 |
| HYBD-REGIME | four regimes (63-day return and volatility against their own past), size = past reward per risk in the regime, shrunk, 0 to 1.5, refit each quarter on MINT's own books. Both halves | windows 42, 126 days |
| REV1-STATE | forecast: result of a trade with a 5-volatility trailing exit, days the trend rule is long minus days it is flat, many markets from 2000. Money: already inside, ablation = both halves always held | trailing 3, 8 |
| REV1-TRAIL | sell when the close is 5 daily volatilities (at entry) below the best close since entry; back in at a new signal or above the old high. Both halves. lab_price | 3, 8 |
| BRK-1700 | all Bitcoin money in one book at 17:00 UTC in place of four hours | 15:00, 19:00; every hour; best past hour chosen each January |
| MARKETS1-TIDE | gold half: half size while the 200-day average is lower than 20 sessions ago. lab_price gold | 10, 40 sessions; Bitcoin |
| SCALE1-TIME | half size for the first 10 decisions of a trade. Both halves. lab_price | 5, 20 |
| SCALE1-PROOF | half size until the trade is 1 M ahead. Both halves. lab_price | .5, 2 M |
| SCALE2 | Bitcoin: thirds at 0, .5, 1 M, stop at -.5 M, breakeven when full; M from the one-day option volatility when there is a price (June 2019 on), before that past volatility. lab_price with past volatility | past volatility only; no stop |
| SCALE3 | same with a one-day move and no stop | 2-day, half-day move |
| SPLIT1 | already inside. Ablation: four hours against the average single hour (honest) and against 00:00 (the old +3.4) | all 24 single hours |
| WAIT-BTC | Bitcoin buys wait until, 12 hours or more later, price is at or above the signal price with the signal still on; exits unchanged | 6, 24, 48 h |
| SWITCH | every Monday weights 1 for a half whose trend is on, .5 if off, scaled to sum 1; .10% cost of moving. Also six sleeves (gold, silver, oil, bonds, shares, euro) from 2001 | .25, .75 |
| BEHIND-HALF | full at once, half while price is below the entry price. Both halves. lab_price | .25, .75 |
| HOURLY-CHECK | one Bitcoin book that checks the 30-day rule every hour, acting an hour later, in place of four daily looks | 660, 780 h; 24 daily books |
| JUMPS | after a 15-minute move of 5 usual sizes, follow it 5 minutes later for 24 h, both directions; Bitcoin minutes from Sept 2017 (older years added); added at 20% of risk. Evidence: eight other coins | thresholds 4, 6; 30 minutes late; rises only |
| SLOW-DRIFT | hidden slow-drift model, fitted each January on past coin days only, replaces the 30-day signal from 2018 (coins.parquet if complete, else ten big coins) | as a size tilt on the trend |
| RISK-SPLIT | each month Bitcoin and gold halves weighted by 1 / 60-day volatility of the half, limits .2 to .8 | 30, 120 days |
| V2-JUMPCUT | after a 15-minute fall of 5 usual sizes while Bitcoin is held: half size for 24 h, 5 minutes later; from Sept 2017 | 6 h; threshold 4, 6 |
| ORDERS-PATIENT | each of MINT's Bitcoin orders rests at the decision price for 30 minutes, filled if price trades .01% through it, else market order; resting saves .02% (Deribit); minutes from Sept 2017 | 5, 60 minutes; saving .03% (Kraken) |
| PATTERNS-SINGLE | falling wedge breakouts on all Yahoo markets of TECH-1, bought at the next close, 10 sessions, equal risk each, minus the average of the group; added at 20% of risk. New evidence: exam markets before 2015, never scored before | 5, 20 sessions; unhedged |
| TECH-ACCOUNT | all 16 formations on Bitcoin and GLD, 10 sessions, quarter size, beside MINT, as in the original | 5, 20 sessions |
| Q2-JUMP | trend rule x good state of the jump model (penalty 50), both halves; new evidence: 98 exam markets before 2015 | penalty 25, 100 |
| Q5-FROG | as published: 261 shares, monthly; in the top and bottom third of 12-1 month return, buy smooth winners and jumpy losers, sell jumpy winners and smooth losers; equal amounts; added at 20% of risk | 6-month formation; winners only; the old timing form |
| Q6-HIGH | hold while the price is within half a year's volatility of its 52-week high, in place of the trend rules, both halves; new evidence: exam markets before 2015 | .25, 1 |
Lab for BRK-1700, SPLIT1, HOURLY-CHECK, WAIT-BTC, ORDERS-PATIENT: my hourly made-up market. For JUMPS, V2-JUMPCUT: lab_clue on active days. SWITCH, RISK-SPLIT: lab worlds of the bench with the same weights rule. PATTERNS, FROG: lab_clue stream with many markets.
## Amendments
All of these were made on 24 Dec 2026, after the plan was committed. Where results had been seen first, it says so.
1. **Simulator made exact (results had been seen).** The first runs of the rules on MINT's own books used my approximate simulator (gold link .86). I then rebuilt it to match MINT exactly on both halves and reran everything. First-version numbers were, for example, BE-STOP -1.85, SPLIT1 -.08, GOLD-MA +.75. No rule or setting was changed.
2. **More history in front** for long look-backs (gold futures before 2004, Yahoo Bitcoin), so that rules with 252 or 365 days are not blind at the start.
3. **SLOW-DRIFT** starts in January 2019, not 2018, and is fitted on eight coins with minute prices. The full coin list had not arrived, and there were too few coin days before 2018. Decided before the result was seen.
4. **S1-STATE** is scored from the first forecast on (March 2017), not from 2015.
5. **PATTERNS-SINGLE** leaves out coins, because their file was missing.
6. **ORDERS-PATIENT made-up test** was run twice (the first result was seen). A minute grid made fills look too costly (-.28 in pure noise, where the true answer is about 0). The second run uses seconds.
7. **SPLIT1 error on other coins** was widened from .17 to .30 after seeing the first figure, because coins move together. This makes the claim weaker.
8. **S4-DERISK and the lab for V2-JUMPCUT**: the measured difference between days was turned into a link by the usual formula for rare events.
9. **REV1-STATE** has overlapping trades, so its error comes from redrawing whole half-years. For SLOW-DRIFT and V2-JUMPCUT the pooled error may not fall below half of Bitcoin's own, because coins move together. Both were set before the results were seen.
10. Neighbours named in the plan but not run: GOLD-MOM long-short form.
