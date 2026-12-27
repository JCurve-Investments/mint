# Refined MINT, GROWTH and CORE: specification for a possible paper challenger
Version of 25 December 2026. Paper only. Nothing here is running, and nothing may start before AP approves a frozen copy. Companies appear as roles; no venue is recommended. Replay: `proto.py` (no network, no keys, no orders). All past figures are simulated and end on 30 June 2025. E is the account's value. "Point" = 1% of E.

## A. Signals (unchanged MINT)
1. Prices: middle of three sources (section D). Volatility: on prices p, r = p(i)/p(i-1)-1; v = r² at the first return, then v = Lv + (1-L)r², L = 0.5^(1/20); one-day volatility = √v.
2. **Bitcoin half: four equal books**, deciding at 00, 06, 12, 18 UTC, each on its own daily series (last hourly close at that moment).
3. Signal: price above the price 30 days earlier. Wish = signal × min(.40 / (volatility × √365), 1).
4. Brake: index of the book = running product of 1 + size held × price move. Below .85 of its highest value, wish × .5. Then cap .85.
5. Trade only if the wish differs from the size held by more than .20, or the wish is 0 and something is held.
6. w = average size of the four books. Bitcoin wanted by the trend: X = .5·w·E.
7. **Gold half:** daily session closes, filled forward to calendar days. Signal: 50-day average above the 200-day average. Wish = signal × min(.12 / (volatility × √252), 1). Same brake, cap, band. Decided at one session, filled at the next close. Gold wanted = .5·size·E.
8. **200-day rule** (GROWTH, CORE): a Bitcoin book's wish × .5 while its price is below the average of its last 200 daily prices, before the cap; a change of this state trades at once.
9. *Option, off by default:* lock-out repair (a first purchase always trades, whatever the band). Past effect +.24 (.14) points, only +.03 (.14) after allowing for the larger holding: unproven. If AP wants it, it must be a separate third record.

## B. Where the money stands
| Role | Holds | Share of MINT | Fails: lost |
|---|---|---|---|
| Exchange 1 and 2 (different owners, different dollar tokens where possible) | half each of: the short or long contract, coins worth .16 E, dollars won and not yet moved | 17% together on average | 8 on average, 16 at the worst past moment with a 25% fall before the hedge is back |
| Coin keepers 1 and 2 (two US coin funds with different custodians, or two own wallets with separate keys) | the rest of the coins, about .2 E, half each | 22%, at most 29% | 11, at most 15 |
| Gold funds 1 and 2 (different custodians) | gold, half each | at most 45% | at most 23 |
| Broker | T-bills, funds | rest | assumed .1% a year |

## C. The account
1. **Pair:** coins S = .375 E, always. Contract Q = X - S (mostly a short). Coins are corrected when off by more than 3.75 points.
2. **Trend orders** go to the contract at the decision, half at each exchange. Daily reset at 00:00 UTC only when S + Q is off X by more than 2 points; gold likewise on sessions.
3. **Margin is coins, not cash:** coins worth .16 E stand at the exchanges as collateral. They are part of S, so nothing idles.
4. **Settle inside:** corrections of S are bought or sold at the exchange with the dollars standing there. New coins stay there.
5. **Daily check, once, at any fixed hour:** if dollars won or lost exceed 5 points, move them out (to T-bills) or refill; if the coins there are off .16 E by more than 30%, restore. No other move. About 16 moves a year over both exchanges.
6. **A refill may take a week** without a forced closing in the past. Collateral cut to 80% together with a 5% margin demand gave .1 closings since 2015 on average over check hours (0 with .1875 E: use that if the venue's terms are worse than 95% and 1%).
7. **Alarms that need a person or an automatic rule:** (a) short closed by the exchange: sell the coins standing there at once and reopen the short at the other exchange; (b) an exchange stops withdrawals: treat it as failed, short the uncovered coins at the other exchange, and add coins or dollars there the same day, because it then carries the whole short; (c) guard without a price for 24 hours.
8. **Idle money** earns 3-month T-bills less .25%.

**Costs charged** (share of the amount): contract .05%; slippage .03% + .02 × volatility on the net Bitcoin trade; coins .05% in a fund (.10% at an exchange, for own wallets), plus .02% when both legs trade; coin fund .25% a year (own wallet 0); gold .05% and .10% a year; dollars owed to an exchange cost T-bills + 5% - .25%; funding on the contract, 3% fixed and real, side by side. Not in the figures: $2 to $5 a move, taxes, a broker's minimum fee.

## D. Data guard (`../guard/priceguard.py`, 13 tests)
1. Three companies, at least two quoting real dollars. An answer counts only if its own time stamp is the slot asked for, it is positive, and it differs from the slot before.
2. Decide on the middle of the sources that lie within 2% of the middle. Alarm for any other.
3. Fewer than two good sources, or none that agree: **keep the holding, trade nothing**, try again next slot; after 4 slots a person must act.
4. A split vote where the majority jumped over 5% and the odd source moved less than half as far: hold, for at most 4 slots.
5. Never store volatility or index. At each run ask the sources again for the last 40 days, rebuild the history, then compute. Holdings really held are never rewritten.
6. Gold: future, fund and token compared by daily move, not by level.

## E. The three accounts
- **MINT** = A without the 200-day rule, B, C, D.
- **GROWTH** = .9 × (A with the 200-day rule, B, C, D) + .10 dollars for crash orders. **Three exchanges**, each a third of everything. The crash dollars stay separate from the coins that back the short. Crash orders: rules of research/grand3 at the reviewers' cautious level, the same income per dollar assumed at every venue.
- **CORE** = .60 fund trend (half Bitcoin, half gold) + .20 funding reserve + .10 insurance fund + .10 crash dollars. Fund trend: price at 15:00 New York decides, 16:00 fills, on sessions; signal, size, brake and 200-day rule as above; two coin funds and two gold funds; 2-point zone; idle Bitcoin money joins the reserve. Crash dollars at two exchanges. **Not repaired:** up to 25 points stand in one short fund. The insurance fund needs $250,000 (cheapest class), so below $2.5 million its tenth stays in T-bills.
- **Smallest accounts (my judgement):** MINT $25,000, GROWTH and CORE $50,000. At $10,000 the moves cost .3 to .8 points a year.

## F. Past figures this must reproduce
| January 2020 to 26 June 2025 | Recorded | Refined | `proto.py` |
|---|---|---|---|
| MINT, 3% funding: a year / worst fall | 25.2 / 11.2 | 26.7 / 11.0 | 26.7 / 11.0 |
| MINT, real funding | 26.7 / 11.0 | 28.3 / 10.8 | 28.3 / 10.8 |
| MINT since October 2015, 3% | 29.2 / 16.4 | 31.0 / 15.2 | 31.0 / 15.2 |
| GROWTH | 22.8 / 8.6 | 24.1 / 8.4 | 24.3 / 7.7 (gold future instead of the fund) |
| CORE | 16.2 / 5.7 | 16.8 / 5.6 | 16.8 / 5.6 |

**Honest expectation: about 15% a year for MINT, not 27** (planning level 14, plus about 1.2 of lower costs), with a typical worst fall near 18 in 5.5 years. The refinement does not reduce ordinary falls. It removes most of the loss from one failing company.

## G. Paper challenger, if AP approves
1. **Freeze** this file, the code and their hashes before the first decision. No filling in of missed slots.
2. **Two records from the same prices, minute by minute:** (R) the recorded rules with the record's costs, (N) this specification. FWD-V1 stays untouched and is read only for its own purposes. The holdings of R and N must be equal; any other difference is a fault.
3. **What is measured:** N - R, split into gold cost, resets, pair trades, interest, coin fund fee. Each charged cost is set beside a live quote.
4. **How long.** Against version 1 of FWD-V1 (which leaves out resets and the gold fund's fee) the past gap is .8 to .9 points. It exceeds twice its error after **14 to 47 weeks**, and does so with 80% certainty after **28 to 95 weeks**. Against twin R (gap 1.2 to 1.3): 7 to 21 and 14 to 42 weeks. **Only if both use the same gold price.** If N uses the gold fund's own closes and the other the future, daily noise is three times larger and it takes 2 to 10 years. So keep "fund against future" as its own line.
5. **What the test cannot show.** Costs in a paper record are charged, not paid; the gap mostly confirms arithmetic. It cannot show a company failure, a forced closing under real rules, or profit of the trend.
6. **Stop at once:** holdings of R and N differ; hash changed; any slot decided on a price the guard later repairs by over 2% without an alarm. **Stop and review:** measured costs over 1.5 times the charged ones after 30 trades; more than 5% of slots missing; more than one false hold a year; a paper forced closing; a role's terms change (Bitcoin not accepted as collateral, value under 80%, margin demand over 5%); fall of 15% (review) or 20% (stop), as in FWD-V1.
7. **Before any real money** (a separate decision): check on official pages whether AP's country and venues allow these roles, the collateral value of Bitcoin, margin steps, how a negative dollar balance is treated, and tax.
