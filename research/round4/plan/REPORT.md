# PLAN: are the planning figures right, and is the lock-out a fault? (ROUND4, 25 December 2026)
Simulated, never traded; nothing after 30 June 2025. Points = percent of the account a year; errors in brackets (91-day blocks). "Fall" is the typical worst fall over 5.5 / 10 years at daily closes.

## Answer
1. **The program was right.** My own simulator, written from the words alone, gave every planned return within .8 points and every typical fall within .8. After four differences of reading were traced, the gaps are .2 and .4.
2. **The number fed into it is too friendly.** My own estimate for full-size MINT is **12% a year, not 14** (reasonable cases 8 to 15). With all doubts together the middle is 11.4 and the typical fall 21 / 26, not 18.5 / 22.
3. **The range "7 to 22" has been misread.** Its source calls it the *middle half* of five-year results. A 90% range for refined MINT over 5.5 years is about **-2 to 29**.
4. **The lock-out is an implementation fault** in both versions. For any future version I recommend that entries, exits and switches of a halving always trade. This is not a gain in profit; it could not be confirmed as one.

## 1. The rebuild
**Past, January 2020 to 26 June 2025, mine against published** (return / fall / fall inside the day):
| | Mine | Published | Taken from a saved series |
|---|---|---|---|
| MINT refined | 26.4 / 11.9 / 13.7 | 26.6 / 11.9 / 13.7 | nothing |
| GROWTH refined | 24.1 / 8.5 / 9.9 | 24.1 / 8.4 / 9.7 | crash orders |
| CORE refined | 16.7 / 5.6 / 6.5 | 16.8 / 5.6 / 6.7 | crash orders, fund reserve, insurance fund |
| Full trend + crash orders | 26.6 / 9.6 / 11.0 | 26.6 / 9.4 / 10.9 | crash orders |

**Planned, blind / after tracing / published:**
| | Return | Fall, 5.5 years | Fall, 10 years |
|---|---|---|---|
| MINT original | 13.2 / 13.8 / 13.7 | 19.6 / 19.3 / 18.9 | 23.1 / 22.6 / 22.4 |
| MINT refined | 13.7 / 14.4 / 14.2 | 19.2 / 18.8 / 18.5 | 22.6 / 22.1 / 21.8 |
| CORE refined | 10.6 / 10.6 / 10.5 | 9.3 / 9.3 / 9.0 | 10.8 / 10.8 / 10.5 |
| GROWTH refined | 14.2 / 13.7 / 13.5 | 14.1 / 14.3 / 14.1 | 16.4 / 16.6 / 16.5 |
| Full trend + crash orders | 15.4 / 14.9 / 14.7 | 15.8 / 16.0 / 15.8 | 18.3 / 18.7 / 18.5 |

The other four are in `out/blind_candidates.json`. **Causes:** blocks that wrap round the end of the record (.3 to .5 for MINT); the published program gives the 200-day version the same 14%, while I charged the same price per unit of risk, which gives it more (.6 to .8); belief set for each record apart (.1).
**Fault found:** the published "planned return" and its range come from *ten-year* histories, but stand beside 5.5-year falls without saying so. Over 5.5 years the 90% range of refined MINT is .5 to 32, not 3 to 28.
**Frontier** (falls of 1, 2, 3, 5, 7.5, 10%): blind 4.2, 5.2, 6.0, 7.9, 9.7, 11.7; traced 3.8, 5.0, 5.8, 7.2, 9.2, 10.7; published 3.9, 5.1, 5.9, 7.4, 9.4, 11.0. **At my own 12%: 3.6, 4.7, 5.4, 6.6, 7.8, 9.0.**
**Five-year chances with failing companies**, mine (published): 30% / 1% is 0 (0) for all. 20% / 10%: GROWTH refined 6 (6), CORE refined 5 (5). 15% / 10%: 9 (9), 18 (17). 10% / 5%: CORE .6 (1.5). Losing money: MINT refined 7 (6), GROWTH 3 (4). A fall over 30: MINT original 14 (13), refined 10 (9). At my 12% refined MINT loses money in 10% of cases and falls over 30 in 14%.

## 2. What each assumption moves (refined MINT; base 14.2, fall 18.8 / 22.1)
| Assumption changed | Return | Fall |
|---|---|---|
| Middle 10 / 12 / 16 instead of 14 | -4.0 / -2.0 / +2.1 | +2.4, +3.3 / +1.1, +1.5 / -1.2, -1.4 |
| Spread 0 or 7 instead of 4.6 | +.2 / 0 | 0 |
| Blocks of 30 / 182 / 365 days | +.4 / -.3 / 0 | +.4, +.6 / -.6, -.8 / -.9, -.9 |
| Lower income taken evenly / from winning days | +.1 / +.1 | +1.7, +2.2 / -1.9, -2.3 |
| Days since 2015 only / since 2020 only | +.1 / -.3 | +.9, +1.1 / -1.2, -1.3 |
| Volatility clustering, fitted, against independent days | +.1 | +.8, +2.3 (one in five: 29 becomes 35) |
| Fat tails without clustering | 0 | 0 |
| Lows inside the day | 0 | +.5, +.5 |
| Bitcoin -50% day at 1% / 3% a year | -.4 / -.6 | +.3, +.4 / +.7, +1.1 |
| Trend dies for ever at 5% / 10% a year | -1.8 / -3.3 | +1.0, +2.6 / +1.8, +5.1 |
| Trend dead from the start | -12.1 | +10, +14 |
| Swing 15% higher / lower than recorded | 0 | +3.7, +4.4 / -4.0, -4.6 |
| Record redrawn (error of the fall itself) | 13.4 to 15.1 | 15.5 to 22.7, 17.8 to 27.0 (90%) |

GROWTH and CORE move alike (`out/assumptions_*.csv`). The middle and the swing matter; block length and tails hardly do.
**Where 14 comes from.** A reviewer's estimate of 24 December that pulled Bitcoin's own reward to .4 and kept half of the past timing gain; by its own words "judgement". The 4.6 has no evidence of its own.
**My estimate.** The Bitcoin half earned a Sharpe ratio of 1.66 (.38) since October 2015. The same rule earned **.39 (.28)** on 343 coins since 2017, and no better on unused than on used ones. I took .27 off for choice among about 50 tries, gave the record half weight and let Bitcoin differ from coins by .25: .72 (.31). Gold: .58 (.26) from 2001 to September 2015, .13 (.10) on 22 other funds: .31 (.17). Together 12.1% (90% of the belief: 5 to 20).
| Other weights | Coins only | Record fades | 600 tries | Record in full | Bitcoin very different from coins | Record at its word |
|---|---|---|---|---|---|---|
| Return | 6.4 | 8.2 | 11.6 | 15.1 | 15.2 to 19.2 | 28.7 |

**Honest range to plan on:**
| Refined, all doubts together | Middle return | 90% range over 5.5 years | Typical fall 5.5 / 10 years | One in five is worse (10 years) |
|---|---|---|---|---|
| MINT | **11** | -2 to 29 | **21 / 26** | 36 |
| GROWTH | **11** | -1 to 26 | **16 / 20** | 28 |
| CORE | **9** | 1 to 19 | **11 / 13** | 18 |

This adds a swing uncertain by 12%, a trend that dies at 3% a year and a -50% day at 1% a year. These three rates are my assumptions. Fourteen is still possible, but it is an upper-middle case.

## 3. The lock-out
**Verdict: an implementation fault.** The papers say what each rule is for. The band "avoids paying costs for tiny changes" (`timemachine/sim.py`, 20 December). The brake is "halve size below -15% from peak" (`hybrid/ARCHITECTURE.md`, 21 December). The band went from .10 to .20 under the heading "costs" (`ideal/PREREG_STAGE2.md`, B3), which halved the volatility at which a book locks. No paper says "stay out", and RISK_RULES.md describes the code without mentioning the effect. Economically it contradicts both rules: "half" becomes "zero", and a book that holds nothing cannot win its way back to a new high.
**It has a second face.** With .40 or less held, halving asks for a change of .20 or less, so *the brake does not cut*: 17 of 79 times in MINT's Bitcoin books since 2015. The 200-day rule already escapes this for its own switches, because they trade at once.
**A defect is not kept because its past looks better.** For MINT + 200-day the fault did look better on Bitcoin: a fall of 11.1 against 12.8 repaired. On unused coins the repaired rule fell *less*.

| Correction minus original, at equal swing | FIRST: first purchase always trades | SCALE: band shrinks with each halving | STORM: explicit "no entry", brake on and volatility 100% | EVENT: entries, exits and switches always trade |
|---|---|---|---|---|
| Unused coins, MINT, Sharpe | +.06 (.06) | +.03 (.05) | +.01 (.01) | +.04 (.06) |
| Unused coins, 200-day | +.04 (.05) | +.04 (.04) | -.02 (.04) | +.04 (.05) |
| 11 coins 2013 to July 2017, MINT / 200-day | +.37 (.17) / +.05 (.06) | +.31 (.13) / +.04 (.06) | -.04 (.09) / -.50 (.28) | +.39 (.15) / +.07 (.09) |
| Fall on unused coins (13.4), MINT / 200-day | -.4 (.4) / -.5 (.4) | -.2 (.5) / -.3 (.4) | -.2 (.1) / .0 (.5) | -.3 (.5) / -.5 (.4) |
| Bitcoin since 2015, points, MINT / 200-day | +.1 (.1) / -.4 (.4) | -.1 (.2) / -.4 (.4) | 0 / -.4 (.4) | -.2 (.1) / -.4 (.4) |
| Fall on Bitcoin (16.3 / 11.1) | 16.3 / 12.6 | 16.1 / 12.4 | 16.3 / 12.7 | 16.2 / 12.8 |
| Worlds: Bitcoin-like / bad storms, MINT (errors .005) | +.02 / -.03 | +.02 / -.02 | 0 / 0 | +.03 / -.03 |

- **Missed trades.** Bitcoin: MINT was shut out 2 days a year per book and missed no whole trend; the 200-day version 20 days and 7 trends of five days or more per book. Unused coins: 36% (MINT) and 43% (200-day) of trends missed.
- **Is "no entry in a storm after a loss" a good rule?** Such days earned less than calm ones (-1.03 (.52) Sharpe) but still a positive .42 (.39), and in 2013-17 the sign was opposite. The size is already halved. Not supported; a threshold of 75% did harm (-.16 (.08)).
- **Recommendation for a FUTURE version: EVENT,** the same in MINT and MINT + 200-day. It is the only one that makes both halvings do what the papers say, and it needs no new number. FIRST is simpler, but leaves the brake that does not cut. Running tests stay as they are.
- **Honest limit.** By the letter of my own mark no correction passes: each loses .01 to .03 Sharpe in worlds without a trend or with truly bad storms. The choice rests on the papers, not on profit. My test finds a gain of .1 only about one time in three.

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | The planning program has an error | Blind rebuild | Gaps up to .8 | Two readings of the words; horizon not stated | Traced one by one | .2 / .4 |
| 2 | Fat tails and clustering make falls worse | Fitted model | Exploded | Shocks without limit | Shocks cut, equal swing | +.8 / +2.3 |
| 3 | 14% is supported | Own shrinkage | 12.1 | "7 to 22" was a middle half | All doubts joined | 11.4, fall 21 / 26 |
| 4 | The lock-out only stops entries | Reading and count | The brake also fails to cut | FIRST cures one side | EVENT | both sides cured |

**Limits.** Coins and Bitcoin share the same years, so the prior is not independent. Survivors are over-represented among unused coins. CORE's low inside the day is scaled from the exchange form. A frontier gap of .3 at the 10% target stays unexplained. Company failure chances are assumed.
