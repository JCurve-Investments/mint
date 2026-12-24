# Reserves: what survives real accounts (24 December 2026)
Paper research, data to 30 June 2025. "Extra" is points a year above T-bills on the money in the reserve; the reserve is 40% of the account. Errors in brackets, 91-day blocks. Nine registered tests: none confirmed. All of this history had been looked at before, so "lead" is the ceiling.

## A. The regulated reserve
**With futures contracts it is a product for large accounts (no).** One micro contract is worth $10,700, so a 50/50 reserve needs a $54,000 account before one fits. Commission and spread are paid again at every monthly roll. A gain above .5 since 2022 needs about $1,000,000.

| Account | CME contracts | with .01 BTC contracts | spot fund + short-futures fund |
|---|---|---|---|
| $10,000 | none fits | +.1 (.3), since 2022 -.4 (.2) | +.2 (.3), since 2022 -.3 (.2) |
| $20,000 | none fits | +.4 (.3), -.1 (.2) | +.9 (.4), +.3 (.2) |
| $50,000 | none fits | +.7 (.4), -.1 (.2) | **+1.3 (.4), +.7 (.2)**; at double cost +.9, +.3 |
| $250,000 | +1.0 (.4), +.3 (.1) | +1.0 (.4), +.4 (.2) | +1.4 (.4), +.8 (.3) |

Contract columns let the old contract settle in cash; the registered two-sided roll is .2 to .3 lower.
**Remedy that works on past data (lead, found late):** half in a spot Bitcoin fund, half in a fund that is itself short CME futures (BITI, since June 2022). No contracts, no margin calls, interest is inside the fund. It gives **+.5 (.2) points a year on a whole $50,000 account since 2017, +.3 (.1) since 2022**. Before June 2022 the short fund is a model; it matches the real fund to .04 points a year, but with an error of 2. The table uses today's costs in all years. With the custody costs of the time the registered $10,000 test fails: -1.2 (.6). Smallest sensible account: about $50,000, at a stretch $20,000.
**Skill-free copy.** The contract rule moved to random dates: none of 200 did as well.
**Margin.** At 50/50 cash never fell below the exchange minimum, even in Feb 2021, Mar 2024 and Nov 2024; it was below the broker's level inside the day 7 times in 989 sessions. A 25% night leaves 60% of the short in cash from a fresh start, but only 11% from just above the cut line, where a forced sale follows. Contract holders should refill at 50%.
**Quarterly contracts** save two thirds of the rolls: +.7 (.5) at $50,000 since 2022 against -.1 (.2) monthly, but falls reach 4%, and Binance quarters stand in for CME's. Cannot tell. Adding ether or a cost-tied entry mark made small accounts worse.

## B. MINT without a crypto exchange (cannot tell, promising)
Bitcoin held as a spot fund, traded at 16:00 New York on share-market days, idle money in the fund reserve: **26.1% a year, fall 10.8%, Sharpe 1.48** against MINT's 24.8 / 12.6 / 1.44. Gain at equal risk +.6 (2.0). The 90% range reaches -2.8, so "not worse by more than 1 point" is not shown. Since 2022 it is 1.9 (2.2) worse. Weekend gaps cost about 2 points a year at 16:00, and the worst weekend held was -14.5%. The hour alone moves the return between 23.5 and 28.3%; four hours a day give a Sharpe of 1.62.
Removing the exchange saves .25, .5 or 1.0 points a year at a failure rate of .5, 1 or 2% (.15, .3, .6 in the 60% account). At 1% a year the chance of losing over a quarter in ten years falls from 9% to about 0 in the 60% account. Full version, 60% of this with the 200-day rule + 40% fund reserve: **16.1% a year, fall 5.7%**, against 16.1 / 5.3 with MINT on an exchange.

## C. Catastrophe bonds (lead)
SHRIX with payouts: +3.8 a year (1.2 by blocks; 2.1 if one allows for the big season not yet seen), fall 14%. **Without 2023-24 it is 2.5.** The interval fund SRRIX made +.3 a year in 2013-22, fell 31% and stayed under water over six years after 2017.
- Events, lowest value within 60 days, SHRIX / SRRIX: Irma -13 / -14%, Ian -13 / -12%, Milton -7 / -7%. Index: 2011 +3.6%, 2017 about 0, 2022 -2.2%, and -16% in a day before Irma. No 2005 figure was found.
- SHRIX shows no smoothing. Pioneer's interval fund does; its Sharpe drops from .81 to .62. Interval funds buy back only 5 to 10% of shares a quarter.
- Forward: +3.4 a year (2.4 to 4.4), swing 7.5, 1-in-50 season about -19% (-13 to -25% in two other loss models; far worse, near -55%, if the fund holds much riskier bonds), 91% of seasons above T-bills. At 10% of the account +.3 points and -1.9% in that season; at 20% +.7 and -3.8%. Link with MINT .02.

## D. Four other incomes (none passes)
Last block, extra on the sleeve: municipal closed-end funds in tax season +.5 (1.5), after +7.2 (2.4) before 2016, now mostly plain bond market risk; VIX months +.3 (1.4); oil and gas months +1.2 (1.6); convertible and arbitrage funds +3.2 (1.7), Holm p .12. The last falls to 1.4 (1.1) without its share-market link.

## E. Why did income fall?
Perpetual funding fell 4.6 points a year (1.1) beyond Bitcoin's own moves. **The CME basis shows no such trend: +.03 a year (.55).** Bitcoin's 90-day rise explains most of it. Hedged-dollar coins and funds' short positions grew together with time and can't be told apart. So the forward figure for the fund reserve is the one since 2022: about +.7 on the sleeve, +.3 on the account. No free fund-inflow data were found.

## Faults made and mended
False coin orders in the "today's scale" view; share-market holidays counted twice in the short fund; drift between resets first counted as income (+.4). EGRIX is not a catastrophe fund. First versions are named in PLAN.md amendments.
## Untested
Real CME margin and spreads by day, real CME quarter prices, nano-contract prices and fees (assumed $.60), tax, whether the owner's country allows these US funds, fund-custodian failure, live fills at the close. CME, SEC, Stone Ridge and Artemis sites were blocked; margins and index years come from search summaries. The 2025 bond spread used in C (5.5 points above expected loss) comes from an undated 2025 article, so it may be a little later than June.
