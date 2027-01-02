# Review of COINS. 2 January 2027
**Verdict.** The main answer stands: no fall is seen after old coins are delivered for sale, and nothing here helps MINT. Nothing passes Holm. Two timing faults change no verdict, but "the link sits in REST" must go.

## 1. My own sorting (made before reading the author's)
Delivered = value reaches, within 2 days and at most 6 steps, an address busy on 3+ of the 90 days before, or is swept with other people's coins (5+ inputs, old value under half). Moved = the rest, dated 2 days later.
- Totals against Open Bitcoin Metrics: rank link .999 (2013-18) and .997 (2019-25), 97.5% and 93.8% of the value.
- Delivered is 12.5% and 15.2% of old value, moved 79% and 75%, back to the same address 9% and 10%.
- Link with exchange inflow: delivered .60 and .62, moved .43 and .36. With the author's S .85, P .80.
- Coinbase, Bitfinex and Mt. Gox all fall in moved.

## 2. Link with the next 5 days (one full day late; after 30-day move and young coins)
Larger of two errors.
| | 2013-18 | 2019-25 | All |
|---|---|---|---|
| All old coins (T5) | +.122 (.053) | +.099 (.036) | +.107 (.032) |
| Delivered | +.086 (.049) | +.047 (.041) | +.063 (.033) |
| Moved | +.098 (.051) | +.079 (.035) | +.087 (.032) |
| Delivered, moved held equal | +.054 (.046) | +.014 (.045) | +.029 (.033) |
| Moved, delivered held equal | +.072 (.049) | +.065 (.037) | +.068 (.031) |
| **Difference** | -.012 (.049) | -.032 (.045) | -.025 (.032) |
Next 1 day, all years: delivered +.030 (.016), moved +.049 (.017). 20 days: +.051 (.056), +.039 (.053). Without the day's delay, delivered is +.051 (.024) and +.012 (.020) on the first day: no fall.

## 3. Long-dormant coins and very large days
- Links over 5 days, all years, 3+ years: delivered +.074 (.037), moved +.103 (.035), but delivered with moved held equal +.024 (.034). 5+ years: +.017 (.035) and +.038 (.034).
- 40 largest days, 10+ days apart, next 5 days less ordinary days of the same year: all old +3.3% (1.5), delivered +1.4% (1.3), moved +5.0% (1.7). After 1 day: +.4 (.7), +.8 (.6), +1.6 (.8); 20 days: +2.4 (3.2), +.5 (2.7), +2.8 (3.5).
- The +5.0% is the best of 54 figures, picks the largest days with hindsight, and those days followed a 13% rise in 30 days (ordinary 6%). Without hindsight (new one-year highs, 11 days): +3.5% (3.3). Not evidence.

## 4. Faults in the author's programs
1. **Look-ahead in REST (build.py).** REST on day A leaves out coins "still unspent at A+7", so it knows up to seven later days. It is a control in C1 and the basis of that sentence. Dated when known, 2019-25: REST +.058 (.043), not above two errors; C1 moves from -.020 to +.001 (.042). The second design has no such fault.
2. **Book one day early (worth.py, worth2.py).** The weight for day D uses the clue to D-1, so it trades at the midnight the clue is complete, not a day later as planned; its swing includes day D itself. I reproduce the author's numbers; repaired: C4 -1.12 (1.28), C7 +.19 (1.15). Still nothing.
3. **C2 is narrow.** H holds 37 to 40% of old value and is dated seven days late. Most Coinbase coins of December 2018 (about 480,000) landed in REST, not H. So C2 does not show that harmless transfers say nothing; my broad moved group has +.087 (.032), shown only.
4. **C3 depends on days with almost no such coins** before 2019: +.028 (.064) with a floor of 1 BTC, +.102 (.054) with .01.
5. The 1 BTC limit loses 2.5 to 6% of old value: harmless.

**What could be missed.** Four times in five only a link of .11 to .12 is found (2019-25), .09 over all years. In price: 1.1% per swing of the clue over 5 days in 2019-25, .9% over all years. My estimate is +.23% (.33), so a fall above about .4% per swing is unlikely; a smaller one cannot be excluded. Late sweeps and private sales are missed, which weakens every test.

## 5. Holm, two-sided, seven tests (late part, author's numbers)
C5 p .14, Holm .98. C3 .26, C4 .35, C6 .80, C1 .81, C7 .97, C2 .98: all Holm 1.00. None passes. My rebuilds: C1 -.020 (.048), C2 -.008 (.039), C3 +.044 (.042), C5 +.060 (.038), C6 +.005 (.043).

## What may be said
"Old coins that move have been followed by slightly higher prices, not lower ones (promising, all years seen before). We sorted them in three ways into delivered for sale and only moved. No sorting showed a fall after delivery, and no proven difference between the two kinds. A selling effect of about 1% in five days for a usual swing in deliveries could be missed. It adds nothing proven to MINT."
Not: "selling has no effect" or "harmless transfers carry no information".
**Grades:** selling clue (C1, C3, C5) cannot tell; harmless part (C2, C6) cannot tell; worth (C4, C7) rejected: mark missed, though errors above 1 point hide small gains; T5 stays promising.

**Added after my first results:** no-delay check, 1 BTC floor, repaired REST and book.
