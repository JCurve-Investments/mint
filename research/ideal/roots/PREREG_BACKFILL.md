# The clues that had too little history (written 23 Dec 2026, before any result)
AP asked what happened to the untested half of MINT's clues and to give them past data. Paper only, free data, nothing after 2025-06-30.
The first retrial asked for 500 days with a value. Release clues only exist on release days (12 a year), so they could never reach it. The fair test looks at releases, not days.
Clues, each rebuilt with a longer free history where one exists (stand-ins for the Kalshi versions, same idea):
- E1 CPI surprise: first-print monthly CPI minus the last Cleveland Fed nowcast dated at least one day before the release (from late 2013; Kalshi version from Aug 2022).
- E2 the same for core CPI.
- E3 heat gap before the CPI release: nowcast minus the mean of the last 12 monthly CPI prints then known. Decided before the release.
- E4 payroll surprise: first-print change minus the mean of the last 3 known changes (gold from Sep 2000, Bitcoin from Sep 2014; Kalshi version from Oct 2023).
- E5 Fed surprise: change in the 2-year Treasury yield on the decision day (gold from Aug 2000; Kalshi version from Feb 2024).
- E6 how much of the first reaction is still to come: (1 - lat_er_done_frac) x direction of the release-day move (existing values, 2020-2025; no longer history added).
Surprises are divided by the standard deviation of the earlier ones (at least 6). Outcome: Bitcoin / gold move from the first price MINT could really trade at after the value is known, over 1 and 5 trading days,
divided by 20-day EWMA volatility known at the start. E3 starts at the last tradable close before the release.
Test: Spearman rank correlation, two-sided. 6 clues x 2 assets x 2 horizons = 24 tests, Holm at 5%. A pass is a lead for version 2, not a pass for trading.
Shown beside it, not a test: correlation of each surprise with the release-day move itself, which MINT cannot trade. It tells whether the data is right and whether the information is already in the price.
Not rebuilt, with the reason: Kalshi widths, probabilities and reaction betas (the market did not exist earlier), options positioning (free trades start Nov 2024), hours since release (a clock time, not a clue), constant columns.
