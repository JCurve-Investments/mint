# MINT profit, cost and tax audit (24 Dec 2026)

Full report: https://claude.ai/artifact/HB5JDTAxkkcar4E1jKDHsJ. Workbook: `profit_audit/MINT_profit_audit.xlsx` in the project files.
All returns are historical simulations on data before 1 July 2025. No existing record, portfolio, model or experiment was changed.

## Answer
- 25.7% (Jan 2020 to 26 Jun 2025) and 27.4% (Jan 2016 to Jun 2025) are correct compound yearly growth of the same strategy. Reproduced: 25.68% / Sharpe 1.731 / drawdown 10.59%, and 27.42% / 1.788 / 16.01%. Only the start year differs.
- With omitted costs added: 25.7% (monthly 50/50 balancing), 25.1% (daily), 24.8% (daily, fills one hour late). $10,000 becomes $35,022, $34,042 and $33,600. Drawdown 11.1%, Sharpe 1.63 (about 1.46 net of T-bills).
- Illustrative after tax, resident already in the 30% slab, no funding hedge (24.9% before tax): 14.5% if every winning Bitcoin trade is taxed with no loss relief, 18.1% if futures are speculative business income. Hypothetical, unverified, not advice.
- "26.7" in Project 226 is a simple average since 20 Jul 2015. Its compound equivalent is 29.2%.

## Faults found (points a year, best MINT)
| Fault | Effect |
|---|---|
| Free daily resets of sizes and 50/50 split | -0.35 to -0.5 |
| No gold fund fee (0.4%) | -0.13 |
| No hedge entry/exit cost | -0.02 to -0.03 |
| Gold profit booked one day late | -0.1; Sharpe 1.73 to 1.67; drawdown 10.6% to 11.0% |
| Bitcoin filled at the signal price | -0.4 to -1.0 at 1 hour late; about 0 at 2 to 6 hours |
| Funding fixed at 3% (Binance averaged about 13.5%) | +1.3 |

No double-counted interest or funding. The hedge must be topped up actively: a rise of about 33% without a transfer wipes out the short's margin.

## Identical terms, Jan 2020 to 26 Jun 2025
| Version | Gross | Net | Drawdown | Sharpe | Costs x2 | Costs x3 |
|---|---|---|---|---|---|---|
| Original MINT | 21.8 | 19.6 | 21.1 | 1.10 | 17.9 | 16.2 |
| Hybrid MINT | 29.4 | 26.0 | 12.4 | 1.58 | 23.0 | 20.0 |
| Basic trend rules | 26.9 | 24.5 | 11.9 | 1.54 | 22.3 | 20.2 |
| Version 1, one decision a day | 24.6 | 23.3 | 10.9 | 1.49 | 21.4 | 19.5 |
| Best MINT | 27.0 | 25.7 | 11.1 | 1.63 | 23.8 | 22.0 |
| Buy and hold | 44.7 | 42.0 | 51.1 | 1.21 | 41.7 | 41.4 |

At equal risk, best against hybrid is not distinguishable (0.7, error 2.0); best against original is 7.7 (error 4.4).
Trading more often gave no reliable gain: each extra 1x turnover of the Bitcoin half needs about 0.14 points of extra gross return on that half (0.28 and 0.42 at doubled and tripled costs).

## Limits
Fee pages and government sites were blocked, so fees and tax rules come from search extracts. Spreads were measured on a few Binance days only. The strategy was developed on this same history.

## Files and running order
Paths are absolute: outputs in `/tmp/audit`, raw prices in `/tmp/e8/raw`, engine clone from branch `claude/project-thread-ll06yn` (`ENGINE_ROOT`), research clone from `claude/project-thread-1h8l8y`.
1. `repro.py`: reproduces the published figures.
2. `prep.py`: engine series used by the ledger.
3. `main/`: `acct.py` (dollar ledger), `runs.py`, `tax.py`, `freq.py`, `tables.py`, `final.py`, `book.py` (workbook). `extra.py`'s standalone gold line is superseded by `accounts.csv`.
4. `indep/`: rebuild from raw prices without the original code. `review/`: final reviewer's checks. `tax/` and `costs/`: research notes with source labels.
