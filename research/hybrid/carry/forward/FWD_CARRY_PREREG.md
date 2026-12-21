# FWD-CARRY: forward paper shadows CARRY-2b and the one-book Bitcoin hybrid (pre-registration, 21 Dec 2026)

AP approved both shadows on 21 Dec 2026 at 12:20 UTC ("Start both shadows"). This is paper only, with no account, keys or orders.
Nothing changes in BC (live Bitcoin Carry, `paper/FORWARD_BTC_PREREG.md`), FWD-HYB, SH-1/SH-2 or `hybrid.py` on evowtm.
The rules are frozen in `carry_fwd.py` (`RULES`). The rules hash covers `RULES` and this file. Any edit halts the shadow.
A change of rules means a new version with a new launch.

Origin: HYB-2 CARRY-2 development study (`../PREREG_CARRY2.md`, `../RESULTS_CARRY2.md`). There, cost-aware switching (C1),
idle-cash T-bill (C3) and maker execution (C4) passed. The quarterly basis leg failed, and the one-book design was an
exploratory, post-hoc lead. The development numbers are in-sample for the choice of components, so this forward test is the
real check.

## Portfolios ($10,000 each, daily decision at 00:00 UTC, data completed before that moment)
| id | what | role |
|---|---|---|
| B0K | BC entry/exit rules (7-day mean funding > 5%/yr enter, > 0 stay), 75% notional, taker costs (spot 0.45%, perp 0.09%) | benchmark for C2B (same data, same simulator) |
| C2B | **CARRY-2b** = C1 + C3 + C4: funding forecast f̂ = EWMA (half-life 7 d) of daily funding; enter when f̂·60/365 > RT, exit when f̂·30/365 < −RT/2, RT = 2·(0.25% + 0.02%) maker; orders fill at the next decision; out-of-trade cash earns ^IRX − 0.25%/yr | challenger |
| HYBK | HYBF replica: perp position w·E/X, where w is FWD-HYB's HYBF btc decision for that date, taker 0.09%, funding paid | benchmark for ONEBOOK |
| ONEBOOK | spot BTC = 75% of equity while CARRY-2b's carry state is on (maker, filled 1 decision later); perp net = w·E/X − spot qty (taker); no T-bill | challenger: one unified book |

Prices are Kraken PF_XBTUSD spot-index daily candles. The spot leg is priced at the index, so it is an **estimate**, as in BC.
The perp is priced on PF_XBTUSD trade candles. Funding is Kraken's hourly relative rate: the hours stamped in (D 00:00, D+1 00:00]
apply to holding over day D, and a day needs at least 20 hours of funding. The EWMA is warmed up on funding from 2025-12-17 to
2026-12-21. Those are features only: no return before 22 Dec is computed.

HYBF weights are read from `research/hybrid/forward/log/journal.csv` on `claude/project-thread-evowtm`. That journal is written by
FWD-HYB's daily run at 05:37 UTC; this shadow runs at 06:23 UTC. If a day's HYBF row is missing, the previous weight is used, and
the row is marked `w_source=stale`. A logged decision keeps the weight it was made with.

Resize rules: both carry legs resize back to 75% when they drift more than 10% off. Perp targets trade only when the change
exceeds 2% of equity.

**Liquidation flag (kill).** A day counts as a liquidation if the net short notional S > 0 and the day's index high would
have consumed the collateral: S·(high/X − 1) ≥ (E − spot value) − 1% maintenance. Intraday rebalancing is not simulated.

## Decision log and outcomes
`log/decisions.csv` is append-only. Each day's run writes that day's targets and state before its outcome exists, and marks
backfilled rows (days a run missed). `log/daily.csv` (returns, costs, funding, equity) is rebuilt every run from the
append-only data stores in `data/`. If a replay differs from a logged carry state, the run reports the mismatch.

## Verdict (frozen): 2027-12-21, at least 364 return days. Holm across V1 and V2.
| gate | pass rule |
|---|---|
| V1 CARRY-2b vs BC rules | daily C2B − B0K: annualised mean, 90% stationary-bootstrap CI (block 21, 2,000 reps, seed 20271221) lower bound > 0, Holm p < 0.05, C2B max drawdown better than −5%, no liquidation flag |
| V2 one book vs hybrid alone | daily ONEBOOK − HYBK: same CI rule, Holm p < 0.05, ONEBOOK Sharpe > HYBK Sharpe, drawdown no more than 2 points worse, no liquidation flag |

Descriptive reports at 13 and 26 weeks only; there are no early verdicts. The run halts on a rules-hash mismatch or a
liquidation flag in C2B or ONEBOOK. If a gate fails but its interval still includes gains of a few %/yr, the verdict is
**inconclusive**, not adopt. Also reported (never used to pass): live BC equity (main), FWD-HYB's own HYBF evaluation,
cost and funding totals, time in carry, stale-weight days.

A pass leads only to a proposal to AP (a dashboard paper portfolio). It never replaces BC automatically.

## Known limits
- Spot is priced at the index, an estimate.
- Not modelled: exchange failure, ADL, tax, and maker fill risk beyond the one-day delay.
- The daily liquidation check is coarser than BC's 5-minute margin engine.
- At launch, funding was about 3%/yr, near the C2B entry hurdle of about 3.3%. The carry may stay out for long periods.
  That is a valid outcome, and C3 then earns the T-bill rate.
