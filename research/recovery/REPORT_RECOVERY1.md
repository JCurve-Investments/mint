# RECOVERY-1 report (23 Dec 2026)
Why the eight EIGHT-1 ideas failed and whether any can be rescued. Rules: PREREG_RECOVERY1.md (committed before any correction ran). Diagnosis: `diagnose.py` (descriptive). Corrections: `correct.py`. Reviewer's scripts: `review/`. My check of the review: `check_review.py`. Numbers: `out/*.json`. Paper only.

**Nothing was rescued as a trading rule.** Haki stays a promising forecast of move size without a profitable use. The combined system is unchanged (version 1 + SPLIT-1).

## Corrections (8 p-values, Holm)
| Test | Fault corrected | Result | Verdict after review |
|---|---|---|---|
| R1 Poker | only 13% of buys were 20-day breakouts, clues used one at a time | 301 true breakouts, joint model rho +0.044, p 0.26, AUC 0.527 | insufficient evidence |
| R2 Byakugan | liquidations on one coin | 10 coins, slope +0.03, p 0.35; following loses 0.9% a trade | taker flow flawed; the rest insufficient evidence |
| R3 L / Dark Souls | fixed wait instead of "behind or ahead" | 131 coins -1.28 pts/yr (se 0.87), 1 of 8 years, 27 of 87 coins; Bitcoin +0.9 (se 1.3), gold -0.9 | fundamentally flawed as designed |
| R5 Haki | same-asset, same-years evidence | ETH QLIKE +0.0129 (5.4%), p 0.015, Holm 0.106 | promising, forecast only |
| R6a, R6b Shikamaru | edge estimate too high, cash return missing | BTC -8.1; gold +0.07 (se 1.5) pts/yr | flawed on BTC; insufficient on gold |
| R7 Pokemon | abrupt switching | ETFs, continuous weights +0.09 (se 0.55), p 0.44 | insufficient evidence, leaning to no effect |
| R8 Subaru | frozen knowledge | refit +0.0162 QLIKE, Holm 0.014 | passes by letter, marked down: see below |

## Independent review
No look-ahead or coding fault that explains a failure. R5, R8, H2, R2, R3 (BTC), R6a, S1 and R7 were recomputed and match. NOT checked: R1's score, R6b, R3 gold, the d7/d8/d12 numbers, K1/K2/U1/U2, the combined system, and the origin of the 1-day implied volatility file. Changes accepted:
- R8 is one level reset after March 2020, not learning. Own check: level refresh alone +0.0152; full refit beyond that +0.0010 (p 0.36); without March 2020 in training +0.0038 (p 0.26). The reviewer finds -0.0030 on ETH (p 0.70).
- R5 is the same effect in a sister market in the same years: daily gains correlate 0.73, nothing left after removing BTC's part (p 0.63).
- H2 (EIGHT-1) goes from "proven" to "promising, probably real": +0.0118, p 0.024 without the crash in training.
- "Waiting makes you pay up" is a selection effect: over all trades the price rises 0.11% in 12 h. The ahead/behind gap reverses on other coins.
- The planner's stated fault was not the cause: correcting it made the result worse. Forced to zero with the trend off it still loses 1.6 (se 1.0).
- "Perfect foresight of size adds nothing" becomes "no detectable benefit": +1.9 (se 2.9).
- "Wrong sign" for liquidations becomes "no effect found". Pokemon's early success being luck is not proven.

## Disclosures
- The prereg says 9 p-values; 8 exist (R4 was not needed; R6 counts two).
- `correct.py` was first committed together with its results; the prereg alone was committed before.
- R1 first returned NaN (missing outcomes, then dropped). R7 first ran on the wrong ETF list (+0.07) and was rerun on the registered one (+0.09).
- EIGHT-1's H2 was registered as ridge and coded as plain least squares, without an amendment. The reviewer's ridge gives the same +0.0175.
- **Locked data.** EIGHT-1 said nothing on or after 2025-07-01 was requested. That is too strong. The shared loader (`timemachine/data/pit.py:_read`) reads whole store files, which run into 2026, and then cuts them; `filter1.py` does the same with gold bars to 30 Sep 2025, a file that was also downloaded whole here. No locked price was found entering any result and no number changes. Future builds should cut the files before reading.

## Combination
No correction added profit, so there is nothing to combine. Version 1 + SPLIT-1 stays as in EIGHT-1: 25.6%/yr, worst fall -10.6% (2020 to mid-2025, in-sample); plan for about 1 point a year over the hybrid. No running portfolio was changed and no change is proposed.
