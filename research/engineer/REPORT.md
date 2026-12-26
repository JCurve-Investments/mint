# ENGINEER-1: refinement and stress tests of the existing MINT (26 December 2026)
Paper research. Prices up to 30 June 2025 only. The full report for AP is the tab "Engineering" of [The Road to Ideal MINT](https://claude.ai/artifact/JbUv1UZPnJcP7yhpV8N7Gr); this page is the index of the evidence.

**Result.** Harder to break, not more profitable. All six baselines rebuilt within .1 point. Verified aggregate gain: +.02 to +.06 points a year (cheaper funds). Everything else is risk, repair, or unproven. Planning centre unchanged (14, spread 5.8).

| Question | Folder | Verdict |
|---|---|---|
| Baseline, brake, double counting | `rebuild/` | holds; brake works as intended; no double counting |
| Parts, equal swing, combined version, frontier, forecast | `core/` | no candidate proven better; combined version is a cash cushion, -.3 at real past funding |
| Costs, cash, execution | `exec/` | .02 to .06 sure; exchange choice .12 to .5 |
| Stress laboratory, 19 markets, 2 generators | `lab/` | main failures shared; three repairs, one ledger fault |
| Existing intelligence | `intel/` | keep volatility, slow trend, warnings; five patches, none applied |
| Paper tests, 58 planted faults | `faults/`, `review/patches`, `review/verify`, `review/CHANGE_RECORD.md` | repaired with AP's approval (decision 27), frozen before the first scored day |
| Final independent review | `review/final/` | figures hold, seven corrections, all applied |
| Possible paper challenger (not started) | `CHALLENGER.md` | needs AP's approval (decision 29) |

## Status of every refinement
| Refinement | Gain a year | Status |
|---|---|---|
| Cheaper coin and T-bill funds | +.02 to +.06 | Independently supported (arithmetic) |
| Corrected brake | +.72 past, +.21 (.56) at equal swing, -.6 (.5) since 2015 | Operational improvement / risk improvement only |
| Reopen a closed short only after the refill | 0 past (never happened); 24 instead of 49 worst fall in the squeeze world | Operational improvement |
| Coins .30 | +.04 at 3% funding, -.89 at real past funding | Risk improvement only |
| Crash dollars .05 | -.1 to -.3 normal, +1.1 to +1.3 in failures | Risk improvement only |
| Cheaper exchange | +.12 to +.17 | Operational improvement, needs access |
| Interest on crash dollars | +.10 to +.13 | Promising but unconfirmed |
| Lower assumed slippage | up to .7 | Requires forward evidence |
| One order a day, wider zones | -.7 to +.7 | Inconclusive |
| Cutting oversized positions at .10 | 0 on 10 coins and 419 markets | Rejected |
| Resting orders, netting, weekly transfer check | 0 | Rejected |
| Second broker | cost up to $60 | Risk improvement only |
| Paper-test repairs M1 to M10 | none | Operational improvement, done |
| Live forecast results kept, price-file check, wording (patches 1 to 3) | none | Operational improvement, waits (decision 28) |
| Order-book check, news input (patches 4, 5) | none | Risk / operational, next version |

## Corrections to older papers
- `research/round4` catastrophe table, exchange fails: Best MINT 53.3 / 58.6, not 55.4 / 64.3; CORE 12.7 / 25.3, not 14.4 / 27.0. Gold -15% row slightly too mild (candidate 5: 11.3 instead of about 10.4).
- Rule R1's words differ from the program; the program is what was tested.
- `eng._v2` reopens a closed short hourly without money. No past figure is affected.
Old files are left as they are.

## Limits
All past data was studied before. The laboratory's worlds, the cost study and the centre of 14 had no second author. Tests of rules: Q1 not passed, Q2 rejected, Q4 no effect; nothing was tuned afterwards.
