# INTEL: do news, volatility forecasts and chart shapes have value anywhere else? (25 December 2026)
Paper only; prices to 30 June 2025, headlines to 1 February 2025. "Points" are percent of the account a year; errors in brackets, 91-day blocks unless stated.

**Answer.** Not as income. The width forecast is real and holds on coins not used before, but every free use of it is worth less than about .1 point. News adds nothing, not even as an alarm. The one thing worth building is a plain guard against bad prices, which needs no forecast. **The reason is arithmetic:** the decisions left are small, so even a perfect forecast could not earn 1 point (ceilings: safety cash about .5, exchange failure .5 at 1% a year, crash cash .3 to .4, walking the order book .0004 at $100,000). `out/ability_map.csv` lists 41 pairs of ability and use, old and new; 4 remain untested.

| Use | Forecast gain | Before costs | After costs | Risk | Given up | Net for MINT | Word |
|---|---|---|---|---|---|---|---|
| Safety cash, range forecast | 15.8% (6.2) less cash than MINT's own swing at equal cover, 16 unused coins | +.06 | -.04 to +.07 against a constant | same | 0 | 0 | promising, unconfirmed; no use for Bitcoin |
| When trading is dear | depth 24 to 36% lower at releases | .0004 | 0 | none | 0 | 0 | real, worth nothing |
| 5% loss within 5 days | eight clues 48% worse (27) than size x swing | | 0 | none | | 0 | no |
| Headline alarm for a failing platform | 0 of 18 halts | 0 | -.09 to -.29 | none | false alarms | negative | no |
| When crash money must be ready | 82% (11) of income on 39% of days, unused years | up to +.2 | -.21 to +.06 | a third to half less time at the exchange | .02 to .4 | 0 | clue supported, no money |
| News in a volatility forecast | -.02% (.03) | 0 | 0 | none | 0 | 0 | no |
| Guard against bad prices | flags every print 10% or more off | | | removes a loss of 1.1 on average, 9.3 at worst | 0 | insurance | supported |

**a. Safety cash.** The question is the largest rise of the exchange's mark price within 24 hours of midnight. Forecasting from the last 4 hours to 30 days of ranges cuts the width error by 40% against MINT's own swing. The cash saved is 15.8% at 99.9% cover (range 1.1 to 21.4, p .025, **.15 after Holm**), 8.0% (3.0) at 99%, and similar for 4 hours. Calibration is good: .82% (.12) of days not covered against 1% wanted, .07% (.02) against .1%. DVOL, funding with open interest, and news alarms add nothing useful; chart shapes cut the width error by 2.5% (.7), too little to matter.
For MINT's Bitcoin pair it does not help: Bitcoin needed 7% *more* cash than under a constant (20). With no closing since 2021 the cash needed averages 7.9 of 12.5 points (constant), 6.4 (own swing) and 7.1 (range forecast). These levels are fitted in hindsight, and the 25% rise of 13 March 2020 alone needed 9.5, so I would not go under 10. Coins as collateral (COST) removes the need altogether and is better than any forecast. In a 12-coin reserve the forecast lifts income by about 5%, or .01 on the account.

**b. Trading.** Bitcoin's book holds about $100 million within 1% (weakest 1% of times: $53 million). MINT's orders would pay .0004 points a year at $100,000 and .004 at $1 million to walk it; the spread is .05 hundredths of a percent. Release minutes are thinner, but looking at the book now explains 83 to 89% of the next five minutes, against 4 to 14% for the range in four small coins and nothing for Bitcoin and Ether. For small coins the spread is 1 to 1.5 hundredths, so reserve rebalances gain nothing either. Fees are the cost, not timing.

**c. Tail risk.** MINT's own size times its own swing already ranks danger well (.82 on unused coins, .5 is chance) and is roughly honest: said 2.2%, got 2.0% in the top fifth. The range forecast adds 1.4% (1.8) at 5 days and 2.7% (1.0) at 20. The registered set of eight clues failed badly: 54 bad days can't teach eight clues, and it also missed a planted effect, so it proves little about each clue. MINT itself had 0, 2 and 9 spells of 5% within 1, 5 and 20 days since 2021: cannot tell. No action uses it: moving coins off the exchange only pays if platforms fail on stormy days, and 9 of 17 halts came after days above Bitcoin's middle range, as chance would have it.
**Headlines about the platform itself.** Ten small platforms had no headline at all in the 30 days before they locked withdrawals. For FTX a one-source rule fired 4 days ahead; the registered two-source rule missed it. With one source each exchange gives 1.6 false alarms a year (Binance 7). Each alarm costs .22 points, so false ones cost .35 a year, against at most .06 saved at a failure rate of 1%. Coins in own custody is the answer.

**d. Bad data** (planted on 400 random dates; gap in the account 90 days later)
| Fault, no guard | Average | Worst twentieth | Worst | If the bad price is later removed from memory |
|---|---|---|---|---|
| One false print, half or ten times the price | 1.8 | 6.8 | -9.3 | .05 |
| One print 10% off | .3 | 1.8 | -4.1 | .02 |
| Venue 10% too low for a day | 1.2 | 6.5 | -12.6 | .11 |
| Feed frozen 24 h / 72 h | .1 / .3 | 1.1 / 2.0 | -3.9 | .02 / .08 |
| Clock a day late for 30 days | .8 | 3.3 | -3.9 | .4 |
| Gold false by 10% / one session missing | .9 / .04 | 3.5 / .6 | -4.7 / -1.4 | not run |

**Why so much:** the wrong decision itself costs almost nothing. The bad price stays in the volatility memory, and MINT sits too small for months. *Repairing the memory removes 97% of the damage.* **Guard (chosen after looking):** decide on the median of three prices (two exchanges and the contract); report any that is over 2% from the median or unchanged for 6 hours; when a price is found bad, recompute from repaired history. By construction it removes any one-venue fault. A 2% gap never occurred on 8,000 real marks since September 2019, 1% about twice a year. Coinbase against Binance alone was over 2% apart at 257 marks, the last on 27 June 2019, because of the dollar token. Second best is two venues with a stop (.12 left on average, against .35 for a jump filter and .74 for nothing), but it stands still while they disagree. Running MINT on the median changed it by +.27 (.20), so it does no harm. For gold, future against fund: over 2% apart .3 times a year. Our own files held one false print (six cents) in ten years; at that rate the guard is worth about .1 a year, and mostly saves the rare 9. I have not seen MINT's live code: **check whether it repairs its memory.**

**e. News beyond price.** With the price reaction in the forecast, news changes the error of the next 4 hours by -.02% (.03) in Bitcoin; it is better in 3 of 8 coins. A planted 30% was found. After equal moves, prices with news go on slightly *less*: slope -.096 (.043) in Bitcoin, -.021 (.015) in eight coins. Betting against such moves earns .17% (.07) in coins before a cost of .20%. No rule.

## Correction cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | Forecast frees cash | Rise of the last trade | 16.5% less | Bitcoin's largest rise was one stray trade at 48,169, which closes nobody | Mark prices | 15.8% (6.2) |
| 2 | Bitcoin's width says when crash money must be ready | Income kept by day | 53% on 37% of days, p .08 | Crash fills follow wild days in *small coins* | Range of 11 coins, tested on March 2018 to December 2020 | **82% on 39%, p < .001** (75% without March 2020) |
| 3 | So crash money can earn T-bills on calm days | Money at the planning level | -.21 to +.06 | Interest saved equals income missed | Ready if range *or* funding is up: 90 to 98% kept on 66% of days | -.05 to +.04 (.04). **Ends in arithmetic:** 10 points x a third of days x 3% = .1 |

Putting twice the crash money out, on alarm days only, would earn .3 to 1.1 more, but simply holding that larger sum every day earns about the same (net 1.7 to 1.8 against 1.2 to 1.9). It is a decision about size, not a gain from the forecast.

## Faults and limits
Mended: a missing weekday that let a placebo "improve" the volatility forecast; a third headline file overlooked at first; a release mark that covered all minutes. My coin check for news had almost no events as planned and was redefined after looking. The coins' range alarm was not in the plan, 2018 and 2019 had few fills, and with money a day late and without March 2020 its p is .06. The fresh pairs and contracts share the same crash days. Coins are those still trading in 2025. Depth starts in 2023; spreads come from 13 sample days. Halt dates come from general knowledge. One author, no rebuild.
**Untested:** outflows and the exchange's own coin as a custody alarm (needs dated outflows of failed platforms); headlines for dying strategies or for sharing money among them (too few deaths with headlines); option spreads (ceiling too low).
