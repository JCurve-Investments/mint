# DRAWDOWN-1: can MINT fall less without earning less? Rules written 24 Dec 2026, before any protection was scored for this study
AP's brief of 24 Dec 2026, 09:35 UTC. Paper research. No existing model, portfolio, forward test, record or frozen file is changed. Nothing dated 2025-07-01 or later is requested or read. No paid source. No uncovered option selling.
## Seen before writing
All earlier studies; the rebuilt engine's own results (dd.py: 25.1% a year, Sharpe 1.70, fall 10.7% for 2020 to June 2025 with all identified costs, daily resets; 29.1%, 1.86, 16.3% from October 2015); the split of its 19 falls of 4% or more (phase1/); the engine with 60% of the holding; and one ablation made while testing the ruler: without the existing brake (half size once a book is 15% below its peak) the worst fall is 22.6% instead of 16.3% and return per point of fall is lower (p .71), while on 185 other markets the brake slightly hurts (+.014 without it, error .009). No other protection was scored.
## The one question
MINT with a share of its money moved to T-bills already falls less. A protection counts only if it beats that. The ruler is therefore **return above T-bills per point of worst fall** (rpf), which holding less cannot improve.
- Primary number of every test: `fair()["rpf_gain"]` on October 2015 to June 2025, with its one-sided p from 2,000 paired histories (91-day blocks). Shown beside it: worst fall at MINT's own yearly return, yearly return at worst falls of 5, 7.5 and 10%, gain at equal volatility with its error.
- Second evidence, same rule unchanged: `panel_test()` on 10 coins and 175 funds, futures, indexes and currencies. Team 3's streams use their own other-market evidence instead.
- Third evidence: the laboratory of Team 5 (made-up markets). It can show weakness, never prove an edge.
- Robustness, always: doubled cost, one step late, both halves of history, neighbouring settings (all shown, none chosen), share of the best months kept.
## Limits known in advance
One history of about ten years holds about six independent large falls. The bootstrap error of rpf is large, so a true improvement of 10 to 20% will usually NOT reach p < .05. Each test reports the smallest improvement it could have shown. An idea is never rejected for being small, and never called proven for looking good.
## Classes, by script
1. **Supported**: p below .05 after Holm over ALL primary tests of the study; gain above 0 at doubled cost and one step late; both halves above 0; panel (or its stand-in) not negative; not harmful in the laboratory.
2. **Promising**: gain above 0 with p below .20, above 0 at doubled cost, both halves not worse, AND second evidence above 0.
3. **Only holds less**: the worst fall is smaller at the rule's own size, but rpf gain is at or below 0.
4. **Harmful**: rpf gain below 0 and chance of being truly better below 20%.
5. **Unproven**: everything else.
At most 8 primary tests a team, fixed in teams/<team>/PLAN.md and committed before any outcome. Settings come from first principles, literature or the original study, not from a search. Anything looked at later is labelled so. Bitcoin and gold history to June 2025 is used history: even class 1 means "worth a forward paper test", not "proven".
## Combination, fixed now
(a) Combined-S: MINT plus every class 1 idea. (b) Combined-P: MINT plus every class 1 and 2 idea, one per mechanism, at registered settings, no weights fitted; labelled hindsight. (c) Honest choice: each January from 2019, the ideas (from ALL tests) whose rpf gain on earlier years only was above 0 with p below .20, one per mechanism, applied for the next year. (d) The same picking as (b) on skill-free copies (each idea's difference to MINT loses its mean, blocks redrawn), to show what luck alone gives. The frontier shows MINT resized, (a), (b), (c) and the theoretical limit for a given Sharpe ratio.
"New MINT" is proposed only from class 1. Class 2 may be proposed as a separate forward paper test.
## Independent check
A Devil's Advocate who built none of it rebuilds the engine's baseline and the best findings with their own code, attacks them from AP's six questions, and also looks for wrongly buried ideas. Corrections are applied before the report.
