# EDGE-1: common rules (23 Dec 2026, before any result)
AP's request of 23 Dec 2026, 15:29 UTC, "Predictive Intelligence Breakthrough Investigation". Four investigations: inv1 new information, inv2 big winners against big losers, inv3 learning across markets, inv4 cheaper execution. Then a Devil's Advocate and an integration test.
## Hard rules
- Paper research only. Locked data: nothing dated 2025-07-01 or later may be read for analysis, printed or plotted. Request end dates of 2025-06-30, and cut again when reading.
- Point in time: every clue is used only from the moment it was public, with its real delay. Say when a source is revised later and how that was handled.
- New information only. Read "Already used" below. An old idea may return only with a different hypothesis, data set or method that answers why it failed, written down first.
- Before looking at any outcome, write PREREG.md in your folder (mechanism, why it may not be priced in, clue formula, delay, horizon, sample, statistic, pass mark, neighbouring settings to be shown) and commit it. Amendments are dated and committed before the run they cover. Pass marks never move after a result.
- Practice and exam are separated in time or by market. Report every try. At most 6 exam p-values per investigation; one-sided in the expected direction; Holm over the four investigations together.
- Overlap: block bootstrap with 91-day blocks (or whole months), or non-overlapping periods. Compare trading results at equal risk with today's rule, after costs (Bitcoin 0.10% a side of position change in the simple book, gold 0.05%, futures 0.04%).
- A clue that passes must also survive: neighbouring settings, being one day later, leaving out its best year, and removing what the past price trend and volatility already say.
- A model that gains by avoiding losers but misses the largest winners fails.
- Diagnose a failure in one line: wrong idea, bad data, too few cases, or already in the price. One correction only when a specific fault is found, declared as an amendment.
## Targets (from INTEL-1; link = correlation of EXTRA knowledge with the next 5 days)
| | pays costs | +1 point a year | +3 | provable in 10 years |
|---|---|---|---|---|
| Bitcoin direction | .051 | .070 | .103 | .226 |
| Gold direction | .050 | .108 | .153 | .243 |
| 21 futures, weekly | .017 | .021 | .030 | .051 |
Share right = 50% + asin(link)/pi.
## Already used (do not repeat)
Trend and momentum at all horizons; funding, open interest and crowding on Bitcoin; stablecoin supply; Coinbase premium; exchange flows; option skew, DVOL, dealer gamma; liquidations; order flow and taker volume (single coins, cross-section, 25 currency pairs); breadth and dispersion; CME basis; Bitcoin stocks; gold miners; trend-fund forced trades; 2x funds; calendar and session effects; economic surprises, drift after news, CPI, jobs and Fed directions; Fed policy against information shocks; Kalshi; GDELT tone; headline counts and causes; safe-haven moves, dollar and real yields for gold; COT net positions (level, change, contrarian, hedgers); gold variance premium; China and India gold premiums; matched events on price, volume, fear, credit, breadth; strong against weak coins; one-day reversal; dips; month-end flows; one-day options; weekly trend votes and learned combinations on 21 futures.
## Shared places
- Code: research/edge1/inv<k>/ only your own folder. Raw downloads: /tmp/e8/raw/e1/ (look there first; other investigations share it; write to a temporary name, then rename). Existing raw data: /tmp/e8/raw. Never commit raw data or headlines.
- Results as JSON in your folder's out/, a REPORT.md of at most one page with a results table, every p-value and the number of tries.
