# FWD-MONTHEND: month-end rebalancing on new days, on paper only
Registered 24 December 2026, before the first decision (24 December, near the New York close). AP approved it that day as a separate paper experiment. There is no real account, key or order. No portfolio, frozen rule or other test is touched, and it is not part of MINT.

## Idea
Big funds keep fixed shares of stocks and bonds. At month end they sell what rose and buy what fell. Past result (Project 226, V2-MONTHEND): 0.53% a month after trading costs (error 0.18) in 275 months, 0.32% (0.21) from 2014. It is an estimate on used history.

## Rule (frozen; monthend.py and this file give the rules hash on every row)
- Decision day: the fifth-last New York session of the month. Compare SPY (US shares) and TLT (long US government bonds) since the last close of the month before, dividends included.
- Buy $10,000 of the one that did worse and sell $10,000 of the other. Hold for the last four sessions. Close at the last close of the month. Every month starts again with $10,000 a side.
- On time: recorded 60 to 10 minutes before the close with live prices, filled at that day's official close. If that run fails, the next session's run records the decision day's sign and fills at its own close; the month is marked late and counts. With no record by then the month is missed. Nothing is filled in afterwards.
- A closing the calendar does not know (such as a day of mourning) leaves the recorded days as they are; a fill or last day without a session makes the month missed.

## Money, shown three ways
1. Recorded: prices only, dividends included.
2. After trading costs: 0.03% a side for each fund, 0.12% a month.
3. After all identified costs: also a 0.5% a year borrowing fee on the fund sold and the T-bill interest given up on $10,000 (^IRX), for the days held. Tax is not included.

## Second part: foreign share indexes, as evidence only
Eleven indexes (AEX, AXJO, BFX, FCHI, FTSE, GDAXI, GSPTSE, HSI, N225, SSMI, STOXX50E), from January 2027. Side against what the index did relative to TLT up to four sessions before its month end, next four sessions, no costs: an index cannot be bought. Control: the same trade ending ten sessions earlier. It is worked out by the frozen program early in the next month.

## Judging (monthend.py verdict)
- Monthly score from January 2027: half the US result after trading costs divided by 2.95%, half the average of at least eight foreign indexes divided by 1.72%. December 2026 counts for the money only, because some foreign decision days came before this registration.
- Looks: December 2029 (one-sided t-test, p < .02) and December 2031 (p < .04). None between. A failed first look does not stop the test.
- PASS needs the p value and a US result above zero after all identified costs since December 2026. More than 10% of months missed: invalid.
- The money is shown every month. It never changes the rules and is not a verdict.
- Loss limit: stop when the US pair is 35% of $10,000 below its best point, after all costs. The worst past fall was 31.6%, the worst month -11.6% (February 2020).
- Honest odds (drawn again from past months): if the average since 2014 holds, 23% pass by the first look and 45% by the second; with the whole past average, 25% and 58%. With nothing there, 3%.
- A pass would make it a candidate to stand beside MINT. That is a separate decision by AP.
