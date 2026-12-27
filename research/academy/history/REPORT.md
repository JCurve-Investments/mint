# HISTORY: why MINT lost, missed and won, October 2015 to June 2025 (26 December 2026)
Paper research on prices studied many times; it describes and proves nothing. Points = percent of the account, not compounded; errors in brackets. Version 6 (corrected brake, crash orders); version 2 in the files. Funding 3% unless "real". Up/down/sideways quarters are named by hindsight.

## Answer
1. **The losses are the price of the winners, not mistakes that could be seen.** Bitcoin made 129 trade episodes: 49 won 273.5 points, 80 lost 47.9. The ten best Bitcoin episodes made 97% of the net 225.6.
2. **No clue known at the time told losers from winners reliably.** None of 25 tests makes halving pay beyond luck. The five clues that looked best fail on ten coins and 153 other markets.
3. **The test is blunt.** It sees a skill of about 3.5 points a year (5 after correction). Halving every loser with perfect sight would save only 2.5. So a smaller real clue cannot be excluded, but it could not be told from luck here either.
4. **No correction to the trading rules is justified.** I tried one repair (halve once instead of twice); it failed.

## 1. The trade book (`out/trades_v6.csv`, `trades_v2.csv`; four books grouped in `episodes_v*.csv`)
| Length of Bitcoin episode | Under 5 days | 5 to 10 | 10 to 30 | 30 to 60 | Over 60 |
|---|---|---|---|---|---|
| Episodes (won) | 70 (18) | 17 (2) | 13 (2) | 20 (18) | 9 (9) |
| Points | -18.8 | -6.1 | -17.2 | 74.6 | 193.0 |

Gold: 12 trades, 8 won, 36.5 points; two trades (June 2019, November 2023) made 32.6. The ledger's lines equal the change of the account to 1 in 10^14. Version 2: 127 Bitcoin episodes, 47 won, 224.9 points, losers 61.8.

## 2. The 20 falls of 4% or more (140 points together; `out/falls_v6.csv`, `fall_answers.csv`)
| By part | Points | | By cause | Points |
|---|---|---|---|---|
| Bitcoin signal at full size | -225.3 | | Strategy itself: a trend gives back profit | -68.2 |
| ... size by swing gave back | +94.0 | | Missing information: days beyond 2.5 swings | -49.8 |
| ... 200-day rule / brake | +9.0 / +5.3 | | Market conditions: the trend never came | -21.3 |
| ... cap, band, zone | -2.4 | | Implementation: costs, band, fees, less funding | -2.1 |
| Gold | -20.5 | | Crash orders | +1.3 |
| Costs / funding, interest, fees / crash orders | -4.2 / +2.7 / +1.3 | | **Whole** | **-140.0** |

| AP's question | Answer |
|---|---|
| Unavoidable? | Without giving up profit, yes, as far as this can see. Shock days cost 49.8 inside falls but **earned 8.1 a year** over all days |
| Warning there? | At all 20 highs at least one of five was on. But Bitcoin days with price 40% above its average earned .14 each against .09 without; with a big size .17 against .07. The weakest (funding over 20%, high swing) still earned .06 and .03 |
| Misunderstood? | Yes, if read as "sell". Those warnings mostly say "a trend is running" |
| Wrong response? | 47 new trades opened during falls lost 24.2. They cannot be told from the re-entries that caught the next trend |
| Too slow? | 89 points were lost before the size was halved. That is the 30-day signal's delay; faster exits are closed (refine/decide) |
| Too large? | A ceiling of .45 saves 29.5 in the falls and costs 7.2 **a year**, about 70 in all |
| Costs? | 4.2 of 140 |
| Transferable? | One lesson: expect a fall after every strong run, and do not act on it |

**Missed rises.** Of 88 rises of 10% or more, 72 were caught less than half. In those 72: no purchase yet 407 points, size by swing 251, out early 83, brake 38, 200-day rule 33, everything else about 0. Of 24 rises over 50%, 44% of the points were caught; of 38 under 20%, 14%, because 58% of them ended within 5 days.
**Ten best trades** (`out/winners.csv`; nine Bitcoin, one gold). Their state at entry was ordinary (trend strength from 0 to .7 swings, both sides of the 200-day average). October 2020 made 45.4. Size by swing cost most in October 2017 (-39.3); the brake cost -6.5 in 2019 and -5.6 in 2017.
**Operational failures.** None can be in this record, since nothing was traded. The known ones are program faults: the old brake's shut-out (15 to 31 days a book in version 2, 1.2 points of signal missed; none in 6) and false prints.

## 3. Could losers be told at the time? (`out/clues_*.csv`)
Rule: halve when a clue is in its bad third, learned from other eras. "Skill" = net less a random halving of equal size.
| Best clues, points a year | Saved in losers | Lost in winners | Net | Skill (spread) | p, corrected | Version 2 | Ten coins, Sharpe | 153 others |
|---|---|---|---|---|---|---|---|---|
| Entry: last episode lost | 1.2 | .7 | +.5 | 2.1 (1.4) | .49 | .14 | +.75 (.68) wrong way | .00 (.07) |
| Entry: swing has been rising | 1.0 | 1.5 | -.5 | 1.8 (1.4) | .92 | .42 | -.24 (1.01) | -.09 (.10) |
| Entry: 30-day low is recent | .9 | 2.1 | -1.2 | 1.4 (1.4) | 1.0 | 1.0 | +.82 (1.26) wrong way | +.01 (.08) |
| During: gold far above its average | 8.9 | 10.8 | -1.9 | 2.5 (1.3) | .04 | .13 | -1.85 (2.08) | -.29 (.26) |
| During: weak 90-day move | 4.7 | 5.9 | -1.3 | 1.6 (1.4) | .85 | .91 | -1.35 (1.15) | .00 (.17) |

- The other clues (swing, trend strength, distance from the average, volume, funding, age, open profit, fall from the best, gold's month) are no better; votes of all clues: .33 at entry, .05 during, before correction.
- Gold's trend passes in version 6 alone. Over both tables together its p is about .08, walk-forward .16, and obeying it still loses 1.9 a year. Its sign is the same elsewhere but within error. **Inconclusive, not usable.**
- Planted clues: one linked .69 to the result was found in 95% of trials, one linked .43 in 43%.
- Volume is the Bitcoin trust GBTC's; no exchange volume is on disk. Funding exists since 2020 only.

## 4. Failure map (39 quarters; full table `out/failure_map.csv`)
| Part | Works | Struggles or fails | Deepest cause |
|---|---|---|---|
| Bitcoin trend | 16 up quarters (12 separate runs): +16.8 each, all good | 18 sideways (12 runs): -.8 (.6). 5 down: -3.2 each, none good | It is paid only when a move lasts longer than about a month. Few do, and each start looks alike |
| Size by swing | Down: +4.3, 5 of 5 | Up: -9.1, 0 of 16 | Swing says how far, not which way. Trend days paid .46 / .33 / .45% a day in calm / middle / wild times, so the wild ones pay under half the reward per unit of swing |
| 200-day rule | August 2024 +3.0 | Up: -1.2 each. 26 events, 15 good, sum -7.7 | A slow average is still wrong when a new rise begins |
| Brake | Down: +.7, 3 of 5 | Up: -1.8 each. 36 events, 16 good, sum -26.1; February to May 2019 alone -7.0 | It looks at its own past loss, which does not predict; it buys a smaller size |
| Gold trend | 18 up quarters: +2.4, 94% good | 7 down: -.6; 14 sideways: -.1 | Two long moves made nearly all |
| 50/50 split | Gold gained in 10 of Bitcoin's 16 losing quarters (+16 against -39) | Both halves lost on 268 days, 228 expected; 4 quarters | Link .11 a day; gold's swing is a third of Bitcoin's, so it cannot carry the account |
| Crash orders | 61 separate crash groups since 2020; half the income in the wildest third of days | Calm markets; 35 of 187 days lost; .02 in half of 2025 | It is paid for forced selling, which is rare in calm times |
| **Reserve** | 2020: +3.8 above T-bills per dollar held | **2021 to June 2025: .00 (.30) a year** | The premium was large only in 2020 |
| Funding | Real rate 18% while Bitcoin is held | 5% while out; 224 days below zero, no quarter | Buyers pay to borrow in rises, so it is linked to the trend |
| Costs | | -.26 to -.36 every quarter; 86 episodes under 10 days paid 3.7 of 8.9 | False starts must be bought to own the true ones |
| Crash cap, band | Small | Cap -.9 in up quarters | Insurance against a jump; not a forecast |

## 5. Cycles
| Weakness | Why | Deeper why | Correction | Result | Status |
|---|---|---|---|---|---|
| 80 losing trades | False starts | Starts of true and false trends look alike | Halve on a clue | 25 tests; none holds elsewhere | Rejected, small effects inconclusive |
| Brake and 200-day rule cost most on the same dates (2019) | Both answer the same past fall, so a quarter is left | Two safety parts, one fact | Halve once if either is on | Equal swing -.2 (.4) since 2015, worst fall 14.8 instead of 11.8; coins -.003 (.049), others .000 (.003) after shuffled days | **Rejected** |

## 6. Corrections
**To the rules: none.** For the plan, not the program: count the CORE reserve at the T-bill rate (its .2 share earned about .14 a year more, all of it in 2020). *Requires forward evidence.*

## 7. Faults and unfavourable findings
- Earlier work: the reserve's gain (+.17, +.27 at equal swing in engineer/core; planned at .5 on its own money in grand3) was not split by year. The "brake saved 14, 200-day rule 17 points in falls" of refine/falls is right for slow declines, but over all days both cost.
- Mine: cause labels, "bad thirds" and quarters use hindsight; the order of the layers matters; the order was not varied. The error for the other markets in "halve once" treats them as independent, so it is too small. "Halve once" was added after I saw results. Swing beyond 2.5 is one border; no other was tried.
- Not done: exchange volume, funding before 2020, order of layers averaged, the reserve and crash orders before 2020 (no data).
