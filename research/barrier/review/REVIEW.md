# Independent review of BARRIER-1 (1 January 2027)
Own code first for the options, trusts, funding, sizing and open-contract tests; authors' programs read afterwards. Payers' and arch's data files were reused, not downloaded again. Nothing from July 2025 on. Errors in brackets. Points = % a year.

**Result: no finding is overturned, and nothing in BARRIER-1 is an independently supported income.** Option selling at real prices earns nothing shown. The step from there to gold is too harsh. M2b should be marked down. "The future as hedge" was never the future. ".3 reaches both marks" and "one measure" are wrong as worded.

| Claim | My number | Verdict |
|---|---|---|
| **optq** strip at real bid, gate days, 2017 on: +.02 (.08) | +.05 (.11); always -.03 (.19) | **holds** |
| Condor: +.04 (.21) | +.05 (.18); day by day link with the author's .99 | **holds** |
| Index formula: +.63 (.18) | +.63 (.16) | **holds** |
| Are the two in like units? | Largest loss: index contract 3.0, strip 3.4 (3.1 to 3.7) in units of variance: near. Equal swing: index +.38 (.10), strip +.05 (.11), paired gap **+.32 (.07)** | gap **holds**, half as large at equal swing |
| Index stands 14% above the tradeable price | 17% with my weights (SPY 21, QQQ 16, IWM 15) | holds, depends on construction |
| So take 14% off: 2.4 points for gold, "expect closed" | 13.8% off turns the formula to -.09 (gate) and -.48 (always), **below** what the real book earned. What matches the real book is **10.5 to 12%**: 1.8 to 2.1 points at GVZ 17.2 | **wrong step** |
| "2008 to June 2025, three markets" | QQQ files begin in 2011 | change |
| **payers** M1 stress desk, 2018 on: +1.30 (.56) | +1.35 (.62) against the FUNDS. Against real gold and silver futures **+1.09 (.62)**, double cost +.72 (.55); to 2017 +.38 (.51) | arithmetic holds, **label wrong** |
| M2b: +2.0 (1.2) | +1.83 (1.23), double +.83; link with the author's days .996 | holds, **verdict too kind** |
| **arch** T-bills taken off futures twice in six/learner/shares.py | Confirmed (line 39). Holding two-year notes: reward +.13 becomes -.98 | **holds** |
| Link needed for five-day sizing, +.5 on Bitcoin: .054 | **.063** free, .070 to .073 with .1% cost; for +1 .080, .094 to .096 (theirs .077) | holds with change |
| **devil** 448, 115, 15 years | 448, 115, 14 | **holds** |
| Falls and losing years are one measure (.99) | 1.00 on their kind of systems, **.00** once shape differs | **wrong** |
| Unlinked .3 reaches both marks | Falls -8.7% (mark -10%), losing years -3.2 (mark -3) | **wrong, narrowly** |
| **info** T4 +.003 (.013), before +.036 (.013) | .000 (.013), before +.035 (.013) | **holds** |
| T1 +.001 (.008), at breaks -.011 (.013) | +.001 (.007), -.014 (.013) | **holds** |

## 1. Options: what was attacked
- **Hedge:** sign is right. Turned round, the error rises from .11 to .38. Carrying, dividends and 1 bp counted. Unhedged -.10 (.20).
- **Look-ahead:** none. Gate is one day old. Sale and first hedge use the same 16:00 picture, which is fair: bid and ask are seen together.
- **Quotes look real:** price at the money follows VIX, VXN, RVX day by day, yearly link .75 to .99; forward from parity within .16% of the close; crossed quotes .15% at most. Source still undocumented.
- **Weights and wings:** mine use strike spacing / strike squared and the nearest strike to two swings. Strips differ by day (.76 to .89), means do not.
- **Days:** I keep 11,353 of his 11,884; the lost days average about nothing (-.004 to +.001 a part).
- **Errors:** 63-day blocks longer than any trade: fine. About 34 blocks since 2017.
- **What is excluded:** two errors above my strip is +.27, above the condor +.41. "Gone" is too strong; "not shown, and not above about +.3 on the strip" is right.
- **Gold:** shares have a steep price for falls, gold less so; the share need not carry over. The gold reading measures the same gap (index less tradeable), and on shares that gap overstated the true cost by a seventh to a third. A gold reading of 2.4 would mean about 2.0. The marks (1 and 2.1) stay frozen; expect **near the mark, cannot tell**.

## 2. Payers
- **Closing times:** the feared 13:30 against 16:00 fault is absent, because the code uses GLD, SLV, PPLT and PALL at 16:00 and never a future. That also means the future was assumed, not tested. My futures run has the unequal times, which adds noise; platinum and palladium stay on funds there. After fund fees +1.23 (.62).
- **Splits, payouts:** adjusted prices change nothing that matters.
- **Concentration:** of +1.35 since 2018, +.78 comes from three trades (platinum trust April 2020 and January 2019, silver trust March 2020). Without them about +.6. Without 2020 +.80 (.40), against futures +.53 (.41). Without the platinum trust +.98 (.60).
- **Left:** a real mechanism, fading, an income that cannot be told from zero against true futures.
- **M2b:** all of it is three months: December 2023, March and April 2024. **Without them +.2 a year.** Signal at 07:00 and trade at 09:00: +1.02 (1.19), nothing at double cost. Threshold 4 or 12 points: +1.2, +.1. Funding over 30 days: -2.7 (2.3). One day late +1.65 (1.37). No look-ahead found. Left: **cannot tell**; plan zero.

## 3. Devil
- His eight systems differ only in reward, so any two measures of harm must move together. With equal reward but days shuffled: fall 8.6 against 8.7, losing years 9.0 against 15.8. An income of .3 that loses three yearly swings once a decade together with MINT: falls **25% larger**, losing years still 3.6 points fewer. So problems 5 and 6 share a cure but need two marks.
- By interpolation about .35 unlinked reaches both marks, before any joint disaster.

## 4. Whole family
**106 ledger rows:** payers 38, arch 21, info 18, review_t5 14, devil 11, optq 4. Inside them at least 70 further settings (47 in arch, 18 and 5 in payers). 90 rows carry a usable figure and error. Holm over these 90, two-sided (rows overlap, so it is strict; settings tried are not counted, so it is also kind):

| Row | t | Holm p | What it is |
|---|---|---|---|
| M5-8 weekend moves come back | 4.0 | .006 | real, gross; **-.12% after cost** |
| BR20 gold/commodity break in all currencies, 20 days | -4.0 | .007 | not the planned horizon, opposite sign, **zero in 2000-12**. My errors: -.094 (.021 to .029), 11 of 13 years negative |
| RT5-3c Bitcoin differs from other coins | 3.6 | .025 | a contrast, not an income |
| O3 index formula | 3.5 | .040 | the flattery itself |
| M4-dev collateral gap 2021-22 | 3.1 | .17 | gone since 2023 |
| **T5 old coins** | 2.8 | **.39 to .41** | held in both periods |
| M1b with "future" / M1 desk | 2.4 / 2.3 | 1.0 | |
| M2b | 1.6 | 1.0 | |

**No row with money left after costs passes.** What may honestly be said:
- **Promising:** T5 only (planned exam, second period agrees, rebuilt), at the weak end.
- **Real but not an income:** metal-trust gaps, weekend moves.
- **Cannot tell:** M1 desk, M2b. **Trace to write down, not use:** BR20; only new data could test it.
- **Independently supported improvement of MINT:** none.

## Corrections, exact wording to use
1. optq, answer: "At real bid and ask no income is shown: +.02 (.08) here, +.05 (.11) rebuilt. More than about +.3 a year is excluded for the strip, not for the condor."
2. optq, gold: "On shares, taking 10.5 to 12% off the index reproduces what the real book earned; taking the full quoted gap of 14% takes off too much. At a usual GVZ of 17.2 that is 1.8 to 2.1 points, at the closing mark of 2.1. Gold may differ. Cannot tell; the live readings decide."
3. optq, lesson: "Never count option income from an index alone. Take about a tenth to an eighth of the index level off, then call it an estimate." (instead of "2 to 3 points off every record")
4. optq, data: "SPY and IWM from 2008, QQQ from 2011."
5. optq, add: "At equal swing the index formula gives +.38 (.10), the real strip +.05 (.11); gap +.32 (.07)."
6. payers, M1 (also every M1b row with 'future as hedge'): "Hedge measured with the metal FUNDS at 16:00, borrowing and T-bills assumed away as a future would. With real gold and silver futures the stress desk gives +1.09 (.62), double cost +.72. Three trades make over half. Cannot tell."
7. payers, M2b: "+1.8 to +2.0 (1.2), all from three months; +.2 without them; nothing at double cost when traded at 09:00 instead of 02:00. Cannot tell; plan zero."
8. arch: "Needed link about .05 to .065 without costs, about .07 with them."
9. arch, fault: keep, and add to six/CORRECTIONS.md: "six/learner/shares.py yahoo() takes T-bills off futures returns that are already above T-bills. All results on its futures need a rerun; no verdict was a pass."
10. devil, limit 4: "Extra unlinked reward improves both typical falls and losing years. They are not one measure: joint disasters and clustering of losses move them apart. Keep both marks."
11. devil, limit 5: "Unlinked .3 meets the losing-year mark and just misses the fall mark (-9%); about .35 (interpolated) meets both; a joint disaster of three swings a decade makes falls 25% larger."

## Seals
Checked against the .sha files. The designs (arch des.py, run.py, breadth.py; info t4m.py, lib.py, t5.py, t5s.py; review_t5 plans; FROZEN_T5.md) are unchanged. Changed after sealing: arch PLAN.md, FROZEN.md, exam.py, skill.py, audit.py (the report admits reruns on the mended panel) and info PLAN.md and t14.py (**not mentioned in its report**). No older copies exist, so I cannot say what changed. My own T1 and T4 agree with t14.py's results, so nothing rests on it. The authors should say what was edited.

## Limits
- Same data files as the authors, so a fault in the source would hit both. Arch's designs, M3 to M5, T2, T3, T6 and CNBREAK were not rebuilt. The contract-change calendar in T4 is borrowed.
- My strip's void days were cut on wing distance, not chosen by result.
- third/ was still being written and is not reviewed or counted.

Programs: opt.py, optscore.py, optcmp.py, opt2.py, m1rev.py, m2rev.py, archrev.py, inforev.py, br20.py, family.py; outputs out_*.txt.
