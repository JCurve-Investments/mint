# Faults found in reports written before 23 Dec 2026
Row names refer to `inventory_before.jsonl`. "Verdict" says whether the fault changes how the idea is classed.

| # | Fault | Source | Verdict |
|---|---|---|---|
| 1 | Trend "not a general effect" was concluded from **next-day hit rate**. REV-1 shows trend wins about 37% of trades even by luck and earns from the size of wins, so hit rate cannot settle it. | ft6fta DIR-2 against 8jrmvn REV-1 | **Yes**: strategy mismatch |
| 2 | REV-2's trend base **lost 5.2% a year (Sharpe -1.51)** on 27 markets in 2010-19. The number is in its JSON, not in the report. It tested a fast one-month trend at 0.10% a side. It weakens "Bitcoin's one-month trend is the surviving edge" (V3 report), and the sizing test sat on a losing base. | 8jrmvn rev2.json | **Yes**: Bitcoin trend is unconfirmed |
| 3 | "Not predictable", "closed" or "0 of N passed" where only huge effects could be seen: REV-1 (rank link 0.6 to 0.7), Stage 6 (0.35), FG-1 (0.25), options (9 points of hit rate). FG-1 lists its flow blend as closed at p 0.051, against its own power note. | Those reports | **Yes**: inconclusive |
| 4 | HYB-1's rules were amended after versions 0 and 1 lost on the same data. Its gate then opened on about 2.5% of Bitcoin days, so parts that "added 0.0" (options too) were never really tried. Disclosed. | 2s4rjn engine/SPEC.md; x4xtlq options | **Yes**: simulation deficiency |
| 5 | Exchange flow was dropped partly because an overlay that halves holdings lost money. The link itself held in both halves (p 0.04, corrected 0.12). | c02dwl BRK-2 | **Yes**: strategy mismatch |
| 6 | The registered Coinbase premium mixed in the dollar token's own drift. The clean version changes sign (-0.039 to +0.075), but was seen afterwards. | c02dwl BRK-2 | **Yes**: implementation failure |
| 7 | Gold's daily close is 13:30 New York, before the 14:00 Fed statement. Gold FOMC tests in V2 phase 1, Stage 6, MAG-1 and the causal pilot used the wrong day's reaction. MAG-1 found it; the others were not rerun. | 1d7oe9 report, gfxqcj | **Yes** for V2-D4; weakens the rest |
| 8 | DVOL was called useless after an unlogged term blew up on a few crash days (median day was better). The logged form shows no gain; one-day options look much better. | 1d7oe9 V3, oy4oqu, mqm673 | **Yes**: implementation failure |
| 9 | "The move is gone when MINT detects it" rests on a ratio of 0.81 with a 95% range of 0.54 to 1.14. LAT-1 finds 92% of Bitcoin's extra risk still ahead at 9 minutes for scheduled releases. True for direction, not shown for size. | chal Stage 2, V2 review | Partly |
| 10 | "Zero edge" in MINT's news calls comes from 92 episodes in one falling market; about 780 are needed. | chal V2 review | **Yes**: inconclusive |
| 11 | The 54.7% four-hour reversal is real (I reproduced it) but earns +2.6 bp (error 1.2) before an 18 bp cost. "+7 bp net" came from 805 chosen trades with no error given. | 2s4rjn HYB-D | **Yes**: predictive, not profitable |
| 12 | HYB-1's deflated Sharpe of 0.986 is overstated: luck was measured only across near-identical versions (hurdle 0.45). V3's method gives a hurdle of 0.88 and a score of 0.86 for the same base rule. | 2s4rjn u3.json, final_btc.json | No |
| 13 | Stage 4 says volatility targeting helped gold, from Sharpe ratios with no error range. | chal Stage 4 | **Yes**: inconclusive |
| 14 | Carry Sharpe ratios of 4 to 9 leave out exchange failure and intraday margin calls. | chal Time Machine, ee9zkn | Yes: unconfirmed |
| 15 | Early ideas (65% confidence, breakeven stop, follow rules, gates) were chosen and shown on the same trades. A to D had no pass mark. | chal trial plan, V2 review | Yes: inconclusive |

Checked and sound: the reported numbers I compared with the JSON files matched. The one-day date fault in gold and dollar data was fixed and changed no verdict. The Bitcoin volatility tests rescored on five-minute data do not flip.
