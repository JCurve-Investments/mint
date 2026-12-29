# Plan, fixed before any result (29 December 2026)
Forms, all with the same gold half and 10% crash dollars, trend rules of version 6 (switch A2 = HD=1,F1=1):
- **Hedge** = Full Trend as built (coins .375, .24 of them at exchanges; short contract). **Plain** = the same Bitcoin target in coins at an exchange, no contract, rest in T-bills. **Funds** = Bitcoin through a US coin fund, decided 15:00, filled 16:00 New York. **Two homes** = half Hedge, half Funds.
- Funding: 0, 3%, actual (3% before Sept 2019), -10%, and three made paths: *fading* (10% falling in a straight line to -2%), *linked* (+12% while price is above 30 days ago, -4% otherwise), *squeezes* (3%, but -30% for 14 days after each day of -12% or worse).
- Windows: 1 Oct 2015 and 1 Jan 2020 to 26 June 2025. Errors: 91-day blocks. Real past can refuse, not prove.
**One rule for the coin share.** Reason: a hedged coin earns funding and gives up T-bills. So, on the first day of each month: if the average funding of the last 30 finished days is at least the T-bill rate the account gets, use Hedge (.375); else use Plain (coins = trend holding only, no short). Switching costs .17% of the coins sold or bought. No other threshold will be tried.
**Refused if** it gains less than .1 a year at actual funding in either window. It is insurance only if it also loses less than .1 there and gains at 0 and -10%.
**Custody.** Two exchanges hold the hedge half each, crash dollars lie on those two and a third. Failure takes half or all of what lies there and closes its short; the hedge is rebuilt after 24 hours. 50 start days, 2016 to 2024.

Note after the runs: the funding file starts 1 January 2020; before that 3% is assumed. The 26-market run (worlds.py) and the broker freeze (extra.py) were added after the first results.
