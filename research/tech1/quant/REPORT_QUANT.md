# TECH-1 family C: quant methods, report (23 Dec 2026)
**None of the 8 methods passes. Smallest corrected p .88. Nothing here should change MINT or enter "combined".** Paper only, data to 30 June 2025. Rules: PREREG_QUANT.md (committed before any outcome, no amendments). Not independently reviewed.

Exam = 98 markets no earlier MINT study used (funds, indexes, futures, currencies), 2015 to June 2025. Gain in points a year at equal risk against version 1's gold rule on the same markets (10% risk); Q3 and Q8: yearly Sharpe of an income stream. In brackets: standard error. "Visible" = smallest effect the test could see. Bitcoin, gold, both: money against version 1's books (gain (se), p); historical evidence only, not counted. "Both" starts in 2016, gold alone in 2006.
| Method | Practice gain, p | Exam gain | p / Holm | Visible | Neighbours | Halves | Bitcoin | Gold | Both | Verdict and cause |
|---|---|---|---|---|---|---|---|---|---|---|
| Q1 1,453 rules, false-discovery control | -2.8, .81 | +5.8 (4.7) | .11 / .88 | 11.8 | +3.3 +7.2 | +6.2 +10.9 | -4.6 (5.7), .79 | -5.7 (3.0), .97 | -2.1 (2.7), .79 | fails: the exam gain is one market with a data fault (below) |
| Q2 jump model switches trend off | -1.0, .80 | -1.5 (1.4) | .86 / 1 | 3.6 | -1.0 +0.1 | -2.0 -1.0 | -5.4 (4.5), .89 | -1.0 (1.6), .73 | -2.7 (1.4), .97 | fails: switches late; trend already avoids most bad regimes |
| Q3 value and momentum stream | +.58, .02 | +.25 (.34) | .23 / 1 | .85 | +.27 +.03 | -.21 +.78 | +0.7 (2.1), .38 | -0.8 (1.2), .75 | +0.7 (0.9), .23 | fails: weaker than in practice, first half negative |
| Q4 partial trading, 40% of the gap a day | -0.3, .89 | -0.4 (0.3) | .85 / 1 | 0.9 | -0.5 -0.1 | -0.3 -0.4 | -1.7 (1.8), .83 | +1.0 (0.4), .02 | -0.2 (0.6), .65 | fails: few trades to save on, slower entry costs more |
| Q5 frog in the pan | 0.0, .48 | -0.1 (1.0) | .54 / 1 | 2.5 | -0.8 +1.1 | +0.9 -1.3 | +1.1 (4.4), .42 | -1.7 (1.0), .94 | -0.6 (1.2), .69 | fails: no effect seen in time-series form |
| Q6 52-week high | -1.3, .82 | -0.6 (1.5) | .66 / 1 | 3.9 | -1.8 +1.9 | +1.0 -2.5 | -7.7 (6.4), .89 | -3.0 (1.7), .96 | -5.1 (2.2), .99 | fails: another slow trend rule, not better |
| Q7 learning over 12 trend speeds | -0.4, .66 | +1.1 (1.6) | .25 / 1 | 4.1 | +1.1 +1.0 | +2.6 -0.6 | 0.0 (4.7), .50 | -0.9 (1.2), .79 | -1.2 (1.4), .80 | fails: learning adds nothing over an equal vote (-0.2, p .81) |
| Q8 currency carry stream | +.05, .43 | +.23 (.28) | .20 / 1 | .69 | -.08 +.18 | -.04 +.55 | - | - | +0.3 (0.8), .38 (20% of risk) | fails: income of 10.3 points a year mostly lost again on the exchange rate |

## What we learned
- **Rules do not persist.** Rank link between a rule's past result and its next year: .026 a year on average (t 1.1 over 11 years; .09 to .13 in 2015-18, about 0 since). The control kept nothing in 95% of market-years and **never kept a rule on gold**. On Bitcoin it kept nearly all rules in 2017-22: the 1,453 rules move together, so the choice is all or nothing.
- **Q1's fault:** 97% of its panel profit is the dollar against the Turkish lira. Spot prices leave out interest, and the lira paid about 15% a year more than the dollar. Without that market: -2.0 (se 4.1), p .69 (seen after the event). Not re-run as a correction: it can only lower a result that already fails. The reference book has the same omission on all currency pairs.
- **Slower trading on gold** (+1.0, raw p .02; neighbours p .04 and .04) is one of 69 uncounted Bitcoin and gold p-values (all versions) and does not hold on 98 markets. No claim.
- **Value blended into trend** (Q3's transfer form) gave +1.9 on the panel, p .10; practice -1.0. Not counted.
- **Power:** effects under about 1 point (Q4), 2.5 to 4 (Q2, Q5-Q7) or 12 (Q1), and Sharpe under .7 to .85 (Q3, Q8), cannot be ruled out. Bitcoin alone can only show 4 to 16 points.
## Checks and disclosures
- Reference signal through the new simulator equals `btc_books` and `gold_book` exactly (link with the engine's Bitcoin book .999). Signals for Q1-Q3, Q5-Q7 did not change when later data were cut off, 3 dates on 4 markets. Perfect foresight: Sharpe about 19.
- Made-up worlds (24 markets): Q1 kept 4% of rules in noise, 42% with a planted trend. The jump model finds planted regimes only weakly (link .29 with the truth). Neither it nor learning beat its simple rival there by a visible amount, so for Q2 and Q7 a failure says "of little use", not "no regimes exist". Q3 and Q8 had no planted check.
- Panel fills are at the next close, later than the master rule's next open, for both sides. RSX and ^MERV had no data. Index levels lack dividends; futures are Yahoo front contracts with roll jumps. Bad ticks were repaired by looking one day ahead, the same for every method.
- Emerging-market carry uses OECD interbank rates, not real forwards, at .04% cost. Q8's practice is the same currencies at an earlier time. Q8's rates may have been slightly revised.
- First output files were written to confidence/out by a path slip and moved; no earlier file was touched. Practice was started several times (path, speed, a half-saved file); settings did not change.
- **Tries:** 8 counted tests, 16 neighbours, 4 candidate speeds for Q4 in practice, 4 uncounted panel comparisons, 1 after-the-event check, plus Bitcoin, gold and both for each version (all p-values in out/target.json).
## Files
qlib.py, run.py (practice, exam, target), check.py, check_jump.py, after.py; out/*.json. Daily series: /tmp/e8/raw/tech1/quant_<version>.parquet, columns btc, gold, btc_ref, gold_ref. quant_q3 is the trend blend; quant_q3_stream and quant_q8* hold one column, stream.
