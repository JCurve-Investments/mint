# Core study: parts, equal risk, combined version, frontier, forecast (26 December 2026)
Simulated on prices up to 30 June 2025, all of them studied before. "Points" = percent of the account a year. "Equal swing" = the portfolio without the part is brought to the swing of the whole candidate. If it is calmer it is enlarged with money borrowed at the T-bill rate, which AP could not do. Errors in brackets, 91-day blocks. Q tests are in ../PREREG.md; everything else describes. Corrected on 26 December after ../review/final (E1 to E7); the first wording is in the git history.

## 1. Which part earns its place (out/parts.csv; candidate 5)
| Part | Return added | Fall added | Gain at equal swing | Reading |
|---|---|---|---|---|
| Bitcoin trend | 19.1 | 4.0 | 11.0 (9.7); **3.8 (3.0) without any borrowing** | the engine; error nearly as large as the gain |
| Gold trend | 5.4 | -.3 | 2.9 (2.6); **2.6 (2.4) without borrowing** | second income and calmer |
| Crash orders | .6 | 0 | .64 (.24) | small, only past crash days |
| 200-day rule | -.5 | -2.3 | .6 (1.7) | smaller size, no proven skill |
| Brake | -3.8 | -.2 | -1.6 (1.3) | insurance that cost money |
| Reserve (CORE only) | .17 | 0 | .27 (.14) | tiny |
Over the longer record from October 2015 the brake cut refined MINT's worst fall from 21.5 to 15.3 at no change in return per unit of swing (1.771 against 1.768). It cost 3.1 a year (31.0 against 34.1). Part of the smaller fall is only smaller size: at equal swing the fall without it is 19.6, so the brake itself saved 4.3, not 6.2. This is one history. It is an insurance and is kept.
In the laboratory (out/stress_parts.csv) the Bitcoin trend adds 11 to 12.5 where trends exist. It loses in sideways markets (-1.8), false recoveries (-3.2) and without the best months (-3.6), and does about nothing in reversals and without an edge. Without the best months gold (+3.9), the brake (+1.8) and the 200-day rule (+.8) help. In sideways markets and false recoveries the brake does nothing clear and the 200-day rule costs 1.5 to 1.8.
PREREG Q3 promised all orders of removal averaged where cheap; only one-part removal was run.

## 2. Q1, corrected brake at equal swing: **not passed**
Candidate 6 less 5: +.21 (.56), p .35.

## 3. Q2, cutting an oversized position sooner: **rejected**
Only 8 of 135 lost Bitcoin points in 20 falls of 4% or more came from size above the wish. Cutting at .10 instead of .20: ten coins +.035 (.071) in return per unit of swing, 419 other markets +.0013 (.0015). No gain; not adopted, no other band tried.

## 4. Q4, do Bitcoin and gold fall together more than chance? **No**
Worst fall 15.9 against 15.1 for shifted copies; 20-day spans in which the Bitcoin half lost over 2 points and the gold half over 1: .51% against .85% expected, one-sided p .83. No refinement follows.

## 5. The repairs one by one and together (out/versions.csv; funding 3%)
| Version | Past return | Past worst fall | Lowest free cash (T-bills less exchange debt, at midnight, crash dollars not counted), % of account | Return at real past funding |
|---|---|---|---|---|
| 5 as published | 26.71 | 9.51 | 4.0 | 28.59 |
| + corrected brake | 27.43 | 9.60 | 3.1 | 29.12 |
| + reopen the short only after refill (never tested by the past: no forced closing since July 2015) | 26.71 | 9.51 | 4.0 | 28.59 |
| + coins .30 | 26.75 | 9.48 | 12.1 | 27.70 |
| + cheaper coin fund | 26.73 | 9.51 | 3.2 | 28.60 |
| **All together** | **27.50** | **9.57** | **12.0** | 28.27 |
| All together, crash dollars .05 | 27.21 | 9.58 | 16.8 | 27.96 |
| GROWTH as published | 24.34 | 8.53 | 11.2 | 26.02 |
| GROWTH, all together | 25.05 | 8.57 | 18.4 | 25.67 |
By the hour the lowest free cash is about 3 to 5 with .375 coins and about 10 to 12 with .30.
The parts add up (.78 against .79), so they do not disturb each other. That alone does not prove that nothing is counted twice; the proof is the second ledger, where every dollar and every income line adds up each hour (../review/final).
**At real past funding the whole package earned .32 a year less than candidate 5** (28.27 against 28.59), because .30 coins give up .89 of funding. With funding at 3% it earned .79 more, of which .72 is the corrected brake, which did not pass Q1 and rests on three months of 2020. Since October 2015 the combined version is no better: 31.6 with a worst fall of 11.8, against 31.8 and 10.7; the corrected brake alone is -.6 (.5) at equal swing there.
**So its value is a thicker cash cushion, not profit.** Money that can be relied on: .02 a year from the cheaper coin fund, .02 to .06 with a cheaper T-bill fund too (../exec).

## 6. Frontier (out/frontier.csv) and forecast (out/forecast.csv)
Planned central return at a typical 5.5-year worst fall of 1/2/3/5/7.5/10%: 3.2/4.1/4.8/6.2/7.9/9.6 with crash dollars in proportion; 3.8/4.7/5.4/6.7/8.3/9.8 if the crash book keeps its full size. The published row 3.5/4.6/5.5/6.8/8.3/9.8 was made with a spread of 4.6 and crash dollars of 4, 8 and then 10%. With the spread 5.8 it falls by .1 at most, within the error of the simulation, so it stays. A fall of 1 or 2 with the full crash book is not allowed by the plan's own rule. Falls here are at daily closes; inside the day they are up to about 2 larger. Crash-dollar rows: out/frontier_crash_dollars.txt. If the fall may be passed only once in 20: 2.8/3.4/3.9/4.7/5.7/6.6.
The forecast centre (14, spread 5.8) was fixed beforehand and is an assumption; candidate figures are within .3 of the published ones. Pessimistic, central, optimistic = 1-in-10, middle and 9-in-10 results; they hold doubt about the rule and plain luck. Candidate 6's planned lead of .3 over 5 comes only from its larger size; its fall is .3 larger too. Chance of 30% a year with a fall of 1%: none of 10,000 histories.

## Known limits
Errors use the same history that chose the parts. Crash income before 2020 is unknown. The combined version was rebuilt in a second ledger (27.44 against 27.50; ../review/final), which shares the raw prices and the crash and reserve series.
