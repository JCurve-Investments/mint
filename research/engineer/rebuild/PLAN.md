# PLAN of the accounting rebuild, written 26 December 2026 before the first number
Kind of work: verification of finished rules. Paper only; data cut at 30 June 2025 on load and asserted. The published targets were known to me from the task and the reports. Not opened before my numbers were hashed: any code of round4/final, plan, v2, fulltrend, final_audit or refine/*/code (nor refine/bench, refine/forward/refined.py).
**Question.** Do the written rules give the published past figures of the six candidates, does every dollar add up, what does the corrected brake really do, and are the catastrophe rows right?
**Pass mark.** Every gap in return and in both falls at most .2 points; larger ones are traced to one cause each, one change at a time. Money: |sum of places - (start + all income and cost lines)| under 1e-9 of the account at every hour. Catastrophe rows: mean within 1, worst within 3 points (start days differ).

## Readings fixed now, where the words leave room
1. Bitcoin: Coinbase hourly to 17 August 2017, then Binance (final_audit/REPORT names this). Missing hours keep the last close. A low under half the hour's close is a false print.
2. Ledger starts 1 October 2015 in T-bills, books warm from July 2015; window = closes 1 Jan 2020 00:00 to 27 June 2025 00:00 (2,004 days), growth on 365.25 days.
3. Gold: GLD closes, dated 00:00 UTC after the session. Fee of .40% put back into the price; each form then pays its own (.10%; candidate 1: .40%). Signal, volatility and brake from the raw close. 50/200 averages over calendar days, filled forward. Decided at close k, filled at close k+1.
4. T-bill rate: last DTB3 dated before the day, less .25%, never under zero; simple, /365. Money on a move stays in T-bills until it arrives.
5. Funding 3% on the contract's value, hourly; profit of the contract settled hourly at the exchange. Dollars standing at an exchange earn nothing; dollars owed cost T-bill rate + 5%.
6. Hour order at 00:00: price, income, gold, arrivals of moves, correction of coins (R1), crash dollars, Bitcoin orders, daily check (sized on arrival 24 hours later, R3 floor .20).
7. Trend orders cost .05% + .03% + .02 x that book's daily volatility. Corrections: coin fee + .05% contract + .02%. Refills .15% of the coins moved.
8. 200-day rule: half while the price is under the mean of the last 200 daily prices including today's; a change of that state trades at once if the signal is up.
9. EVENT: entry, exit and any change of the brake or 200-day state trade at once, Bitcoin and gold books alike.
10. Crash dollars: target .10 E, limited by T-bills + crash dollars - .01 E - planned gold purchase; changed only when more than .01 E off; 24 hours to arrive, at once when called back. Income of day d = dollars held x series / .10, booked at 00:00 of d+1, at the crash exchange. The series already holds the interest forgone, so the dollars earn none.
11. GROWTH: every number of the trend form x .9, plus .10 crash dollars.
12. CORE: 16:00 New York each calendar day. Bitcoin decided on the 15:00 price, filled at 16:00, sessions only, own zone 2 points of E x .60; cost .05 + .03% + .02 x volatility, fund fee .25%. Gold .05% and .10%. Reserve .20 and crash .10 set back every day, reserve return as recorded; rest T-bills.
13. Candidate 1 (record): coins .375 E, contract the rest, .125 E idle dollars without interest, funding 3%, 1% a year on the Bitcoin half, Bitcoin trades .05 + .03% + .02 x vol, gold .32% + .02 x vol and .40% a year, T-bills on idle gold money, all sizes and halves reset every day.
14. Fall inside the day: for each hour, Bitcoin at its low, that day's GLD low against its close, crash book's recorded worst mark x dollars / .10 on the 37 marked days, all in one hour, against the highest hourly value so far.
## Catastrophes
50 start days evenly spread 15 January 2020 to 28 June 2024, 00:00 UTC, and beside it every day. World changed in the first hour: all later Bitcoin prices x .5; gold x .85 from that day's close; crash dollars all filled and half lost; exchange 1 fails after the fall (half of its coins, dollars and contract; a third of crash dollars; candidate 1: everything at its exchange). Contract rebuilt within the hour at the other exchange, refill after 24 hours. Loss = value 48 hours later against the start.
## Brake
For each book: list of switches in both versions, size before and after, days shut out (signal up, nothing held), profit difference of the book until the two versions hold the same again, in points of the account.
