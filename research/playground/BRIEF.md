# PLAYGROUND-1: weakness training of the existing MINT, 27 December 2026
AP's brief: cmsg_01Ue95o8rPL9zVbfSGwL6GyVDFcr2rRsFVXp3428jrUMPR. Follows ACADEMY-1 (research/academy). Only refinements of existing parts. No new strategy, market or data source.
## House rules for everyone
1. Paper research. No order, account, key, paid data; nothing sent to anybody. Never edit a frozen test, its log, or a file outside your own folder. Never commit or push; the coordinator does.
2. Nothing dated 1 July 2025 or later may be used to choose, tune or judge a rule. Loaders cut and assert.
3. Bitcoin and gold history before July 2025 is used up. A gain there is never proof; nor is a gain in made-up markets.
4. Write PLAN.md in your folder (question, method, pass mark) before the first result; add later changes with the time (`date -u`).
5. Words for a result: supported in simulation / promising but unconfirmed / operational improvement / risk improvement only / inconclusive / rejected / requires forward evidence.
6. Rival = the unchanged rule, scaled to the same swing (base.scaled: a loan costs T-bills + 1.5%). A smaller fall earns no credit if a smaller unchanged MINT gives it too. Always an error; count correlated histories once.
7. A failure is followed by "why", then "why again". A new cycle needs a different explanation, not another setting.
8. Machine: 4 cores, 15 GB, shared by four. One process each, scripts of about a minute, `python3 -B`. numba works. Scratch in /tmp/pg_<name>; code and small outputs (under 1 MB) in your folder.
9. REPORT.md, at most two pages: answer first, tables, plain words, errors, limits, a cycle table (weakness, why, deeper why, correction, result, status), and LEDGER.csv (id, question, registered yes/no, result, status).
10. Write down unfavourable findings, about earlier work and your own. Not run = say not run.
## Known faults of ACADEMY-1 to avoid
Regular leg lengths (rise 12-25 days, fall 8-18) that a clone can memorise and that sit in anti-phase with the 30-day signal; worst days of -17% where the real one was -39.5%; the same raw path under every world (put the world's name in the seed); gold set to T-bills; funding too low; tests on worlds shaped like the training worlds.
## Definitions
E = the account; a point = 1% of E a year. Versions: 1 Best MINT (benchmark), 2 refined MINT, 3 refined CORE without the insurance fund, 4 refined GROWTH, 6 full trend + corrected brake + crash orders. Program: research/academy/base.py (engine with switches) and run.py (`one(M,x,version,switches,cache)` gives daily returns).
MINT's Bitcoin rule: four daily books 6 hours apart; hold when price is above its price 30 days ago; size = 40% yearly target / swing (20-day half-life), at most .85; halved under the 200-day average; halved while the book is more than 15% under its peak (brake); resized only when the size moves more than .20. Half of the account.
Closed, do not repeat: trend speeds and votes, 25 exits, scale-in by thirds, moving weights, bands, resting orders, profit taking, news/chart/volume filters, halving after losses, yearly floor, brake in steps or released later, halve once, hourly swing, evolved settings, zigzag (variance-ratio) filter as a stand-aside rule.
