# BOTTLENECK-1 report (23 Dec 2026)
Do the eight failures share one cause, and is there information MINT could get early enough? Rules: PREREG_BOTTLENECK1.md with 3 amendments, each committed before its tests ran. Code: step1.py (diagnosis), tests.py, check_review.py (own check of the review), review/ (reviewer's scripts). 17 forecasting and 5 money p-values, Holm inside each family. Paper only; new downloads and reads are cut before 2025-07-01. M1, M3 and M4e also use the shared gold and T-bill loaders, which still read whole files and then cut them (see RECOVERY-1).

**Nothing passed. No profit gain was found and MINT stays as it is.**
## Diagnosis (descriptive)
Three bottlenecks, not one.
1. Timing: daily changes in 22 clues have an average rank correlation with price of 0.20 (Bitcoin) / 0.12 (gold) on the same day, 0.03 / 0.02 the next day, 0.02 / 0.01 over 5 days. None is detectable at 5 days (Bitcoin tests see about 0.09 and up).
2. Lopsided profit: the best five trades earn 110% (Bitcoin) / 133% (gold) of all profit. A filter that skips trades must be right 70% / 80% of the time to break even in raw points; the reviewer finds about 60% / 67% at equal risk.
3. Too few bets: about 15 Bitcoin and 1 gold trades a year. A clue of 0.05 needs about 50 years to prove at 50 separate bets a year, 2.5 years at 1,000.
Illustration only: in a made-up market fitted to Bitcoin a 30-day rule has Sharpe 0.88, the best on/off cut-off on prices 1.12, perfect knowledge 2.46. The fit is unstable. Gold shows no separate trend state. Ten coins do not follow Bitcoin's hour late (-0.05).
## Tests
| Test | Result | Verdict after review |
|---|---|---|
| N1 gold miners' own part | rho +0.056, p 0.013, Holm 0.20 | Lead, forecast only |
| N1r same in silver, oil, copper, older gold | +0.038, p 0.015, 4 of 4 right | supports N1; 0.031, p 0.05 without older gold (reviewer) |
| M1 money on gold | -3.1 pts/yr | fails: costs |
| N2 Bitcoin stocks | +0.026, p 0.25 | fails |
| N3 trend funds, gold; M3 | +0.017, p 0.23; -3.9 pts/yr | fails |
| N4 trend funds, Bitcoin; M4 | +0.069, p 0.014, Holm 0.20; +5.5 pts/yr (se 3.0), Holm 0.16 | weak lead, probably look-back luck |
| N4c, N4x coins | +0.051; 0.001 after removing the market | not independent of N4; fails |
| N4e 22 funds; M4e | +0.025, p 0.014; -1.6 pts/yr | weak lead; fails after costs |
| N4f 26 other markets | +0.017, p 0.005; +0.012, p 0.11 on years the funds do not cover | met its rule, marked down |
| N4s trend against other look-backs | +0.020, p 0.022 | no support: neighbours fail |
| M4c 131 coins | +0.5 (se 1.4) | fails |
| N5 funding deadlines | +0.026, p 0.024, sign flips between halves | fails; 2 basis points |
| N6 double-size funds at the close | +0.038, p 0.22; 0.048 before the funds existed | fails |
| N7, N8 early warning | log loss worse, p 0.95 / 0.94 | fail; N8 has little data |
| N9 CME premium | +0.002, p 0.48 | fails |
| N10, N10b two-state model | -36; -4.7 pts/yr | invalid as tests |
## What broke the trend-fund clue
Moving its look-backs by a few days removes it: 20/60/120/240 days gives 0.003 on Bitcoin and -0.008 on the funds; 30/91/182/365 gives -0.029 on Bitcoin and -5.0 pts/yr. Trend funds use many look-backs, so a real flow would not vanish. "Forced trading" is not supported. Honest expectation for M4: about zero.
## Faults and disclosures
- N8 (and one clue in N7) first ran with US-market clues blank because of a weekend gap. Fixed and rerun after the review; verdicts unchanged. First outputs kept as `*_first.json`.
- N10's model locked on to jump days. The corrected N10b sat on its limit, so neither tests the best price-only rule.
- "Fresh data" in amendment 3 was too strong: after 2007 the funds already hold several of the 26 markets.
- The one-day versions of N1 and N2 had been seen in step 1. M1 was rewritten once (entries only while the trend is on): -3.2 before, -3.1 after.
- Amendment 3 was committed in the same command that then ran its tests.
- The first Yahoo download had summer dates one day early for the dollar index and CME future; found because the dollar seemed to lead gold by a day (-0.24), fixed before any test.
- Not checked by the reviewer: N2, N5, N6, N9, recomputation of N4c, N4x and M4c.
- AP chose "No income tests for now" at 10:12 UTC: no income idea was tested.
