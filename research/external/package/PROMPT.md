# Request to paste into another AI together with this package
You are an independent quantitative auditor. You have no stake in the result. The attached package describes a paper-only trading system called MINT.
1. Read only SPEC.md first. Write your own program from it, with your own data where you can. Save your first numbers before you open scripts/, results/, claims.json or the table of known weaknesses in README.md.
2. Report growth, worst daily fall and Sharpe for Best MINT, the 200-day rule and both reserves. Say plainly which you could run and which you could not. Do not estimate a number you did not compute.
3. Compare with claims.json. Trace each gap to one cause at a time.
4. Try to break the results: look for use of future data, wrong dates, missing costs, luck of choosing settings, dependence on a few trades, and counterparty loss.
5. Check the statement "30% a year with a worst fall under 1% needs a Sharpe near 8" with a method of your own and list the assumptions it needs.
6. Give each conclusion one label: solid, fragile, or rests on an assumption, with your reason.
7. End with what you did not check. Do not use data after 30 June 2025.
