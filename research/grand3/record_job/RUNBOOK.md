# Record job: runbook
**What it does.** Every 4 hours at minute 35 `job.py` (1) writes the paper bids for Kalshi and pushes their fingerprint before the hour begins, (2) brings the paper record of the crash orders up to date and pushes its fingerprint, (3) once a day, only if switched on, records the thin pairs. The record programs are unchanged copies of the reviewed ones:
| File | SHA-256 |
|---|---|
| bids/record_fixed.py (= ../review/bids/record_fixed.py, run with `--budget 1100`) | 7f25f738b2ed4e1b238c244ea945b980af02e00b2e68a24aca2b1da50c0c9a3e |
| crash/record_fixed.py (= ../review/crash/record_fixed.py) | 3df2817f0665bd215d9c6f2d2e879ad495b9dc40b355abec2f4cf0d5dba3ab7d |

**Where things are.** No program needed a change: both take their folder or file as an option (`--dir`, `--log`).
- Big files and state: `/mnt/project-files/round3_records/{bids,crash,thin}`. Each program works on a local copy; new files are copied back, read again and compared. The state is only a cache, it is rebuilt from the record if lost.
- In git, `log/`: `bids/<month>.jsonl` is the bids' own chain line by line (it holds the SHA-256 of every bids file). `crash/<month>.jsonl` holds number, type, previous hash and hash of every line, and the whole line for fills and exits of form C, which FWD-MIX reads. `summary/<month>.jsonl` one line a job, no results. `claim.json` the lock.

**Proof.** A line in `log/bids/` names a bids file by its hash. Its commit is on GitHub before the hour named in `window`; `summary` says so (`before_start`). A list pushed too late is marked false and must not count as proven.

**Faults it handles.** Two jobs at once: the claim is a pushed commit, the second push is refused, the job re-reads and leaves; a dead job's claim ends after 100 minutes. A refused push: fetch, merge, push again, seven times. A record in the store that is not the one in git (shortened, altered): that step stops, nothing is written, the other step goes on. A step that breaks off early gets one second try. A failure is told only the second time in a row. The clocks: the bids program checks its clock against Kalshi's, the crash program uses Coinbase's.

**Commands**
| | |
|---|---|
| `job.py freeze` | once, before the first run |
| `job.py start`, then `job.py wait` until DONE | one job; `wait` returns after 9 minutes at most |
| `job.py verify` | chains in git against all files in the store |
| `python3 -B bids/record_fixed.py`, `crash/record_fixed.py --verify --log <store>/crash/crash_record.jsonl` | never run the first by hand; the second only reads |
| `job.py start --dry --records <other folder>` | trial: own store, commits stay in the clone, no push |

**Thin pairs:** switched on, 25 December 2026, with the reviewer's mended copy (`thin/record_thin.py` = ../review/thinpairs/record_fixed.py; SHA-256 in `thin/ON`). How everything is judged: RECORD_RULES.md.
**Stop the bids:** put an empty file `STOP` into the store's `bids` folder. They end by themselves on 18 April 2027 (last reading 10 May).
**If the store is lost:** the record programs begin again only with an empty `log/bids` and `log/crash`; that is a new record and needs a decision.

**Tried on 25 December 2026** in a scratch clone with a scratch store, real sources, nothing pushed:
| | first run | second run |
|---|---|---|
| start to bids committed | 5 min 4 s | 2 min 6 s |
| bids step | 305 s, 2,405 bids | 126 s, 2,408 bids |
| crash step, quiet market | 14 s | 26 s |
| whole job | 5 min 20 s | 2 min 33 s |
| new in the store | 107 KB bids + 105 KB state + 10 KB crash | 68 KB + 8 KB |
| new in git | 1.9 KB | 1.7 KB |

Both runs lay minutes apart, so no finished hour had to be scored. The reviewer's run after a staged four-hour gap wrote its bids after 327 seconds and ended after 470; his cold run took 783 (../review/bids/REVIEW.md). **So start the very first run by hand at about minute 20.** The clone takes 1 to 2 seconds and 1 MB. On a crash day the crash step may take 15 minutes; form C's whole lines add about 1.7 KB for each fill. Expect about 0.5 MB a day in the store and 10 KB a day in git. `test_job.py`: 17 of 17 with a made-up server and made-up programs. Not tried: a push to the real branch.
