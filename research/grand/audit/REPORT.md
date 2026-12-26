# Audit of the running paper tests, 24 December 2026 (about 13:30 UTC)

**The two main tests are honest so far. Three side tests have faults that would spoil their result if left alone: Hybrid, its companion shadows, and funding trade.** Rule fingerprints match the files that carry them, no log row was rewritten in git history, and both main-test record chains check out. All tests are 0 to 3 days old.

| Test | Finding | Note |
|---|---|---|
| FWD-V1 (Best MINT) | sound with a note | All 5 Bitcoin slots and the gold slot logged, 5 minutes after the hour. I recounted day 1: matches to 0.00001% (the log stores funding rounded). No lookahead found. |
| FWD-LONG200 | sound with a note | No decision yet (first at 18:00 today); rules fixed before it. Same program as FWD-V1. |
| Hybrid log | **fault** | Faults 2, 3, 4. |
| Shadows SH-1, SH-2 | **fault** | Fault 3. |
| Funding trade (CARRY) | **fault** | Faults 1, 3. |
| FWD-ORDERS | sound with a note | One run so far, nothing settled. |
| FWD-DIPS | sound with a note | One day. Rule changes are not blocked (fault 7). |
| Daily collection | **fault** | Fund sizes failed in 3 of 4 runs on 23 Dec (fault 8). |
| FWD-PIC | sound | One week, all 272 markets, none late. |
| FWD-MONTHEND | sound | First decision due about 17:19 UTC today. |
| Reader, ANT, options, volatility, latency (light look) | sound | Daily files present; reader logs only grow. |

## Faults, worst first (paths are on each test's branch)
1. **Funding trade can stay stuck on an old Hybrid weight.** `research/hybrid/carry/forward/carry_fwd.py:168-171, 288-289`: if Hybrid has no Bitcoin row for today by 06:23, it reuses its own last logged value, and logged values then override Hybrid's late rows. All 3 days are marked "stale" at 0. *Repair:* read the newest Hybrid row dated up to today, run after Hybrid has one, and restart the one-book comparison with a new start date.
2. **Hybrid's Bitcoin decisions come late.** No 24 Dec Bitcoin row at the 05:59 run; 22 Dec was filled in afterwards. It will be written tomorrow as "backfilled" (`research/hybrid/forward/fwd_hybrid.py:270-272`). Cause not established; the 09:00 shadow run did get the price. *Repair:* move the scheduled run to after 09:00 (no rule change).
3. **Bitcoin decisions are committed hours after the return starts.** The return counts from 00:00; commits came 6.4 h later (funding trade), 9 to 13 h (shadows), 8.5 h or more (Hybrid): `shadow.py:280`, `fwd_hybrid.py:270`. All positions were zero, so no effect yet; no lookahead seen, but the record cannot show there is none. *Repair:* report a second figure that enters at the first price after the commit.
4. **Hybrid's scoring will not charge the funding its rules promise.** The rules say Kraken funding (`FWD_HYB_PREREG.md` section 4); the scoring data never fetches it, so `research/timemachine/sim.py:84-89` silently uses 8% (Bitcoin) and 5% (gold) a year. *Repair:* fetch it in the scoring step, or amend the text. Decide before reading Monday's (28 Dec) interim figures.
5. **Nothing notices a run that never happens.** `research/ideal/forward/tracker.py:121-125` counts missing days only up to the last day written. All tests run as Claude sessions, and sessions here were cut off by errors today. *Repair:* a separate daily check that every expected row exists.
6. **One missing Coinbase candle would stop both main tests' daily accounts for good** (`research/ideal/forward/v14/live.py:144`; same in LONG200). Not yet happened. *Repair:* agree now that the missing price may be added to `data/btc_6h.json` with a note (data, not rules).
7. **Some files are not protected by the fingerprint:** funding-trade program code (`carry_fwd.py:44-48`), the shadows' fitted model `frozen_model.json` (`shadow.py:39`), Hybrid's fitted settings (checked at launch only), and FWD-DIPS records a fingerprint but never stops on a change (`dips.py:7`). *Repair:* a list of file fingerprints checked from outside the tests.
8. **Fund sizes not saved** (`research/eight/forward/2026-12.jsonl`). A replacement collector was scheduled today; its first run (25 Dec) is unchecked.

Also: Hybrid and shadow rules changed after their first decisions (commits 5ec8d80da, 7da93e175), approved and written down; logged rows kept. Neither scoring step shows filled-in rows separately, as the shadow rules promise.

**Main tests, costs:** fees, spread and funding are applied as written. Not counted in either account: daily resizing and gold fund fees (about 0.5 points a year, both sides; only LONG200 says so), the one-off cost of opening FWD-V1's hedged funding position (about 0.04%, favours version 1), and roll jumps in the gold futures price.

## Smallest yearly improvement each main test would detect 8 times in 10
| | 1 year | 2 years | 5 years |
|---|---|---|---|
| FWD-V1, its own daily stopping rule | 8.3 | 5.8 | 3.7 |
| FWD-LONG200, its own daily stopping rule | 11.5 | 8.1 | 5.1 |
| FWD-V1 / LONG200, one look at the end | 5.7 / 8.0 | 4.0 / 5.6 | 2.6 / 3.6 |

Points a year; made-up normal daily differences. FWD-V1 ends after 1 year and LONG200 after 3, so longer columns are hypothetical. FWD-V1's daily noise (2.3 points a year) is inferred from its rules ("3 points passes 1 time in 10"); I found no measurement for this pair, so treat it as rough. LONG200's (3.2) comes from the past study's error. Its past gain was about 1 point: it will almost certainly end "not proven".

**Not done:** I did not rerun the tests' own past-data checks or any forward program. Commit times are the sessions' own clocks. FWD-BRK and FWD-RISK were not on the list and were not audited.
