# Devil's advocate: what really blocks us? (1 January 2027)
Paper only; nothing from July 2025 on used. Errors in brackets. "Reward" = return above T-bills for each unit of yearly swing. MINT's plan: .85 at 12.7% swing.

**Answer.** Of 16 limits, 2 are false, 8 come from our methods and 6 are real. Removing the first two kinds opens tests, not profits.

## Limits
| # | Claim | Verdict | Arithmetic and way round |
|---|---|---|---|
| 1 | Small gains take centuries to prove | METHOD, partly real | Years = 7.85 / reward². +.5 point needs a clue with reward .26: 448 years judged as MINT against MINT at equal swing, 115 judged on the clue itself, 15 in eight independent markets **if it works there too**. fundamental/method knew this; six/STANDARDS went back to the worst unit |
| 2 | False breaks need licensed futures data | **FALSE** | A free archive has bid, ask, volume and open contracts of every delivery month, 45 Chinese futures, 2010 on. Tested below |
| 3 | The mark of problem 4 measures skill | METHOD | **Corrected.** Random 1.5/.5 sizes "save" 10.6% at equal swing only if breaks are independent. Where many breaks share a month they save .5 to 1.7% (CNBREAK), 3 to 4% in c3. So the mark is near noise for one market, not for a panel. With 529 independent breaks a real link of .10 beats coin tosses by two errors in 10% of tries; with 5,000, 77% |
| 4 | Problems 5 and 6 are two problems | METHOD | Over eight systems at one planned return, typical fall and losing years move together (.99). One problem, counted twice |
| 5 | They need an income with reward .5 | METHOD | Unlinked .3 gives falls 9% smaller and losing years 3.1 points lower; .5 gives 21% and 7. But see 12 |
| 6 | Small incomes and a shares engine failed on real falls | METHOD | One 5.5-year stretch decides little: two **equally good** systems differ by over 1.3 times in worst fall in 23 to 35% of cases. Real falls: cannot tell. Both also missed the fall mark in simulation, so they stay unpassed |
| 7 | No lasting change of trend health in 39 years | METHOD | Its own error hides a lasting spread up to .41, more than the average reward (.35), and it can't see changes common to all. My rerun: futures trend .92 (.38) to 2008, .18 (.22) since; fall .74 (.44). Cannot tell |
| 8 | Gold option income needs 20 readings | METHOD, open | Old end-of-day chains exist, but the free archive found is offline (below) |
| 9 | Gold or Tokyo minutes before 2009 reopen problem 1 | **FALSE** | Not what binds: Tokyo has paid -.7 bp since 2021 before costs, and gold's clock is worth about half a point at best |
| 10 | Public facts cannot forecast | METHOD beyond a day, real inside it | For +1 point: hourly bets need a link of .004 but earn .3 bp gross, under any fee. Five-day bets need .043 and earn 31 bp. |
| 11 | Two trends carry too little reward | REAL | Two unlinked .60s make .85. A third trend at today's .18 makes .87. More trends do not help; another payer would |
| 12 | Small incomes fall with MINT | REAL | The seven on file at 5% swing lost **18%** from 20 February to 23 March 2020; worst other 33 days 4%. A reward of .5 that loses three yearly swings every ten years is worth .2 |
| 13 | Own results teach too slowly | REAL | Alive against dead at 19 to 1: 2 ln 20 / .85² = 8.3 years |
| 14 | Bitcoin funding is not free income | REAL | 1.9 points above T-bills since 2022 before costs, so a 1.9% yearly chance of losing the venue cancels it |
| 15 | 30% a year at a 1% fall | REAL | Needs reward near 9 to 10. That is about 900 unlinked bets of .3. With links of .1 no number passes .95 |
| 16 | We cannot see who trades | REAL until new days | Free Hyperliquid forced-trade files start in May 2025, almost wholly inside our protected period |


## Past "no" verdicts, code read
- **c3/activity/vol.py:** front-contract volume jumps at contract changes, so it is invalid for futures. "Paid data needed" did not follow.
- **bottle2/breakouts/i2.py:** main score sound. It **already** tested new money against short covering at 3,630 coin breaks: -.05 (.11). Not encouraging.
- **six/years/real2.py:** sums sound, but one stretch of history serves as a verdict (limit 6).

**Reruns, seen data, beside MINT:** seven small incomes .57 (.74) since 2020, flattered by survivors; plain shares .33 (.38). Cannot tell.

## CNBREAK result
Free Chinese futures archive: signed trades, volume and open contracts over all months at 20-day breaks. Plan first. First part 2011-12, 1,994 breaks. Exam January 2013 to 11 July 2017, 6,159 breaks, 41 products, opened once. The 90-minute download limit ended it there; later days are unread. Error reached .083 to .092 (planned .064): links of .23 to .26 are seen.

| Clue (plus expected) | First part | Exam | Holm | Loss saved; random sizes 1.6% (3.3) |
|---|---|---|---|---|
| M: aggressive trades with new contracts (main) | -.056 (.160) | **-.055 (.092)** | .55 | -5.3% |
| V: volume over all months | -.175 (.126) | +.211 (.088) | .049 | -.1% |
| F: aggressive trades alone | +.111 (.159) | -.126 (.083) | .26 | -4.3% |

**Nothing passes.** V turned its sign and saves nothing. The data once called "paid and needed" do not solve problem 4.

- **Cause, not settled:** aggression partly restates the break day's own move (link .48), but holding that move equal does not rescue F: -.224 (.088). Root, my reading: flow shows how hard people push, not why.
- **Second design, on seen data:** does the near month lead the far one (real scarcity)? -.196 (.117), then +.188 (.098). Later it saved 15.7% against 1.7% (3.3) for random sizes but kept only 88% of the best ten; earlier it saved nothing. **Cannot tell.** The unread days from July 2017 can settle this one form (error about .07).
- **Calendar spreads (experiment 5), one form:** near against far month by a year's relative gain. Reward 1.49 (.55) to 2012, **.43 (.49)** after, at 8 bp a round trip. I left out the cost of contract changes. Cannot tell; fading.

Prices agree with New York by week (gold .77, copper .87). Uploader anonymous, licence "other": right of use unproven; raw files were deleted.

## Experiments, ranked
| # | Mechanism and data | Test | Expected size, power | Problems |
|---|---|---|---|---|
| 1 | **Gold option income at real quotes.** The old-quote host is dead (coordinator) | Run by the coordinator | - | 3, perhaps 5/6 |
| 2 | **Shares and bonds beside trend, long record.** Savers pay to avoid recessions. Yahoo index from 1927, FRED yields. six/third planned 1928 but its data began about 1985 | 200-day rule and plain holding, 1927-84 first read, joint disasters kept | Reward .3; 58 years see .37, 98 years .28. Falls with MINT in panics | 5/6 |
| 3 | **CNBREAK, last part.** Near month against far month at a break | Form S frozen in cn/second.py, July 2017 to June 2025, once | Error about .07, sees .20. Only if the right of use is cleared | 4, 1 |
| 4 | **Breaks in one currency or all.** A gold break seen only in dollars is a dollar move; one in every currency is demand for gold. Yahoo futures and currencies, here. Not found in the ledgers | Link of "share of currencies also breaking" with next 5 days; 24 commodities; 2000-12, then after | Link 0 to .1; error guessed at .08, sees .22 | 4, 1 |

**First repair the marks (no data needed).** Judge a clue by its own reward beside MINT, over many markets. Judge 4 against random sizes only. Merge 5 and 6 and ask for an extra reward of .3 **after** a charged joint disaster. This must not reopen old verdicts.

## Root tree
```
A. No lasting payer we can reach ---> 3 Sideways
     |                            \-> B
     '- firm rights pay little; rare-loss pay falls with MINT
B. Reward of two trends about .85 ---> 5 Falls = 6 Years (ONE problem)
                                  \-> 2 Learning (8 years to notice)
C. Direction information weak or unseen -> 1 Prediction -> 4 False breaks
D. Tests too blunt ---> hides small gains in 1, 2, 4, 5/6; creates none
```
- **Shared:** A feeds 3, 5, 6 and part of 2. One good income moves them together.
- **Not shared:** C. An income would not reveal false breaks.
- D is the only root fully in our hands. Fixing it makes answers honest, not better.

## Not opened
- `static.philippdubach.com`: offline in 2026 according to its mirrors (coordinator). Limit 8 therefore stands for now: new readings are needed.

Nobody rebuilt my numbers. Limits 3 to 6 rest on simulation from MINT's own history.
