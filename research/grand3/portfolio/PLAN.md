# Portfolio, Round III (25 December 2026). Written after the choice part (data to December 2021), before any design was run on later data
**What I already know.** I have read every report named in the task, so I know how MINT, CORE and GROWTH did after 2022, and that 200 days, four speeds and sharing the crash dollars were looked at by others. A pass is therefore a lead at best. D1 to D5 themselves were computed only to 31 December 2021 (`code/c1.py`, `code/c2_choice.py`, `out/c2_choice.txt`).
**Cautious levels, same daily shape.** Crash orders: form C on pairs 1-100, shrunk evenly to +.5 a year after the interest lost on 10% ready dollars. Reserve: +.5 on its own money. SHRIX: +3.0 on its own money (+.3 at 10%). Event bids: 0. Trend as recorded; planning level cuts it to 14% a year at full size, with exchange failure at 1% a year.
**Cycle 1 (choice part): where the falls come from.** Eleven of twelve falls over 4% since October 2015 came wholly or mostly from the Bitcoin half, in steady rises after all speeds agreed. That same state earned 64 points a year against 0 to 4 when they did not. So there is no state whose removal cuts loss without cutting gain. This speaks against state rules and for spreading.
## Registered designs (five, no later change)
| | Design | Reason |
|---|---|---|
| D1 | Weights by reward for risk: Sharpe shrunk half way to the average, links half way to zero, fitted once on July 2018 to 2021, swing at CORE's 8.2%, at most 90%; 10% crash dollars | promised in Round II |
| D2 | GROWTH, size = 2(8% - fall)/8%, fall from the highest value of the last 180 days | control rule with quicker return |
| D3 | 45% exchange trend + 45% fund trend, each split over 15, 30, 60, 120 days, all with the 200-day rule; 10% crash dollars | timing luck and company risk spread |
| D4 | 100% exchange trend, crash orders paid from its idle coin money (at most 10% of the account), which gives up its hedged pair | money lent between engines |
| D5 | 50% exchange + 50% fund trend, four speeds, no separate sleeves: crash orders and fund reserve use only idle trend money | all of these joined |
**Rival.** MINT + 200-day with T-bills at the design's own daily swing (chosen as rival because its Sharpe to 2021 is higher than MINT's). Also shown: MINT, and both at the design's worst fall; scaling up means borrowing at the T-bill rate.
**Test.** January 2022 to June 2025, points a year above the rival at equal swing, one-sided, 91-day blocks, Holm over five. **Pass:** Holm p < .05 and gain at equal worst fall above zero both since 2022 and since 2020. **Fail:** gain below zero. Otherwise inconclusive.
**Power.** With an error of 1 to 2.5 points, a true gain of 2.5 to 6 points is found four times in five. Smaller gains cannot be shown in 3.5 years.
**Controls.** Planted: rival plus 5 points a year must pass; empty: rival moved to random mixes of itself must not.
## Not registered (description only)
B3: the 200-day rule against the crash income, no search. B4: joint target. B5: year table. Company limits: built from public documents, tax and access hypothetical. Longer history: trend parts alone, Bitcoin from October 2015, gold from 2005.
