# Team slow: 23 ideas (gold rules, on-chain, macro, positions), 24 December 2026
Paper only, data to June 2025. "Reward for risk" is yearly gain divided by yearly swing; "points" are points a year for MINT at equal risk; errors in brackets.

**Status: 0 supported, 5 rejected, 4 awaiting, 14 exhausted.** Eight planned tests on unused data were opened once. None passed; the smallest p is .15.

| Status | Ideas |
|---|---|
| Rejected | GOLD-CALM, GOLD-REV, GBTC-MOOD, FG-DISP, REV2-FEAT |
| Awaiting | LIQUIDITY-BTC, HASH, ADDRESSES, SHARES-BTC |
| Exhausted | GOLD-MACRO, TM-GOLDFAC, GOLD-G7, GOLD-MOM12, GOLD-DIPS, GOLD-COT, MONTH-TURN, BRK2-STABLE, FG-GOLDPREM, BTC-STOCKS, TRENDFUND-GOLD, MARKETS1-COMPANY, VIEWS-BTC, GOLD-LEARN |

## New tests
| Test | Result after costs | Reading |
|---|---|---|
| Gold 1973 to 2000 (macro / filters / six signals) | +.06 (.21) / -.02 (.18) / +.22 (.21) | The missing years show nothing sure. The plus of the six signals comes from trend, which MINT has |
| Gold 1973 to 2000, 12-month rule less average rule | -.05 (.07) | Same trade |
| Other central banks' money on Bitcoin and Ether, and US money on Bitcoin 2011 to 2014 | -.08 (.43) | Foreign money goes the wrong way; the US clue holds |
| Crypto shares never used, clocks repaired | +.10 (.37) | Speed was not the problem |
| Trend funds' trades, 1980 to 1998 | -.79 (.26) | Fails clearly |
| Crowded speculators, 1986 to 1999 | -.33 (.29) | Fails again |

## What surprised me
- **Narrow money (M1) and shares.** In 10 of 11 countries, faster M1 growth was followed by better share returns: +.43 (.13) for all together since the 1960s, in every period, also without share growth. This was planned as supporting evidence only. It uses revised figures, and first-published ones do not go back far enough for free. It is a lead for a new idea, not proof for Bitcoin.
- **TRENDFUND-GOLD costs are about .01% a side, not .04%.** At that price the twelve large futures earn +.45 (.21) since 1999. The unused years before say the opposite, so cost was never the real question.

## Faults found in earlier work
1. BTC-STOCKS compared shares at 4 pm New York with Bitcoin at midnight UTC.
2. Pooling assumed the same spread between markets (.15) for every idea. Measured, it runs from 0 to .53. This helped to close GOLD-CALM and made ADDRESSES and BRK2-STABLE less sure.
3. status.settle shrinks the whole error with time, although the spread between markets stays. Other teams' "awaiting" verdicts may be too hopeful.

## Failures and weak points
- **Data rule broken once.** My first request for the monthly gold file took the whole file, including rows after 30 June 2025, and saved it for a moment. I looked at no such row, deleted both copies and fetched again with a cut at February 2003.
- I changed the rejection rule after seeing the first pooled table. Every change made rejection harder (PLAN.md, amendment 2); three gold ideas moved from rejected to exhausted.
- **Least sure:** GBTC-MOOD (upper end .099 against .10), FG-DISP and GOLD-CALM (open under the old assumed spread), ADDRESSES (chance to settle exactly .30), TRENDFUND-GOLD (old years may be an unfair test), LIQUIDITY-BTC (awaiting only if M1 counts; without it the chance to settle is 18%).
- Gold before 2000 exists only as monthly averages. In a made-up check this method finds a true .5 in 70% of cases and cries wolf in 4%. Smaller gains would be missed.
- The mark, franc and lira were no longer available; the Danish krone stands in. No new test for 15 ideas, with reasons in each file. Foreign position reports, silver before 2000 and hourly page views were not tried.
