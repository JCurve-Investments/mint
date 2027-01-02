# Review of COINS. Written 2 January 2027 before any number of mine; build.py, build2.py, test*.py, worth*.py unread (only extract.py, PLAN.md, frozen T5)
**My sorting (flow.py), known at the end of each day.** Old = age 365 days or more at spending, from my own store of unspent outputs.
- Hub on day D: an address with 20+ receipts or 20+ spendings a day on at least 3 of the 90 days BEFORE D.
- Follow the value of every old coin through at most 6 steps, each output in proportion. Value back to an input address of the same transaction = SELF, out. Old coins leaving a hub address = HOUSE (a firm's own), out of delivery, in MOVED.
- Arrival: the value enters a hub, or (after at least one step) is spent in a pooling transaction: 5+ inputs, and the followed old value is under half of its input value. That is how deposits are swept.
- **DEL(t):** arrivals on day t within 2 days of the spending. **MOV(t):** value spent on t-2, not SELF, not arrived by t (dated t, when known); includes HOUSE. LATE(t): arrivals 3 to 14 days after (shown). Bands 1-3, 3-5, 5+ years.
**Check, no prices:** total against Open Bitcoin Metrics; DEL against MOV in rank link of weekly z with CoinMetrics inflow; Coinbase 3-9 Dec 2018, Bitfinex 1 Feb 2022, Mt. Gox 28 May 2024 must be MOV. A repair is allowed only before prices and is written here.
**Tests (test.py).** Clue = frozen T5 transform (7-day sum over supply, log, less 365-day mean, over swing, cut at 3); known D-1, entry D, log price(D+h)/price(D); h 5 main, 1 and 20 shown. Partial rank link after 30-day move and Young. Entry 2013-18; 2019 to 25 June 2025. Errors: 400 circular shifts of 60+ days; 2,000 draws of 60-day blocks.
- R1 DEL after MOV held. R2 MOV after DEL held. R3 the difference: link(DEL)-link(MOV), each without the other, and with the other; its own error from joint shifts/blocks. Pooled: both parts weighted.
- R4 DEL 3+ and 5+ years. R5 40 largest days (DEL, MOV, total; raw BTC over supply; 10 days apart so that they do not overlap; also 3+, 5+): next 1, 5, 20 days less the mean of ordinary days of the same year, error by 2,000 draws of random days of the same years. Largest picked over the whole window = hindsight, so also a causal version: value above the highest of the past 365 days.
- Missed effect: two-sided 5%, 80% power = 2.8 errors; turned to % per swing of clue.
**Then** read the author's programs for faults, and rebuild C1, C2, C5, C7 from the daily files with my code. Holm two-sided, seven tests.
**Verdict rule:** "no fall after deliveries" may be said only as far as the error allows.
