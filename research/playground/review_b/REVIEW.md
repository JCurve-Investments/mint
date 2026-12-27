# Review B: independent check of the playground claims, 27 December 2026
**Answer.** The numbers are honestly computed and the code does not look ahead. Three readings must change. (1) Clockwork explains about half of the 33% market, not most, and it is not tied to the 30-day look-back. (2) F1 is mostly caution: half of its exam gain comes only from holding less Bitcoin beside gold. (3) C2's exam pass comes from one world out of four. Nothing here is proof of profit.

Points = % of the account a year; brackets = one error. "My" = own code (v.py), 60 to 100 histories.

| Claim | Theirs | Mine | Verdict |
|---|---|---|---|
| 1 Clockwork, 18+13 days | -11.0 / fall 33 regular; -3.6 / 18 irregular | -11.6 / 32; -4.2 / 16. Same spread of lengths, but each market keeps its own steady beat: -11.6 / 33 | Confirmed. Share of the loss below T-bills: 55% theirs, 53% mine: **about half** |
| 1 "Near 30 days" | cycles near 30 days | 5+4 days -15.5, 9+7 -16.4; look-back 45, 60, 90 days instead of 30: -7.8, -11.0, -10.5 | **Wrong.** Any steady beat up to about 60 days hurts |
| 1 -83 / +83 | on / off | -83 / +83 | Right, but one fact, not two: the market is forced to end where it began, so off = minus on. With irregular legs -43, without legs -1 |
| 1 Loss split | costs 1.3; brake saves 10, size 7, 200-day .6 | costs 1.0; 10.9, 6.7, .7. Of -12.0 gross: trades that never rose 1% -7.4, rose then lost -7.8, winners +3.3 (after giving back 3.6) | Confirmed. The savings depend on this market: with no legs all three are about 0 |
| 2 F1, 33% market | -5.5 / 20.5 | -5.8 / 18.7. A plain smaller MINT with the same swing or fall: +.20 (.15) and -.01 | **Only caution there.** Irregular twin: -.79 (.12), worse than smaller |
| 2 F1, exam | +2.0 (.1) false breakouts, +1.5 sideways | whole account made smaller 2.09, 1.49; only Bitcoin made smaller **.99, .35**; error between worlds .36, .11 | Half or less is left. Ordinary .02, crash .09 |
| 2 F1, past | +1.3 (2.0); -.5 (1.7) | own code +.5 (2.1); -1.4 (1.8). Against smaller Bitcoin +1.1 (1.7); -.3 (1.5). Same worst fall: +3.0 since 2020, -1.6 since 2015 | Nothing shown; sign depends on the start |
| 2 Winners kept, past | 88% | 85%; only 4 trades since 2020 and 8 since 2015; range 78 to 92 | Confirmed, very rough |
| 2 Other markets | 419: -.046 (.013); coins +.03 (.15) | -.043 (.013), without costs -.069 (.012); coins -.01 (.14) | Confirmed: F1 does harm there |
| 3 C2 | exam +.41 (.02); past never acted | crash_chain +1.43, the other three +.04 to +.10; error between worlds **.34**. Trigger: 7 to 12 days a history, 0 on the real past | **Too strong.** It works where falls were written as chains |
| 4 C1 | past -1.4 (.8); +.6 (1.1) | -1.7 (.7); +.3 (1.0); 419 others +.003 (.003) | Rejection confirmed |
| Version 6, past | 27.4 / 9.6; 31.6 / 11.8 | 25.4 / 10.2; 29.7 / 11.8 | Close enough |

**Fair rival for F1.** With or without the loan matters little (exam 2.01 or 1.94). What matters is which part is made smaller. F1 cuts Bitcoin only, so its rival must cut Bitcoin only. Proof: F1 "gains" 1.3 in the exam's fair_walk, where the next move cannot be foreseen; gold alone earns 8% there. Against a smaller Bitcoin half .7 (.2) is left. My Bitcoin-only account agrees (.85 and .26).

**Multiple testing.** 36 real-price tests in out/past.csv and out/transfer.csv, Holm: two survive. F1 on 419 others is harmful (p .013). S1 on 419 others is +.037 (.004), but in my code this is only saved cost (+.030 with costs, -.006 without). On the Bitcoin past nothing survives (best p .12, for dropping crash orders, which is worse).

**The 90% mark.** Not sensible alone. It is read at the rule's own size, so MINT at 70% size keeps 70% and fails without any fault. Judge profit after winners and losers together, at equal Bitcoin swing, and keep the winners' share as a warning. For F1 on the past: winners 84 to 85%, losers' losses 48 to 54%, net 89 to 90%, with the swing at 89 to 90%. So F1 is about even.

## Faults by severity
1. **High.** Rival shrinks gold together with Bitcoin (train.py `summary`, past2.py). This flatters every rule that cuts only Bitcoin wherever gold rises: F1, F1L, F1R, "shield". (C1 cuts gold too.) House rule 6 asks for the whole-account rival, so this is a fault of the ruler, not a breach.
2. **High.** Errors count histories only. The four worlds of a family differ far more: F1 .10 becomes .42, C2 .02 becomes .34. No claim should carry "(.02)".
3. **Medium.** C2 "supported in simulation": use "promising but unconfirmed, insurance against chains of falls". In training, having no crash orders at all beat C2 in all four crash worlds (+2.0 to +6.1 against +.3 to +1.5).
4. **Medium.** Market artefacts. Exam crash orders earn about nothing or lose; the real book earned 7.7% of its dollars a year with a worst day of -.3%. Swing memory is too short (mostly .04 to .08, real .13), which works against C1. hostile_starts and false_dawns lose about 150% a year while the signal is on above the 200-day average; the real figure is +127 and the lowest real three years +1.
5. **Low.** rules.py: F1 with S1 together can give a negative holding (-.08 seen). No job in train.py joins them; block it.
6. **Low.** The text calls F1 "in proportion", but the .20 resize step makes it coarse: 18% of its days hold under .10.
7. **Low.** Claim 5, "keep both": on the past, no brake gave +1.5 (1.1) since 2020 and +.4 (1.0) since 2015 at equal swing, but a fall of 16.5 instead of 11.8 since 2015. Keep it for the fall, not for return.

**Correct as written.** book2: changing all prices after a day changes no earlier holding, for every switch; shadow book and latch do what the text says. My book and theirs agree (link .9985). table.py averages correctly apart from fault 2. Exam figures came back within error in the 3 worlds rerun.

**Not checked.** Claims 6 and 7, the 13% overlap in claim 5, CORE's New York account beyond reading, the hourly ledger inside, R1, R2, F2 and F1L with own code, and the adversary's bank. Fault 1 was not re-measured for "shield" or F1R. The no-legs market, Bitcoin-only rival and C2 split were added after my first results.
