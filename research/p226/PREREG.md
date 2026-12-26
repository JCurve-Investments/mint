# Project 226: every unresolved MINT idea, measured with one yardstick. Rules written 24 Dec 2026, before any new test
AP's request of 24 Dec 2026, 03:40 UTC. Paper research. No earlier file, model, portfolio, running test or validation mark is changed.
## Seen before writing
All earlier reports and the 338-row matrix. The bench was checked with: best MINT rebuilt (26.7 points a year from 20 July 2015, risk 14.2, as before), MINT's rule on made-up prices (link .95 with the real Bitcoin book), perfect foresight (pays when on time, loses when one day late), 30 noise clues (average -2.3 against equal exposure). No entry's result was looked at.
## Scope
The 226 rows of MINT_resurrection_matrix.xlsx whose verdict is "inconclusive" (204) or "promising but unconfirmed" (22). Every code gets one file in teams/<team>/entries. The master list is out/master.csv; a script fails if a code is missing.
## Hard rules
- Nothing dated 2025-07-01 or later is requested or read. Logs of running paper tests are not opened for results.
- All Bitcoin and gold history to June 2025 is used history: results on it are **estimated**, never confirmed. **Supported** needs evidence not used before for that question. **Confirmed** needs forward days after a frozen rule. No entry can become confirmed in this project.
- A clue acts only after it was public; the bench adds the trading delay. Costs per side: Bitcoin .10%, gold .05%, funds and shares .05% (.03% for index futures), futures and currencies .04%, other coins .15%.
- Each entry gets ONE primary test: the registered rule of the original study, or the stated correction, with settings fixed from the original study or from first principles, written in the team's PLAN.md and committed BEFORE its outcome is computed. Neighbouring settings are shown as a robustness range; the best neighbour is never quoted as the result. Further uses of the same clue are secondary and labelled "chosen after looking".
- An identical earlier computation may be reused after its number has been checked against the stored file; it is labelled "reused".
- Failed, abandoned and broken attempts are listed.
## Yardstick (bench.py)
Primary number: extra points a year against best MINT on the same days, after costs, at equal risk. Also: raw points; error and 90% range (block bootstrap, 91 days); chance of seeing +.1, +.5, +1, +2, +3, +5 and the entry's own size; doubled costs; one day late; without best year; same-exposure twin; daily drawdown; bull, bear, sideways, calm, stormy; share of the best months kept; turnover; money used. Income streams are held at 20% of MINT's risk. Clues use fixed formulas (policy in bench.py).
## Laboratory
lab_clue hides a clue of strength 0, .03, .07, .15, the entry's own measured strength, a reversing one and a fading one, with delay, doubled costs and crashes. lab_price runs price-only rules on made-up prices. Practice worlds: real 60-day blocks. Final exam: another maker and other seeds (7,000,001 and 7,500,001), used for the reported numbers and never for choosing settings. The lab shows what a capability would be worth; it is never evidence that the market contains the clue.
## Verdicts, by script from the numbers (final/verdict.py), one for each entry
1. Confirmed improvement: a completed forward test. 
2. Promising historical improvement: gain above 0 with its whole 90% range above 0, and still positive at doubled costs, one day late and without the best year (tests that do not apply are left out).
3. Small potential improvement: estimate above 0 and at most 3 points, still positive at doubled costs; range includes 0.
4. Useful risk or forecasting capability: a forecast better than its baseline (one-sided p below .05) on evidence of at least two separate periods or markets with the same sign, without a money gain that meets 2 or 3.
5. Inconclusive: everything else with a range that includes gains.
6. Data-blocked: the question cannot be measured with data we can get free.
7. Genuinely rejected: the upper end of the 90% range is at or below 0, or (forecast only) at or below 0 link. **A small gain is never a reason to reject.**
The audit's stricter rule (upper end below +1 point AND at least 50% power) is kept and shown in its own column, unchanged. Holm and false-discovery corrections run over all primary p-values together. Nothing is approved for MINT unless it also meets the earlier validation marks.
Ranking: shrunken estimate (empirical Bayes over all entries with a money estimate: noisy results are pulled toward the average) and strength of evidence, shown separately.
## Combination test, fixed now
Uses each entry's saved daily account series. (a) Fixed selection: entries with verdict 2 or 3. Reported only as an optimistic, selected-in-hindsight figure. (b) Honest version, the headline: each January the engine sees only earlier years, takes one entry per family (highest shrunken gain so far, above 0, at least 2 years of history), adds their differences to MINT with equal weights and total added risk capped at 30% of MINT's, and is judged on the following year, 2019 to June 2025. (c) Placebo of equal complexity: the same engine fed with the same difference series shifted in time by random amounts of at least 200 days (200 draws). (d) Overlap: links between the differences, number of independent bets, and the sum of single gains against the measured joint gain.
## Independent review
Two reviewers who did not build the tests recompute a sample with their own code: timing, profit maths, risk comparison, lab realism, power, independence, overfitting, other explanations. Their corrections are applied before the report and listed.

## Amendment 1, 24 Dec 2026, after the six teams' results were seen and before the combined test
- **Sizing fault in bench.add_stream** (found by three teams): books that are idle most days get far more risk than the 20% written here, because their quiet days shrink the measured volatility. final/verdict.py therefore measures the added risk of every income stream (spread of new minus MINT, over MINT's spread) and scales the added part down to .20 where it is above .25. The entry files keep the first number; the table shows the corrected one.
- **Rejection made harder, not easier.** Rule 7 looked only at money. Our fixed formula for using a clue costs about 2 points even when the clue is neutral, so a negative result can be the formula's fault. An entry is now rejected only if its money range ends at or below 0 AND its forecast, when one was measured, does not point the hypothesised way (one-sided p at or above .50). If the forecast points the right way it stays "inconclusive" with the note "fails in its original use". The count under the first wording is shown beside it.
- Entries already inside the best MINT are judged on the ablation (MINT with against without them) and marked "already inside, 0 extra".
- Zero error means nothing traded: inconclusive, never rejected.
- Combination: streams that already sit inside MINT are not added again.

## Amendment 2, 24 Dec 2026, after the first combined run
The registered placebo (series shifted in time) is not free of intelligence: a shifted income series keeps its average profit and loses its link with MINT, so it diversifies better than the real one. It came out at +3.3 against -0.2 for the honest engine. It stays in the output. A fairer copy is added: every entry's difference loses its average return beyond its link with MINT (its alpha), then MINT and all differences are redrawn together in 91-day blocks (same links, risks and engine, no skill). The honest engine and its rule are unchanged. A first version removed the equal-risk gain instead of the alpha and came out at +2.1; that is not skill-free either, because an entry that breaks even alone still helps when many are mixed. It was replaced.

## Amendment 3, 24 Dec 2026, after the two independent reviews
Applied through final/overrides.json, each with its reason: three corrected numbers (CARRY-K8, FUNDING-PARK, ANT-GAP), 24 rejections moved to inconclusive, 7 capability claims and 2 promising labels taken down. Shrinkage refitted with one consistent model. Forecast p-values now also corrected for many tests. Hindsight and its luck benchmark use one picking rule. Laboratory gains are shown for both makers. Known and left: gold clues known on a Friday or Saturday act one session early in bench.py (effect -.06 to +.18 points in 17 entries checked, no verdict changes).
