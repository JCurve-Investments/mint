# Independent check of the repaired programs, 26 December 2026
**Verdict.** `refined.py`, its RULES.md and `daily_check.py`: **GO**. `mix.py`: **NO-GO until one line is changed**; its RULES.md needs one sentence corrected. No trading rule, weight, cost, account, look or pass mark changed in any program.

## Must change before freezing (both in FWD-MIX)
1. **`mix.py`, `from_coinbase`.** One Coinbase price that is null, empty or sent as text breaks MIX off every day for ever; nothing more is saved. The old program lost nothing if that hour was not a mark, so **the repair made this worse**, and it contradicts the new rule ("not a number is a missing price"). REF already handles it.
   - now: `C = {t + 3600: c for t, l, h, o, c, v in r if 0 < c < math.inf};`
   - new: `C = {t + 3600: float(c) for t, l, h, o, c, v in r if c and 0 < float(c) < math.inf};`
   - Tried on a copy: null, empty, NaN and text pass; clean run and a run with holes give the same inputs and rows as before the change; `test_mix.py` 52 of 52.
2. **`RULES.md`, words only.** The program's limits are .6 and 1.6 times the last close, so a rise counts only above 60% (IBIT +50% was taken without a remark). Old sentence and old limits, repeated in the new one. In "Added before the first day", replace "A fund close still over 40% away from the last one without a split after five days is taken" by "A fund close is held back when it is more than 40% below or more than 60% above the last one. If it still is, without a split, after five days, it is taken". Leave the code.

## Behaviour changed (complete list from the line by line comparison)
- **REF:** unreadable answers count as late; zero, negative or empty prices are missing; after 3 days Kraken prices or funding that refuse no longer stop it, T-bills keep the last rate; a 3% gap waits up to 3 days, with TELL; remarks for a missed decision and for a far high or low; a crash says STOP.
- **MIX:** waits without any T-bill rate; FWD-V1 unreadable = silent; missed decision = missing day; single odd hour replaced; hole over 6 hours filled after 3 days from at most 48 hours before, missing marks asked again; remarks for odd price, hole, fund jump; SHRIX jump not counted.
- **Daily check:** yesterday's result and saved prices of both upstream tests; their daily.csv may only grow.

## Tests
| Test | Result |
|---|---|
| Two own markets, 1 Jan to 16 Mar 2027, short trade gaps, late FRED, clock change | REF daily.csv byte-equal; all MIX rows equal; inputs in the same order; same messages |
| Same, two days without a run (2 Jan or 19 Jan, and 14 Mar) | same rows |
| 2 January start | REF writes 1 January; MIX waits for the T-bill rate, about 5 January. Normal, as before |
| 19 hole cases: before and across 1 January, clock change, 47 h, 60 h, random | every saved mark equals the last trade, every remark right, no STOP, at most 2 requests a run; 60 h waits, as the rules say |
| Coinbase up to 11 h behind | same rows |
| Error text with HTTP 200 | REF waits and recovers; Kraken dead for good: goes on with remarks. MIX says STOP that day, recovers when Coinbase does |
| SHRIX x3 / IBIT x3 | counted 0 / 1 |
| FWD-V1 gone from 8 January | MIX goes on after a week from FWD-LONG200, not counted |
| Daily check, 15 kinds of damage | 12 reported. A damaged header line in decisions or daily.csv breaks the whole check off (2 cases; loud; the decisions case is old). An empty price list `{}` is not noticed (1) |
| verify, look, freeze | verify refuses a changed row, input or rule; no look before 12 months; REF refuses a late freeze |
| Existing fault suite on the repaired files | 80 pass, 10 known open, no new failure |

A re-asked mark can be saved after later ones. That is harmless: values are found by their time, and the day waits until its marks are there.

## Leave
- `mix.py freeze` works after 1 January, and says "already frozen" while the old `log/frozen.json` is there. Move that file, freeze by hand before 1 January, then renew the daily check's fingerprints.
- MIX breaks off on a whole error text from Coinbase instead of saying "late". It recovers by itself.
- The opening comment of `mix.py` still says a price is never filled; RULES.md says which sentence holds.
- If FWD-V1 is rescued as an "-R" copy, MIX has already moved to FWD-LONG200 after a week. Same rule, said in the row.

**Limits.** Web, git and clock are the first specialist's stand-ins; markets, faults and the price audit are mine. I did not run a full year or a verdict at 12 months (the reviewer did). Real answers were not looked at.
Scripts here: clean_verify, holes, holes2, daily, tamper, fix (.py).
