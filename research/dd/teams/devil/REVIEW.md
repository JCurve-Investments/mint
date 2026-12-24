# Devil's Advocate review of DRAWDOWN-1 (24 Dec 2026)
**Verdict.** The main conclusion stands: no tested protection is shown to beat holding less MINT. Two calculation faults and one misleading headline must be corrected. The one "promising" rule gains almost nothing outside 2018 and 2022. No buried idea deserves to be called proven.

I rebuilt prices, books, account, rules and rulers with my own code (`mine.py`, a simulator in real dollars). "Score" is return above T-bills per point of worst fall. Errors are in brackets. Items marked † were chosen after looking.

| Claim | Theirs | Mine | Verdict | Why |
|---|---|---|---|---|
| MINT, Oct 2015 to June 2025; from 2020 | 29.1%, Sharpe 1.86, fall 16.3%; 25.1%, 1.70, 10.7% | 29.3%, 1.87, 16.3%; 25.3%, 1.71, 10.8% | Holds with their gold dates | Daily link .9998. Bitcoin prices and holdings are identical. No look-ahead found. |
| Gold dates | Same day as Bitcoin | **Gold is booked one day late** | Wrong, small | `gold_day.parquet` stamps a close with the next date, and `dd.py` reads it as the same date. On true dates: 29.3%, 1.82, 16.4%; from 2020 25.2%, 1.65, 11.2%. |
| Daily Bitcoin-gold link inside MINT | -.02 | +.07 | Corrected | Same fault. Days when both lose cost 236 points over the whole history, not 165. |
| MINT with the gold fund GLD† | not shown | 29.0%, 16.5%; from 2020 25.0%, **12.5%** | Add | The 10.7% depends on futures prices. The fund's fee is counted twice here (about .1 to .2 points a year). |
| Split of the 19 falls | winners 80, false starts 40, later failures 21 | same | Arithmetic holds | The 10-day line is arbitrary: at 20 days false starts are 57 and later failures 4. |
| "Winners giving profit back" is the main cause | 80 of 151 | Five worst falls: **losing trades 41, winners 22**. Worst fall: 13.5 against 4.1 | Headline misleading | Winners dominate the 14 smaller falls (57 of 92). The big falls come mostly from trades that never paid. The words are fair: those winners were ahead when they lost it. The label uses hindsight. |
| `prevent.py`: wait 10 days; leave 3 normal days below the high | saves 35, costs 83, score -.07; 36, 58, +.15 | 35, 83, -.07 (.36); 36, 57, +.20 (.38) | Holds | The second is unproven, not useless. |
| LONGSTATE | 29.6%, fall 11.1%, +.23, p .14 | 29.7%, 11.0%, +.25 (.29), p .13 | Holds | True gold dates change nothing. |
| LONGSTATE "gains without 2018 and without 2022" | +.15, +.16 | +.18, +.18; **without both +.03 (.27), p .47** | Misleading | Only one year at a time was removed. Without both, the plain score is lower than MINT's (-.11). |
| Ideas called "harmful" or "only holds less" | order by score | rank agreement .93 to .98 on three other rulers | Holds | Average of five falls, ulcer index and worst 5% of months. |
| Average of the six best leads | +.21, p .03 | +.21, p .03; skill-free copies picked alike: typical +.10 to +.12, p .08 to .09 | p must not be quoted | 17 to 19% of copies reach p .03 or less, and 5% reach the gain. Averaging all 29 gives -.01. |
| Honest yearly choice, 2019 on | +.02, p .44 | +.02 (.19), p .43; repaired +.04 (.21), p .39 | Holds | Return 25.3% against 26.7%; fall 11.7% against 10.7% (theirs 10.2%). |
| FUNDING-PARK-X inside the yearly choice | p below .20, picked for 2024 and 2025 | real funding: -.01, p .84 | **Wrong input** | `combine.py` scores it on invented constant 3% funding, where it looks sure to win. |
| MINT sized for 25%: typical and 1-in-20 fall | 13.1%, 19.8% | 13.0%, 19.9% (year-long blocks 12.7%, 19.5%) | Holds | |
| Best chance of 25% with a fall below 10 / 7.5 / 5% | 9% / 1.5% / 0 | 10 to 14% / 2% / 0 | Holds | Assumes MINT's measured skill is its true skill. |
| Sharpe needed for 10 / 7.5 / 5% | 1.96 / 2.25 / 2.76 | 1.96 / 2.24 / 2.73 (normal days 2.10 / 2.49 / 3.18) | Holds | |
| Unrelated streams of Sharpe .5 needed for 10% | 3.3 | 3.3 from 1.74; **6.2 from MINT's 1.51 since 2020** | Incomplete | For 7.5% it is 8 to 11, for 5% 18 to 21. |
| TREND-BOOK harmful | -.22, p .91 | no trading cost -.08 (.20); real funds -.14 (.21) | Direction holds, size overstated | Costs take its Sharpe from -.02 to -.43. Real funds had .03. |
| PUT-SPREAD-ALWAYS loses before costs | -2.9 points a year | -3.1, own prices, flat smile | Holds | But the loss itself is not certain: averaged by 30-day blocks it is .24% (.58) of the Bitcoin held. |

## AP's six questions about LONGSTATE
1. **Is it only less investment?** No. It holds 9% less Bitcoin. MINT with that same average falls 14.9%, not 11.0%. Resized to equal swings, MINT falls 15.8%.
2. **Does it lose the big winners?** Mostly not: the 20 best trades give 145 of 150 points, the 10 best months all. But 2020 made 52% instead of 61%, and 2021 12% instead of 17%.
3. **Do costs eat it?** No. It trades less. At three times the cost the gain is +.23.
4. **Does it depend on 2018 and 2022?** Yes, almost wholly.
5. **Does it survive elsewhere?** No sign of it. Bitcoin 2011 to 2015: -.23 (.42), and 99% a year instead of 114%. Ten coins: -.01 in my version, with 4 of 10 below zero. Their second evidence is +.008 (.055) and +.001 (.006): a coin toss. In the laboratory it hurts sideways markets.
6. **Hidden risk?** Longest time below a peak rises from 510 to 642 days (April 2021 to January 2023). It gave up 3.5 points in early 2019, 2 in April to July 2020 and 5 in late 2021, but gained 2.5 in early 2023. The 200-day line is widely watched; I could not measure crowding. Settings of 50 to 200 days all gain (+.21 to +.27); 225 days and longer give +.10 to +.01.

**How surprising is it?** Not very. In a study of this size, skill-free copies give on average one idea that passes the first tests of "promising", and 8 to 12% give a best gain as large. The 370 earlier ideas make it less surprising still. Keep the word only as the script's label.

## What a reasonable person might still want
- **SCALE2-RE** and **SPREAD** cut the worst months by about a quarter at equal return (5.3% to 3.9 and 4.2%), p .10 and .12†. MINT resized to their returns falls 15.6 and 16.0%, against 12.0 and 13.4%. They are worth listing as watch items beside LONGSTATE, not as proven.
- **MAXVOL** (26.7%, 12.8%) and **ACCT-VOL** (26.0%, 13.8%): MINT held smaller to the same return falls 14.8 and 14.4%. In redrawn histories the falls are equal. Correctly set aside.
- **CONT**: 20.6% with 10.6%, against 11.1% for smaller MINT. Small, and right-sided on all four rulers.

## Changes that must be made
1. Say that the **largest falls** come mainly from false starts and failed trends (41 points against 22), and that winners giving back dominates only the smaller falls. Say that labels use hindsight.
2. Fix the gold date (use the stamp minus one day) or state the fault. Quote about 1.82 and 1.65 for Sharpe, 11% for the fall since 2020, and +.07 for the daily link. Mention 12.5% with GLD. Recheck the "both down" figures.
3. Beside LONGSTATE print: "without 2018 and 2022 the gain is +.03 (.27)". Never show 11.1% alone: that is the untouched fall of early 2017. Show the typical 13% and the 1-in-20 19%.
4. In `combine.py`, score FUNDING-PARK-X on real funding or drop it from the yearly choice.
5. Do not quote p .03 for the six-idea average without the 17 to 19% luck figure. It was chosen after looking.
6. State the deviations from PREREG: the luck test copies the yearly picking (c), not (b) as written; related ideas (two STRETCH, two CUSHION, volatility sizing) were not grouped as one mechanism; "not harmful in the laboratory" is not coded (no result depends on it).
7. Say that the frontier assumes MINT's past skill is real. If its true Sharpe above T-bills is 1.5, today's "25%" size gives 22%, a typical fall of 15% and a 2% chance of 25% with under 10%. At 1.2: 17%, 18% and .2%. **This is what could mislead AP most.**
8. Quote 3 to 6 streams for the 10% target. No stream in this study has shown a Sharpe of .5.
9. Call TREND-BOOK's -.22 "with fund-level costs", and give -.08 to -.14 as the fair range.

## Not checked
The laboratory's made-up markets; the 356-coin and 175-market panels (read, not rebuilt); the saved income streams; option prices before 2019; the collar; actual funding for MINT; whether the older published engine has the same gold date fault; whether crowding hurts the 200-day rule. My luck copies are random changes, so they do not cover choices made while designing the rules.
