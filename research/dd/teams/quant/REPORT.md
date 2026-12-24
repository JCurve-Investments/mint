# Team quant: what professional research offers MINT
**Answer.** None of the five professional techniques gave more return per point of fall than MINT held at a smaller size. The mathematics explains why this is hard: 25% a year with a typical worst fall under 10% needs a Sharpe ratio of about 2.0, and MINT's is about 1.7. Only more independent profit raises that number.

## 1. The limit (theory.json, limit_curve.csv)
Sharpe ratio above T-bills needed for 25% a year over ten years. First number: normal days. Second: MINT's own days redrawn in 91-day blocks.

| Worst fall | typical (half do better) | 1-in-4 luck is enough | safe in 3 of 4 cases |
|---|---|---|---|
| 15% | 1.63 / 1.62 | 1.49 / 1.50 | 1.80 / 1.75 |
| 10% | 2.09 / 1.96 | 1.92 / 1.83 | 2.30 / 2.10 |
| 7.5% | 2.49 / 2.25 | 2.29 / 2.11 | 2.72 / 2.41 |
| 5% | 3.17 / 2.76 | 2.93 / 2.76 | 3.44 / 2.97 |

- MINT since October 2015: 1.74 above T-bills, error .35, 90% range 1.08 to 2.22 (1.86 without subtracting T-bills). Since 2020: 1.51, error .48, range .67 to 2.25.
- At 1.74, the typical limit is about 11 to 12% a year at a 5% fall, 15 to 16% at 7.5%, and 19 to 20% at 10%.
- MINT sized for 25% has a typical ten-year worst fall of 13%. With the doubt about its Sharpe ratio included, the chance of staying under 10% is 16%, under 7.5% it is below 1%, and under 5% no simulated path managed it.
- This is a best case. Borrowing is free here, and MINT was picked as the best of many rules, so its true Sharpe ratio is probably lower. The block method reuses one history, so its numbers at 5% are too kind.

## 2. The five tests
Return above T-bills per point of worst fall (rpf); MINT has 1.47. Classes are my reading of PREREG.md; the script decides.

| Test | rpf gain (error) | p | doubled cost / late | at equal volatility, points a year | worst fall at own size (MINT 16.3) | other markets, rpf gain (error) | class |
|---|---|---|---|---|---|---|---|
| CUSHION: money to the half near its peak | -.00 (.29) | .50 | -.02 / -.03 | -1.5 (1.6) | 14.6 | 83 pairs -.001 (.006) | only holds less |
| BSC: size by MINT's own six-month volatility | -.02 (.33) | .53 | -.01 / -.13 | +.6 (1.6) | 22.3 | coins -.01 (.06); others +.011 (.012) | unproven |
| STRETCH: smaller when a trend is stretched | -.07 (.22) | .66 | -.06 / -.08 | +1.4 (1.3) | 14.2 | coins -.04 (.06); others -.001 (.002) | only holds less |
| BUFFER: trade to the edge of the band | -.08 (.13) | .78 | -.07 / -.09 | -.8 (.9) | 16.6 | coins +.02 (.04); others -.005 (.006) | unproven |
| CONTRA: money to the half that fell | -.27 (.23) | .92 | -.27 / -.24 | -1.3 (1.3) | 20.0 | 83 pairs -.016 (.007) | harmful |

The smallest gain these tests could have shown with 80% certainty is .33 to .83, or 23% to 56% of MINT's own figure. A small true benefit of BSC, STRETCH, CUSHION or BUFFER is therefore not excluded.

**The five worst falls, at equal volatility (%)**

| | Dec 2017 | Jan 2017 | May 2024 | Nov 2021 | Jun 2019 |
|---|---|---|---|---|---|
| MINT | 16.3 | 11.1 | 10.7 | 10.4 | 9.7 |
| BSC | 20.8 | 10.4 | 7.7 | 14.1 | 8.8 |
| STRETCH | 16.0 | 8.2 | 12.4 | 11.9 | 10.5 |
| BUFFER | 16.6 | 12.7 | 11.0 | 10.9 | 10.5 |
| CUSHION | 13.1 | 11.5 | 7.9 | 8.9 | 9.0 |
| CONTRA | 18.6 | 10.0 | 12.6 | 11.5 | 10.3 |

## 3. What was learned
- **BSC fails for a clear reason.** After months out of the market, MINT's own results look calm, so the rule goes big just as the false starts of 2018 and 2022 arrive. A neighbour that may only cut gives +.03 (p .35). That was seen afterwards and is not a finding.
- **STRETCH earns more but falls more.** It has 1.4 points more return at equal volatility, yet typical falls of 17.1% against 15.3%. It trims strong trends and leaves false starts at full size. The first half of history was better (1.94 against 1.77), the second worse (1.51 against 1.75).
- **CUSHION softens four of the five worst falls** and keeps 91% of the best months. The lower return cancels it.
- **CONTRA should not be done.** It is worse on MINT, on other markets, and more so the stronger it is.
- **BUFFER** saves .09 points a year in costs and loses more by lagging. MINT's costs are too small for it to matter.

## 4. Literature (LITERATURE.md)
Trend itself, steadier sizing against extreme days, and the link between Sharpe ratio and falls are well supported. Volatility sizing as extra profit, stops and far-out puts are disputed. Firms rely on many independent markets, and use fall limits mainly to detect lost skill. I found no replicated trick that keeps one strategy's return and removes its falls. Most journal papers could only be read as abstracts or search extracts; the table says which.

## 5. Checks, mistakes and limits
- Prices changed after a mark altered no earlier decision, for all five rules (causal.py).
- My first table of the five worst falls left out each fall's first day; it was corrected and no other number changed.
- The simulation agrees with the known formula (11.9% against 12.4%; daily steps make it slightly smaller).
- In dd.py I found no error. Its "one step late" test delays only Bitcoin, not gold.
