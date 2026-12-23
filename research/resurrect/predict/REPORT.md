# RESURRECT-1 predict: what should MINT predict, and should it learn? (23 Dec 2026)
**No objective beat the present rule, and learning did not beat a frozen model.** 4 counted p-values, none below .10 before correction. Data to 30 June 2025, all used before, so gate C was out of reach. Rules, power and one amendment: PREREG.md. Numbers: out/.
## Objectives: 17,299 trades and 156,053 held days, 2008-2025 (coins 2021-2025), one framework
Extra link = rank link with the outcome beyond a volatility-and-trend rival. Points = gain a year at equal 10% risk after costs, for the pooled book.
| Objective | Link (rival) | Extra (error) | Families left out | Calibration (1 = right) | Points (error) [90%] | Beats random | Bitcoin / gold points | Class |
|---|---|---|---|---|---|---|---|---|
| Direction, 10 days | .018 (.031) | -.001 (.015) | -.009 | .11 | -0.5 (.5) [-1.3, 0.5] | 7% | -0.7 / +0.9 | rejected |
| Win | .014 (.005) | .013 (.013) | .012 | -.02 | +0.2 (.5) [-0.5, 1.1] | 41% | -0.1 / -0.4 | inconclusive, narrowly |
| Net return | -.026 (-.028) | -.013 (.012) | -.018 | -.22 | +0.2 (.4) [-0.5, 0.97] | 45% | -0.5 / -0.6 | rejected, narrowly |
| Big win | .078 (.103) | -.001 (.013) | .045 | .60 | -0.2 (.4) [-0.9, 0.4] | 10% | -1.5 / -0.3 | predictive, not profitable |
| **Big loss** | **.183 (.158)** | **.094 (.012)** | .067 | 1.03 | -0.1 (.5) [-0.8, 0.7] | 67% | +0.4 / -0.4 | **predictive, not profitable** |
| Best plus worst point | -.010 (.011) | -.029 (.015) | -.009 | .24 | -0.3 (.4) [-1.0, 0.5] | 5% | -1.2 / -0.1 | rejected |
| Beat cash | -.003 (.000) | -.004 (.012) | -.008 | -.21 | +0.6 (.4) [-0.1, 1.3] | 84% | -0.5 / -0.4 | inconclusive |
| **P2** enter now or wait | .022 (.044) | -.002 (.014), p .55 | .005 | .17 | +0.6 (.3) [-0.0, 1.1]; +0.16 (.13) [-0.1, 0.4] over waiting without a clue | 93% | -0.9 / +0.3 | rejected |
| **P3** win and loss joined | -.048 (-.030) | -.037 (.014), p .997 | -.040 | -.66 | -0.2 (.5) [-1.0, 0.6] | 27% | -1.3 / -0.7 | rejected |
| **P1** keep holding | .014 (-.004) | .017 (.014), p .105 | .038 | -.04 | -0.4 (.5) [-1.2, 0.5] | 97% | -1.4 / -0.7 | rejected as a rule; forecast inconclusive |

"Rejected" is for the pooled book only. Errors for Bitcoin alone are 0.9 to 1.5 points, for gold 0.4 to 0.8: most answers there are **inconclusive**.
- **Why loss forecasts earn nothing:** the trades with the highest loss chance also have the fattest wins. Average result by third of loss chance: -.008 low, -.013 middle, +.031 high; cutting the risky ones gives -0.1.
- **Hold** picks better days than chance (beats 97% of time-shifted twins, +0.5 (.3) over its cost-matched daily twin) but its resizing costs about 0.6 points and it ends below doing nothing. Leaving when the forecast is below zero: -1.9. Trained without the family: link better, money worse (-0.7). Trees: extra link -.003.
- **Waiting** three days on every entry, no clue: +0.7 (.6). It skips short false starts; not proven, not a forecast.
- The pooled trend book itself earns only 1.1 points a year above T-bills at 10% risk. It is a good place to look for skill, a poor stand-in for MINT.
## Learning, same hold task (2008-2025), and planted signals of link .10
| Learner | Real link | Minus frozen (error) | Control: size of move | Never changes | Months until a dead clue is halved | ...a reversed clue | First year after a dead clue returns |
|---|---|---|---|---|---|---|---|
| Frozen at 2007 | .003 | | .160 | .069 | never | never | .067 |
| Yearly refit | -.019 | -.022 (.027) | .147 | .069 | 96 | 36 | .070 |
| Online fast / slow | .008 / .002 | +.005 (.031) / -.001 (.021) | .130 / .158 | .043 / .062 | 5 / 63 | 3 / 21 | .018 / .033 |
| **P4** forgetting, 3 years | -.003 | -.005 (.034), p .55 | .153 | .059 | 21 | 8 | .029 |
| Change-detecting | .003 | +.001 (.033) | .138 | .053 | 22 | 9 | .030 |
| Switching off clues | -.016 | -.019 (.029) | .151 | .067 | 35 | 17 | .030 |
| Risk-only | -.036 | -.039 (.013) | .157 | .059 | 18 | 7 | .037 |
| Shared with shrunk own part | -.013 | -.016 (.032) | .158 | .042 | not within the data | 72 | .056 |

Bitcoin alone minus frozen +.10 (.11), gold alone +.07 (.06), only because frozen was negative there (own links -.02, .00); on size of move both are worse alone (-.06 (.03), -.07 (.03)). Calibration of the frozen model on size stays .58 to .95 over four periods; on hold no learner keeps a stable slope. Rising against calm volatility: no clear difference.
**How much is needed?** Learning wins only if the link is large AND changes. All markets: a link of .05 that reverses, learning is better in 96% of worlds, visible in 54%; .10 reverses 100%; .10 that drifts 88%, visible 38%; a link that stays the same never needs learning. Bitcoin alone: even .30 is visible in 13% of worlds at most; gold alone: .30 that reverses, 50%. MINT's measured link is about .00 (.025). **It does not have the strength, and on Bitcoin alone it does not have the data.** Where a real link exists (size of move) it is stable, so frozen is enough. Verdict: learning is inconclusive on all markets, data deficiency on Bitcoin and gold.
## Faults and disclosures
- First daily twin overcharged costs and flattered every rule (wait +1.7, now +0.2): amendment 1. A crash fix changed no number.
- p-values were also printed for the seven uncounted objectives; only big loss is small, already known from THREE-1.
- Inherited from THREE-1: closed days are filled forward, so 17% of fund and futures signals (Fridays) fill at the same close. Futures rolls are not modelled.
- With no signal planted, the fast online learner still scores +.015 from its moving average level: do not read a small plus as skill.
- 8 worlds a point in pred, 24 in learn: found-rates are rough. Learning uses straight-line models only.
