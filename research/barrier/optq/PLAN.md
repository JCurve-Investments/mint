# OPTQ: does capped option selling earn anything at REAL old bid and ask prices? Written 1 January 2027 before any result
Why: problem 3 waits for 20 gold readings because old income figures came from volatility INDEXES, not prices. No free old gold chain was found (the archive that may have held one went offline in 2026). The same question can be answered where real quotes exist: SPY, QQQ, IWM end-of-day bid and ask 2008 to June 2025 (surviving public copy, MIT text, original source undocumented; 16:00 snapshot). It tells how much the index formula flatters, and whether sellers are paid after the spread.
Seen before: index versions of the same three markets (six/options, +1.24 a year always, +.67 gated, pooled 12 markets), S&P put-write index -.1 (1.5) since 2013. So the sign on the index is known, the quotes are not.
**Forms.** Every trading day, expiry nearest 30 calendar days (20 to 45), monthly or weekly alike; forward from put-call parity at the strike nearest the price.
- A (main): strip as in six/goldopt: out-of-the-money options weighted 1/strike² to two monthly swings, sold at the bid, the same total of wings bought at the ask; delta hedged daily at the close with entry volatility (1 bp a trade), held to the end.
- B (practical): iron condor, short strikes nearest 1 swing, wings nearest 2 swings, sold at bid, bought at ask, $.65 a contract a leg, no hedge, held to the end.
- C: A at middle prices. D: index formula of six/options (`var`, cost 0 and 1 point) on the same days. A less C = spread; C less D = index flattery.
Size: open parts lose at most 2% of the account (each day's part 2%/21, share of its own largest loss). Worst loss of A by grid of end prices before hedging.
**Gate** as six/options: 50 day mean under 200 day mean, or 60-day move under half its 60-day swing, known the day before.
**Split:** 2008 to 2016, then 2017 to June 2025 (entries whose expiry is by 30 June 2025). One run prints both, no choice is made from the first part, so no form can be tuned.
**Main number:** pooled three markets, A, gate days, 2017 on, points a year. Error: 63-day blocks common to the three. Pass: above zero by two errors, and B the same sign. **Power:** index error about .25, so sees .5 a year. Tests: 2 (A gate, B gate), Holm.
**Use for gold:** the gap D less A in volatility points, as a share of the index level, is carried to GVZ at the same ratio. An estimate, never a pass; the live readings still decide.
Checks: parity forward against the ETF close, at-the-money volatility against VIX, void days counted.
