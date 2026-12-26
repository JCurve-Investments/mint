# FAULTS: plan, written 26 December 2026 before any fault was injected
**Question.** Can a remaining failure corrupt a paper result, create exposure nobody sees, or silently void a verdict in FWD-V1, FWD-LONG200 (L200), FWD-REFINED (REF) or FWD-MIX (MIX)?

**Method.** Unchanged copies of the four frozen programs and of the outside check run in scratch, in a made-up world: invented prices, faked web answers, faked git, faked clock. FWD-V1 and L200 write real chained logs, REF and MIX read them. A fault is planted; the run is compared with the same run without it. No live price, no result of a running test is used. The frozen originals are only read.

**Classes.** a = refused or waited out. b = recorded with a remark (or said aloud). c = silently accepted.
**Material** = class c and (.5 points or more on a recorded account, or a verdict could stand on days that should not count, or a false forced closing), or any class that can end a record for good without a written way out. A fault that is only possible if the container's clock or a file is tampered with is named but not called material when the daily outside check sees it.
**Urgent before 1 January** = material, likely enough to happen at least once in three years, and the repair changes a frozen file.

**Catalogue** (id, program, fault)
Time: T01 one run missing; T02 run twice; T03 two runs at once; T04 run 61 minutes late; T05 run across midnight; T06 month and year end; T07 29 February 2028; T08 New York clock change; T09 holidays, 1 January as first day; T10 early closes; T11 clock ahead; T12 clock behind; T13 no run for 3 days; T14 for 10; T15 for 40, then catch-up.
Upstream log: U01 rows missing in the middle; U02 rows missing at the end; U03 duplicate row; U04 edited row; U05 half a last line; U06 reordered; U07 changed column; U08 a missed Bitcoin decision upstream; U09 gold.json edited (not chained); U10 branch gone; U11 FWD-V1 silent 8 days; U12 end of FWD-V1 and switch; U13 a price hole that stops both upstream tests.
Prices: P01 zero; P02 negative; P03 not a number; P04 x10 at Coinbase; P05 x100 gold; P06 stale repeated; P07 wrong time stamp; P08 one source off 3%; P09 off 30%; P10 history revised; P11 one wrong Kraken high; P12 wrong quote; P13 fund close x10; P14 candles missing in the 300-day window; P15 gold close published late at the turn of the year; P16 funding x100; P17 stale T-bill rate.
Answers and files: F01 empty answer; F02 HTML; F03 half JSON; F04 push rejected after a row; F05 merge conflict; F06 disk full or killed while writing; F07 frozen file changed; F08 T-bill source silent; F09 funding silent; F10 T-bill source silent on the first run; F11 own saved input altered or cut.
Rules: R01 forced closing with an hour of mark prices missing; R02 look reported twice or early; R03 more than 5% of days with a remark; R04 each of the seven repairs of Round IV; R05 decision before outcome; R06 same start day and capital; R07 same costs; R08 history kept apart.

**Order.** Harness, clean run, faults, daily check on each class c, repairs as patches tried on copies, report. Changes to this plan are noted below with the time.
Sat Dec 26 05:32:58 UTC 2026

**Changes, 26 December 2026.** (1) Faults found on the way got the names M1 to M14 and N1. (2) Added: a test that the patches leave every row of a clean run as it was. (3) Added: how often Coinbase had a hole or stood apart from Binance before July 2025 (archive prices only). (4) The switch from FWD-V1 to FWD-LONG200 was tried by moving its date forward in the copy. (5) U08 is M2, U10 is M3, U13 is M4. (6) R05 also compares the times of the real logs with their GitHub commits; no result was read.
