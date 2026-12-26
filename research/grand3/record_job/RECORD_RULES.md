# Paper records of fills: what is recorded and how it will be judged
Written 25 December 2026, 12:10 UTC, before the first line of any record. AP approved paper-only validation of patient orders on 25 December 2026. No account, login, key or order exists in this code; nothing recorded here enters a research number or changes a rule. Programs and their SHA-256: RUNBOOK.md and `log/frozen.json`. They are the reviewers' mended copies, not the authors' own.
| Record | Rule | Judged once | Pass | Fail |
|---|---|---|---|---|
| **Bids** (Kalshi, bids/) | rule N, a bid for NO 40 cents under the last fair price, list written before the hour, stands up to 4 hours; every event outside sport, an eighth of sport; at most 100 contracts a fill, half of what trades beyond us | after 16 weeks, or after 8 weeks once 250 fills are in | after the fee: by count above zero at one-sided p < .01 (errors by day or event, the larger), by size above zero, above zero with 1 cent worse, fewer than 20% of snap-back trades gone after 7 days, 80% of the lists proven in time | by size below zero with 250 fills, or half of the snap-back trades gone; also **too small** if the whole exchange pays under $1,000 a year at 100 contracts |
| beside it | withdraw after the first order, 1,000 contracts | same day | by size above zero, p < .025 | - |
| beside it | rule R3 | same day | p < .01 by count and above zero by size | - |
| beside it, no verdict | **cash rule:** of each list only the bids with the highest (24-hour volume / bid) that $1,000, and $2,000, of stake can pay for | same day | dollars a year and cash really needed | - |
| **Crash orders** (Coinbase, crash/) | form C: half 8%, half 16% deep, nearest first, 10% in all; base, A and B beside it | `--verdict`: after 20 and 40 separate crash episodes, 24 months at most | in code, 1% each look, also above zero at .60 / 1.20% fees | in code |
| **Thin pairs** (Binance archive, thin/) | bids 5% under the busy pair's price 2 seconds old, the 20 best USDC pairs | `--verdict`: after 6 and 12 whole months | in code, double cost, above T-bills | in code |

**Shown for every record:** hypothetical orders, assumed queue, displayed size, missed and part fills, costs, price after the fill, cancelled trades.
**Expected.** Bids: $2,000 a year (0 to 5,000). Crash orders .5 point a year (0 to 1). Thin pairs 0 (0 to .7). A pass is evidence on new days about fills that would have been possible; only real orders could show refusals and how others react.
**Every 4 hours, not hourly,** to spare AP's shared usage. Lost by that: a fresh order book for about three quarters of the crash fills.
**Access is not confirmed** for any of these venues. A pass is no advice to open an account.

**Addenda, 25 December 2026, after the first run and before any fill was scored.** (1) The time "12:10" at the top is wrong: the file was committed at 12:00:06 UTC and the first line of a record was written at 12:06:59, so the order was right. (2) A list of bids without a line in `log/summary` (the job was killed) counts as not proven in time. (3) SHA-256 of the text above this addendum is in commit 91e4c511b.
