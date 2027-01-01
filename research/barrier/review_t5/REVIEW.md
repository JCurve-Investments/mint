# Review of T5, old Bitcoins waking up (1 January 2027)
**Verdict: promising, at the weak end.** The Bitcoin link is real arithmetic and I rebuilt it. It did not spread to other coins, it just misses the family mark, and it adds nothing shown to MINT. Do not spend the July 2025 look now.

## 1. Rebuilt (own code, before opening info/)
| | 2013-18 | 2019 to June 2025 |
|---|---|---|
| Link, mine (shift error; block error) | +.122 (.049; .052) | +.099 (.035; .032) |
| Link, info | +.114 (.047) | +.104 (.037) |
| Book Sharpe after 5 bp, mine | 1.46 (.59) | 1.22 (.39) |
| at 10 bp | 1.43 | 1.18 |

## 2. Attack
- **Look-ahead: none found.** Day D counts blocks stamped in that UTC day. CoinMetrics' own chain figures were complete 2 to 6 hours after midnight in the cleanest quarter to half of cases. The form waits a full day. Entry 12 or 24 hours later: +.093, +.097 (2019-25). Two days late +.096, five days late +.064. The Open Bitcoin Metrics file itself only appeared in July 2026, so a live user would have needed a full node or a paid supplier.
- **Source rules.** Every spent output except newly minted input counts, by age in days. No cleaning for exchange wallet moves, custody moves or Mt. Gox, so no later knowledge enters; but "spent" is not "sold". One release only (v0.1.0), so its own revisions cannot be checked.
- **Sign.** The sign was opposite to the one first written. So all p figures here are two-sided.
- **Years.** Leaving out any year keeps 2019-25 at +.084 to +.107. Early: without 2013 the link is **+.060 (.061)**; 2014 and 2015 alone are negative. Early support is mostly the year 2013.
- **Large events.** With the 5, 20, 40 biggest old-coin days of 2019-25 set to normal: +.082, +.075, +.051 (.035). Not a handful, but it leans on big days.
- **Ten best weeks** out: Sharpe .58 (2019-25), .64 (2013-18), -.19 (2014-18). Plain holding suffers the same drop (1.13 to .65), and removing the ten worst too gives 1.07.
- **Near settings.** 2019-25: windows 3 to 14 days +.066 to +.100; horizons 1 to 10 days all above two errors, 15 and 20 not. Of 48 near forms 98% are positive; the best beats chance at p .022 (2013-18: .061).
- **Ages do not agree.** 2013-18 lives in coins of 1 to 2 years (+.108); 2019-25 in 2 to 5 years (over two years +.122; 1 to 2 years +.035). Half a year to a year: nothing. That weakens the story.
- **Another coat? No.** After 5/20/30/60/120-day moves, their sizes, three swings, young coins, total spent and transaction count: +.095 (.045) and +.100 (.038). Adding active addresses and price over cost: +.094, +.098. Adding exchange inflow: +.089, +.088 (.038).
- **Long and short.** 2019-25: long side Sharpe 1.65, +14.6 (5.9) points a year beyond holding the same average; short side -.13, +7.1 (3.7) beyond. Average position +.02, so not hidden leverage. After holding, trend and E1: +12.0 (5.2). October 2015-18: -4.9 (12.5).
- **Family.** 16 tries: p .060 by Holm on my figures, .079 on info's. Just misses .05.

## 3. Other coins (PLAN3.md frozen first)
CoinMetrics' free service no longer gives one-year active supply. An older public version of its files (June 2022, still held in its repository's pull request reference) does. January and June 2022 versions agree on every day for all coins, so nothing was rewritten between them; earlier rewriting cannot be excluded.

Measure: change of one-year active supply less new issue = coins woken less coins falling asleep. On Bitcoin it matches the Open Bitcoin Metrics figure with rank link **.69** (2013-18) and **.70** (2019-22). Hence +.10 should show as about +.07. On Bitcoin itself it gives +.147 (.044), so the measure works.

| 12 coins, 24,133 coin-days, 2014 to June 2022 | Link (larger error) | Power for +.07 |
|---|---|---|
| **A** after own 30-day move | **+.031 (.025)** | 79% |
| **B** the same less Bitcoin's move | **-.009 (.019)** | 96% |

- A: cannot tell. It neither shows the effect nor excludes +.07 (1.6 errors below). Halves +.032 and +.027. With 16 coins +.026 (.023); eight large coins +.031 (.026).
- B: an own-coin effect of that size is excluded, by 4 errors.
- After Bitcoin's own clue, A falls to +.017 (.025). Bitcoin less other coins on the same measure: +.116 (.032).
- Bitcoin's clue links with the other coins' next five days at +.072 (.038), and with nothing once Bitcoin's move is removed (-.020). That is one market move, not fresh evidence.

Reading: "old holders waking up is good for a coin" is **not** a general rule. What is left is special to Bitcoin, or luck. Thin coins and the net measure make A a blunt test; B is sharp.

## 4. Value to MINT (quarter-swing book, 5 bp; 10 bp costs .1 to .2 more)
| | Oct 2015-18 | 2019 to June 2025 |
|---|---|---|
| Bitcoin half, equal swing, points a year | -1.3 (3.4) | +2.3 (1.4) |
| Whole MINT, equal swing | -.6 (1.7) | +1.1 (.8) |
| Whole MINT, equal worst fall | -3.7 | +6.3 |
| Worst fall of whole MINT at equal swing | 9.5 to 10.5 | 8.0 to 6.8 |
| Daily link with whole MINT | +.44 | +.38 |

Whole period at MINT: +.5 (.75) a year; worst fall 9.5 to 10.7. On MINT's worst 5% of days the book loses too, 78% of the time, by one of its own daily swings on average. No protection. The equal-fall gain rests on one fall and turns round in the other period. **Not shown.** The quarter was scaled with whole-window swings, which flatters slightly.

## 5. Is the one look worth it? No, not now
549 days give an error of **.087** (measured on 549-day windows). Chance to confirm +.10 one-sided: **31%**; +.05: 14%. Chance to exclude +.10 if nothing is there: 31%. In two looks of three we would learn nothing and the data would be used. For 80% power about seven years are needed. Better: keep it closed, write the clue down daily from now on, and open old and new days together. Worth doing first at no cost in fresh data: split spending into exchange, custody and true holder moves; that could show why Bitcoin differs.

## Limits
Other-coin data stop in June 2022. Shown tests beyond A and B are for reading, not proof. No figure from 1 July 2025 on was read or scored. One full Litecoin file with later rows was saved for a moment while I searched its column names, then overwritten; its values were never shown.
