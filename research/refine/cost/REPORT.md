# COST: the same bets, cheaper (25 December 2026)
Simulated, never traded; data to 30 June 2025. "Points" are extra return a year on the whole account against MINT as recorded, 91-day block errors in brackets. MINT's holdings are unchanged everywhere. My ledger gives back the bench within .05 points a year (25.16% against 25.13%).

**Answer.** About **1.2 points a year** can be saved at Binance-type fees, **1.0** at Kraken's .40% coin fee and about .7 at .80%. It holds at 3% funding and at real funding, since 2020 and since 2022. The past 25.2% becomes 26.8% (fall 11.2% to 11.0%), of which about .1 is price luck. Beside the planning figure of 14% this means about 15%, not 27%. It doesn't move MINT toward a 1% fall.

| Part (steps added in order, 3% funding) | Since 2020 | Since 2022 | Kind | Depends on |
|---|---|---|---|---|
| Gold in a .10% fund at real spreads instead of .34% a side and .40% a year | +.52 (.08) | +.42 (.05) | arithmetic | a broker with US funds; an Indian fund gives +.23, token gold at .40% gives nothing |
| Reset only when a holding is off by more than 2% of the account | +.09 sure cost, +.13 price luck | +.08, -.02 | paired choice | nothing |
| The pair's own trades charged as they are, instead of 1% a year | +.29 (.06) | +.30 (.08) | arithmetic | coin fee: .35 at .10%, .08 at .40%, -.28 at .80% (alone) |
| Coins serve as collateral, so the pair's idle quarter earns T-bills | +.25 (.05) | +.39 (.04) | arithmetic | a venue that takes Bitcoin as collateral; T-bill rate |
| **Together ("best")** | **+1.28 (.16)** | **+1.16 (.12)** | | real funding: +1.32 (.17), +1.17 (.12) |

The first three lines are mostly the record being stricter than reality. Only the reset zone and the collateral change what one does. "Best" was chosen after the first table of part 1; the combination planned beforehand gave +1.12 (.20) and +1.40 (.18) at 3% funding, but +.87 (.22) and +.60 (.25) at real funding.

**1. What the Bitcoin half's money should earn** (Binance fees; "exchange" is the average share of the account that an exchange failure would take)
| Design | 3%: 2020 / 2022 | Real funding: 2020 / 2022 | Exchange |
|---|---|---|---|
| Pair always on, own trades charged | +.35 / +.38 | +.43 / +.42 | 51% |
| Same, coins as collateral | +.59 / +.76 | +.68 / +.80 | 41% |
| Same, coins in own custody, cash margin only | +.35 / +.38 | +.43 / +.42 | 12% |
| Coins for the trend, T-bills behind | +.19 / +.55 | -1.00 / +.28 | 18% |
| Contracts for the trend, T-bills behind | +.44 / +1.02 | **-3.49 / -.67** | 6% |
| Pair by the frozen 10% rule, else coins | as coins | +.30 / +.23 | 34% |
| Pair by the frozen 10% rule, else contracts | as contracts | +.17 / +.14 | 29% |
- **The trend buys when funding is dear.** Since 2022 funding averaged 11.0% while MINT was in and 4.4% while it was out (7.5% overall). The flat 3% hides this, so contracts plus T-bills look best at 3% and worst in reality. The CME future was no cheaper: -2.0 (.7) and -.3 (.3) against the record at real funding.
- **Rule of thumb:** the pair beats T-bills whenever average funding is above the T-bill rate plus about .7 of a point (break-even 4.8% with T-bills at 4%, 3.2% at 2.6%, Binance fees). The switch can't be told apart from an always-on pair; at best it earned .05 more (Deribit fees).
- **Coins or contracts for the trend:** coins win when the trend pays more than about 4 to 5% funding at a .10% coin fee, 8 to 9% at .18% and 19 to 20% at .40% (`breakeven.py`). At Kraken's fees never use coins (-2.4 points).
- **Exchange failure.** Each 1% yearly chance of total loss costs .50 points a year as recorded, .41 with coins as collateral, .13 with coins in own custody and .06 with contracts. Own custody overtakes the collateral version (+.25 to +.39) at a chance of about .9 to 1.4% a year.
- **Margin.** From one resize to the next the short's price once rose 30.8%, against 33% of cash behind it (worst single day +24%, two days +42%). With cash margin, topping up must happen within the day or the margin must be larger. Coins as collateral remove most of this danger.

**2. Resets, band, netting.** Theory gives a best zone of 2.0% of the account for Bitcoin and 1.4 to 2.6% for gold. At 2% the cost falls by .21 (.02) at recorded gold cost, .10 (.01) at real gold cost; the risk taken is worth under .01. Zones of 1 to 5%, weekly and monthly save .16 to .25. Their larger totals (up to +.84) are price luck: on 200 made-up histories the total equals the cost saved (.143 against .141).
The .20 band is wider than theory's .05, but every other band differs by less than .3 points in cost and none can be told apart (.05: +.21 (.53); .10: +.71 (.48); .25: -.68 (.53)). Leave it. The four books never trade against each other at the same moment. Netting them over 24 hours removes 12% of trading, at most .13 points, and delays the trend: not worth it. Trend orders already come out of the pair's short, so there is nothing left to net there.

**3. Gold.** Public pages: GLD .40%, IAU .25%, SGOL .17%, GLDM .10% a year; spreads under .02%. The record is over-cautious about seven times per trade and right to charge GLD's fee. Range: +.37 (.15% a side) to +.57 (.02%). Futures with T-bills gain only .04 more, and one ounce is already too big for a small account. Traded on GLD's own closes the gain since 2020 is +.32 (.19): a fund follows the future within noise (-.20 (.19)).
**Account size.** With a broker minimum of $.35 to $1 an order, all gold orders under daily resets cost .39 to .52 a year at $10,000, .15 to .29 at $50,000 and .06 to .10 at $250,000. With the 2% zone it is .05 to .10, .03 to .04 and about .03. So at $10,000 the recorded gold charge is fair unless the zone is used, and the saving of about 1.2 holds at all three sizes with it. Half of the daily Bitcoin resets there (about $43) are below one common contract of .001 coin.

**4. Order timing: cannot tell, and small.** Over MINT's 697 orders since 2020, slices cost +.04 (.06), +.10 (.11) and +.16 (.16) points a year more over 15, 30 and 60 minutes (Holm p 1.0). Waiting one minute costs -.01 (.04), an hour +.31 (.25). Slicing raises the spread of outcomes around the decision price (.21 to .43% an order against .12% for one minute's delay). Trade at once. Bitcoin's spread is too small to measure from minutes; 00, 12 and 18 UTC are busier than average (rank 18, 16, 20 of 24), 06 is thin but calm. A Fed minute moves 1.0% against a normal .10%, inflation 1.0% against .13%; only 2 of MINT's orders fell on a Fed minute (.1% of trading), so moving them changes nothing.

**5. Whole account** (3% / real funding, since 2020)
| | Growth | Worst fall | Gain at double costs | Exchange, average / most |
|---|---|---|---|---|
| Recorded | 25.2 / 26.7 | 11.2 / 11.0 | | 50 / 50% |
| Best | 26.8 / 28.3 | 11.0 / 10.8 | +1.7 / +1.7 | 41 / 44% |
| Best, coins in own custody | 26.4 / 28.1 | 11.1 / 10.9 | +1.4 / +1.5 | 12 / 12% |
| Gold fund and zone only | 26.1 / 27.5 | 11.2 / 11.0 | +1.3 / +1.3 | 50 / 50% |
| Contracts + T-bills, no pair | 26.5 / 23.2 | 10.9 / 11.2 | +1.7 / -2.2 | 6 / 15% |
| US broker coins + T-bills | 25.5 / 25.5 | 11.1 / 11.1 | -.2 / -1.4 | 18 / 45% (at the broker) |

A MINT enlarged to the same volatility reaches 25.3 / 26.8. Every year since 2020 is better with "best" (+.5 to +2.3). Orders six hours late leave the gain at +1.3.

| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | T-bills behind contracts beat the pair | five designs, both fundings | +.44 at 3%, -3.49 at real funding | trend pays 11 to 19% funding | coins for the trend, pair when funding is high | -3.49 becomes +.30, still below the plain pair |
| 2 | the switch beats the plain pair | cost by cost | .13 to .28 lower | the 10% entry skips funding between T-bills and 10%; coin fees on 15x turnover; the pair's cash idles | leave the pair on, free its cash with coins as collateral | +.43 becomes +.68, positive in all 32 cells of funding 0 to 13.5% and T-bills 0 to 5% |
| 3 | wider reset zones earn more | zones, calendar, random walks | up to +.84 | price luck, not saving | count cost only | .10 at real gold cost |

**Limits.** Fees come from search extracts, not opened fee pages, and Kraken's coin fee is disputed (.40 or .80%). Whether AP's country and venue accept Bitcoin as collateral, and at what discount, is unknown; settling losses in dollars may need transfers or cost borrowing. Funding is Binance's. The CME gap uses the front contract at one daily time. Tax isn't included. Inflation and jobs dates include a few revision days. No live fills. One author, no independent rebuild yet.
Code: `costlib.py` (`cheaper(M, wb, wg, variant)`), `p1.py` to `p5.py`, numbers in `out/`.
