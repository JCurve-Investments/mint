# FWD-ONEBOOK2: the one-book Bitcoin comparison, restarted (written 24 December 2026, before its first decision)

AP approved the repair and restart on 24 December 2026, 15:28 UTC ("Repair the three faulty paper tests, documenting any
resets or changes"). Paper only, no account, keys or orders.

## Why it restarts
FWD-CARRY has two comparisons. The second (V2, ONEBOOK against HYBK) needs Hybrid MINT's Bitcoin position each day. The run
came before Hybrid had logged that position, so it used an old value, and an old value once logged was kept for good. All
three days so far (22 to 24 December) were marked "stale". The old and true positions happen to be the same, zero, so no
wrong profit was recorded. The fault would have mattered as soon as Hybrid bought Bitcoin.

## What changes
1. **Weight.** For decision day D, use the newest HYBF Bitcoin row dated D or earlier in Hybrid's journal at the time of the
   run. `w_source` says `journal` when that row is dated D and `older row <date>` when it is not.
2. **Clock.** The run comes after Hybrid's (11:17 UTC against 09:41 UTC).
3. **Start.** First decision 25 December 2026, $10,000 in each book, nothing held.
4. **Verdict date.** 24 December 2027, at least 364 return days.

Everything else is FWD-CARRY's, taken from its unchanged code (`../forward/carry_fwd.py`): books, prices, costs, funding,
no-trade bands, liquidation flag, gate V2 and its numbers. Holm still counts two tests, V1 and V2, so V2's p-value is
compared as the family of two with V1 at its own verdict.

## What happens to the old test
- V1 (CARRY-2b against BC's rules) never used the Hybrid weight. It carries on in `../forward` from 22 December 2026 with its
  rules, fingerprint, rows and verdict date unchanged.
- V2 in `../forward` is **void from 24 December 2026**. Its columns are still written, because removing them would change the
  rules, but no verdict may be drawn from them. The early-verdict monitor of FWD-BRK reads those columns, so its line
  "FWD-CARRY ONEBOOK vs HYBK" is void too.

## Second figure
Returns count from 00:00 UTC, as before, although the decision is saved about 11 hours later. A second figure in which every
trade is made at the first hourly price after saving is worked out each Monday
(`research/forward_checks/late_entry.py`, branch `claude/project-thread-sac4s0`). A pass of the main figure that
disappears in the second must be reported as not usable.

## Halts and reports
The run stops if the fingerprint of this file, `onebook2.py` or `carry_fwd.py` changes. Descriptive reports at 13 and 26 weeks only.
