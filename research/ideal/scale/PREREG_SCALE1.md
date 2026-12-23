# SCALE-1: can MINT make fake rises cheaper by starting small?
Registered 23 Dec 2026 before any result. AP chose "No, keep improving it first" on the paper-trading card. Past data to 30 Jun 2025 only; paper only; version 1 (try 3) stays as it is unless a rule passes.
**Reason:** FILTER-1, MARKETS-1 and NEWS-1 (0 of 16) could not tell fakes from real rises at the buy, and skipping buys lost profit. Starting small needs no forecast: a fake that dies early costs half as much. The price is a smaller first part of every big trend.
**Rules, both on top of version 1's own signal, sizing, brake, 0.2 trade band and 0.85 cap:**
- T (time): half size for the first 10 trading days of a rise, then full size.
- P (proof): half size until the close is at least one normal 10-day move (60-day daily volatility x sqrt(10), measured at the buy) above the buy price, then full size until the signal ends.
A change from half to full always trades, even inside the trade band. The same applies to the first buy, because half sizes would otherwise often fall under the band.
**Family: 4 tests**, Holm-corrected. Bitcoin's rule (30-day momentum) on other coins: the COINS-1 universe, dead coins included, equal parts, 2018-01 to 2025-06, 0.15% + volatility slippage a side, 3% a year financing.
Gold's rule (50 over 200-day average) on the 22 BREADTH-1 funds, equal parts of those available, 2001-01 to 2025-06, version 1's gold costs, positions charged 2% a year for cash forgone.
**Measure:** gain at equal risk = (new Sharpe - old Sharpe) x old volatility, in points a year, against version 1's rule on the same markets.
**A rule is adopted for Bitcoin (coins) or gold (funds) only if all hold:**
1. gain > 0 with Holm-corrected one-sided block-bootstrap p < 0.05 (91-day blocks, 10,000 draws);
2. better in at least 60% of calendar years, and gain still above zero without its best year;
3. own market, version 1's account, July 2015 to June 2025: equal-risk gain not negative (this history has been studied often, so it can only veto);
4. fresh simulated worlds (seeds 9301 recent, 9302 full, 2,000 paths each, 10 economies): at least 95% of years within a 20% fall everywhere, and the flat year loses less than version 1.
If both T and P pass for one asset, the one with the larger gain is taken. One look; no other sizes, waits or proof levels are tried.
**Not independent:** these coins and funds were used today for other questions (MARKETS-1, COINS-1, BREADTH-1). This rule has not been scored on them, but MARKETS-1's finding that weak buys still paid on average is known. A 3-day full wait (A5) was tried before and hurt real history.
Reported without a mark: worst falls, the smallest gain the test could reliably see (2.5 standard errors), marks 3 and 4 also for rules that fail mark 1.
