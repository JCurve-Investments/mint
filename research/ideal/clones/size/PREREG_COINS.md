# COINS-1: one independent test of the "step out when it gets suddenly wild" lesson (fixed before any coin result, 23 Dec 2026)
AP: "do our very best". The coordinator chose to run this test; past prices only. MINT still trades only Bitcoin and gold. Nothing after 2025-06-30 is requested.
**The rule, frozen** (try 2's pick on all Bitcoin eras; nothing is chosen here): while 5-day volatility is above 1.8 x 60-day volatility, hold nothing; otherwise today's MINT rule exactly
(30-day momentum, 40% volatility target, brake, trade band 0.2, cap 0.85). Compared with today's rule on the same coins.
**Are other coins fair?** CLONE-1 used 7 surviving coins, for a rule family that reacted to single falling days, not to volatility spikes; this lesson has never been scored on any coin. Two problems remain and are handled:
- Coins move with Bitcoin, so the period that produced Bitcoin's gain (July 2016 to December 2017) is left out: scoring starts 2018-01-01. Later years are only partly independent of Bitcoin's own record,
  where this lesson was about flat from 2018 on (-5.6, +2.3, +2.5, -0.1, -0.8 by era). That is known in advance and makes a pass less likely.
- Survivors flatter everything: the universe is every Binance spot USDT pair in the public archive, dead ones included, except Bitcoin, stablecoins, fiat, gold tokens, wrapped Bitcoin and leveraged tokens. Each month the 30 with the
  highest median daily dollar volume over the previous 90 days, with at least 200 days of history, are held in equal parts. A coin that stops trading leaves at its last price.
Costs both sides: 0.05% fee + 0.10% slippage (coins trade wider than Bitcoin) + volatility slippage; funding 3% a year.
**Mark (one look):** equal-risk gain of the equal-weight book, 2018-01 to 2025-06, above zero with one-sided p < 0.05 (3-month block bootstrap); better in at least 5 of the 8 calendar years (2025 is a half year); and still
above zero without its best year. All three are needed. PASS = the lesson becomes a candidate for MINT's Bitcoin sizing, still to face the locked exam. FAIL = the lesson is dropped, and no other trigger values are tried.
Reported without a mark: worst falls, doubled costs, the share of coins that improve, and the smallest gain the test could reliably see.
## Amendment (after a data check, before any result)
Some tickers were relaunched with new units or a new token after a halt (LUNA, COCOS, DREP, QUICK, SUN...), which would book false jumps. Any gap of 3 days or more ends that coin at its last price; what trades afterwards counts as a new coin
that must build up its own 200 days. Real crashes (LUNA May 2022) stay in. The archive is thin at first: the universe averages 3 coins in 2018, 19 in 2019 and 30 from 2020.
