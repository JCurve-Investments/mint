# Trading costs, funding and forced moves: 25 ideas
Paper research to 30 June 2025. Points are points a year for MINT at equal risk; the number in brackets is the error. Every idea has its own file in `entries/`.

**Result: 0 confirmed, 2 promising, 0 for risk only, 8 unprofitable, 15 unresolved.** Nothing here adds much to MINT today. For four unresolved ideas the open question is now an exact condition.

## What was settled
**Unprofitable (class 4).** The edge was measured on new markets and set against the cost of a trade.
| Idea | Edge of a trade before costs, new markets | Cost |
|---|---|---|
| S3-SHOCK | +.04% (.07), 40 coins | .30% |
| S3-SPEED | +.03% (.02), headlines on 8 other coins | .20 to .30% |
| JUMPS | -.43% (.21), 40 coins | .30% |
| LEVERAGED-FUNDS | -.06% (.05) Ethereum, -.09% (.07) four shares | .20%, .10% |
| MI1-CAUSE-FORCED | -.38% (.50), 39 small coins; books on old and new coins both lose | .56% |
| BRK-WKND | a weekend earns +.57% (.17) while Bitcoin is held, so selling gives that up | .20% |
| S4-DERISK, LAT-SPEED | release days while held earn +.80% (.32) on Bitcoin and +1.14% (.35) on coins, so there is nothing to avoid | .20% |

**Answered by a condition (still class 5 or 2).**
- **FUNDING-PARK:** waiting in T-bills pays only if MINT receives less than about 65% of Binance's Bitcoin funding. At MINT's own 35.4% it earns +.44 (.23). On funding paid in full it costs .25 (.15). Deribit paid 62% of Binance's rate.
- **ORDERS-PATIENT:** a resting order pays on Bitcoin only if its fee is lower by more than .014% (range .006 to .023); on coins .033%.
- **TM-CARRY:** funding pays when the 7-day rate is at least 5 points a year above T-bills (+6.2% (1.9) a year over the next month). At 0 to 5 points it pays +.2% (.9), less than the trade costs.
- **FG-XFUND:** the gap between exchanges paid 13% to 16% a year in 2020 and 2021 on new pairs, and -2.4% (.4) since 2023.

## Best leads
1. **CARRY-K1K4, class 2: +.30 (.04) points.** Resting orders for the funding trades give all of it; fewer switches give nothing on Bitcoin. It needs a proof of real fills and depends on the exchange's fees.
2. **TM-CARRY, class 2: +4.0 (2.7) as an extra book, but -.2 without 2021.** New places paid +5.3% (2.2) a year above T-bills, p .009; since 2022 +1.4% (1.3). MINT already holds this risk, the book uses twice the account, and an exchange failure is not in the numbers.
3. **Idle money in T-bills (seen while testing CARRY-K8):** since 2022 MINT's Bitcoin part held as plain coins with idle money in T-bills beat the joint book by .9 (.2) to 1.4 (.1) points. Over five years on funding paid in full it did not (-.5 (.7)). For the coordinator to check on the whole of MINT.

## Conclusions that changed
- CARRY-K1K4: Project 226 found the gain gone at doubled costs. It had doubled only the new version's costs. Treated alike, the gain holds.
- FUNDING-PARK: from "small gain" to a condition whose answer can turn negative.
- JUMPS: the earlier small signal has the opposite sign on 40 new coins.
- S1-STATE: the forecast is real for choosing between coins (link .018 (.006)), not for direction (.013 (.012), Bitcoin needs .027).
- BYAKUGAN: the lead on exchange inflows did not repeat on Ethereum (.013 (.024)).

## Frozen tests on unused data
TM-CARRY p .009 (at doubled costs p .12). CARRY-K1K4 switching rule p .011. FG-XFUND p .037, but it loses since 2023. The new rule "buy a coin after a sharp 15-minute fall" p .12: **not passed**. It lost .91% (.30) a trade on coins of 2017 to 2019 and made .72% (.32) on 60 further perpetuals, whose dates overlap those where the rule was found. None is strong enough for class 1.

## Faults found
- `bench.link` compares a slow clue with its own whole-history average. In short histories this flatters it: S1-STATE .036 becomes .013, DIR-H3 .037 becomes .020. Other teams' slow clues should be checked.
- Project 226's coin filter for "BUSD" also removes BNB, ARB, SHIB and other names ending in B (`p226/teams/income/panel.py`). My three fixed coin sets inherited it.
- MINT's 35.4% share of funding is caution, not a measurement. Bitcoin funding paid 13.3% a year since July 2020 and 6.2% in the last twelve months.
- **My own slip:** one request to Kraken's public funding address returned rows of December 2025. A few were shown on screen; none was saved or used, and the address was not called again.

## What the methods showed
- **Byakugan** (who pays): the most useful. It closed most fast ideas and showed that funding paid mainly in 2020 and 2021.
- **Shikamaru** (orders and costs): gave the only steady gain, cheaper trading.
- **First principles:** found unequal treatment of T-bills and costs in the funding tests.
- **Pokemon** (only in some states): found the 5-point funding condition; weekends and release days failed.
- **Return by Death:** the ten worst purchases after falls were mostly lone falls, not shared crashes. The correction written in advance (skip shared falls) made the other trades worse: -.08% (.26) against +.35% (.25).
- **Observation Haki:** price features and flows gave no usable forecast of direction.
- **Shadow Clones:** no made-up markets were run; Project 226's were enough for these questions.

## Failed, left out or replaced
- MI1-LEAD-5SIGMA: only 15 new cases exist, so it cannot be tested. OPT-DIR: only the days needed were worked out (4 to 17 years for its real question). Solana and XRP options were not tried.
- Resting orders were judged on 15-minute bars, not on single trades. The place in the queue is unknown.
- Kraken's paid funding is not free beyond the latest year. Free records of forced trades with their side end in October 2024.
- Replacements: a word list for the AI reader (S3-SPEED); flows without local-currency pairs (FG-BTCFLOW).
- Most new data are new coins in years already seen, not new years.
