# The smallest responsible learning system for MINT (proposal, paper only)
Nothing here is switched on. It says what a learning part may do if AP ever approves one. Reasons: REPORT.md.

**Principle.** MINT's rules stay frozen. The system measures, warns and keeps records. Only facts seen directly in fills and data feeds may change something by themselves.

| Part | May change by itself | Evidence needed | Undo |
|---|---|---|---|
| Cost used in reports and forecasts | yes | last 30 fills; mean of paid cost less model | rolls on every fill |
| Buying while trading is very dear | may wait with *new* purchases; may never delay a sale | quoted cost above 8 times the model (about 1% a trade) on two decisions in a row | next decision with a quote under 4 times |
| False prices | may hold back one decision and ask a second source | a move over 3 daily swings and 8% that the second source does not show | second source agrees, or one day later |
| Belief about MINT's Sharpe | number is updated daily, **changes no size** | formula below | none needed |
| Trend length, volatility memory, bands, cap, brake, target risk, prior, hazard, marks | **never** | see "A change of rule" | - |
| Risk above 100% of the approved size | **never** | - | - |

Data kept per change: time, old and new value, the fills or quotes behind it, code fingerprint, who or what caused it, and the date it ends. A change without a full row does not count.

**Frozen twin.** The version of the launch day runs beside MINT on the same prices, with the same fills model, for ever. Every change is charged with its own cost. Daily line: MINT, twin, difference, reason of any difference.
**Roll-back.** If MINT falls 1.5 points of the account behind its twin since the last change, the twin's behaviour returns the same day, for one year at least. (Costs and data guards should differ from the twin by tenths of a point; 1.5 means a fault.) Rolling back needs no approval, coming back does.
**Memory.** Nothing is deleted. Evidence is not discounted in the archive. The belief forgets only through its 10% yearly chance of a new truth. An old setting is never removed from the list of twins; it costs nothing on paper.

**Belief (living).** Grid of yearly Sharpe above T-bills from -2.5 to 4, step .1. Start: normal, .77 (.41), from 14% a year (7 to 22), 3% T-bills and a swing of 14.2%. Each week: belief = (1 - h) x belief + h x new, h = .1 x 7 / 365, new = half normal 0 (.3), half the start; then times the normal likelihood of the week's sum of standardised daily returns. Report the average E, its spread, and the chance Q of zero or less.
**Cause meter.** Monthly likelihood of "drift with a half-life of 40 days and a yearly Sharpe spread of 2" against "no drift", on volatility-scaled daily returns of Bitcoin and, apart, the average of ten fixed coins (ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT). Running sum of evidence against the trend, floor 0. Marks for one false alarm in ten years: 1.6 (Bitcoin), .8 (ten coins). State on 30 June 2025: 1.0 and .6, both raised by 2025, neither at its mark.
**Words, and what each allows**
| State | Word | Action |
|---|---|---|
| E above .35 and neither meter at its mark | "no sign of trouble" (not "safe") | none |
| E below .35, or one meter at its mark | "doubtful" | written review of costs, data and code within a week; no change of size |
| E below .35 **and** a meter at its mark | "trend income in doubt" | AP is asked: go on, half size, or stop. The system does not decide |
| E below 0 | "probably dead" | same question, with half size as the recommendation |
Sizing by belief is not automatic because it is worth about +.1 points a year if the truth changes as assumed, +.6 if MINT is dead from the start, and costs .1 to .4 if it lives on or returns (REPORT.md, part 4).

**A change of rule** needs all of: a written reason; at least ten markets never used for it; a gain of .05 Sharpe or more with p under .05 after Holm; the same sign at double cost; an independent rebuild; AP's yes. MINT's own results never suffice: one market needs 50 years or more to show a better trend length. At most one change of rule a year; the old rule becomes another twin.
**Never:** pick last year's best setting, refit after a loss, change a prior or a mark after seeing results, use news or a language model's opinion as evidence for a setting, learn from prices that failed the guard.
