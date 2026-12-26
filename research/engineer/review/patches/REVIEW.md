# Review of the repairs for the frozen forward tests, 26 December 2026
**Answer.** All nine faults are real. No patch changes a row in a clean run. Three things were left open or came with the patches and are mended here: **use `REF_final.patch`, `MIX_final.patch`, `CHECK_final.patch` instead of the originals**, with the sentences in `RULES_ADDITIONS.md`. Not applying anything is defensible only with the rescue rule and a count by hand of missed decisions before each look.

| Patch | Verdict | Why |
|---|---|---|
| REF_all (M1, M2, M5, M6, M9) | apply after change | M1 was half repaired: an error text sent as a good answer (HTTP 200, no "rates"; "candles" empty) or one empty Coinbase price still broke it off every day. A day waiting for the 3% rule was silent; now TELL. The false high of M9 is told too |
| MIX_all (M2, M3, M5, M7, M10) | apply after change | see new faults 1 to 3 |
| CHECK_M8 | apply after change | a damaged or empty price file made the whole daily check break off, for all tests; now it is reported |

**Confirmed on unpatched copies, own markets.** M1 (403: REF ends two days before), M2 (a missed 00, 12 or 18 UTC decision leaves no mark; with 22 such days MIX gives a verdict, patched NO VERDICT), M3, M4 (one empty 6-hour block stops both upstream tests), M5 (x10 at 06:00: SPREAD +69 points; x1.3 at midnight: REF 11.6 for a day, 1.5 lasting; not a number: REF is nothing from then on), M6, M7 (IBIT x10: +141 for a day), M9 (x3 with the short full: $9,994 becomes $2,489), M10.

**New faults.**
1. **MIX waits for ever after a Coinbase hole of more than 6 hours**, also when the two upstream records are mended by hand (15-hour hole, as in August 2018). Its inputs are chained, so nobody can mend it. The first report missed this: it tried one block only. Mended: after 3 days the last trade of 48 hours, with a remark. The new lines act only when a mark is missing.
2. MIX M5 replaced a wrong 15:00 or 16:00 New York price, on which the judged CORE decides, **without saying so**. Now said.
3. MIX M7's remark on SHRIX counted toward the 5%, against AP's decision that this fund can't void the test. Now not counted.
4. MIX waits for ever if FRED dies; no patch, rescue rule. M1's T-bill and funding halves help little alone: FWD-V1 needs the same pages and stops too.

**Attacks that failed.**
- *Clean runs:* 4 markets (jumps to 16% an hour, Kraken up to 1.8% away), 1 January to 5 April 2027: all REF rows byte-equal, all MIX rows equal, no remark, `verify` right. With 30 to 64 days without a run: same rows. MIX over all of 2027 and its look: equal, also asked twice. REF at the end of FWD-V1, and MIX prices at three clock changes: equal (MIX at that end: only the fault suite). REF was not run over a whole year (stopped after 20 minutes).
- *3% wait:* a true gap of 78 hours over four days gives the same rows and remarks, at most 2 days later. No deadlock. A late run gives the same figures.
- *Void marks:* no normal day marked, 1 January included; 23 December is never read.
- *Choosing a value:* no profit is looked at anywhere. The odd-price rule uses the next hour, only to reject an error of over 25%.
- `test_mix.py`: 52 of 52. Fault suite on the final files, with the new rules text: 80 pass, 10 stay open (upstream or wording), as before.

**Left as it is.** If FWD-V1 can't be read on one single day after a pause of MIX of over a week, MIX takes those days from FWD-LONG200 at once (.01 points here, said, not counted). After a long pause one refusal by Kraken gives several days a remark. A source dead for good keeps the record alive, but over 5% of days with remarks means no verdict. The wrong price itself stays after 3 days (M5, M7, M9): marked, not cured.

**Limits.** The other specialist's world was used for web, git and clock, with my markets and faults. Real answers were not looked at. Read the runs of 2 to 5 January by hand.

Tests: `tests/build.sh`, then the scripts beside it.
