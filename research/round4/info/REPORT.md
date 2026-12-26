# Do the new sources help a decision? (ROUND4 info, 25 December 2026)

> **Corrected after review (25 December 2026).** Option prices: read "cannot tell" instead of "no". Atlanta Fed estimates and regulatory documents were tested later, in info2/.
Simulated on past prices, never traded; nothing after 30 June 2025. Errors in brackets, grouped by day or month. "Swing" = the usual daily movement of that market. Earlier rounds registered 218 tests, about 616 on real markets; this round adds six.

## Answer
1. **None of the six questions passed.** After correction for six tests every p is 1. None improved a trade, a size or an exit.
2. **For ordinary falls the cause is the information itself, not our delay.** With no delay at all the best clue is worth about .3% on a trade, which is the cost.
3. **A catalogue error, in our favour:** crypto documents of the Federal Register are public about 21 hours earlier than our library says.
4. **The AI reader cannot be judged yet.** If it is right 55% of the time, that takes about 10 months of events; at 53%, 29 months.
5. **Exchange flows cannot be tested on the past at all**, because their history was rewritten in 2026.

## 1. Which source was known in time?
Full table with samples: `out/audit_table.csv`.
| Source | Public before the decision? | What to know |
|---|---|---|
| Forecaster survey, GDPNow, Cleveland | Yes, from the next day | Minute unknown; GDPNow equals its second archive on 98% of 732 days |
| Kalshi; Fed statements and press | Yes | 186 events; all 7 printed release minutes I sampled agree |
| Federal Register | Yes, **a day earlier than stamped** | 59 of 60 copies dated; only 59% of the titles hold a crypto word |
| Fund sizes | **Only from now on** | Two lines so far; the gold fund GLD has its own archive since 2004 |
| Exchange flows | **No** for the past, only from now on | Values recomputed in April 2026; free for Bitcoin and Ether only |
| Binance order books | Yes, if read live | 19% of sampled files are dated over a month late |
| Kraken liquidations and book | Yes | 28,694 hours unchanged against our older copy; Kraken trades under 1% of the volume of Binance |
| Binance coin-margined liquidations | Yes, but stopped October 2024 | Every row stands twice: halve the sums |
| Option trades, volatility index | Yes | Raw trades only since November 2024; the later file was not opened; volatility index not sampled again |
| AI reader | **Only from now on** | See below |

**AI reader (counted, not scored against prices).** There are 459 events since 9 November 2026, not 435, on 91 days-per-market. It said "down" 74% of the time, and on 57% of those days it said both. MINT's rule changed its direction 17 times. Only 9 events carry the exact clock time of the answer; the others carry the start of the run.
| Truly right | One test | Three tests |
|---|---|---|
| 60% | 3 months, 770 events | 4 months |
| 55% | 10 months, 3,100 events | 15 months |
| 53% | 29 months, 8,600 events | 42 months |

To pay .1% of costs on an average day it must be right 53% of the time on Bitcoin and 57% on gold. Whether MINT's rule should overrule it needs about 18 months.

## 2. The six questions
| Question | Data | Result | Money | Word |
|---|---|---|---|---|
| 1. Do forced falls come back? | 8,078 falls, 85 new coins, 772 days | .02 (.04) swings between least and most forced | Most forced third less the rest: .05% (.56) a trade | **No** |
| 2. Do thin books warn of a big loss? | 40 coins, 25,609 coin-days | Forecast .2% (.2) worse | .1 (.4) points a year | **No** |
| 3. Do trends last when forecasters disagree? | 155 markets since 1990; 60 series 1969 to 1989 | Sharpe -.06 (.17) per unit | -.2 (.8) and -1.3 (1.3) points | **Cannot tell**, no sign of it |
| 4. Do option prices warn of a big loss in a trend? | 102 share markets; 40 coins | Forecast 1.0% (.6) and 9% (4) worse | .3 (.5) and .1 (.6) points | **No** as a rule |
| 5. Are inflows worse in old trends? | Bitcoin 2012 on, Ether 2016 on | .02 (.08) swings | Not worth a rule | **Cannot tell**, no sign with revised values |
| 6. Is the shock over when the book refills? | 4,588 falls, 40 coins | .00 (.06) swings | Quickest third less the rest: -.41% (.42) | **No** |

**Execution.** Even a perfect view of the book could save MINT little: its orders move the price by about .03 points a year at $100,000 and .08 at $1 million (figures of round4/partials). *Structurally unsuitable* at this size.

## 3. Why each one failed
| Question | Information | Timing | Target | Implementation | Mechanism | **Cause** |
|---|---|---|---|---|---|---|
| 1 | Second source .07 (.13) | No delay .07 (.04); three hours .01 (.04) | Chance of a big loss is no lower: +.06 (.04) | Whole-market share is no better | Half true: forced falls go .3 (.13) swings deeper, but do not come back further | Information; what there is lasts under an hour |
| 2 | None in any of the three clues | No delay: still worse | Movement and pay: nothing that lasts in both halves | A planted warning is found at 11 errors | Fails: volume and past movement already contain it | Information |
| 3 | Next quarter's spread known today: .27 (.28) | Early knowledge does not help | Each forecast alone: nothing | Moved clues behave alike | Not visible | Too few quarters; no rule can cure that |
| 4 | Slope alone: big losses 25% (11) more likely per unit | Not the limit | Pay the next day does not fall: .01 (.02) | The fitted line loses out of time | Half true: risk rises, reward too | A risk mark without income |
| 5 | None, even with the revised values | No delay: .00 (.08) | 21 days .11 (.10); big loss: nothing | - | Not visible | Information |
| 6 | None in bids, asks or 5% band | First 10 minutes: same | Later movement: nothing | - | **Fails:** the book still holds 93% of its bids in the hour of the fall and 91% an hour later | Mechanism: ordinary falls do not empty the book |

Question 6 fits the crash study: books empty for minutes in the few market-wide crashes, not in ordinary hourly falls. Whether refill speed helps the crash orders is untested: only about seven crash episodes since 2023 have both records.

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | Forced falls rebound | Kraken share in 85 coins | .02 (.04) | Kraken is small, the clue may be noisy | Whole market, second exchange, falls over 8% | At event hours the two sources agree (.63), so noise is not the cause; still nothing at 24 hours |
| 2 | Thin books warn | Forecast out of time | Worse | Three side results stood near two errors | Split by coin, market and half | Gone in the second half; as a coin book -41% (16) a year after costs |
| 3 | Options warn | Fitted rule | Worse | Few shocks spoil a fitted line | Plain link without fitting ahead | Risk link for the slope only, no pay |
| 4 | Disagreement helps trends | 1990 on and 1969 to 1989 | None | My printed error was 1.3 times too small | Moved clues | Error .17, same verdict |

## What may be kept
- **Promising, unconfirmed:** the slope of share option prices as a mark in risk reports, not as a trade.
- **Seen after looking, cannot tell:** when much of the whole market's volume is forced, coins earned 3.9% (1.9) more over 72 hours. It is one of eight holding times, and the second source shows nothing at 24 hours.
- **Fix in the library:** Federal Register stamps, its wide word search, and the doubled liquidation rows.
- **Keep recording:** fund sizes, exchange flows as first shown, and the AI reader's answers with the clock.

## Limits
The coins are new for these questions, but the days are not: other studies used the same crashes. Universe of question 2 is fixed on December 2022, with later deaths kept; question 1 uses contracts that Kraken still lists, so coins it dropped are missing. Errors for question 3 rest on few quarters. No second person has rebuilt this. Checks passed: moving later prices changes no earlier event or clue; the clocks of Kraken and Binance agree; shuffled clues give nothing.
