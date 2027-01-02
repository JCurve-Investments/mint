# US bonds at month end: second builder and second cycle (2 January 2027)
Paper only, nothing after June 2025. Errors in brackets, by whole years. Reward = return above T-bills per unit of yearly swing.

## Answer
| Question | Verdict |
|---|---|
| Is the month-end pay real in 1986-2002? | **Independently supported.** 1.07 (.33) before costs, .92 after |
| Is it paid by index followers who must buy length? | **Rejected** |
| Planned reward | **.31** by the rule I sealed; .18 with a stricter prior |
| Barrier 11 | **Not solved.** Promising: these years were opened before, and the payer is unknown |
| Barrier 12 | **Partial at best, promising.** Marks met in simulation if MINT is worth 10%, missed at 14% |

MINT stays as it is.

## 1. Blind rebuild
Before my code had run I read only sections 3 to 5 of the engine report. Par bonds with interest from FRED yields, and the Fed staff's fitted curve, which has no "new bond is dearer" fault. 10- and 30-year bonds at equal risk.

| Before costs | FRED yields | Fitted curve |
|---|---|---|
| 1962-75 | -.33 (.29) | from 1971: -.18 (.46) |
| 1976-85 | -.37 (.33) | -.30 (.34) |
| **1986-July 2002** | 1.00 (.35) | **1.07 (.33)** |
| August 2002-2025 | 1.17 (.17) | 1.07 (.17) |
| 2015 on | 1.26 (.21) | 1.14 (.22) |
| October 2019 on | 1.07 (.18) | .89 (.23) |

- After .02% a side: .92, .92, .99, .75 in the last four rows of the fitted curve. TLT itself 2002-25: .88.
- **Correction:** the engine's -.76 for 1962-85 is mostly trading cost on very quiet bonds. Before costs the 10-year bond earned -.08 (.17): no pay, not a loss.
- Even 2-year notes earn it (1.06, 1.31).

## 2. Does the pay follow the forced buying? No
**Main test (sealed).** I worked out how many years longer the Treasury index becomes each month end, from 2,259 note and bond auctions since 1979. It is about .10 year in February, May, August, November and .03 to .05 otherwise.

| | Result |
|---|---|
| Extra pay per .1 year of lengthening | **-.01% (.10)**; +.54% expected if the story were true |
| Refunding months / others | .327% / .320% a month |
| Pay left when the index does not lengthen | .33% (.09), that is all of it |

**Sealed exam on unread funds** (14 funds of company, mortgage, town and inflation-linked bonds): their own part, without Treasuries, .15 (.17). Control windows give .13, .18, -.02. Rejected.

**What is known about the pay:**
- Over half comes in the very last session (.19 of .32%), in TLT both overnight and by day.
- Same after good and bad share months.
- Next ten sessions: since 2002 they gave back .21 of it (.13), before 2002 they added .19.
- Relief after the 2-, 5-, 7-year auctions: no clear link.
- Swap rates 2000-16 fell too, but less. They are fixed at 11 a.m., so this cannot settle whether only Treasuries are bought.

## 3. Planned reward (written before MINT was added)
| Rule | |
|---|---|
| Half of the lowest period | .38 |
| Sceptical prior (0, spread .30) on 1986-2002, less a quarter for publication | **.31** |
| The US as one of seven areas, same quarter off | .54 |

My plan said: the lowest if the main test fails. Kindest .75, harshest .26. With double trading cost the same rule gives about .26.. The payer is unknown, so nobody can say when it stops.

## 4. Beside MINT
**Simulation** (4,000 ten-year histories of solve/payer, link .1, shared bad day, once in ten years a 6% jump inside the window). Money in TLT as share of the account. The weaker of the median and average-growth comparison is shown.

| | MINT worth 14% | MINT worth 10% |
|---|---|---|
| Money in TLT / MINT size | 37% / .47 | 48% / .40 |
| Typical fall (mark -10%) | **-7.3%** | **-20.3%** |
| Losing years (mark -3 points) | **-1.6** | **-4.7** |
| Reward needed for the fall | about .34 | about .23 |
| Reward needed for losing years | about .38 | about .26 |
| If it pays nothing: fall against a MINT of .45 alone | 12.2 / 10.9% | 14.3 / 12.0% |

- Two redrawn worlds agree.
- No size passes at 14%. With link .3: +1.0% at 14%; -9.8% / -2.7 at 10%, **missed**.
- At 10% with jumps on top of the plan: -5.3% / -1.9, **missed**.

**One bad jump:** the worst three sessions since 1977 (-12.3%, March 2020, not at a month end) cost 4.6% of the account at 37%, 5.9% at 48%. Put into year 5 of every history, the gain at 14% is gone. Worst real held window: -5.2% (January 2009).

**Real days October 2015 to June 2025 (known years):** link .09 (.09) by month. In MINT's ten worst months it lost .43 of a yearly swing (allowed .5). MINT .47 + 37% TLT: 15.0% a year, fall 4.5; MINT alone with the same return 5.1. At equal swing **+.92 (.51) points**.

**Ordinary account.** The money is there: on held days MINT left at least 56% idle at size .52.

| | $10,000 | $50,000 |
|---|---|---|
| Planned a year, 37 to 48% in TLT | $57 to 73 | $283 to 367 |
| 24 orders at $1 | $24 | $24 |
| Reward left | **.18 to .21** | .28 to .29 |

So at $10,000 it works only with free orders. Micro Treasury futures (one tenth size, $8.80 and $20.47 a hundredth of a point of yield): at $10,000 one smaller contract is already more than the right size; at $50,000 three. Margin and fees not verified.

## 5. Second design
- **Failure:** no dose. **Cause:** it is not index buying. **Deeper cause tested:** money the Treasury pays back on the last day and on the 15th must be put to work.
- **Sealed test:** the three sessions ending on the 15th, sized by the money paid back, 1988-2025, net: **.30 (.17)**. It needed more than .30 and two errors: **not passed, cannot tell**. Since 2015 only .07. Pay against money paid back: +.05 (.05). No mix was built, as the plan said.

## 6. What would reopen it
1. Dated trades of insurers, pension and index funds (paid data). They would show who buys on the last day.
2. Swap rates taken at 3 p.m.: is it Treasuries or all long rates?
3. New month ends from now on, rule written first: a true .7 needs about 8 years, a true .31 about 40.

## Faults and limits
- The US years 1986-2002 had been opened by the first builder; my rebuild removes faults of code and data, not that look.
- I had seen the history when I fixed the planning rules, and R2's .31 passes .30 only just.
- Public copies hold the auction table (GitHub); I did not check it against the Treasury, whose sites an earlier team found refused.  Its page showed a few facts from 2026; not used.
- Fund days over 2.5% away from Treasuries were dropped, mostly 1981-82 and March 2020.
- Not done: pay against the assets of index funds (no free figure looked for).

## Earlier mentions
dips_income, clones_v2 E7/E14, track2 A2, edge1/inv4, p226 and FWD-MONTHEND trade **shares against bonds** after the month's winner. It got about 0 (planned .02) because 1970-2002 showed nothing (p .69) and it halved after 2014. fundamental/info traded auction days: profit as large as the cost. Bonds alone were first valued by the engine team.
