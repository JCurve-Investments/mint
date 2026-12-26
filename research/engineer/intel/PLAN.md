# INTEL AUDIT: plan (written 26 December 2026 06:07 UTC, before reading the live code)
**Question.** Does MINT correctly use the intelligence it already has? No new signal, source or predictive test.
**Code under test.** origin/main at 442d8a3 (26 December 2026 05:23 UTC), copied to /tmp/eng_intel/live. Nothing live is run; network, keys and messages are blocked in the tests.
**Method.** Read the code; one offline test for each property that can be tested, with made-up data. A test that shows a fault stays in the set and is marked FAULT. Pass mark: the property holds in every made-up case. No profit is computed. Forward logs of frozen tests: format only.

| # | Capability | Property that must hold |
|---|---|---|
| V1 | Volatility | uses only past prices: changing later prices moves nothing |
| V2 | | annualised with 365 (Bitcoin) and 252 (gold); horizon scaling by square root of the right number of days |
| V3 | | zero, missing, x10 and frozen price: refused, or repaired later so that the volatility returns to its true value |
| V4 | | gold weekend rows do not dilute the volatility |
| R1 | Ranges | nested (50% inside 80% inside 95%), widening with horizon, low < middle < high, above zero |
| R2 | | stored at the time of the forecast, never rewritten; scored against the right later price |
| R3 | | live cover against the stated cover: count only; under 30 non-overlapping rows = too few |
| N1 | News | stale items refused; undated items not treated as new |
| N2 | | duplicates counted once |
| N3 | | time zones: offsets turned into UTC, no naive comparison |
| N4 | | missing, broken or out-of-range AI answer handled as "no view", not as a vote |
| W1 | Risk warnings | fires on real trouble, silent on a missing price, and changes no trade |
| T1 | Trend | last closed bar only; a flat or missing price is no signal |
| L1 | Learning | an outcome is used only after its horizon has passed, and not in the decision it is graded on |
| L2 | | steps bounded; twin starts frozen and stays unchanged |
| C1 | Confidence | between 0 and 1 (or the stated scale) and rises with evidence; no evidence gives no confidence |
| P1 | Paper engine | zero, x10 and stale price: no fill, no stop, no lasting damage |

**Calibration (already recorded live forecasts).** Cover counts, direction hit counts and confidence against hits, thinned to non-overlapping horizons, with Wilson intervals. "Too few" under 30 non-overlapping rows.
**Word for each capability:** one of the seven of the brief. Verdict: keep / monitor only / retire candidate.

## Later changes (06:18 UTC)
- V2: the live program uses 252 nowhere (gold is the PAXG token, hourly, square root of 24), so only 365 and 24 were tested.
- Added after looking: the count of links that start two events (my headline count was wrong), the gate journal as second record, the double count in the signal check, one whole paper cycle on the fake exchange (tests/paper_cycle.py).
