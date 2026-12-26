# Independent review of the engineer study (26 December 2026)
Simulated past only; no price after 30 June 2025, no new rule, no tuning. My code: `r1_ledger.py` (combined version in the second ledger), `r2_stats.py` (sections 1 to 4), `r3_forecast.py` (own simulator), `r4_overrun.py` (Q2 from raw prices). Points = percent of the account a year.

## Verdict
**The numbers hold. I found no cost, income, dollar, risk or doubt counted twice.** Six statements in `core/REPORT.md` need correcting; four of them (E1 to E4) matter for how AP reads the result. None makes a candidate better.

| Item | Verdict |
|---|---|
| 1. Table 5 | Figures confirmed; the reading is too kind (E1, E2) |
| 2. Q1, Q2, Q4 | Results confirmed; the equal-swing method is described wrongly (E3); two labels wrong (E6) |
| 3. Forecast and frontier | Confirmed, doubt used once; one sentence on the frontier is false (E5) |
| 4. Parts, brake, 200-day rule | "No part protects" is false (E4); the brake's price is left out (E4) |
| 5. Laboratory, claims 1 to 6 | 1 to 5 confirmed; 6 needs four words (E7) |

## Errors, worst first
**E1. High. Section 5 hides that the whole package loses at real past funding.** The table shows 28.59 and 28.27, the text only the gain. Parts there: +.53, 0, -.89, +.01.
Replace "The rest of the value is a thicker cash cushion." with: "**At real past funding the whole package earned .32 a year less than candidate 5** (28.27 against 28.59), because .30 coins give up .89 of funding. With funding at 3% it earned .79 more. Its value is a thicker cash cushion, not profit."

**E2. High. The combined version is shown only from 2020, the brake's good years.** `versions.csv` also has October 2015 on: all together 31.57 with a fall of 11.76, candidate 5 as published 31.75 with 10.68. At equal swing the corrected brake is **-.63 (.47)** there (my run).
Add after the table: "Since October 2015 the combined version is no better: 31.6 with a worst fall of 11.8, against 31.8 and 10.7. The corrected brake alone is -.6 (.5) at equal swing there."
Also replace "The parts add up (...), so nothing is counted twice and nothing fights" with: "The parts add up (.78 against .79), so they do not disturb each other. That alone does not prove that nothing is counted twice; the proof is the second ledger, where every dollar and every income line adds up each hour (../review/final)."

**E3. High. "Equal swing" is not what the code does.** The text says the calmer portfolio is never enlarged. `core1.pair` always brings the *other* portfolio to the whole candidate's swing. Without the Bitcoin trend the swing is 5.3 against 13.8, so it is enlarged 2.6 times at the T-bill rate, with no borrowing charge (the laboratory charges 1.5%).
Replace the sentence with: "'Equal swing' = the portfolio without the part is brought to the swing of the whole candidate. If it is calmer it is enlarged with money borrowed at the T-bill rate, which AP could not do."
By the rule as written: **Bitcoin trend 3.8 (3.0), not 11.0 (9.7); gold trend 2.6 (2.4), not 2.9 (2.6).** Q1, crash orders, 200-day rule and brake do not change. Show both figures for Bitcoin and gold.

**E4. High. "No part protects against this" is false.** In the same file, in the world without the best months, the brake adds 1.9 / 1.6, gold 3.4 / 4.4 and the 200-day rule .7 / .9 (two generators). The Bitcoin trend also does not lose in every world without trends: reversals +.2, no edge +.3 (inside the error).
Replace the last two sentences of section 1 with: "In the laboratory the Bitcoin trend adds 11 to 12.5 where trends exist. It loses in sideways markets (-1.8), false recoveries (-3.2) and without the best months (-3.6), and does about nothing in reversals and without an edge. Without the best months gold (+3.9), the brake (+1.8) and the 200-day rule (+.8) help. In sideways markets and false recoveries the brake does nothing clear and the 200-day rule costs 1.5 to 1.8."
The brake sentence is true (1.771 against 1.768) but leaves out the price. Add: "It cost 3.1 a year (31.0 against 34.1). Part of the smaller fall is only smaller size: at equal swing the fall without it is 19.6, so the brake itself saved 4.3, not 6.2. This is one history."

**E5. Medium. "The published row lies between" is false.** At falls of 3 and 5 it is above both rows (5.5 against 5.4, 6.8 against 6.7); at 7.5 and 10 it equals the upper one. It was made with the narrower spread 4.6.
Also, 3.8 at a fall of 1% needs a full crash book whose own worst mark (2.3 to 2.6 inside the day) is over the target; the published plan forbids that.
Replace with: "The published row was made with a spread of 4.6 and crash dollars of 4, 8 and then 10%. With the spread 5.8 it falls by .1 at most, within the error of the simulation. A fall of 1 or 2 with the full crash book is not allowed by the plan's own rule. Falls here are at daily closes; inside the day they are up to about 2 larger." Save the output of `core5b.py`: the second row is in no file.

**E6. Low. Wrong labels and gaps.**
- Section 3: "429 other markets" is **419**. The count of 429 includes the ten coins. The result stays +.0013 (.0015).
- Section 4: "days with both down" are **20-day spans in which the Bitcoin half lost over 2 points and the gold half over 1**. p is one-sided.
- "Lowest free cash" is T-bills less debt to the exchanges **at midnight before the day's trades, crash dollars not included**. By the hour my ledger finds 2.9 (candidate 5), 11.3 (all together) and 9.9 (coins .30 alone; the table says 12.1). Write "about 10 to 12", and "about 3 to 5" for .375 coins. The drop from 4.0 to 3.2 with a cheaper fund is chance of dates, not a cost.
- `closed` in the csv counts forced closings of the short since July 2015, not since 2020. It is 0 everywhere, so the reopening rule was **never tested by the past**. Say so beside its row.
- ".02 to .06 from cheaper funds" includes a cheaper T-bill fund that is not in this table; the table's own fund line is .02.
- Say: "Pessimistic, central, optimistic = 1-in-10, middle and 9-in-10 results; they hold doubt about the rule and plain luck." Candidate 6's planned lead of .3 over 5 comes only from its larger size; its fall is .3 larger too.
- PREREG Q3 promised all orders averaged "where cheap". Only one-part removal was run. Write that down.
- The limit "has not been rebuilt by a second person" can now go: see below.

**E7. Low. Laboratory claim 6.** .6 to 3.0 below T-bills and the fall of 13 belong to the world where the crash income is gone too. While it pays, CORE is .2 *above* to .6 below. Write: "Without any edge **and without crash income** the candidates ...".

## What I confirmed
**Combined ledger, rebuilt on `rebuild/ledger.py`, funding 3% / real funding:**
| | Mine: return, fall | Core: return, fall | Real funding, mine / core |
|---|---|---|---|
| 5 as published | 26.66, 9.52 | 26.71, 9.51 | 28.51 / 28.59 |
| All together | 27.44, 9.58 | 27.50, 9.57 | 28.24 / 28.27 |
| All, crash dollars .05 | 27.18, 9.58 | 27.21, 9.58 | 27.90 / 27.96 |
| GROWTH, all together | 24.99, 8.57 | 25.05, 8.57 | 25.65 / 25.67 |
- My parts: .73, .05 and .01 against .78 together. The short never lacked cover. The books close to 1 in 10 trillion every hour, and no place was ever negative except debts booked as debts. Coins at an exchange carry the trend and are security too; that is one dollar with two jobs, counted once.
- **Q1:** +.21 (.54), p .34 (they: .56, .35). **Q2 from raw prices:** coins +.035 (.071), others +.0013 (.0014). **Q4** re-run, same figures. Errors are sound; p is the share of redrawn histories at or below zero, and centring it changes no verdict.
- **Doubt is used once.** With the doubt switched off the spread of candidate 1's 5.5-year results falls from 10.1 to 8.2: luck and doubt are separate and each enters once. The past average is taken out before the planned level is put in, so costs and funding are inside the level and not charged again; the cost of swings is converted once; crash income (.5) and the cheaper form (.5) are added once.
- **Forecast, mine / core, candidate 5, 5.5 years:** 2.9, 13.7, 27.2 / 2.9, 13.7, 26.9; typical fall 16.6 / 16.7; worst of five years -3.9 / -3.9 (1 in 10: -13.3 / -13.7); all five years up 31 / 32%. Candidate 6: 13.9 / 14.0. No history with 30% and a fall of 1.
- **Frontier, mine:** 3.2/4.1/4.8/6.2/7.8/9.4 and 3.8/4.7/5.4/6.7/8.3/9.7; 1 in 20: 2.8/3.4/3.8/4.7/5.6/6.4. The tables match the csv files.
- **Laboratory against its csv:** neutral +.1 and +.2; six hard worlds -1.0 to -4.4; 200-day rule -1.9 to -3.0 in sideways, false and reversal worlds (but 0 in whipsaw); brake +.4 to +1.4 there and 0 without an edge.

## Limits
My ledger shares the crash and reserve series, their marks and the raw prices with the study. My simulator shares the engine's past daily returns and risk. I did not re-run the laboratory's histories, nor rebuild `exec/`. The centre of 14 and its spread are judgements I did not test again.
