# FAULT-25: the 25 tests that were built wrongly, done again correctly
Written 24 Dec 2026, after reading the old code and reports and before any outcome below was computed. Track 1 of AP's brief of 24 Dec 2026, 12:31 UTC. Paper research only. MINT, its portfolios, forward tests and older files are not changed.
## Hard rules
- Nothing dated 2025-07-01 or later is requested, read or kept. No paid or signed-in source.
- The stricter standard AP adopted applies: a clue is judged first on many markets or years where this question was never asked; money is measured in a separate small book (20% of MINT's risk, `res.judge`), never by resizing all of MINT, unless the idea itself is about sizing (then against a twin of equal average size and at equal risk).
- Costs a side: Bitcoin .10%, other coins .15%, currencies and futures .04%, US shares and funds .05%, foreign shares .10%. Doubled costs always shown. Coins pay or receive real funding where a perpetual exists.
- Positions act on the day after the clue was public, or later. Income is measured above T-bills.
- Every learner is run on planted clues (it must find them) and on no clue (it must not) before its real result is read.
- One primary number and one one-sided p per entry, 25 in all, corrected together by Holm. Everything else is exploratory. Signs are the original hypotheses' signs and are never turned.
- Errors: redrawn blocks of days across all markets together (91 days; 28 where the window is under three years).
## Verdicts
- **Confirmed**: Holm p < .05, on new evidence, positive after doubled costs, neighbours agree, and an independent reviewer reproduces it.
- **Lead**: positive after costs and doubled costs, chance of a true gain at least 80% after shrinking (final109/status.py).
- **Rejected**: that chance is at most 5%, or the upper end of the range is at most +.10 points a year for MINT.
- **Works as a method, no profit**: the repaired machine does its job on planted clues, but real clues give it nothing after costs.
- **No profit shown, not excluded**: everything else, with what would settle it.
## Data
Coins: all Binance dollar coins 2017 to June 2025, dead ones included (income/coins.parquet), without Bitcoin, stablecoins and leveraged tokens, at least 400 days and $1m a day median in the first 90 days. Set A = coins whose name's md5 is even, set B = odd. A is for learning and choosing, B is the exam. *Coins were used by earlier studies for other questions; "new" below means new for this question.*
Old years: Federal Reserve daily currency rates 1971 to 2003 and share indexes before 2004 (Yahoo), never used for the daily trend call. 300 foreign shares on 12 exchanges (never used in any MINT study; today's members, so dead ones are missing). Coinbase dollar prices of about 80 coins. Ethereum exchange flows, and Bitcoin flows before 2019. News: the headline archive with its clock repaired (stamps are Tehran time).
## The 25 tests
| # | Code | Original fault | Corrected test | Primary number |
|---|---|---|---|---|
| 1 | NEWS-PROB | Confidence was hand-set, never fitted; stamps 3.5 h late | MINT's calls rebuilt at true times. Chance of being right fitted each year on past calls only (stated chance, rule, library, volume and buyer votes, last day's move, first reaction, each times the called side; sources; age). Trade 24 h only when chance x average win beats average loss and cost | rank link of the fitted chance with being right, 2022 on |
| 2 | NEWS-SIZE | Size could not vary with news | Size of the next 24 h move learned from past events of the same kind and number of sources, beyond past volatility; and headline count against next-day volatility on 60+ coins (new) | gain in volatility forecast error on coins |
| 3 | V2-NEWSWARN | Limit learned in wild years never fired | Limit = the top 5% of the last 90 days. Headline count beyond its norm added to past volatility, refitted yearly. MINT's Bitcoin half is halved for the day after a warning, 2021 on | gain over a twin of equal average size |
| 4 | LIVE-LEARNER | Facts saved after the event; could not learn to stop | Online learner on the same events, facts of the moment only, every forecast kept, "no trade" allowed, against the same model frozen after its first 500 events | net book of the learner |
| 5 | V2-D4 | Fed days were read with a price taken before the statement | All prices taken after 14:00 New York. Position against the day's move in the 2-year yield, 5 sessions, on 30 rate-sensitive markets (bonds, metals, currencies, property) entered at the next open; Fed, inflation and jobs days apart | Fed days, mean of all markets after costs |
| 6 | V2-V3 | Straight (unlogged) option index blew up | Everything in logs, yearly refit, with the one-day option price; Bitcoin and Ethereum | gain in forecast error, both coins |
| 7 | DIR-H1 | Trend judged by daily hit rate | The same frozen score judged by money, weekly, on every coin except Bitcoin, dead ones included; long, short or flat | net reward for risk |
| 8 | DIR2-T1 | Same, other markets | The same score judged by money, weekly, on currencies 1971-2003 and indexes before 2004 (new years); then the 22 original markets | net reward for risk, new years |
| 9 | TWO-STATE | Fit locked on jump days | Two-state model with fat tails and a floor on how long a state lasts, fitted each January on all coins in set A; held when the chance of the rising state is above one half; exam on set B | equal-risk gain over the 30-day trend |
| 10 | S2-FLAT | Asked the trend to earn when nothing trends | The 11 old signals plus the 200-day rule judged at equal risk in flat and trending years of set A; the best is frozen and examined on set B and old years. Then the other route: how much the flat-year loss shrinks if the best is mixed half and half with today's | equal-risk gain in flat years without loss in the others |
| 11 | CARRY-K6 | Judged on raw return; carry took all the money | Trend and funding income on the 30 largest coins (not Bitcoin), split by past risk, compared with fixed halves and with trend alone at equal risk, cash only (no borrowing) and up to 2x | equal-risk gain over trend alone, cash only |
| 12 | CARRY-K7 | Daily resizing ate the income | Idle trend money earns funding on the same coin, moved only when the gap passes a quarter of capital; same coins | extra return over T-bills on idle money |
| 13 | BRK2-CBPREM | The dollar token's own drift was mixed in | Coinbase dollar price against Binance token price times Coinbase's own token price; 7-day mean less its 90-day mean; one day late, next 7 days; 60+ coins except Bitcoin (new) | rank link across time, all coins together |
| 14 | BRK2-NETFLOW | A clue used to halve a rising asset | Net flow to exchanges, 7 days, against its own past year, small long/short book; Ethereum 2017 on and Bitcoin 2012-2018 (both new) | net reward for risk, both together |
| 15 | SIM1-LEARNER | One gate over the whole stack drowned a good clue | One clue at a time, ranked, pooled over coins (set A), quarterly, error limit over all clues; the clues that pass trade set B | net reward for risk on set B |
| 16 | HYB1-STACK | Gate open on 2.5% of days | Same real inputs, no gate: a heavily shrunken blend always acts in a small separate book, 2020 to June 2025, Bitcoin and gold | net gain for MINT |
| 17 | HYB2-OPTIN | Option inputs never acted | The option inputs trade directly through the repaired blend; Bitcoin and Ethereum days available | net book |
| 18 | CLONE1 | Copies learned the weeks, not reactions | Three settings only (entry look-back, exit look-back, stop), learned on real coins of set A up to each year, exam on set B in the next year, against the 30-day rule with equal volatility sizing | equal-risk gain |
| 19 | CLONE2S-TEN | Ten knobs, 15 eras | One knob at a time (ten knobs), learned on set A plus old markets, frozen, exam on set B; must first recover a planted lesson worth +3 | equal-risk gain of the learned set |
| 20 | C5-COMBINED | Weak clues hidden inside a long-only tilt | The six clues traded long and short in their own right, equal votes and learned weights (set A), on set B | net reward for risk |
| 21 | C5-VOL | Practice worlds paid for strength without any signal | Size by trend strength per unit of risk against the on/off rule, at equal risk, set B and old years; practice worlds rebuilt from shuffled real blocks must show zero | equal-risk gain |
| 22 | MISTAKES | 97% of losses excused as bad luck | Buy signals of the 30-day rule on set A, ten facts at the buy; every loss counts; learners with losses weighted once and twice, against the plain past win rate; exam on set B | log-loss gain of the double-weighted learner over the single |
| 23 | DEADCLUE | One market is too few to notice a death | The same drop rule fed by 40 markets at once in made-up worlds; then added to test 15 | share of dead clues dropped within a year (needs 80%, wrong drops at most 10%) |
| 24 | MI1-A-BTC | Right formula, bad chance estimate | Chance = shrunken past win rate by strength of trend, learned on all coins before each year; trade when expected value is above cost; exam on set B and Bitcoin | equal-risk gain over the plain rule |
| 25 | TECH-PICTURE | A link of .02 used on two markets | The frozen picture reader (weights unchanged) on 300 foreign shares, 2015 to June 2025, weekly, held 10 sessions, best against worst tenth inside each exchange | rank link; money after costs beside it |
## Order and combination
Lab controls first, then exams, each exam opened once. At the end all entries that are at least a lead go into one honest account; if there is none, the proposal is "no change". An independent reviewer checks the strongest findings and the most surprising rejections.
