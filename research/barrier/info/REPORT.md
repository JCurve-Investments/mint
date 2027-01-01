# BARRIER-1, Track A: new information (1 January 2027)
Paper research. Nothing dated 1 July 2025 or later was scored. Errors in brackets, from 400 time-shifted copies of each clue or month blocks. Plan, second designs and tries were written before each result (PLAN.md). 16 tries.

## Answer
**One new clue held on years not used to choose it, and it is not in MINT: old Bitcoins being spent.** When more coins older than a year move than usual, Bitcoin tends to rise over the next five days. It is **promising, not proven, and not ready for MINT**. Tests of five other sources gave nothing usable.

## 1. The clue that held (T5)
Earlier cycles called coin age "raw chain only, about a terabyte". That barrier is gone: Open Bitcoin Metrics (July 2026, free, CC BY) publishes it daily from a full node. It follows from the chain, so it is not rewritten later. I checked it against the raw chain on Amazon: total spent value agrees on three days, and coins over a year old, rebuilt by me for 5 May 2011, give 1,150.0 against 1,150.0.

| Measure | 2013-18 (development) | 2019 to June 2025 (exam, opened once) |
|---|---|---|
| Link with the next 5 days, after the 30-day move and young coins | +.114 (.047) | **+.104 (.037)** |
| The same after 5, 20, 30, 60 and 120-day moves | +.098 (.044) | +.109 (.039) |
| Two more days late | +.100 (.048) | +.092 (.038) |
| At Bitcoin's up breaks, next 20 days | +.229 (.143) | +.181 (.113) |
| Own small book after 5 bp a side: Sharpe | 1.45 (.65) | 1.20 (.46) |
| That book after removing E1, trend and holding, points a year | -5.4 (11.9), 2015-18 | +11.5 (5.2) |
| A quarter of the swing beside E1, points a year on the Bitcoin half | -2.2 (4.7), 2015-18 | +2.5 (2.1) |
| E1 position sized by the clue | -8.9 (5.5), 2015-18 | +1.9 (3.4) |

**What speaks against it**
- **I expected the opposite sign.** My reason was "old holders sell, so price falls". The new reason (owners sell winners too early, which slows a rise so it goes on) came after the result.
- Development rests mostly on 2013 (yearly link .35); 2014 and 2015 were negative. All exam years were zero or positive.
- After 16 tries the exam p is .08 two-sided, .04 if the sign from development counts.
- It fades within a week, and a 30-day window shows nothing in the exam.
- The mark of problem 1 (half a point a year above two errors) is **not met**.
- One author made the source. Nobody has repeated my test.

**Next step:** FROZEN_T5.md fixes the form. July 2025 to December 2026 is unseen in the same file. One look would have an error near .08: it can refute more easily than prove.

## 2. What failed
| Test | Exam result | Verdict |
|---|---|---|
| T1 Option positions of large speculators, 37 futures | +.001 (.008); at breaks -.011 (.013) | rejected |
| T1 second: producers' option protection | +.003 (.024) | rejected |
| T2 Bitfinex margin longs less shorts | -.030 (.045); at breaks -.052 (.103) | cannot tell; nothing above .12 |
| T2 second: three coins less Bitcoin | -.016 (.040) | cannot tell; nothing above .10 |
| T3 Gold futures premium at the settlement minute | -.034 (.045); at breaks +.174 (.091), but -.018 before | cannot tell |
| T3 second: one-day shock, same-day entry | -.012 (.022) | rejected |
| T4 Open contracts over **all** months at 20-day breaks, 38 futures | +.003 (.013), after +.036 (.013) | rejected |
| T4 second: contracts in the week of the break | +.004 (.014) | rejected |
| T6 Breaks made by forced trades (Bitfinex records) | -.019 (.091) | cannot tell |
| T6 second: open contracts on the break day, 243 coins | -.040 (.041), wrong sign | rejected |

**Roots**
- **T1:** option positions follow price (link +.025 with the past week). Even without the three-day delay the link is only -.018 (.008), less than costs.
- **T2:** lending was nearly free, so the longs are probably half of hedged trades. In 2024 there were 60,964 coins long against 347 short.
- **T3:** the premium is pinned to interest. The middle daily change is 2.3 hundredths of a per cent, about the cost of one trade.
- **T4:** DIVISIONS.md asked for activity summed over all contract months to reopen false breakouts. Weekly open contracts supply that, and 14,000 breaks show no lasting difference. This is not the same as signed daily volume, which stays untested.
- **T6:** Bitfinex is small, and only 222 exam breaks had a forced trade on the days collected.

**Weak traces, chosen after looking, for new data only:** Bitcoin breaks made by forced trades did worse in both parts, -.137 (.116) and -.263 (.130). Gold with T4 sizes saved 15% of the loss of false breaks, but random sizes saved 11% (3.3).

## 3. What would settle each problem
| Problem | Information that would settle it | Free version? | Distance of the best substitute |
|---|---|---|---|
| 1 Prediction | Orders of large holders before they are filled | No | Coin age (T5): sees coins move, not sales. Closest yet |
| 2 Learning | Many independent results a year from a cause outside price | Partly | Hyperliquid wallets since November 2025: real positions of each trader. Needs 2 or more years |
| 3 Sideways | Live prices of gold and Bitcoin options, fills included | Bitcoin yes, gold being recorded | Near: 20 readings from 4 January |
| 4 False breakouts | CME trades with the buyer or seller named, 15 years | No, paid. One free sample day | Far: weekly contracts (T4), quotes (C3) and option positions (T1) all failed |
| 5 Severe falls | An income that does not fall with MINT; no forecast data known | No | T5 book has a link of .41 with E1: no protection |
| 6 Every year | The same as 5 | No | The same |

## 4. Catalogue
SOURCES.csv has 50 rows in 11 classes, with what I opened and what I did not. Most useful new ones:
- **Coin age** (T5), and the **raw Bitcoin chain**, for checking.
- **Bitfinex archives:** forced trades since August 2019, margin positions by the minute since November 2016, amounts of loans.
- **Hyperliquid by wallet**, from November 2025: worth recording.
- **Shanghai member positions**, daily and by name: a good candidate for gold. Not opened; its host is not on our list.
- **Single gold contracts at Yahoo** are deleted soon after they expire. Saving them daily would give volume by contract for free.
- **Not used:** a Hugging Face set named as CME replay files. Its owner must approve access and it states no licence, so it is not clearly lawful.

Not reached: Shanghai, Osaka, London, CME, FINRA, Farside and customs sites. FRED timed out today.

## 5. Faults and limits
- T6 was narrowed before any result to days when Bitcoin itself broke out, because the archive allows few calls.
- T6's second design first ran with a unit fault (contracts divided by price). Found, repaired, run again; only the repaired result counts.
- T4's second design reuses exam years of T4. So does T5's book, which was designed after the exam was seen.
- HistData's clock fits the 13:30 settlement in every year from 2009 to 2024, not in 2025, so that year was dropped there.
- A few web and price-server answers carried later figures that I had not asked for. None was used.
- No MINT result changes.

## After the seal
- **PLAN.md:** only additions; each sealed version survives as its opening lines. Added after the last seal: T5's exam note (after development, before exam); then, after T5's exam, its checks, worth and book, and T2's and T6's later designs.
- **t14.py:** one import guard, added 40 seconds after its exam. Removing it restores the seal; no number changes.
- **Dependence:** T5's +.104 keeps its sealed form. Its plus sign, one-sided p of .04 and book rest on unsealed text.
- **Also:** T1's and T4's second designs and T3's contract-date rule were sealed after their results; T2, T3, T5, T6 scripts never before exams.
