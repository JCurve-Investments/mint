# Claims to be reviewed (27 December 2026)

> Superseded by REPORT.md where they differ. Reviews corrected claims 1 (regular beat explains about half, any beat up to 60 days), 2 (mostly caution, loses in crash worlds), 3 (unproven) and 5 (keep both for the fall, not for return).

Code: rules.py (engine with switches), pg.py (own markets), train.py, table.py, autopsy.py, ladder33.py, past2.py, why_f1.py; exam in /home/user/exam (opened). Outputs in out/. Order of events: PREREG.md.
1. The academy's 33% market was clockwork: regular 18+13-day cycles cost 11.0% a year / fall 33; the same moves with irregular lengths 3.6 / 18 (out/autopsy.json). In the academy's market the Bitcoin signal is upside down (-83 log points a year on, +83 off); costs are 1.3 of the 12.8 points a year; the brake saves 10, size by swing 7, the 200-day rule .6.
2. F1 (size in proportion to the 30-day move up to one usual 30-day swing) takes that 33% market from -10.2/31.7 to -5.5/20.5; 70% size gives -6.4/21.9 but costs more in ordinary markets (11.1 against 12.5, unchanged 14.7) (out/ladder33.csv). Hidden exam +2.0 (.1) in false breakouts, +1.5 sideways; own training markets only +.1 to +.4; great winners kept 73 to 84% (past 88%), below the 90% mark; 419 other markets -.046 (.013) Sharpe, ten coins +.03 (.15); past +1.3 (2.0) since 2020, -.5 (1.7) since 2015. Verdict proposed: a trade of return for protection, not supported.
3. C2 (crash orders rest 5 days after a day that lost over 1% of the crash dollars): +.6 to +.8 in crashes in training, +.41 (.02) in the exam, 0 elsewhere, never acted on the real past. Verdict proposed: supported in simulation as insurance only; size unknown because crash-order losses are assumed.
4. C1 (size by the larger of a 20-day and a 5-day swing reading): passed training and development, failed the exam's false breakouts; past -1.4 (.8) / +.6 (1.1). Rejected. R1, R2, S1, F2, F1L: rejected.
5. Brake and 200-day rule act together on 13% of real signal days (18 to 35% in made-up ones). Dropping either or both keeps more of the winners but deepens falls; at equal swing the sign depends on the market maker. Keep both.
6. Learner P1 (learn/REPORT.md) and information limits (info/REPORT.md).
7. Versions before and after: out/four_*.csv, out/past_four.csv. No return is raised with proof; the planning figures stay.
