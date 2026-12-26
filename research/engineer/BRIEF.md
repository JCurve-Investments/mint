# ENGINEER-1: refinement and stress testing of existing MINT, 26 December 2026
AP's brief: cmsg_01Ue95o8rPL9zVbfSGwL6GyV1mt4LwtSVSkYjD5ooR92Bq. Only existing parts. No new signal, strategy, market or data source.

## House rules for everyone
1. Paper research. No order, account, key, paid data. Nothing sent to anybody. Never edit a frozen test, its log, or a file outside your own folder. Never push; the coordinator commits.
2. Nothing dated 1 July 2025 or later may be used to choose, tune or judge a rule. Loaders cut and assert. Forward logs may be read for *format, timing and completeness* only, never for profit.
3. Bitcoin and gold history before July 2025 is used up: about 270 registered tests looked at it. A gain there is never proof. Say "past" for simulated past figures and "plan" for forecasts; never mix them.
4. Register before looking: write PLAN.md in your folder (question, method, pass mark) before the first result, and note later changes with the time.
5. Words for a result: independently supported / promising but unconfirmed / operational improvement / risk improvement only / inconclusive / rejected / requires forward evidence.
6. Compare at equal risk, with a smaller copy of the same thing as rival. Give an error (91-day blocks). Count cash once.
7. When something fails, ask why, then why again. A new cycle needs a different explanation, not another setting. At most five cycles.
8. Machine: 4 cores, 15 GB, shared by four people. One process each, about a minute a script where possible; numba is installed. Scratch in /tmp/eng_<name>, code and small outputs (under 1 MB in all) in your folder. Run python with -B.
9. Report: REPORT.md, at most two pages: answer first, tables, plain words, errors, limits, a cycle table (weakness, why, deeper why, correction, result, status), and LEDGER.csv (id, question, registered yes/no, result, status).
10. Write down unfavourable findings about earlier work and about your own.

## Definitions
E = the account. A point = 1% of E a year. Past window 1 January 2020 to 26 June 2025, long window from 1 October 2015. Data: /tmp/ext, /tmp/e8/raw (y_GLD.csv there is GLD's own closes; r4_income_crypto is an empty placeholder: the new-contract idea is out of scope).
The six candidates: 1 Best MINT original; 2 refined MINT; 3 refined CORE without the insurance fund; 4 refined GROWTH; 5 full trend + crash orders; 6 = 5 with the corrected brake (EVENT: every entry, exit and switch of a halving trades at once).
Rules: research/refine/safe2/SPEC_V2.md, research/round4/final/PLAN.md, research/round4/v2/REPORT.md (rules R1 to R3), RISK_RULES.md in /tmp/fw/sac4s0/research/standards.
Program: research/round4/final/code (eng.py, cand.py, sim.py). It reproduces the published past figures here to the second decimal (checked 26 December, 05:3x UTC).
