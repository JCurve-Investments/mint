# MI-1 Track E report: which decision architecture, and can it learn? (23 Dec 2026)

Everything is **HISTORICAL** (development 2020-01..2025-06, walk-forward; holdout never loaded). Pre-registration and code
were pushed at 06:47 UTC (2dcbca53) before any outcome. `results.json` = registered run, `learning.json` = later diagnostics
(all exploratory), `journal_example.csv.gz` = one row per decision. Reproduce: `python3 decide.py priors; evaluate.py; learn.py`.

**After review (../review/REVIEW.md).** Answers 1 and 2 were reworded. C was chosen on this same period, which flatters it against every challenger.

## Answer
1. **The distributional layer was not shown to beat C,** under any prior or funding assumption we tried. The full distributional layer D-L loses to C on both assets after costs: 0 of 4
   confirmatory tests pass, smallest raw p 0.76.
2. **Learning volatility weights and outcome shapes did not improve forecasts;** other kinds of learning were not tested. Its forecasts were slightly *worse*; its extra BTC profit came mostly from a
   somewhat larger position.
3. **C is already the log-growth answer.** With a constant Sharpe ratio S, the growth-optimal exposure is S / volatility.
   C is therefore a Kelly rule with a net premium of 0.40 Sharpe (BTC) or 0.12 (gold) when the trend is on and none when
   it is off (algebra, not a fit). An elaborate layer can only differ through the size of the premium, which data cannot settle.

## Confirmatory tests (raw one-sided p; the campaign applies Holm)
| id | test | effect, 90% range | raw p | smallest detectable | costs x2 | result |
|---|---|---|---|---|---|---|
| E1 | D-L vs C, BTC, alpha/yr | -5.0% [-15.0, +5.0] | 0.78 | 15.5% | -5.1% | fail |
| E2 | D-L vs C, gold, alpha/yr | -2.2% [-5.8, +1.9] | 0.78 | 6.3% | -2.9% | fail |
| E3 | D-L vs D-F, BTC, CRPS gain | -0.38% of CRPS [-0.85, +0.03] | 0.93 | 0.66% | - | fail |
| E4 | D-L vs D-F, gold, CRPS gain | -0.23% [-0.78, +0.36] | 0.76 | 0.86% | - | fail |
n = 2,007 / 2,004 calendar days (E1/E2), 2,003 / 1,376 forecasts (E3/E4). The ranges do not exclude a BTC gain up to 5%/yr.

Profit of learning over frozen (beside E3/E4): BTC +3.2%/yr [+0.2, +6.3], p 0.037; gold +1.3% [-0.2, +2.6], p 0.080. Measured
against the frozen book itself instead of buy-and-hold, BTC falls to +1.7% [-0.9, +4.2], p 0.14. A profit-only rule would
have been tempted to promote a learner whose forecasts were no better: this is why the score was made primary.

## Books, costs x1 (net CAGR from sim.run; "+T" adds T-bill interest on idle capital)
| BTC | CAGR (+T) | Sharpe | Sortino | max DD | turnover/yr | exposure | cash time | trades | CAGR at costs x2 |
|---|---|---|---|---|---|---|---|---|---|
| **C** | 41.5 (44.3) | 1.33 | 2.16 | -37.4 | 21.6 | 0.40 | 43% | 80 | 37.3 |
| D-L learning | 38.0 (40.9) | 1.45 | 2.33 | -34.1 | 11.6 | 0.39 | 5% | 10 | 35.3 |
| D-F frozen | 33.0 (35.8) | 1.39 | 2.20 | -32.1 | 9.1 | 0.36 | 5% | 10 | 31.1 |
| Conformal size on C | 50.4 (53.4) | 1.38 | 2.22 | -36.8 | 22.1 | 0.45 | 43% | 80 | 46.0 |
| HYBF | 40.8 (43.8) | 1.37 | 2.23 | -28.0 | 24.0 | 0.38 | 42% | 80 | 36.2 |
| Regime half size | 29.4 (32.1) | 1.18 | 1.91 | -36.6 | 20.6 | 0.33 | 43% | 80 | 25.8 |
| Expert mixture | 32.1 (34.6) | 1.17 | 1.81 | -42.5 | 11.1 | 0.45 | 0% | 1 | 30.3 |
| Ridge mean (v0) | 25.5 (28.1) | 0.99 | 1.55 | -42.6 | 15.8 | 0.43 | 20% | 59 | 22.8 |
| Original TM learner | 25.1 (27.5) | 0.86 | 1.29 | -34.2 | 5.3 | 0.48 | 23% | 27 | 24.2 |
| Probability >= 0.5 | -7.7 (-5.7) | -0.13 | -0.17 | -60.7 | 20.8 | 0.29 | 58% | 78 | -10.3 |
| Vol-targeted hold | 37.3 (39.5) | 0.98 | 1.43 | -60.9 | 1.9 | 0.70 | 0% | 1 | 37.0 |
| Buy and hold | 50.5 (52.4) | 0.97 | 1.42 | -78.4 | 0 | 1.00 | 0% | 1 | 50.5 |
| Hold matched to D-L / C | 22.8 / 23.8 | 0.97 | 1.42 | -41 / -43 | 0 | 0.39 / 0.40 | 0% | 1 | - |

| Gold | CAGR (+T) | Sharpe | Sortino | max DD | turnover/yr | exposure | cash time | trades | CAGR at costs x2 |
|---|---|---|---|---|---|---|---|---|---|
| **C** | 7.3 (9.3) | 0.72 | 1.00 | -15.9 | 2.8 | 0.54 | 27% | 7 | 6.9 |
| D-L learning | 2.5 (5.0) | 0.39 | 0.54 | -15.2 | 1.8 | 0.30 | 32% | 5 | 1.2 |
| D-F frozen | 1.8 (4.3) | 0.26 | 0.35 | -14.3 | 1.4 | 0.35 | 31% | 3 | 0.3 |
| Conformal size on C | 7.5 (9.3) | 0.73 | 1.01 | -15.4 | 2.5 | 0.54 | 27% | 7 | 7.1 |
| HYBF | 4.4 (6.4) | 0.47 | 0.64 | -15.9 | 9.1 | 0.51 | 31% | 27 | 3.1 |
| Regime half size | 5.2 (7.4) | 0.67 | 0.92 | -12.9 | 4.9 | 0.41 | 27% | 7 | 4.5 |
| Expert mixture | 5.1 (7.2) | 0.68 | 0.95 | -11.9 | 1.1 | 0.45 | 0% | 1 | 4.9 |
| Ridge mean (v0) | -0.7 (1.6) | -0.05 | -0.06 | -25.5 | 9.8 | 0.30 | 49% | 36 | -2.1 |
| Original TM learner | 5.0 (6.9) | 0.53 | 0.73 | -21.0 | 6.2 | 0.54 | 14% | 27 | 4.1 |
| Probability >= 0.5 | 6.4 (8.4) | 0.62 | 0.86 | -19.8 | 3.3 | 0.58 | 21% | 8 | 6.0 |
| Vol-targeted hold | 6.4 (8.1) | 0.56 | 0.78 | -23.3 | 1.1 | 0.76 | 0% | 1 | 6.2 |
| Buy and hold | 9.4 (10.9) | 0.62 | 0.88 | -29.6 | 0 | 1.00 | 0% | 1 | 9.4 |
| Hold matched to D-L / C | 3.1 / 5.4 | 0.62 | 0.88 | -10 / -17 | 0 | 0.30 / 0.54 | 0% | 1 | - |

Buy-and-hold pays the assumed perpetual funding (8% / 5% before real history); its entry cost falls before the window.

**Six actions (decision days):** enter / increase / maintain / reduce / exit / cash
BTC D-L 10 / 107 / 1661 / 121 / 9 / 99; BTC C 80 / 23 / 1023 / 17 / 79 / 785.
Gold D-L 5 / 20 / 888 / 23 / 4 / 440; gold C 6 / 23 / 962 / 20 / 6 / 363.

**By year (%)**
| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 H1 |
|---|---|---|---|---|---|---|
| BTC D-L | 126.9 | 58.1 | -31.7 | 97.3 | 18.3 | 2.8 |
| BTC D-F | 99.2 | 56.4 | -28.4 | 80.7 | 15.0 | 3.4 |
| BTC C | 169.1 | 42.7 | -32.3 | 119.7 | 22.7 | -3.9 |
| BTC hold | 272.2 | 41.0 | -65.7 | 136.1 | 96.2 | 13.5 |
| Gold D-L | 7.8 | -8.6 | 2.3 | -0.3 | 4.0 | 9.5 |
| Gold D-F | 7.8 | -8.0 | 2.6 | -0.2 | 1.7 | 7.0 |
| Gold C | 7.1 | -6.3 | 4.6 | 2.3 | 19.8 | 14.6 |
| Gold hold | 21.4 | -12.0 | -1.8 | 4.5 | 24.3 | 20.2 |

**By regime (annualised mean %, labels from hybrid.regimes, evaluation only):** bull / bear / sideways / volatile
BTC D-L 33 / 39 / 23 / 45; C 41 / 9 / 52 / 43; hold 25 / 115 / 0 / 103. Gold D-L 2 / 4 / 2 / 3; C 4 / 11 / 9 / 7; hold 13 / 8 / 13 / 10.
"Bear" means the trailing quarter was weak, not the next one, so hold can look good there.

**Without the best 5 trades (CAGR).** Trade counts differ (D-L rarely goes flat), so all books are also shown without the days of C's five
best trades, and without their own five best months:
| | full | without C's best 5 trade windows | without own best 5 months |
|---|---|---|---|
| BTC C / D-L / hold | 41.5 / 38.0 / 50.5 | -5.8 / -0.1 / -8.2 | 12.4 / 13.0 / 10.0 |
| Gold C / D-L / hold | 7.3 / 2.5 / 9.4 | -1.4 / -1.4 / -2.6 | 1.2 / -1.4 / 1.3 |
Every architecture lives off the same few trends. None creates profit elsewhere.

## What each part contributes (D-L with the part removed; alpha/yr against D-L; exploratory)
| removed or changed | BTC | gold | reading |
|---|---|---|---|
| trend state | **-9.9 [-18.4, -1.2]** | -1.8 [-4.3, +0.7] | the only part that clearly carries BTC value; it is C's signal |
| shortfall cap | -0.3 | -1.1 | drawdown -38 vs -34 (BTC), -20 vs -15 (gold): insurance, not return |
| cost term / no-trade zone | +0.2 | -0.2 | saves turnover (12 vs 16 BTC, 1.8 vs 4.7 gold), not visible in return |
| T-bill hurdle | +0.9 | +1.1 (raw +3.0 [-0.8, +6.9]) | gold is decided by the 5% funding + T-bill hurdle |
| uncertainty about the mean | -0.1 | -0.0 | irrelevant once the mean itself is shrunk |
| empirical shape -> normal | +2.7 [-0.0, +5.3] | +0.3 | fat-tail library made D too cautious |
| shrinkage of the premium | +5.8 [-2.8, +14.6] | +0.6 | less shrinkage moves D back toward C |
| premium learned online | -0.6 [-4.8, +4.0] | +0.4 [-1.3, +2.0] | learning alpha adds noise and turnover, no value |
| EWMA-20 only (no experts) | -1.0 | +0.1 | expert volatility mix worth nothing measurable |
| collateral 0 / 100% unpaid | +0.9 / -1.2 | +1.1 / -1.7 | financing assumption matters more than intelligence for gold |

## Alternatives against C (alpha/yr, one configuration each; leads only)
| approach | information it needs | where it fails | BTC | gold |
|---|---|---|---|---|
| C: rule + vol size | trend sign, volatility | whipsaw, fixed premium assumption | - | - |
| D: whole distribution | premium, shape, costs, rates | answer is dominated by the unknowable premium | -5.0 | -2.2 |
| Probability threshold | P(up) | ignores win size: BTC trend-on median can be <= 0 while the mean is high | **-43 [-75, -12]** | -1.2 |
| Ridge mean | many features, labels | shrinks the trend to "no position" | -13.7 [-29.7, +0.4] | -5.7 [-10.5, -0.1] |
| Regime rule | volatility state | halves size exactly when big trends run | -5.7 [-11.5, -0.0] | -0.3 |
| Online expert mixture | past profit of each expert | follows wealth, learns market exposure late | -12.1 [-21.0, -2.9] | -1.1 |
| Conformal quantile size | past errors only | controls coverage, says nothing on direction | +4.8 [-0.8, +10.8] | +0.1 |
| HYBF / TM learner | full stack | no skill beyond C | +0.2 / -17.7 | -2.5 / -1.7 |
Conformal looks best, but against C itself the BTC alpha is +2.4% [-2.9, +8.2], p 0.25: mainly a 13% larger C. Not a lead worth a test slot.
BTC D-L has the higher Sharpe (+0.11 [-0.20, +0.42], p 0.27) and half the turnover of C. That is indistinguishable from zero and on
seen data. Regressed on C it shows +7.1% alpha [-0.6, +14.0], p 0.06: a **lead** (small holdings while the trend is off), nothing more.

## Self-learning: attribution example (BTC D-L, sum of log growth in points; details in learning.json)
| year | realised | expected when deciding | forecast error known by then | unexplained | z of realised minus expected |
|---|---|---|---|---|---|
| 2020 | 81.9 | 7.0 | 1.7 | 73.2 | 2.8 |
| 2021 | 45.8 | 5.1 | 3.9 | 36.8 | 1.7 |
| 2022 | -38.1 | 4.4 | 1.8 | -44.3 | -1.7 |
| 2023 | 68.0 | 5.3 | 4.7 | 58.0 | 2.6 |
| 2024 | 16.8 | 3.1 | 5.3 | 8.4 | 0.6 |
| 2025 H1 | 2.7 | 2.3 | 3.0 | -2.6 | 0.0 |
| all | 177.2 | 27.1 | 20.4 | 129.6 | 2.6 |
- 2022 lost 38 points on decisions with a positive expected value: within bad luck (z -1.7), not evidence of bad decisions.
- Over the whole period z = 2.6 is too large for luck alone: the frozen premium was probably too low for BTC trend-on
  (forecast Sharpe 0.65, realised 2.2, standard error 0.57). Gold trend-on 0.51 vs 1.23 (0.50) is inside noise. One of four
  checks on seen data, so it is a flag for the journal, not a licence to refit.
- Against C, D-L expected +10.1 points and got -13.6 (z -0.8). On days the books differ, "good" and "bad" decisions had good outcomes
  51% and 48% of the time (509 of 989 and 443 of 926): one day's outcome says almost nothing about decision quality.
- Rejected (cash) days are scored too. BTC, 108 days: 13% of outcomes fell below the forecast 5% line; gold, 444 days: 6.5%.
- The promotion rule applied to D-L against D-F: evidence peaked at 2.5 (BTC) and 1.2 (gold) against the 20 required: not promoted.

## How long until a challenger could prove itself (80% power, one-sided 5%, fixed sample)
| true improvement | 2%/yr | 5%/yr | 10%/yr |
|---|---|---|---|
| BTC, D-type rule vs C (tracking error 14.6%) | 328 y | 53 y | 13 y |
| Gold, D-type rule vs C (5.9%) | 54 y | 8.7 y | 2.2 y |
| BTC, learner vs frozen twin (3.9%) | 23 y | 3.7 y | 0.9 y |
| Gold, learner vs frozen twin (2.2%) | 7.6 y | 1.2 y | 0.3 y |
The learner rows use a tiny tracking error; a learner that small can hardly add 5-10%.

**Proper scores are faster only for risk, not for direction** (this narrows consequence 3 of BRK-1):
| claim | profit | score difference (challenger vs twin) | direct bias test (is realised / forecast variance 1?) |
|---|---|---|---|
| volatility wrong by 20%, BTC / gold | ~1,460 y | 4,173 / 1,401 sessions (11 / 5.6 y) | 1,311 / 440 sessions (3.6 / 1.7 y) |
| volatility wrong by 50%, BTC / gold | ~230 y | 992 / 333 sessions | 397 / 133 sessions (1.1 y / 6 months) |
| direction, +0.3 Sharpe | 69 y | about 4x longer | - |
| direction, +1.0 Sharpe | 6.2 y | about 4x longer | - |
Why: a score difference contains half the squared edge as a penalty, so its t-value is half that of an ideal profit test
(simulated 10-year power at +0.6 Sharpe: profit 61%, score 25%). And what is quick to learn is worth little: a
20% volatility error costs 0.8%/yr of growth at Sharpe 0.65, 3.4% at 1.3. (Growth-optimal book assumed.)
Scoring every eligible day still helps: BTC forecasts are scored on all days, C holds a position on only 57%.

## Verified and inferred
Verified: every table above; scrambling all data after a date left all earlier decisions of 8 rules unchanged (6 dates per asset,
0 violations); C, TM and HYBF reproduce the published final figures (41.5 / 25.1 / 40.8% BTC; 7.3 / 5.0 / 4.4% gold).
Not reproduced exactly: BTC ridge v0 (25.5% here, 26.7% in final_btc.json); cause not traced, no conclusion depends on it.
`hybrid_btc.json` holds an older run (HYBF 44.0%): cite `final_btc.json`.
Inferred: the Kelly reading of C, the claim that the premium cannot be learned, transfer of all this to the future.
Limits: funding before real history is an assumption and decides D's gold result; daily bars; one path; five years; the
learning diagnostics were chosen after the registered run. The prior (0.30 +- 0.30) is a judgement and matters.

## What would change the verdict
- A challenger with campaign Holm p < 0.05 and positive net value on data nobody has seen; for BTC that needs an effect near 15%/yr
  or decades. The realistic route is low tracking error: carry, execution and financing (carry one-book lead: +9%/yr
  [+6.5, +12.2], tracking error 3.9%, about 1.2 years to decide).
- Many-market evidence for a trend premium, which would replace the prior by data instead of tuning it on BTC.
- Real gold financing below 5%: with no T-bill charge on collateral D-L gold rises from 2.5% to 6.0% CAGR, still below C.
