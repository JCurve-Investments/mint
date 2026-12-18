# Audit: MINT website "accuracy score" (2026-12-18, read-only; nothing on the site was changed)

**Displayed.** The homepage shows "59% accuracy score" next to "Lazy guess (always down) 59%", with the note "MINT is not beating the lazy guess yet".

## Reproduction: correct arithmetic
I recomputed the figure independently from `data/seen_events.json` (main at 8e45ae187), using news events with a final verdict:
- **Counts:** 288 judged = 107 HIT, 88 MISS, 20 PARTIAL, 73 NO CLEAR MOVE.
- **Score:** (107 + 20) / 215 = **59.1%**, which matches the site exactly.
- **Lazy guess (always down), judged the same way:** **59.4%**, which also matches.
- **No hindsight contamination:** none of the forecasts flagged "made after the event (re-judged)" are in the score.

## How the figure flatters MINT (all true, but easy to misread)
| Issue | Effect |
|---|---|
| PARTIAL (right way, but too small or too short) is counted as a full HIT (`PARTIAL_CREDIT = 1.0`) | Strict hit rate is **49.8%**; with half credit for partials it is 54.4%. A "too small" move usually does not cover trading costs. |
| NO CLEAR MOVE (73 forecasts, 25% of judged) is left out of the denominator | The headline describes 75% of forecasts, not all of them. |
| No uncertainty shown | 59% on 215 forecasts is ±6.6 points (95%), so it is statistically indistinguishable from the 59% lazy guess. |
| 76% of forecasts say "down" in a falling market | Down-bias earns points while prices fall. Bitcoin: MINT 61.6% vs always-down 64.7%. Gold: 56.9% vs best lazy guess 57.0%. |
| Calibration | Forecasts stated at 75%+ were right 37.5% of the time (n=8); 55-65% forecasts were right 48.6%. Stated probabilities overstate confidence. |
| Trend | Weekly score vs lazy guess: W47 79% vs 74%; W48 50 vs 48; W49 64 vs 63; W50 52 vs 62; W51 51 vs 51. Since early December MINT is at or below the lazy guess. |

**Fair to MINT:** the site already shows the lazy-guess comparison and states plainly that MINT is not beating it. That is the most important honesty check, and it passes.

## Recommended display changes (NOT made; they need your approval and touch MINT's site, not paper trading)
1. Headline the strict hit rate, or show both: "50% exact · 59% including partial".
2. Add the uncertainty range (±7 points) and the number of NO CLEAR MOVE forecasts.
3. Show the lazy-guess comparison per asset.
4. Add a note that stated probabilities are not yet calibrated.
