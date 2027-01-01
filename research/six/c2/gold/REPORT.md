# Gold by the minute
1 January 2027. Development years March 2009 to 2016 only. **2017 and later was not opened**, because no form earned it. Figures in bp a trade (.01%), error in brackets.

**Verdict: none of 12 planned forms passed, and a second design on 28 other markets failed clearly. Minutes do not improve MINT's gold half. One lead appeared in a side table: gold keeps going after Fed decisions. It is a finding made after looking, not a result.**

## The 12 forms
| Form | Gold, before cost 2 | Silver, before cost 4 |
|---|---|---|
| N1 follow the first 5 minutes of jobs, CPI, Fed | +2.4 (4.2) | +.2 (6.2) |
| N2 hold over a news day, less other days | +4.9 (7.8) | +14.8 (12.8) |
| S1 follow London's break of the Asia range | +3.1 (2.1) | +1.6 (3.8) |
| S2 trade against a failed break | -3.2 (2.4) | -1.9 (4.0) |
| S3 20-day break, judged after two hours | +15.7 (8.1) | +9.1 (13.1) |
| S4 London's direction into New York | +1.1 (1.8) | -2.3 (3.4) |
| J1 follow jumps in busy hours | +1.2 (1.3) | +3.1 (2.4) |
| J2 against jumps in thin hours | -2.1 (4.0) | -5.6 (7.8) |
| L1 against the last hour when minute ranges are wide | +.2 (.3) | +1.3 (.9) |
| D1 follow smooth days | -1.3 (3.4) | +5.8 (6.4) |
| D2 busy hours against quiet hours | +2.0 (3.5) | +2.0 (6.4) |
| D3 minute swing for the engine's size, a day at equal swing, after cost | -.10 (.14) | +.01 (.16) |

The mark was 2 errors before costs, above zero after them, and silver of the same sign. Best: S3 with 1.9 errors, before correcting for 12. D3 equals -.25 (.35) points a year.

## Why, down to the root
1. **Inside the day the link is almost nil.** Neighbouring 5-minute moves have a link of -.016, hours +.005, days -.01. To pay 2 bp a bet needs a link of .50 over 5 minutes, .14 over an hour, .07 over four hours, .03 over a day. Cheaper trading alone does not repair it.
2. **Bets of a day or more beat the cost, but one market gives too few.** S3 has 55 breaks a year and an error of 8 bp.

## Second design: many markets
The same two-hour judgement, unchanged, on 28 other markets (11,619 breaks), in units of each market's day swing:

| | Gain |
|---|---|
| Next day | -.008 (.019), after costs -.041 |
| Five days | +.015 (.033), after costs -.019 |
| Breaks that held less breaks that failed, next day | -.019 (.037) |
| Same difference in gold alone | +.43 (.18) |

Gold's figure was very likely luck. Two hours after a break the market does not know if it is genuine.

## MINT's gold half
- **Problem 4 (false rises): no help.** The pooled test above is the answer with power. The engine itself gave only six rise signals here, five of them losing; smoothness at the start was 1.09 for the winner and .84 to 1.24 for the losers.
- **Hour of trading:** 11 signals in 7 years. Waiting until 20:00 would have been 8 (4.5) bp cheaper a signal, at most .1 point a year. Not worth a change.

## The lead: after the Fed
Following gold's first 5 minutes after a scheduled Fed decision, from minute 6 to 90:

| Market | bp before costs, 63 meetings |
|---|---|
| Gold | +27.3 (9.3) |
| Silver | +27.0 (12.7) |
| Gold in Australian dollars (49) | +4.7 (6.4) |
| Dollar/yen, dollar/franc, euro | +11.1 (3.8), +13.2 (4.3), +10.8 (4.4) |
| S&P 500 (49) | +9.3 (9.7) |
| Gold, same clock, other days | -.7 (.5) |

Reason: the statement takes time to read and the press conference follows. Most of it looks like a move of the dollar, not of gold. Jobs (-6.5 (7.5)) and CPI (-5.8 (3.7)) went the other way, so the planned pool showed nothing.

**Against it:** it was picked from about 50 side figures; corrected for those, luck alone is up to one in five. One day, March 2009, gave 351 bp. Without the best three days it is +17.7 (7.5), and the middle day gives 12.6. Judging after 1 minute gives +3 (13), after 10 minutes +11 (9). All these markets share the same 63 days, so they are not separate proof. The spread just after the decision is unknown; minute ranges are still 15 bp at minute 5.

**Size if true:** 8 trades at 25 bp would be about 2 points a year on a full position, with a swing of about 2.1. Half of that is a fairer guess.

## Status
Problem 1 and problem 4: unchanged by this work, no step counted.

## What would reopen it
- **Fed lead:** one look at 65 meetings, 2017 to March 2025, exactly as in PROPOSAL.md. Expected error about 9 bp, so a true effect of half the size would usually fail. My plan forbids me to open it; the coordinator may decide.
- **Sessions, jumps, thin markets:** real bid, ask and volume from the futures market. Minute ranges cannot show who trades.
- **Breaks:** only a new kind of information, not another waiting time.

## Limits
Quotes of one provider, no spread, no volume. Gold minutes of 2017 to 2024 were used once before for two other forms. London's clock is off by an hour in a few weeks a year. A second calculation without the shared grid gave the same N1 (+2.4 (4.0)), Fed (+27.3 (9.3)) and S4 (+1.1 (1.9)). A planted gain of 20 bp was seen by S1, S3 and J1. Files: PLAN.md, LEDGER.csv (every figure), lib.py, panel.py, shown.py, fed.py, check.py.
