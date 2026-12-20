# Development-period study: does self-learning add value beyond rising markets?

**Data:** development period only (Jan 2020 – Jun 2025). The holdout (Jul 2025 onward) is locked and was not used. These are **historical development results, not unseen performance**.

**Alpha** = return per year not explained by holding the asset (regression on buy-and-hold, so a strategy that is simply long a rising market gets alpha ≈ 0). 90% CI from a 20-day block bootstrap. Comparisons are the alpha of the daily difference, so shared market drift cancels.

## Bitcoin

| Strategy | Total | Sharpe | Max DD | Exposure | Beta | Alpha %/yr [90% CI] |
|---|---|---|---|---|---|---|
| Buy and hold | +845% | 0.97 | -78% | 1.00 | 1.00 | -0.0 [-0.0, +0.0] |
| Vol-targeted buy and hold | +472% | 0.98 | -61% | 0.70 | 0.63 | +1.9 [-6.6, +10.1] |
| MA 50/200 long-flat | +259% | 0.72 | -61% | 0.62 | 0.66 | -3.6 [-23.9, +19.9] |
| TSMOM 1m long-short, vol-targeted | +414% | 0.92 | -52% | 0.70 | -0.03 | +39.9 [+6.9, +74.2] |
| TSMOM 1m long-flat, vol-targeted | +573% | 1.33 | -37% | 0.40 | 0.30 | +20.5 [+2.6, +37.9] |
| TSMOM 3m long-short, vol-targeted | +2% | 0.22 | -67% | 0.70 | 0.14 | +0.5 [-29.7, +31.9] |
| TSMOM 3m long-flat, vol-targeted | +179% | 0.73 | -44% | 0.45 | 0.39 | +0.7 [-15.6, +19.1] |
| TSMOM 12m long-short, vol-targeted | +448% | 0.96 | -44% | 0.69 | 0.33 | +19.6 [-9.6, +48.3] |
| TSMOM 12m long-flat, vol-targeted | +535% | 1.12 | -40% | 0.51 | 0.48 | +11.0 [-4.7, +26.1] |
| TSMOM blend 1/3/12m, vol-targeted | +287% | 0.98 | -33% | 0.45 | 0.15 | +20.1 [-1.2, +41.1] |
| Frozen twin (long-short) | +159% | 0.69 | -34% | 0.49 | 0.25 | +7.7 [-15.1, +32.7] |
| Learning model (long-short) | +243% | 0.86 | -34% | 0.48 | 0.40 | +2.9 [-11.4, +17.7] |
| Learning, drift factor removed | +73% | 0.47 | -39% | 0.47 | 0.21 | +2.1 [-19.4, +25.2] |
| Frozen twin (long-flat) | +157% | 0.73 | -35% | 0.39 | 0.35 | +0.1 [-15.2, +15.5] |
| Learning model (long-flat) | +252% | 0.87 | -33% | 0.48 | 0.41 | +3.2 [-11.2, +17.4] |
| Learning long-flat, drift removed | +116% | 0.65 | -39% | 0.36 | 0.32 | -1.8 [-16.3, +14.1] |
| RLS online learner (long-short) | +66% | 0.58 | -33% | 0.20 | 0.12 | +4.0 [-8.7, +17.9] |
| RLS online learner (long-flat) | +121% | 0.91 | -22% | 0.17 | 0.16 | +6.0 [-4.0, +17.0] |
| Bandit over sleeves | +327% | 0.89 | -48% | 0.53 | 0.45 | +5.9 [-11.6, +24.4] |
| Equal-weight sleeves (no learning) | +376% | 0.96 | -40% | 0.53 | 0.51 | +4.2 [-10.1, +18.9] |

**Learning vs no learning** (alpha of the difference, %/yr):

| Comparison | Alpha [90% CI] | p | 2020 | 2021 | 2022 | 2023 | 2024 | 2025H1 |
|---|---|---|---|---|---|---|---|---|
| Learning − frozen (long-short) | -4.7 [-15.7, +7.5] | 0.53 | +4.4 | +3.6 | -41.4 | +43.5 | +6.3 | +10.5 |
| Learning without drift − frozen | -5.5 [-11.4, +1.1] | 0.15 | -19.3 | -8.4 | -9.0 | -0.6 | -5.8 | +0.1 |
| Learning − frozen (long-flat) | +3.0 [-2.4, +8.7] | 0.34 | +4.5 | +2.2 | -6.7 | +25.0 | +5.9 | +5.1 |
| RLS − frozen (long-short) | -3.6 [-27.6, +19.6] | 0.75 | -33.4 | +13.7 | -36.0 | -7.7 | -17.3 | +16.7 |
| Bandit − equal-weight sleeves | +1.8 [-5.5, +9.3] | 0.71 | -14.0 | +16.4 | -3.7 | -6.7 | -3.8 | +2.8 |

**Factor admission** (pre-registered sign, +0.2 weight on the frozen trend core; Holm-adjusted p):

| Factor | Sign | Alpha added [90% CI] | p | p Holm |
|---|---|---|---|---|
| calm | + | -3.0 [-9.4, +3.4] | 0.42 | 1.00 |
| vix_calm | + | +2.9 [-6.5, +12.6] | 0.74 | 1.00 |
| equities_3m | + | +4.8 [-3.0, +14.5] | 0.43 | 1.00 |

Bandit average weights: {'Trend core (frozen)': 0.15, 'MA 50/200 long-flat': 0.24, 'Vol-targeted hold': 0.23, 'TSMOM 12m long-flat': 0.19, 'Cash': 0.19}

**Carry sleeve** (2021-05-01 – 2025-06-30): total +25.3%, CAGR +5.6%, Sharpe 7.68, max DD -1.2%, in trade 82% of days, 23 switches (BTC carry (long spot / short perp)). Funding = Binance 8h proxy (third-party mirror). Basis not modelled. Exchange/counterparty risk not modelled.

**Carry sleeve** (2022-03-24 – 2025-06-30): total +16.7%, CAGR +4.8%, Sharpe 4.22, max DD -1.2%, in trade 82% of days, 16 switches (BTC carry (long spot / short perp), with basis P&L). Funding = Binance 8h proxy (third-party mirror). Basis P&L from Kraken perp vs index closes. Exchange/counterparty risk not modelled.

## Gold

| Strategy | Total | Sharpe | Max DD | Exposure | Beta | Alpha %/yr [90% CI] |
|---|---|---|---|---|---|---|
| Buy and hold | +65% | 0.62 | -30% | 1.00 | 1.00 | +0.0 [-0.0, +0.0] |
| Vol-targeted buy and hold | +41% | 0.57 | -23% | 0.76 | 0.71 | -0.5 [-2.5, +1.0] |
| MA 50/200 long-flat | +74% | 0.74 | -20% | 0.74 | 0.79 | +2.9 [-1.7, +7.6] |
| TSMOM 1m long-short, vol-targeted | -43% | -0.75 | -53% | 0.76 | 0.23 | -11.8 [-20.9, -4.1] |
| TSMOM 1m long-flat, vol-targeted | -8% | -0.10 | -33% | 0.46 | 0.47 | -6.0 [-10.7, -1.8] |
| TSMOM 3m long-short, vol-targeted | -11% | -0.11 | -38% | 0.76 | 0.35 | -5.1 [-12.8, +2.4] |
| TSMOM 3m long-flat, vol-targeted | +14% | 0.28 | -27% | 0.51 | 0.53 | -2.6 [-6.8, +1.1] |
| TSMOM 12m long-short, vol-targeted | +10% | 0.20 | -38% | 0.76 | 0.44 | -2.2 [-8.4, +3.6] |
| TSMOM 12m long-flat, vol-targeted | +26% | 0.44 | -29% | 0.58 | 0.58 | -1.2 [-4.8, +2.0] |
| TSMOM blend 1/3/12m, vol-targeted | -15% | -0.24 | -38% | 0.54 | 0.34 | -6.0 [-11.9, -0.4] |
| Frozen twin (long-short) | +12% | 0.26 | -26% | 0.50 | 0.37 | -1.3 [-6.9, +4.0] |
| Learning model (long-short) | +29% | 0.49 | -23% | 0.58 | 0.55 | -0.7 [-3.8, +2.2] |
| Learning, drift factor removed | -0% | 0.03 | -15% | 0.23 | 0.13 | -1.2 [-5.3, +2.3] |
| Frozen twin (long-flat) | +20% | 0.41 | -21% | 0.41 | 0.44 | -0.8 [-4.8, +3.0] |
| Learning model (long-flat) | +29% | 0.50 | -23% | 0.58 | 0.55 | -0.7 [-4.0, +1.9] |
| Learning long-flat, drift removed | +17% | 0.45 | -11% | 0.23 | 0.29 | +0.1 [-3.3, +3.2] |
| RLS online learner (long-short) | +2% | 0.13 | -4% | 0.11 | 0.12 | -0.8 [-2.8, +1.4] |
| RLS online learner (long-flat) | +2% | 0.10 | -4% | 0.09 | 0.13 | -1.0 [-2.5, +0.7] |
| Bandit over sleeves | +27% | 0.48 | -21% | 0.51 | 0.53 | -0.8 [-3.9, +2.2] |
| Equal-weight sleeves (no learning) | +39% | 0.59 | -20% | 0.60 | 0.61 | +0.1 [-3.0, +2.9] |

**Learning vs no learning** (alpha of the difference, %/yr):

| Comparison | Alpha [90% CI] | p | 2020 | 2021 | 2022 | 2023 | 2024 | 2025H1 |
|---|---|---|---|---|---|---|---|---|
| Learning − frozen (long-short) | +0.6 [-3.2, +4.3] | 0.78 | +0.0 | +0.0 | +1.4 | +8.2 | +3.6 | +1.0 |
| Learning without drift − frozen | +0.1 [-5.2, +5.2] | 0.95 | +0.0 | +7.7 | +1.2 | +7.7 | -16.4 | -13.2 |
| Learning − frozen (long-flat) | +0.2 [-2.1, +2.5] | 0.87 | +0.0 | -4.5 | +1.5 | +5.9 | +3.6 | +1.0 |
| RLS − frozen (long-short) | +0.6 [-4.4, +6.0] | 0.80 | -3.4 | +12.1 | +0.9 | +6.7 | -15.8 | -12.0 |
| Bandit − equal-weight sleeves | -0.9 [-1.6, -0.1] | 0.08 | -1.9 | +0.0 | -1.6 | -1.6 | -2.5 | -2.4 |

**Factor admission** (pre-registered sign, +0.2 weight on the frozen trend core; Holm-adjusted p):

| Factor | Sign | Alpha added [90% CI] | p | p Holm |
|---|---|---|---|---|
| calm | + | -1.2 [-3.1, +0.5] | 0.23 | 1.00 |
| vix_calm | − | -1.6 [-3.8, +0.8] | 0.29 | 1.00 |
| dollar_3m | − | -0.5 [-1.7, +0.8] | 0.57 | 1.00 |
| real_yield_3m | − | -1.0 [-2.8, +0.9] | 0.40 | 1.00 |
| cot_crowding | − | -1.5 [-4.1, +1.1] | 0.34 | 1.00 |

Bandit average weights: {'Trend core (frozen)': 0.18, 'MA 50/200 long-flat': 0.23, 'Vol-targeted hold': 0.21, 'TSMOM 12m long-flat': 0.19, 'Cash': 0.18}

