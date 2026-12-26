# Devil's Advocate on the thin pairs (Round III, 25 December 2026)
Paper only, no price after 30 June 2025. Errors in brackets. "A month" = % on the dollars that wait. Own code (`code/rebuild.py`), every public trade of both pairs by exact time stamp. Eight months drawn by seed 20261225 (`PLAN.md`); nine more added afterwards.

| Claim | Verdict | Claimed | My figure |
|---|---|---|---|
| **H1** a fill, price 2 s old, .40% cost | **stands** | +3.38 (.12); drawn months 3.15 (.15) | drawn 8 months **+3.48 (.16)**, 394 fills; 17 months +3.52 (.14), by month (.27). January to June 2025 only 2.1 (.5) |
| **H2** $1,000 in 20 moving orders | **arithmetic stands, the income falls** | 2.7 (.7) a month | 16 months with 20 or more pairs 3.3 (.9), but the money must change its dollar coin about 400 times a month: at .01% each time **-.9 (.9)**, at .10% -38 |
| Same, USDC pairs only (their lead) | **stands smaller, fades** | 4.1 (1.3); 2.5 since July 2024 | 13 months 3.3 (1.1), median 1.2; **January to June 2025: .5 (.3)**, T-bills .35 |
| Planning figure | **smaller** | .6 / .4 / .15 points | **0 until a live record; range 0 to .7** |
| Record program | **falls until mended** | 20 of 20 tests | **freeze `record_fixed.py`**, 26 of 26 tests |

## A. The record program
Timing, fees, ranking and fill rule are right; no later price is used. **Must be mended before freezing** (done; first four shown by `code/faults.py`):
1. **Double counting.** After a run that broke off, the day is written again and the leftover fills count too (12 instead of 6). Now a fill counts only inside the block closed by its own day line.
2. **Missing files are booked as "nothing happened".** A pair whose file is late (404) vanished without a word. Now the newest day waits; a day later it is booked and the names are written.
3. A half downloaded file killed the program; a day with unreadable files blocked the record for ever. Now named, repeated, and a gap after five days.
4. **The verdict looked two days before a month's end,** so a later loss could change it.
5. **The main form cannot be traded** (H2 above). Now the verdict judges the 20 best USDC pairs; the mix of coins stands beside it, charged .10% for every change of coin.
6. Eligibility and the crash gate used the volume and price of the day itself. Now the day before.
7. A halted busy pair gave a stale value and a sale without buyers. Now no order after 60 s without a trade; sold only in a second that traded.
8. JUP and similar coins were left out as "leveraged"; "come back later" returned the code for "done".

**Replay 3 February 2025:** all 333 fills are the same; three sale prices of the 60 s line differ (edit 7). **Files** appear between 01:50 and 03:25 UTC (six days checked), so 06:00 is safe. **Run time:** about 4,200 requests every day (the design says 1,700, but nothing is kept between runs): some 3 minutes (estimate), 5 on a crash day (measured); allow 45. **Log:** 500 bytes a line, 1 to 5 KB on a common day (estimate), 170 KB on a crash day (measured). The chain cannot show a lost or shortened file: commit and push after each run, one container only.
**Verdict:** with real monthly swings it passes in under 1% without an effect, in 82% if income is as recorded, in 52% at half. On 24 December 2026, 255 USDC, 29 FDUSD and no TUSD pairs traded. How many are thin is unknown; the log now says so each day.

## B and C. Attacks
- **Rebuild.** 375 of my 394 fills in the drawn months are theirs. Theirs only: 40 fills at -.2 (.5); their price is 2 to 3 s old, mine exactly 2. Pairs per month agree.
- **Unopened? Not all.** Five of the 24 months (July 2023, January, June, December 2024, May 2025) had been opened for the slow form by the review of `principle`, committed 11 minutes before the freeze. I see no sign that they were used. In the others H1 is 3.17 (.16), H2 2.3 (.8), median 1.0.
- **Clocks.** Both pairs in milliseconds to 2024, microseconds since; best link between them at 0.0 s. No lookahead.
- **The sale is possible.** Sold only to buyers who really came after 2 s, a quarter of that flow: +3.9 for $50 and $500. A tenth takes over 14 s. In 8% of fills nobody traded in those two seconds. In 2025, by money, 2.6 at $50 but 1.5 at $5,000.
- **Half of the dollars under the bid is fair, for the past.** Of a sweep 32% clears within 1% of value, 30% at bids 1 to 5% under it, 38% below 5%. Everything below had to pass our price first. A rival at 4.9% takes all of it, and nobody can test that on paper.
- **Bad prints or new listings?** No. In 45% of fills the busy pair has not moved: +4.6. In 11% it fell over 2% first: -2.0 (.6). In 2025 these are 28%, which is why the gain halved.
- **Concentration.** Not in coins (174, the largest 24 fills) or days (without the best 10 days 3.2). By month the error is .26, twice the stated one. FDUSD's bad day (2 April 2025) changes nothing; March 2023 (USDC) has one fill.
- **Fading: yes.** Their H2 by half year from July 2023: 1.1, 6.4, 2.5, 1.2; at $10,000 waiting .6, 2.3, 1.8, **.35, a T-bill**. Thin USDC pairs fell from 76 in December 2024 to 10 in June 2025, because they grew: the condition itself disappears. "2.5 since July 2024" leaves out April to June 2025 (-.3, 1.2, 0).
- **Many tests.** H1 survives any count. H2 (p .002) does not survive some 60 tests.
- **Order limits.** Their count is honest: 120 in ten seconds against 100 allowed.

## D. What I would plan on
USDC only, 10% of the account waiting, before lost interest of .45: at $10,000, $25,000 and $100,000, July 2024 to June 2025 paid 2.3, 2.0 and 1.7 points, but 2025 alone .6, .6 and .5. Halving the first gives .7, .6 and .4 after interest; the pace of 2025, not halved, gives .1. **I plan 0,** and would use .5 only after a passed record.
**Link with the crash orders:** 56% of the USDC income falls on the 35 days with a fill inside the crash gate, 35% in the gate minutes themselves. So it wants the same money at the same time. One pot in USDC would keep about two thirds of it, and it is no second leg.

## Not tested
A slower change of places (fewer moves of money), real queue, refusals, rivals of 2026, Kraken (H3), the .3% tolerance.
Files: `record_fixed.py`, `test_record.py`, `code/`, `out/`.
