# TECH-1: chart patterns and professional quant methods. Rules, written 23 Dec 2026 before any result
AP's request of 23 Dec 2026, 16:05 UTC. Paper research only. No file, portfolio or running test of an earlier study is changed. Runs beside EDGE-1 (new information, big-winner models, learning across markets, order placing), which keeps those questions.
## Hard rules
- **Locked data:** nothing dated 2025-07-01 or later is requested, read, printed or plotted.
- **Known at the time:** a decision made at a close uses only that close and earlier. A peak or trough exists only once it is confirmed. Trades are filled at the next open; if a market has no usable opens, at the next close.
- **Practice and exam are apart by market and by time.** Practice = markets with role p, before 2015 (coins of set P before 2022). Exam = markets with role e, 2015 to June 2025 (coins of set E 2022 to June 2025). Coins are dealt into P and E by a fixed hash of their name. Bitcoin and gold are in neither: they are a separate exam of transfer. All settings are chosen in practice only. The exam is opened once.
- The exam markets were not used by earlier MINT studies (shares, funds, currencies), except coins, whose prices served trend, dip and strong/weak studies. No earlier study used any market for chart patterns.
- **Costs per side:** shares and funds 0.05%, futures and currencies 0.04%, coins 0.15%, Bitcoin 0.10%, gold 0.05%.
- **Overlap:** months are resampled whole (all markets in a month together); 10,000 draws. **Many tests:** Holm at 5% inside each family below; raw p always shown.
- Shares are today's survivors, so raw share returns flatter buying. Every pattern result is therefore measured against the same market group on the same days.
## Family A: the 16 formations (16 tests)
Engine: volatility-scaled turning points (causal zigzag) and geometric rules, written down in patterns/detect.py. Each formation has a stage 1 (shape complete, no breakout yet) and a stage 2 (close beyond the line in the textbook direction). Also recorded: breakouts the wrong way.
- Outcome y = textbook direction x log move from the fill over 10 sessions, divided by past volatility x sqrt(10), minus the same day's average of its market group, minus what a regression on ordinary trend and volatility facts expects (5, 20, 60, 250-day returns, distance from the 250-day high and low, volatility against its year, new 20-day and 55-day high or low that day). The regression is fitted in practice. So y is what the *pattern* adds beyond trend and a plain breakout.
- **Test:** mean y > 0 at stage 2 in the exam, one-sided. **Pass:** Holm p < .05, same sign at 5 and 20 sessions, same sign in practice, and positive after costs without the subtraction.
- Shown for each: how often the move goes the textbook way (against the base rate), how often a target of 2 volatility units comes before a stop of 1, share of false breakouts (close back inside within 5 sessions), stage 1 result, delay cost, large winners (top tenth) share.
- **Validity checks, before the exam:** patterns drawn into noise must be found (at least 80%); price series with shuffled daily returns show how many "patterns" appear by pure chance; no result may change when future bars are cut off (tested bar by bar).
- **Second opinion:** the kernel-smoothing recognition of Lo, Mamaysky and Wang (2000), their 10 formations, with their information test, on the same split (family A2, 10 tests, own Holm).
## Family B: context (6 tests)
One model per claim, trained in practice, examined once on exam markets. Score = rank link of the forecast with y, resampled by month.
- B1 linear model of context (volume, volatility, liquidity, trend strength, market trend, breadth, shape quality) for "does this breakout work"; B2 the same with trees (interactions); B3 false-breakout detector (AUC inside a year > .5, and better than a volatility-only detector); B4 picture or sequence reader (convolutional net on 60-bar charts, Jiang, Kelly and Xiu 2023) on all days, against a model with ordinary trend facts; B5 large-winner detector: top tenth against bottom tenth (not merely spread); B6 independence: gain of all formations together over trend facts.
- Bitcoin and gold context that only they have (funding, taker buying, options, dollar, yields, news counts) is tested on their own pattern events only if at least 100 independent events exist; otherwise reported as "too few cases".
## Family C: quant methods (Holm inside the family; at most 8 tests), quant/PREREG_QUANT.md
Written by the quant investigator before results, only for methods not already tested by MINT.
## Family D: clones
Only for a capability whose practice result is positive with raw p < .10 on practice markets held out by time. Clones that fail in made-up worlds with a planted effect are not sent to the real exam.
## Family E: money (one test per version)
Baseline = version 1 with the four-part Bitcoin split (`best()` in research/three/base3.py) and today's rule-based MINT. Versions: technical, quantitative, contextual, adaptive, combined. A part enters "combined" only by passing its own family. Failed parts are still shown, labelled failed. Equal risk, after costs, 2016 to June 2025 and 2023 on; gain with 91-day block bootstrap, worst fall, Sharpe, share of profit from the best five trades, each year.
## What counts as proven
Hypothesis (not tested or only practice) < historical evidence (passes the exam) < proven forward (passes on days after the rule was frozen). Nothing here can reach the third level today.
## Amendments
Dated and committed before the run they cover.
### Amendment 1 (23 Dec 2026, after the literature review and the detector checks, before any pattern outcome was calculated)
- Detector checks (counts only): shapes drawn into noise are found 78-100% of the time (first drawings of two shapes were too flat to be clear examples and were redrawn; the symmetrical triangle's tolerance was widened from .20 to .15); 0 of 13,217 shapes changed when later bars were removed.
- Added for comparison: "plain breakout" = first 20-day high or low in 10 sessions, with no shape needed.
- Shown beside each result: average by group and day first (many markets break out together), 1 session, mirror image read together, one day later. Descriptive.
- The picture reader (B4) is compared with a model holding 5-day reversal, volatility and liquidity, and judged after costs too.
- Family C is finished (0 of 8, quant/REPORT_QUANT.md), so the quantitative and adaptive versions in family E show failed parts only.
- An outside report on the same brief, sent by AP at 16:28 UTC, found too few pattern events on Bitcoin and GLD alone (13 and 14 confirmed days). This study answers that with 800 markets. Its result that chart features worsen probability forecasts is checked independently in family B.
### Amendment 2 (23 Dec 2026, after all practice runs, before any exam outcome was calculated)
Practice results are in patterns/out/*practice.json. What the exam will run, frozen:
- **A:** as registered, 16 tests. **A2:** ten Lo-Mamaysky-Wang shapes, own Holm.
- **B (6 tests, Holm):** B1 and B2 rank link with the pattern's own result; B3 false breakouts; B4 picture reader's rank link beyond the number reader; B5 big runs against big losses; B6 formations beyond trend facts.
- **Fault found in B3:** "back inside within 5 sessions" depends mechanically on how far the breakout day went. In practice the AUC was .719, but .710 comes from volatility and the size of the breakout day alone. B3 is therefore judged by its gain over that simple rival. **Fault in B5:** raw 60-session runs favour buying shares, so runs are now measured against the group and trend facts.
- **D clones:** practice p < .10 admits recognition (.004), fakeout (.074), quant (<.001) and combined (.004). Continuation (.27), winner (.24) and context (.38) do not qualify; they are shown uncounted. 4 tests, Holm. In made-up worlds the clones found a planted link of .10 in 6 of 6 worlds, .06 in 3 of 6, .03 in 0 of 6, and raised 1 false alarm in 6. **So a failure rules out only links of about .1 (planted) and above in samples of practice size; the exam is about three times larger.** Bitcoin and gold are scored separately with the same frozen clones.
- **E money, on Bitcoin and gold:** own position added to the best system: 25% of the usual volatility-scaled size in the textbook direction for 10 sessions after each confirmed breakout (gold filled a session later). Technical = all breakouts. Contextual = only those in the top third of the combined clones' practice scores. Quantitative = Q3 trend blend (best in practice), adaptive = Q7 expert learning, both from quant/. Combined = every part that passed its own family; if none, it equals the baseline. 4 tests, Holm. Neighbours: 5 and 20 sessions.
- Also shown, not counted: the same pattern positions as a portfolio over all exam markets.
