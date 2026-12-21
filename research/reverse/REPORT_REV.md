# MINT reverse-engineering profitability: REV-1 and REV-2 report (21 Dec 2026)

Pre-registrations: `PREREG_REV1.md` (c67855ddf) and `PREREG_REV2.md` (e81af5630), both pushed before their data was
loaded. Code: `rev.py`, `study_rev1.py`, `study_rev2.py`, `fetch.py`. Results: `out/rev1_results.json`,
`out/rev2_results.json`, frozen discovery choices `out/frozen_D.json`, `out/rev2_frozen_dis.json`.
Holdout (>= 2025-07-01) never loaded (hard cut in fetch, assert in rev.panel). Everything is **historical**.
One numerical fix in REV-2 before any result was printed: zero-volatility stretches and infinite feature values set to
missing (the first run crashed in the regression).

## 1. The answer in five sentences
1. Over 2020-2025H1 nearly all trend-trading profit came from a handful of large moves: BTC had **12 swings of at least
   two "thresholds"** (6 up, 6 down), and the single March 2020 - November 2021 up-swing (+1,307 %) dominates. The best
   5 of 80 quant-base trades made **104 %** of the base's profit.
2. A trend rule wins **37 %** of trades even on randomly shuffled returns, with a payoff ratio of about 3. That is how a
   44 % hit rate can be profitable: the win rate is a by-product of "cut losers early, let winners run", not of skill.
3. Decomposed, BTC quant-base profit is **56 % market exposure (drift) and 44 % timing**, and the timing part is almost
   entirely the 2022 decline it sat out (timing +0.68 log in 2020-22, +0.09 in 2023-25H1). Gold profit is **all
   exposure**: the MA rule's timing contribution is negative (-0.08 log) and no better than shuffled returns (p 0.71).
4. Nothing we can observe beforehand (volatility state, momentum strength, distance from highs, volume, VIX, S&P,
   dollar, yields, BTC funding, gold COT) reliably separates the big winning trend trades from the losers: **0 of 12**
   pre-registered tests pass for BTC/gold and **0 of 4** on 27 other markets with ~2,000 independent trades per decade.
5. The root cause is precise: a single asset offers only **12-16 independent trend trades per 2.5-3 years**, so the
   smallest detectable condition effect is an information coefficient of 0.6-0.7. The discovery-period effects
   (0.25-0.41) were noise and flipped sign. On 27 markets the power is there, and the effects are ~0.

## 2. Profitability decomposition (2020-01 .. 2025-06, sized log P&L; "perfect" = hindsight benchmark only)
| | BTC quant base | BTC current MINT | Gold quant base | Gold current MINT |
|---|---|---|---|---|
| CAGR / Sharpe / max DD | 44.5 % / 1.36 / -39 % | 30.9 % / 0.99 / -34 % | 6.4 % / 0.65 / -24 % | 7.6 % / 0.78 / -19 % |
| Buy and hold | 63.4 % / 1.10 / -77 % | | 15.1 % / 0.92 / -21 % | |
| Trades, hit rate, payoff | 80, 42.5 %, 3.3 | 21, 33 %, 11.0 | 6, 50 %, 3.5 | 17, 53 %, 4.2 |
| Total log P&L | 2.03 | 1.48 | 0.34 | 0.40 |
| of which exposure (beta) / timing | 1.14 / +0.88 | 1.30 / +0.18 | 0.43 / -0.08 | 0.41 / -0.01 |
| Best-5 share of profit | 104 % | 122 % | 118 % | 126 % |
| Value of perfect direction (skip all losers) | +1.58 | +0.40 | +0.15 | +0.12 |
| Value of perfect entry (at the swing extreme) | +3.17 | +1.07 | +0.33 | +0.20 |
| Value of perfect exit (at the best close) | +2.92 | +1.70 | +0.42 | +0.41 |
| Trading costs paid | 0.18 (~3 %/yr) | 0.04 | 0.03 | 0.05 |
| One extra day of execution delay | +0.07 (no harm) | | +0.05 (no harm) | |
| Unit size instead of vol sizing | 2.83 log, Sharpe 1.40, DD -47 % | | 0.48, Sharpe 0.66, DD -28 % | |

Random-walk null (same rule on 300 shuffled-return paths, BTC): hit rate 37 %, payoff 3.1, CAGR median 20.9 %
(90th pct 41.2 %); the real 44.5 % is beaten by 5.7 % of shuffles. Gold: null CAGR 8.2 %, real 6.4 % (p 0.71).
Hit rate vs Sharpe across BTC lookbacks 5-250 days: hit rates 30-50 % everywhere; the best Sharpe (250-day, 1.49) has
46 % hits and a payoff of 19.

Contribution verdicts (what genuinely contributes vs merely correlates):
- **Market exposure to a rising asset (drift)**: the largest contributor for both assets. Genuine, not predictive.
- **Exit discipline (cutting losers, holding winners)**: creates the payoff asymmetry. Genuine but mechanical; it
  already exists in the base rule. Hindsight exit value is large but no rule we tested (U2 trailing stops) captures it.
- **Directional accuracy**: secondary. A 37 % hit rate is what no skill looks like; BTC adds ~5 points.
- **Entry timing / execution delay**: one extra day costs nothing at daily scale. Not a cause of missed profit.
- **Position sizing**: vol sizing lowers drawdown, does not raise return per unit risk much. Risk control, not alpha.
- **Trading costs**: ~3 %/yr for BTC; real but small; already addressed by CARRY-2 K1/K4.
- **Volatility regime, macro, positioning (funding, COT), expectations (VIX)**: correlated with outcomes inside one
  period only; no out-of-sample contribution (section 4).

## 3. What MINT was missing (ranked by missed value, current MINT = published Time Machine learner)
| rank | cause | BTC | Gold | evidence |
|---|---|---|---|---|
| 1 | **Decision rule kept it long after a decline was identifiable** (learner's long tilt) | -0.68 log over 9 declines (base: -0.08 over 3); largest 2020-02 (-0.30) | -0.15 over 11 (base -0.25) | swing classification A4 |
| 2 | **Timing that subtracts value** (learner rules vs simple trend) | timing +0.18 vs base +0.88; 2023-25 timing -0.41 | about equal | beta/timing split |
| 3 | **No identifiable signal** for which trend trades become the big winners | 0/12 + 0/4 tests | same | F, U tests |
| 4 | Missed parts of captured up-swings (exits/size) | -0.96 log residual on 6 swings, all classed captured | -0.14 | A4 |
| 5 | Short side unused | 2.55 log hindsight over 6 declines | 0.56 | but shorting had negative value out of sample (BTC -0.44 theta, gold -0.57 theta in 2023-25): correctly avoided |
| - | Execution delay | not a cause | not a cause | extra-day test |
| - | Missing information | none of the tested classes adds; options, order flow, regional premiums are tested in other threads | | |

## 4. Confirmatory tests (Holm)
REV-1 (BTC, gold; discover 2020-22, confirm 2023-25H1), 12 tests, 0 pass:
- T trend-state edge in the opportunity label: BTC +0.39 theta (D) -> -0.09 (C), p 0.57; gold +0.20 -> -0.09, p 0.60.
- F conditions selected on D (all reversed or vanished on C): BTC vol regime IC +0.37 -> -0.19; dollar -0.29 -> -0.01;
  10y yield -0.25 -> -0.01. Gold distance from high +0.41 -> -0.08; 10y yield -0.40 -> -0.10; COT crowding +0.30 -> +0.19
  (p 0.12, Holm 1.00, lead only).
- U1 expected-net sizing: BTC -9.7 %/yr [-24.2, +2.8], gold -4.3 %/yr. U2 trailing-stop exit: BTC -4.5 %/yr, gold
  -12.8 %/yr [-21.8, -4.2].
REV-2 (27 markets, discover 2000-09, confirm 2010-19, ~1,900/2,400 effective trades), 4 tests, 0 pass:
- T trend vs counter-trend side: -0.002 theta (D), -0.037 (C); win rates 33-36 % = random walk.
- F: 200-day trend alignment +0.065 -> -0.031; vol compression +0.036 -> +0.026 (p 0.03, Holm 0.13, lead only).
- U pooled sizing: -0.6 %/yr. Caveat: Yahoo continuous futures include roll gaps.

## 5. What MINT should predict instead
Directional accuracy should stop being the objective: a profitable trend system is supposed to be "wrong" 55-65 % of the
time. The supported targets, in order of decidability:
1. **The return distribution** (calibrated ranges, crash probability): learnable in months (BRK-1), and MAG-1 already
   beats current MINT by ~17 coverage points; FWD-RANGE is the fastest decidable claim.
2. **Whether to hold the asset at all vs cash** (expected net drift vs cost and drawdown): currently the trend filter;
   intelligence may only change it with many-episode evidence.
3. **Probability that a decline continues** (the one timing component that paid): untested forward; needs pooled
   evidence across many declines, not BTC's 6.
Run-length ("will this trend be a big one") is **not predictable** with the information tested, on 29 markets.

## 6. Proposed unified model (simplest that the evidence supports)
Per asset: exposure to the premium (long-flat), trend filter as the decline brake, volatility sizing, cost-aware
execution, plus (BTC) carry in one book. That is already HYBF/quant base + CARRY-2, running in FWD-HYB and FWD-CARRY.
Intelligence enters only as forward-logged risk inputs (distribution and crash probability), each judged by forecast
scores, never by P&L. Every REV-tested addition reduced returns out of sample, so none is added.

## 7. Time Machine
No REV candidate passed, so no new replay was produced (a replay of a failed rule would mislead). Current views
(?model=v2, ?model=hybrid) remain the reference.
