# Working notes for GRAND-1 specialists
Read PREREG.md first, then research/standards/TEST_STANDARD.md (`git show origin/claude/project-thread-sac4s0:research/standards/TEST_STANDARD.md`; if missing, use the rules here) and the traps in research/p226/BRIEF.md.
- Repository /home/user/w/r, branch claude/project-thread-vfmj4x. You own research/grand/<team>/ only. Commit only that folder (`git add research/grand/<team> && git commit -q -m "GRAND-1 <team>: ..." -- research/grand/<team>`, retry if locked). End messages with
  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_013ibQ3NnkMJgcqQLURg17vc
- Do not push, make branches, post, message anyone, write project memory or start subagents. Do not merge or change frozen tests, portfolios or the main branch.
- Data: /tmp/e8/raw (E8_RAW), as described in research/p226/BRIEF.md. Paths that begin /home/user/wt or /tmp/work do not exist here. Headlines (private, never commit titles): /mnt/project-files/news_test/*.parquet.
- NOTHING dated 2025-07-01 or later may be read into a result. Cut every file on load and assert it.
- Run Python from /home/user/w/run/<team>/ with OMP_NUM_THREADS=1. At most 2 processes, about a minute a script, under 3 GB. Vectorise.
- Write PLAN.md with exact rules, main number, costs, neighbours, pass mark and power, and commit it BEFORE computing outcomes. Later changes go in "Amendments" with the reason.
- Test every method on made-up data with a planted signal and with none before trusting it.
- Never flip a sign after seeing it, never report the best setting alone, always show all neighbours.
- If something fails, find the cause and test one or two remedies aimed at that cause. At most three rounds.
- Deliver PLAN.md, code, results.json (every number you quote) and REPORT.md (at most 1.5 pages, plain English, no jargon).
- The shared usage budget is small: read only what you need, print little. Checkpoint by committing after each result.
- Final message at most 350 words: main results with errors, p values of confirmatory tests, root cause, faults you found, what you did not do.
