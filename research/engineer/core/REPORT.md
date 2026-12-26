# Core study: parts, equal risk, combined version, frontier, forecast (26 December 2026)
Simulated on prices up to 30 June 2025, all of them studied before. "Points" = percent of the account a year. "Equal swing" = the calmer portfolio is not enlarged; the wilder one is mixed with T-bills until both swing alike, then returns are compared. Errors in brackets, 91-day blocks. `q` tests are in ../PREREG.md; everything else describes.

## 1. Which part earns its place (out/parts.csv; candidate 5)
| Part | Return added | Fall added | Gain at equal swing | Reading |
|---|---|---|---|---|
| Bitcoin trend | 19.1 | 4.0 | 11.0 (9.7) | the engine; error as large as the gain |
| Gold trend | 5.4 | -.3 | 2.9 (2.6) | second income and calmer |
| Crash orders | .6 | 0 | .64 (.24) | small, only past crash days |
| 200-day rule | -.5 | -2.3 | .6 (1.7) | smaller size, no proven skill |
| Brake | -3.8 | -.2 | -1.6 (1.3) | insurance that cost money |
| Reserve (CORE only) | .17 | 0 | .27 (.14) | tiny |
Over the longer record from October 2015 the brake cut refined MINT's worst fall from 21.5 to 15.3 at no change in return per unit of swing (1.771 against 1.768). So it is an insurance and is kept.
In the laboratory (out/stress_parts.csv) the Bitcoin trend adds 11 to 12.5 where trends exist and loses where they do not (sideways -1.8, false recoveries -3.2, no winners -3.6). No part protects against this.

## 2. Q1, corrected brake at equal swing: **not passed**
Candidate 6 less 5: +.21 (.56), p .35.

## 3. Q2, cutting an oversized position sooner: **rejected**
Only 8 of 135 lost Bitcoin points in 20 falls of 4% or more came from size above the wish. Cutting at .10 instead of .20: ten coins +.035 (.071) in return per unit of swing, 429 other markets +.0013 (.0015). No gain; not adopted, no other band tried.

## 4. Q4, do Bitcoin and gold fall together more than chance? **No**
Worst fall 15.9 against 15.1 for shifted copies; days with both down .51% against .85% expected, p .83. No refinement follows.

## 5. The repairs one by one and together (out/versions.csv; funding 3%)
| Version | Past return | Past worst fall | Lowest free cash, % of account | Return at real past funding |
|---|---|---|---|---|
| 5 as published | 26.71 | 9.51 | 4.0 | 28.59 |
| + corrected brake | 27.43 | 9.60 | 3.1 | 29.12 |
| + reopen the short only after refill | 26.71 | 9.51 | 4.0 | 28.59 |
| + coins .30 | 26.75 | 9.48 | 12.1 | 27.70 |
| + cheaper coin fund | 26.73 | 9.51 | 3.2 | 28.60 |
| **All together** | **27.50** | **9.57** | **12.0** | 28.27 |
| All together, crash dollars .05 | 27.21 | 9.58 | 16.8 | 27.96 |
| GROWTH as published | 24.34 | 8.53 | 11.2 | 26.02 |
| GROWTH, all together | 25.05 | 8.57 | 18.4 | 25.67 |
The parts add up (.72 + 0 + .04 + .02 = .78 against .79 together), so nothing is counted twice and nothing fights. But .72 of the .79 is the corrected brake, which did not pass Q1 and rests on three months of 2020. **Money that can be relied on: about .02 to .06 a year, from cheaper funds.** The rest of the value is a thicker cash cushion.

## 6. Frontier (out/frontier.csv) and forecast (out/forecast.csv)
Planned central return at a typical 5.5-year worst fall of 1/2/3/5/7.5/10%: 3.2/4.1/4.8/6.2/7.9/9.6 with crash dollars in proportion; 3.8/4.7/5.4/6.7/8.3/9.8 if the crash book keeps its full size. The published row 3.5/4.6/5.5/6.8/8.3/9.8 lies between and stays. If the fall may be passed only once in 20: 2.8/3.4/3.9/4.7/5.7/6.6.
The forecast centre (14, spread 5.8) was fixed beforehand and is an assumption; candidate figures are within .3 of the published ones. Chance of 30% a year with a fall of 1%: none of 10,000 histories.

## Known limits
Errors use the same history that chose the parts. Crash income before 2020 is unknown. The combined version has not been rebuilt by a second person (see ../review/final).
