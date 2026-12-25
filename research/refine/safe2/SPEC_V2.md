# Refined MINT, version 2 of the safe form: specification
25 December 2026. Replaces `safe/out/REFINED_SPEC.md` for MINT (that file stays as the record). Paper only; nothing is running and nothing may start before AP approves a frozen copy. Simulated figures, prices to 30 June 2025. Companies are roles; none is recommended. Replay: `code/ledger2.py` (`V2`). E = value of the whole account. A point = 1% of E. All hours UTC. Not in version 1 and new: sections C, D, E, F, G.

## A. What to hold (MINT's signals, unchanged)
1. **Prices** come from the guard (F). Volatility on prices p: r = p(i)/p(i-1) - 1; v starts as the first r², then v = L·v + (1-L)·r², L = 0.5^(1/20); daily volatility = √v.
2. **Bitcoin half: four equal books**, deciding at 00, 06, 12 and 18, each only on its own daily series (last hourly close at its hour). Signal: price above the price 30 days earlier. Wish = signal × min(.40 / (volatility × √365), 1).
3. **Brake:** index of a book = running product of 1 + size held × price move. While it is under .85 of its highest value, wish × .5. Then cap at .85.
4. A book trades only if the wish differs from the size held by more than .20, or the wish is 0 and something is held. w = average of the four sizes. **Bitcoin wanted: X = .5·w·E.**
5. **Gold half:** session closes, filled forward to calendar days. Signal: 50-day average above 200-day average. Wish = signal × min(.12 / (volatility × √252), 1), volatility on sessions; same brake, cap, band. Decided at one session's close, filled at the next. **Gold wanted = .5·size·E.**

## B. Where it stands
| Role | Holds | Rule |
|---|---|---|
| Exchanges 1 and 2 | half each of the contract, of C = coins worth .24 E, and of the dollars won or owed | different owners |
| Keepers 1 and 2 | the other coins, .135 E, half each, as two US coin funds | different custodians; no keeper, custodian, owner or affiliate may be an exchange in use |
| Gold funds 1 and 2 | gold, half each | different custodians, .10% a year or less |
| Broker | all funds, T-bills | holds 77% of the account on average |

Coins S (exchanges + keepers) = .375 E, always. Contract Q = X - S, half at each exchange (mostly a short).

## C. Money rules. All amounts count over both exchanges together
1. **Start:** first bring the coins to the exchanges, then open the short.
2. **Order of work at 00:00:** gold of the finished session; correction of coins; Bitcoin orders. At 06, 12, 18: Bitcoin orders only. The daily check comes at one fixed hour; choose one while New York is open, so that fund shares can be sold (any hour gave the same result).
3. **Trend orders:** when w changes, trade the contract until S + Q = X. Otherwise at 00:00 only, if S + Q is off X by more than 2 points. Gold: when its size changes, or on sessions when off by more than 2 points.
4. **Correction of coins, 00:00 only, when S is off .375 E by more than 3.75 points,** back to .375 E. *Too many:* sell at the exchanges; the dollars stay there. *Too few:* buy at the exchanges with the dollars standing there; **what these do not cover is bought in the coin funds with T-bill money, never on credit** (at the next session; the contract is moved in the same moment). Move the contract by the same amount the other way, so that S + Q does not change. A correction never triggers a refill.
5. **Daily check.** Order a move if (a) coins at the exchanges are under .168 E or over .312 E, or (b) dollars there are over +5 or under -5 points. One open order at a time. Sizes are set on arrival; each part is done only if it is then still out of range.
   - *Dollars:* back to 0, out to T-bills or in from T-bills.
   - *Refill of coins to .24 E:* send T-bill dollars; when they arrive buy coins and **in the same minute** sell fund shares of equal worth. Nothing is bare on the way. *Too many coins:* the reverse.
   - Planned time 24 hours, tested to 72. Later than 72: alarm. Moves: 11 a year since 2015, 8 since 2020.
6. **Venues that lend** (dollars may be negative against interest): dollars there aim at 0, as above. Where the limit is a fixed sum, check it against 2.5 points of the account per exchange ($5,000 is reached at $200,000).
7. **Venues that sell coins as soon as dollars run out:** aim at +5 points of dollars; move them when under 0 or over 10. Under harsh terms this cuts the yearly cost from .45 to .21 (since 2015: .73 to .30) and raises the worst loss at one exchange to 24.5.
8. **Refuse a venue** that values Bitcoin under 80% or demands more than 5%.
9. Idle money earns 3-month T-bills less .25%.

## D. When something breaks
1. **An exchange stops or delays withdrawals, or a withdrawal is over 72 hours late: treat it as failed.** Within the hour (at most 24): on the other exchange trade the contract until (coins that remain) + (contract there) = X. The same day send T-bill dollars there and bring its coins to .24 E. Close contracts at the failed exchange if it still trades. Claims count as 0. No second exchange within 30 days: pair off (E).
2. **The short is closed by an exchange:** sell the coins standing there at once or reopen the short at the other exchange, whichever is first possible.
3. **Coins at a keeper frozen:** change nothing, they are still owned and still count in S. If declared lost, they leave S and rule C4 buys new ones at the other keeper.
4. **Two sources of trouble at once, a price stop over 24 hours, a move over 72 hours late:** a person decides; no new orders until then.

## E. Low funding (off by default)
*Option, to be fixed before the start and then not touched:* each day add (funding - T-bill rate - .7) / 365, in % a year. When the sum is .5 below its best since the last switch: **pair off.** When it is .5 above its lowest since then: pair on. Pair off = sell all coins, S = 0, hold X entirely in contracts, and let .24 E of **dollars** stand at the exchanges instead of coins (check as C5b around .24). Cost on real funding since 2020: .26 (.13) a year. Saving over a planted year (plus 90 days): .2 at 0%, 2.0 at -5%, 4.6 at -12%. It is insurance; the past did not repay it.

## F. Data guard (`guard/priceguard2.py`)
1. Three companies, at least two quoting real dollars; every answer carries its own time stamp (`stamped=True`, at most 10 minutes from the slot). Decide on the middle of those within 2%.
2. Two sources that jumped over 5% together against a third are never believed by waiting. Only the third or a person (`confirm`) ends the stop. With the third silent they are believed after 4 slots; if it returns and contradicts, the guard stops again.
3. `ok = False`: keep the holding, no order. At each run repair the last 40 slots and compute from `series()`. Save memory with `dumps()`.
4. Beside running paper tests use only the **passive** mode (`guard/watch.py`): own process, own quotes, own files. Not yet as a gate on trades.
5. Known holes: three sources wrong alike; two that creep under 5%; a slow drift (.1% a slot).

## G. Costs charged
Contract .05%. Slippage .03% + .02 × volatility on the net Bitcoin trade. Coins .10% at an exchange, .05% in a fund (.15% for a refill), .02% more when both legs trade. Coin funds .25% a year. Gold .05% and .10% a year. Dollars owed: T-bills + 5%. Funding 3% fixed, and real. Not charged: money per move, taxes, broker minimum, a program.

## H. Figures a replay must give (check at 00:00, money after 24 hours)
| Growth a year / worst fall | Since Jan 2020, future | Gold-fund closes | Since Oct 2015, future | Gold-fund closes |
|---|---|---|---|---|
| 3% funding, version 2 | 26.7 / 11.0 | **26.6 / 11.9** | 31.1 / 15.1 | 31.0 / 15.3 |
| record | 25.1 / 11.1 | 25.0 / 12.6 | 29.3 / 16.3 | 29.1 / 16.4 |
| Real funding, version 2 | 28.3 / 10.8 | 28.1 / 11.7 | 32.0 / 15.1 | 31.8 / 15.3 |
| record | 26.6 / 10.9 | 26.5 / 11.8 | 30.2 / 16.3 | 30.0 / 16.4 |

**Plan on about 14.4% a year (7 to 22), not on these.** Typical worst fall near 18 to 19 in 5.5 years: unchanged by this form.
**Largest loss from one company:** exchange 22.6 (15 on average; my second ledger says 24.4: plan on 25), gold fund 22.3, keeper 14.6. Shared causes: both exchanges 45, both keepers 29, an exchange that also guards both coin funds 40. That is why B's rules on owners matter.

## I. Smallest account
| | Orders on | Moves | Fixed money | Smallest at .5 points a year |
|---|---|---|---|---|
| Program | 91 days a year, 345 tickets | 8 | $5 a move + $20 a month | **$56,000** (.28 at $100,000) |
| By hand, all orders once a day | about 90 days | 8 | $15 a move | **$24,000** in money; about 40 hours a year (15 minutes an order day, 3 a check: my guess) and nobody awake at night |

By hand is a different test: one execution a day changed the result by -.5 to +.7 (.8), which says nothing. I advise a program, from $60,000.

## J. What AP must confirm before any paper copy is called realistic. None is known
1. May AP's country and account type hold perpetual contracts at two unrelated exchanges **with Bitcoin as collateral**? If not, this form does not exist.
2. Value given to Bitcoin (95% assumed) and its steps; the demand (1%); is the short's profit usable at once?
3. Dollars below zero: lent (rate, limit in dollars) or coins sold (trigger, fee)?
4. Who owns and guards each exchange, coin fund and gold fund? Any name twice?
5. Time and fee of a wire to and from each exchange, weekends included; daily limits.
6. Coin fee at AP's level (over .40% the gain shrinks quickly: see review A).
7. May T-bill money be drawn the same day? Does the broker charge a minimum?
8. Smallest contract and coin order against 1.3 points per exchange.
9. Is each exchange's price for closing (mark price) close to the traded one in a storm? Tests used traded highs.
10. Today's funding against T-bills, and whether AP wants option E.
11. Tax on each leg: taxing every win without relief ruins a hedged pair.
12. Who acts within 24 hours when AP is away?

## K. Repairs after Round IV (25 December 2026). They replace the lines named
Round IV rebuilt sections A to H without the code (`research/round4/v2` on its branch): every figure of H within .13 points, no forced closing on past prices. The tables in H stay as they were, for the rules above. The repairs were chosen after looking at past prices.
1. **C4, too many coins:** the exchanges sell only what stands there above .24 E; the rest is sold from the coin funds, dollars to T-bills. Only if the funds are empty do the exchanges sell more.
2. **C4 with D1:** after an exchange has failed, coins are bought again only after the refill has arrived.
3. **C5a:** refill under .20 E instead of .168 E.
   1 to 3 together cost nothing (+.03 (.01) a year in Round IV's ledger, +.00 to +.02 (.01) in ours) and move the first one-hour jump that closes the short from 50 to 75%, and from 20 to 45% on the day after one exchange failed (Round IV).
4. **C6, venues that lend:** check the limit against **10** points of the account per exchange, not 2.5. Past debt reached 4.8, with the repairs 5.4; a sudden rise of 20% can need 9.4. Otherwise use C7.
5. **E, low funding:** with all contracts on dollars, a fall of 56% closes them, of 27% if one exchange carries everything. The option stays off.
6. **H, largest loss from one company:** the 25 covers an exchange, a keeper or a gold fund. It **leaves out the broker**, which holds 76% on average and 87% at worst by the old rules, 75% and 84% with the repairs. Fund shares and T-bills there are assumed to stay the client's property; if a tenth were missing after insurance, the loss would be about 8 points on average.
7. **A closing at the top of a spike that reverses within the hour** costs 24 points at +60% and 31 at +80% by the old rules. With the repairs it takes a larger spike, and that costs 37 to 54.
8. **Not said before:** the figures in H end on 26 June 2025, and the gold signal uses the fund's raw price.
9. **Planned return and planned fall in H come from different lengths:** the 14.4% rests on ten-year histories, the fall of 18 to 19 on 5.5 years.
