# R2 (hold to window end, no stop) downside study, 20 Dec 2026

Data: 307 MINT forecasts (17 Nov to 19 Dec), re-priced on 1-minute Kraken paths. Results are net % per trade after the 0.18% round-trip cost. Scripts: `downside.py` (output in `downside.json`) and `r5_stop_no_target.py`.

## Bitcoin (132 forecasts)

**R2 result per trade**
- Mean +1.82, median +0.56; 43% lose.
- Worst 5%: −6.8 or lower. Single worst trade: −10.1.
- Standard trade for comparison: mean +0.40, worst 5% −6.0.

**Worst move against the position while it was held**
- Median −1.9%; worst 5% −13.5% or lower; single worst −28%.
- That worst case is 6.3 normal swings. A position at 50% of equity would have been down 14% intra-trade.

**What the stop does**
- 21% of trades went past the standard stop. Only 14% of those recovered to a profit by the window end.
- So R2's extra return comes from uncapped winners (best +26%), not from riding out losers.

**By half of the period**
- Older half: R2 +3.28 vs standard +1.06.
- Newer half: R2 +0.36 vs standard −0.26, but worst 5% −7.9.

## Gold (175 forecasts)
- R2 mean −0.01 vs standard −0.11. Worst 5% −3.1 vs −2.2.
- 27% of trades went past the stop; 6% of those recovered.
- No benefit, and fatter losses.

## R5: keep the stop, drop the profit target
- Bitcoin: +1.38 overall, but older half +3.12 vs newer half −0.36. That is worse than the standard trade (−0.26) in the newer half.
- Gold: older half +0.24, newer half −0.11.
- Not consistent across the two halves.

## Decision
- **R2 stays experimental and is not tradable as is.** Its tail is too heavy without a stop. Its gain depends on the late-November crash regime.
- **R5 is added as a frozen challenger**, scored only on forecasts from 20 Dec on.
- **The gate journal now records two more numbers per forecast:**
  - the worst move against the position while held to the end;
  - the stop-without-target result.
- **Each rule's review now shows its downside:** share of losing trades, worst 5%, worst trade, and for R2 and R4 the worst move while held.
