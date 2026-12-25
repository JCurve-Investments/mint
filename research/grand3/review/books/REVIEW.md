# Devil's Advocate on the paper books (Round III, 25 December 2026)
Paper only, no price after 30 June 2025 in any figure. Errors in brackets. Own code in `code/`, outputs in `out/`. Nothing in the reviewed folders was changed.

## 1. forward_mix: the sums are right, the calendar is not
**Accounting stands.** My recount from the same raw inputs (1 January 2021 to 29 June 2025, `recount.py`) gives CORE, CORE without SHRIX, GROWTH and the 60% account the same end value to the cent, largest daily gap $0.00. Nothing is counted twice. SPREAD was not recounted.

**Must be mended before 1 January.** `forward_mix.patch` (mix.py, RULES.md, RUNBOOK.md, test_mix.py); applied to a clean copy: 45 of 45 tests, sources answer. Needs a new, disclosed freeze. Shown on the frozen file by `faults.py`:
| # | Fault | Shown | Edit |
|---|---|---|---|
| 1 | **No verdict is possible after 24 or 36 months.** FWD-V1's 365 days end on 22 December 2027. If its task stops then, every later day waits 8 days and carries a remark; over 5% remarks = no verdict | made-up run: 369 of 725 days, "NO VERDICT", LATE every day | after that day FWD-LONG200's copy of the same rule is read at once; that remark no longer counts |
| 2 | **FWD-LONG200 ends on 22 December 2029, nine days before month 36.** It has no substitute | third look never reached | rule and runbook: its program runs until 1 January 2030 whatever its verdict |
| 3 | A crash record that ends (24 months at most) does the same as 1 | shown | zero at once after the first silent week, not counted (zero cannot favour CORE or GROWTH) |
| 4 | **A broken program is reported as SAVED.** Only "STOP" is looked for; a traceback has none | shown: a cut-off download | cut-off downloads wait; every other error prints STOP |
| 5 | A payout Yahoo names a day late is lost for good. SHRIX pays each quarter, up to 6.7% | shown; December's payout is .7% of CORE | booked at the next close, once |
| 6 | A split Yahoo names late is booked as a gain or loss. BITI split 1:5 in 2024 and 1:2 last month | shown | a move over 40% without a split waits up to 5 days |
| 7 | Decisions of FWD-V1 that reach GitHub after a week's gap stop the record for ever | "comes out differently" | decisions for written days are not taken |
| 8 | Lookahead on half days: decided at 15:00, "traded" at a 13:00 close (6 days in 3 years) | past result moves by .02 points a year | no size change on those days |

Also: `look` printed PASS beside "NO VERDICT"; marks were told every day.
**Is the comparison fair? Yes.** .613 and .866 follow from the replay's swings. Best MINT leaves out about .5 points of cost, which is against CORE and GROWTH. But the judged CORE holds SHRIX, which a $10,000 account cannot buy: a pass would not be a pass for AP's account. Judging "CORE without SHRIX" instead (swing 8.6, same link) is AP's choice, only possible before the start.

**record_job.** job.py: no fault that must be mended. `record_job.patch` for its `daily_check.patch`: "no row for 2 days" would raise a false alarm on **65 days of 2027, every Monday among them** (FRED shows Friday's rate on Monday evening); 4 days gives none. A bids list without a line in `summary` (job killed) must count as not proven in time; the rules do not say so.
**forward_reserve2: stands.** One number differs. My run of both, March 2020 to June 2025, gives their table (7.9 and 7.4 points; margin hit on 9 and 2 days). `look` can print PASS after a margin hit: the report must quote `run`'s FAILED line first.

## 2. smallbook
| Claim | Verdict | Mine |
|---|---|---|
| Crash orders in BUSD pairs 6.57 (1.89), like 6.52 in USDT, Holm p .002 | **stands** as "they also fill and pay there" | own engine **7.13 (1.90)**; 7.44 a minute later; never over 10% out |
| 6.57 as a yearly income to expect | **falls** | see below; plan .5 as before |
| One pot adds about 1 point, .7 after failures | **smaller: 0** | with thin pairs at 0: +.3, and **0 after exchange failures** (6.1 / 4.2 with, 6.1 / 4.3 without) |
| $10,000: 16.5 / 5.0 with event bids | **stands smaller** | 16.4 / 4.9 as claimed; thin at 0: **15.8 / 5.0 and no coin pot** |
| 6.9 / 3.9 without event bids | **smaller** | 6.2 / 4.2, the same as a broker alone |
| No size makes 30/5 or 20/5 more likely than not | **stands** | best 17% (20/5) and 3% (30/5) with profits left in; the other way of counting was not rerun |
| About $3,300 of event income for an even chance of 20/5 at $10,000 | **stands** | 52% at $3,300; about $3,100 of it received. 30/5: about $5,300 |
| Cash must cover ten times as many bids | **right, and too mild** | about 21 times |

**Why 6.57 and not 2.9.** Not the 10% limit, which holds. The months: February, April and May 2021 and May 2022 give 65% of it; without the four best months mine is 3.3. The USDT orders on the top 100 coins made 5.9 in the same months against 3.1 over 2018 to 2025 and 2.7 since 2023. The six months left out gave 2.5 a year. BUSD no longer trades; in USDC pairs it was 2.66 (.99).
**Map with thin pairs at 0** (their program, their grid; best with a middle fall under 5%): $5,000 6.2 / 4.2; $10,000 15.8 / 5.0; $25,000 11.5 / 4.1; $50,000 9.3 / 3.8; $100,000 7.9 / 3.8; $250,000 7.0 / 3.9. SMALL2 13.9 / 4.6, and 7.4 / 4.0 with ten times the bids.
**Money used twice? No.** Thin orders booked while crash coins still held the dollars: under $1 of $129. Event cash is offered again while a stake waits for its result: on average $89 of $2,000, roughly 2% of that income by the slope of their cash curve. Planned and recorded figures are kept apart.
**The bids doubt.** First live list (25 December, 13:00 UTC): 2,449 bids, $100,090 to stand behind all, against 114 and $4,799 in the old year; the cost of a bid is the same ($41 and $42). $1,000 covers 53 bids (2%), $2,000 covers 86, and by the registered order **none and one** of these have under 500 contracts ahead. At 21 times, event income at $10,000 is about $280 and the book 7.0 / 4.1. One holiday list, an eighth of sport.

## Not tested
A complete day of FWD-MIX on live prices; how late Yahoo names payouts; pushes to the real branch; the bids programs themselves (reviewed elsewhere).
