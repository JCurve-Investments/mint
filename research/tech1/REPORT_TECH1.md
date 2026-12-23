# TECH-1: chart patterns and professional quant methods, report (23 Dec 2026)
**None of the 16 patterns, 8 quant methods or 5 combined versions improves MINT. MINT is unchanged.** One forecast test passed on other markets (a network that reads 60-bar charts); it does not carry over to Bitcoin or gold. Paper only, nothing dated after 30 June 2025. Rules: PREREG_TECH1.md (three amendments), quant/PREREG_QUANT.md. Review: review/REVIEW.md (it covers everything except the runs of amendment 3).

## Results
| Family | Data | Result |
|---|---|---|
| A 16 formations | 497 exam markets, 33,658 breakouts, 2015 (coins 2022) to June 2025 | 0 of 16. Best: falling wedge +.056 volatility units, p .016, Holm .25; +0.98% a trade after costs. All 16 pooled +.020 (se .009, p .014), -0.09% after costs; plain 20-day highs +.014 |
| A2 shapes of Lo et al. | same | rectangles change the spread of results, not the average (a volatility effect, per review) |
| B1, B2 patterns with context | same | link -.003, -.001: nothing |
| B3 false breakouts | same | AUC .722 against .716 for the size of the breakout day and volatility; gain vanishes with formation and group known; no profit |
| **B4 picture reader** | same, weekly | **link +.0206 (se .0044), +.020 beyond the numbers.** Practice only +.0035. Best tenth minus worst tenth after costs: shares 0.00%, coins -0.37%, other markets +0.12% a trade (+0.07% without futures) |
| B4 on Bitcoin, gold | every day 2015 on | link +.003 (se .033), -.002 (se .035) |
| B5, B6 | same | big winners -.004; formations beyond trend +.008, p .09 |
| C 8 quant methods | 98 markets | 0 of 8, smallest Holm .88 |
| D 7 clone families | same as A | best +.0185 (quant forecast, p .015, Holm .062); no transfer to Bitcoin or gold |
| E versions against the best system | 2016 to June 2025, equal risk | technical -0.31, contextual -0.56, quantitative -0.35, adaptive -1.19, combined -0.43 points a year; all Holm 1 |

## Disclosures
- 49 counted tests in six Holm families, plus hundreds of uncounted p-values. Only B4 would survive a correction over all.
- "Combined" was run after the exam (amendment 3) and was not separately reviewed.
- Firm: trading all 16 together does not pay on shares and other markets (upper limit about +0.1% a trade). Not firm: single formations (limits up to about +0.7%). Money differences under about 2 points a year are invisible.
- Bitcoin 86 and gold 249 breakouts: too few to judge. Today's listed shares, funds and coins are used, so markets that died are mostly missing.
- 40 of 252 exam coins had under 300 days and were dropped. The detector is loose: about 8 of 12 drawings looked convincing to the reviewer. Shapes turn up about as often in shuffled prices (.89).
- NBER, SSRN and journals were unreachable: most classic papers were read as abstracts.
- Now spent: all exam markets and periods in universe.py for price-shape ideas.
