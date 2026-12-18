# Stage 2: does news intelligence add tradable value? (research only)

Nothing here changes MINT's forecasting engine, the paper-trading engine or the frozen trial.
Run: `python research/stage2/fetch1m.py`, then `python research/stage2/event_study.py` and `python research/stage2/directional.py` (minutes on 4 CPUs).

## Data and what could not be verified
- Events: MINT's own `data/seen_events.json`, 9 Nov - 18 Dec 2026. 370 events after removing 7 market-triggered ones, grouped into 234 independent 2-hour episodes per asset. 304 live forecasts (re-judged ones excluded).
- Prices: Kraken Futures 1-minute candles for both assets (60,826 bars each).
- Publication times come from news feeds and cannot be independently verified. They were tested indirectly: moves do not rise before the stated time (ratio 0.90 in the hour before), so the times are not obviously late.
- Consensus expectations: not available. GDELT (historical news) refused every connection, and the repo's calendar has only a few forward dates. So "surprise vs news" could only be tested with a headline-wording proxy (7 events): inconclusive.
- Only 5.5 weeks, in one mostly falling market. 48-hour windows overlap, so the confidence ranges for long horizons are somewhat too narrow.

## Findings
Abnormal move = |price move| after the event / median |move| at the same clock time on other days (1.00 = normal); ranges are 95% by episode.

1. Market movement around MINT's news, all events: 1h before 0.90 [0.76, 1.07]; first 15 min 1.01; first hour 0.99 [0.84, 1.16]; 4-24h 0.98. Nothing unusual.
2. By category (8 categories, first hour and 4-24h): none significant in the first hour. Only G4 (central-bank gold buying), 4-24h: 1.68 [1.03, 2.50], 19 episodes. With 16 tests, one hit this size is likely by chance; test it on fresh data.
3. AI-rated "high impact" events: first hour after publication 1.38 [1.11, 1.71] (80 episodes); hour before publication 1.03. These events are real market movers. But first hour after MINT's detection 0.81 [0.54, 1.14], and 1-24h after detection 0.85. The move is over before MINT can act.
4. What is left at detection: median 13% of the next-24-hour move is already done. After detection, movement is at or below normal (0.88).
5. Direction by horizon (15 min to 48 h), measured against always-down on the same episodes: before Dec 1, +0.0 to +0.24%, all ranges include 0. Untouched December test: 0.00 to -0.52% per trade, all ranges include 0. News direction adds nothing beyond the market's drift at any horizon.
6. News plus market context (logistic, trained before Dec 1, tested on December, 103 episodes, 24 h): Brier skill market-only -0.003, news-only -0.008, combined +0.024; hit rate 52%. Too small to call an improvement.
7. Abstention: the best filter chosen on the training period (MINT direction, AI impact high and detected within 1 h, 48 h) failed on the test: hit 44% vs 49% by chance, net per trade +1.86% [-1.10, +5.27] (just market drift). Always-down earned +1.94% per trade on the same December episodes.

## Compared with Stage 1
Stage 1: market state alone has no skill after costs (break-even hit rate 56% Bitcoin, 60% gold at 24 h).
Stage 2: MINT's news stream does not add skill on top of that at the speed MINT runs. The only real news effect (high-impact events) happens in the first hour after publication, before MINT detects it.
