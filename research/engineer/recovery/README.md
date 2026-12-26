# Recovery of the 162 lost forecast results, 26 December 2026
Asked by AP on 26 December, 09:08 UTC. Until pull request 22 a finished result was overwritten with "no price" after 30 days.

- **Source.** 13,468 saved versions of `data/seen_events.json` (9 November to 26 December). Rule fixed before the build: the last of the versions read (one in 72, about every six hours) not older than 29.5 days after the first sight. Later versions can be spoiled, because the 30-day price file no longer reaches back.
- **Result.** 162 of 162 found, plus one live result spoiled at day 30 and repaired (BTC-20261126-01, same verdict). Copied, never recalculated.
- **Checked** (`verify.py`, a second program that reads each commit straight from git): result, first-seen time, direction and frozen forecast are the same; events were first saved 8 to 169 seconds after first sight and forecasts 0 to 324 seconds after they were made. No difference in 163 records. No second person has checked this.
- **82 made at the time:** 38 hit, 6 partial, 24 miss, 14 no clear move. **80 with numbers made after the event** (remade on 17 November, 11:51 UTC, under new rules): 36, 9, 25, 10. The 80 prove nothing about forecasting.
- **Exceptions.** GOLD-20261110-01 changed from up to down four minutes after it was first saved (one of the 80). BTC-20261120-06 (hit to miss) and BTC-20261123-05 (hit to partial) had another verdict within their first day; the lasting one is used and the first is noted. GOLD-20261123-07 had a slightly different start price in the version at 29.9 days, same verdict.
- **Files.** `recovered_results.json` is the copy of the file on main. `lib.py`, `s1.py`, `s2.py`, `v.py`, `build.py` made it, with scratch paths in /tmp.
