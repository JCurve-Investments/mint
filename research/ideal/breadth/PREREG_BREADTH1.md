# BREADTH-1: would MINT's rules on more markets pay for the fake rises?
Registered 23 Dec 2026 before any result. Past data to 30 Jun 2025, study only: MINT still trades Bitcoin and gold, and adding markets is AP's decision. Reason: MARKETS-1, NEWS-1 and FILTER-1 (0 of 16 together) found no way to spot fakes, and fakes still made money on average as a group.
- **A:** version 1 (try 3) as it is, July 2015 to June 2025, low financing case.
- **Sleeve:** MINT's gold rule (50-day > 200-day average) on 22 exchange-traded funds, so costs of rolling futures are inside the prices: SPY QQQ IWM EFA EEM EWJ VNQ TLT IEF LQD TIP SLV PPLT DBB USO UNG DBA CORN FXE FXY FXB FXA (Yahoo adjusted closes). Signal at close t, held from close t+1. Weight = 1/60-day volatility, divided by the sum over all 22, zero when off. No borrowing. Idle cash earns the T-bill rate less 0.25%. Cost 0.10% a side.
- **B:** half in A, half in the sleeve, rebalanced daily (one version only).
- **Fair comparison:** A is mixed with T-bills until its volatility equals B's ("A at equal risk").
Marks: W1 B earns more per year than A at equal risk, one-sided block-bootstrap p < 0.05 (91-day blocks, 10,000 draws). W2 worst fall smaller than A at equal risk. W3 in calendar years when A made under 5%, B beats A at equal risk on average. W4 the best three trades make ≤66% of B's profit. PASS = all four.
Known bias: the funds are ones that still exist today.
## Outcome (23 Dec 2026, scored once): FAIL (only W4 passes)
Per year: version 1 28.1%, at equal risk 15.0%, half and half 14.8%, sleeve alone 2.3% (Sharpe 0.14). Gain -0.16 points a year (se 0.71, p 0.60). Worst fall -9.9% against -7.4%. Weak years 2018 and 2022: worse in both. Top-3 share 36.6%. No other mix was tried.
