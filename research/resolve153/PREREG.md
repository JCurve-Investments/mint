# RESOLVE-153: the 153 ideas Project 226 left inconclusive. Rules written 24 Dec 2026, before any new test
AP's request of 24 Dec 2026, 07:34 UTC. Paper research. No earlier file, model, portfolio, forward test or verdict file is changed.
## Seen before writing
All Project 226 results (estimates, errors, links) for the 153 rows, its reports and both reviews. No new test was run.
## Why a repeat of the same money test cannot help
MINT's reward for risk is about 1.9 at about 14 points of risk. A stream that is independent of MINT with net reward for risk s is worth at best 14 x (sqrt(1.9^2 + s^2) - 1.9) points: s = .3 gives +0.3, .5 gives +0.9, .8 gives +2.3. Ten years of one account measure s with an error of .32, so an idea worth less than about +2.3 cannot be shown (80% chance, 5% test) from MINT's own history. More of the same is useless. Four things can help:
1. **Pooled evidence**: the same mechanism, unchanged, on many markets, older years or other assets never used for that question.
2. **The right translation**: a test that charges a useless clue 2 to 3.5 points for random resizing judges the formula, not the clue. Cheaper uses are named below.
3. **An equivalence test**: if the whole range of a well-measured edge lies below what costs require, the question is answered, although the money test of MINT was too noisy to say so.
4. **The idea's own comparison** (new part against old part), instead of the whole account against MINT.
## Hard rules
- Nothing dated 2025-07-01 or later is requested or read. Results of running paper tests are not opened. No paid or signed-in source.
- Bitcoin and gold history to June 2025 is used history: **estimated** only. Data never used before for that question, in any earlier study, is **new evidence**. Team plans say which data are new and why.
- Clues act only after they were public, plus one trading step. Costs a side: Bitcoin .10%, gold .05%, funds and shares .05%, index futures .03%, other futures and currencies .04%, other coins .15%. Doubled costs are always shown.
- Each idea: one primary test, settings from the original study or first principles, written in teams/<team>/PLAN.md and committed BEFORE its outcome is computed. Sign as in the original idea; never turned. Neighbours are robustness only. Anything chosen after looking is labelled so.
- **Reserve**: every team that searches or learns anything sets aside markets or years first, and opens them once, for a frozen rule.
- No verdict is forced. "Unresolved" is a valid result. No minimum size: a small gain is never a reason to put an idea in class 4.
## Registered translations (chosen from Project 226's made-up markets, not from real results)
- T1, separate book: the clue drives its own long/short position, rebalanced no faster than a third of the clue's horizon, held at up to 20% of MINT's risk. A useless clue costs only its trading.
- T2, proof gate: the clue acts only while its own past record (known then) has t above 2; else MINT is unchanged.
- T3, only-the-extreme: MINT's holding changes only in the outer 10% of past values.
One of these, or the original rule, is each idea's primary use. The others are shown as secondary.
## Numbers for every idea
Extra points a year at MINT's risk (gross, net, doubled costs); 90% range; reward for risk and worst fall of the new account; bull, bear, sideways, calm, stormy; Bitcoin and gold separately (or "not applicable"); marginal effect in the combined MINT; error, chance of seeing +.5 and +1; smallest gain seen 80% of the time; years needed; what evidence is missing.
Combined evidence: own-history and new-evidence reward for risk are pooled by inverse variance with a between-market spread of at least .15 added to the evidence from other markets, so other markets never count as if they were Bitcoin.
## Classes, by script (final/verdict.py)
1. **Confirmed profitable**: a frozen rule passes on data never used before, after costs, corrected (Holm) over all confirmatory tests of this project, AND own-history gain above 0, also at doubled costs.
2. **Promising, needs independent validation**: gain above 0, not negative at doubled costs, chance of being truly positive at least 80% after shrinking over all 153, and new evidence (where there is any) has the same sign.
3. **Risk management only**: not 1 or 2, and either a risk forecast better than its baseline (one-sided p below .05 after false-discovery correction, at least two separate periods or markets agreeing), or a smaller worst fall AND smaller average of the worst 5% of months than a twin with the same average holding, p below .05, agreeing on other markets.
4. **Unprofitable under realistic conditions**: (a) the upper end of the 90% range is at or below 0 both in the original use and in the registered translation; or (b) equivalence: the pooled edge is known well enough that the upper end of its 90% range is below what costs require in the cheapest registered translation, and Bitcoin's or gold's own number does not contradict it (difference below 2 errors); or (c) for a comparison of two versions, the upper end of that comparison is at or below 0.
5. **Genuinely unresolved**: everything else, with the exact evidence missing.
Stand-ins: a class 4 verdict reached only with a stand-in applies to the stand-in; the idea stays in 5 unless the stand-in was shown to be at least as informative.
## Combination, fixed now
(a) Honest engine, the headline: each January, earlier years only; every idea in translation form with at least two years; one per family; size = shrunken expected gain divided by its uncertainty (half the growth-optimal size), added risk at most 30% of MINT's; proof gate at t above 1. Judged 2019 to June 2025, against (b) the same engine on skill-free copies (each difference loses its alpha, 91-day blocks redrawn together). (c) Class 1 and 2 ideas together, labelled hindsight, against the same picking among skill-free copies. (d) Combined costs after netting trades, conflicts, overlap of signals, share of MINT's best months kept.
"Improved MINT" is proposed only if (a) or a confirmed idea supports it; otherwise the comparison is shown and the proposal is "no change".
## Independent audit
A Devil's Advocate who built none of the tests rebuilds the strongest findings and the combined test from raw data with their own code, tries to break the class 4 verdicts as well (wrongly buried ideas), and their corrections are applied before the report.
