# Best MINT: the two risk rules that were only in the code
Approved by AP on 24 December 2026. This page describes what already runs. It changes no trade, and the frozen forward test's own files are not touched.

Source: `research/ideal/v1/v1.py` (`leg`, history) and `research/ideal/forward/v14/live.py` (`decide`, `btc_step`, `gold_step`, forward test FWD-V1), both on branch `claude/project-thread-1hg7pr`.

## Rule 1. The brake looks at price profit only
Each book (four Bitcoin books and one gold book) keeps its own index, which starts at 1.

    index = index x (1 + size held x price change since the last decision)
    peak  = highest value the index has reached
    brake is on while index < 0.85 x peak

- Trading fees, slippage, funding, T-bill income and the hedged funding book are **not** in this index. The money account can therefore be deeper below its peak than the index shows.
- Only prices already known at the decision are used. For gold, a decision fills at the next session's close, and the index uses the size that was really held.
- The peak never resets. The brake ends when the index is back at 85% of its peak or higher.
- Every book has its own brake. There is no brake on the whole account.

## Rule 2. The size is halved first, and capped afterwards

    size = min( signal x min(target / yearly volatility, 1) x (0.5 if the brake is on, else 1), 0.85 )

- Target: 40% for Bitcoin, 12% for gold. The signal is 0 or 1.
- Example: a volatility size of 1.00 with the brake on gives 0.50. Capping first would give 0.425.
- The size is traded only if it differs from the size held by more than 0.2, or if the signal says leave.

## Why it matters
Rebuilding MINT from the older documents alone gave 23.1% a year instead of 25.7% (January 2020 to June 2025). Depending on which rule is added first, rule 1 is worth 1.6 to 2.8 points of that and rule 2 between -0.1 and +1.9 (`research/fundamental/CORRECTIONS.md`, item 4). These are differences in past bookkeeping, not new profit.

Any new backtest of Best MINT must use both rules, and must first reproduce 25.68% a year, Sharpe 1.731 and a worst fall of 10.59% on the published basis.
