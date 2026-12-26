# ACADEMY-1: training and refinement of the existing MINT, 26 December 2026
AP's brief: cmsg_01Ue95o8rPL9zVbfSGwL6GyVCuCBkxwJveGdhfnTPhxgPh. Only existing parts. No new strategy, market for trading, or data source.

## House rules for everyone
1. Paper research. No order, account, key, paid data; nothing sent to anybody. Never edit a frozen test, its log, or a file outside your own folder. Never push; the coordinator commits.
2. Nothing dated 1 July 2025 or later may be used to choose, tune or judge a rule. Loaders cut and assert.
3. Bitcoin and gold history before July 2025 is used up. A gain there is never proof. Made-up markets are assumptions: a gain there is never proof of profit either.
4. Write PLAN.md in your folder (question, method, pass mark) before the first result; note later changes with the time.
5. Words for a result: independently supported / promising but unconfirmed / operational improvement / risk improvement only / inconclusive / rejected / requires forward evidence.
6. Compare at equal swing (the calmer one is never enlarged without paying T-bills + 1.5% for the loan); rival = the unchanged version. Give an error. Count correlated histories as one.
7. When something fails ask why, then why again. A new cycle needs a different explanation, not another setting.
8. Machine: 4 cores, 15 GB, shared by four people. One process each, scripts of about a minute, run python with -B. numba works. Scratch in /tmp/ac_<name>, code and small outputs (under 1 MB) in your folder.
9. REPORT.md, at most two pages: answer first, tables, plain words, errors, limits, a cycle table (weakness, why, deeper why, correction, result, status), and LEDGER.csv (id, question, registered yes/no, result, status).
10. Write down unfavourable findings, about earlier work and your own.
11. A failure to run something is reported as not run, never as done.

## Definitions
E = the account; a point = 1% of E a year. Past = 1 January 2020 to 26 June 2025; long = from 1 October 2015.
Versions: 1 Best MINT original (benchmark); 2 refined MINT; 3 refined CORE without the insurance fund; 4 refined GROWTH; 5 full trend + crash orders with the old brake; 6 = 5 with the corrected brake. AP's four are 2, 3, 4, 6.
Program: research/round4/final/code (eng.py, cand.py), reproduced here on 26 December: 25.0/12.6, 26.6/11.9, 16.5/5.7, 24.3/8.5, 26.7/9.5, 27.4/9.6 (return / worst fall at closes).
Laboratory: research/engineer/lab (gen.py, lab.py): two generators, 19 worlds, 1,092 counted days after 420 of warm-up.
Earlier verdicts: research/engineer/REPORT.md and its parts, research/round4/REPORT.md, research/refine, research/clones5, research/clones_v2 where present. Do not repeat a closed question; say which one it is.
