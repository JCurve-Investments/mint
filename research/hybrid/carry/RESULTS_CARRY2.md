# HYB-2 CARRY-2 results — Bitcoin market-neutral carry challenger (21 Dec 2026)

Pre-registration `PREREG_CARRY2.md` (commit 8bb78bb, before scoring). Code `carry2.py`, data `fetch_basis.py`, hybrid export
`export_hybf.py`. Outputs in `out/`. Decisions 2020-07-01 .. 2025-06-30 (holdout never downloaded). Paper only. BC (live
forward carry), its rules hash, HYB-1 and FWD-HYB are untouched.

## Verdict in one paragraph
Two cheap, boring changes to the Bitcoin Carry rules add real money: **stop switching in and out** (cost-aware rule, +1.6%/yr)
and **trade with patient maker orders** (+1.4%/yr); paying T-bill interest on idle cash adds +0.4%/yr. Locking the quarterly
futures basis **does not** help after costs (K2 fails), and because it was in the bundle, the full CARRY-2 package fails its
Sharpe condition (K5). Adding the sleeve to the hybrid **as two separate pots fails** (K6, K7). The one combination that clearly
adds value is a **single book** (spot BTC inventory hedged with a perp short whose size the hybrid's view sets), about
+9%/yr over the hybrid with the same drawdown, but it was designed after seeing K7, so it is a lead for a forward shadow, not a pass.

## Registered tests (Holm across K1–K7)
| id | test | annualised difference, 90% CI | Holm p | result |
|---|---|---|---|---|
| K1 | cost-aware switching (C1) vs BC rules | +1.63% [+0.87, +2.40] | 0.004 | **pass** |
| K2 | + quarterly basis leg (C2) vs C1 | −0.56% [−1.64, +0.56] | 1.00 | fail |
| K3 | T-bill on idle cash (C3) vs BC rules | +0.42% [+0.21, +0.66] | 0.030 | **pass** (mechanical) |
| K4 | maker execution, fills 1 day late (C4) vs BC rules | +1.36% [+1.02, +1.72] | 0.004 | **pass** |
| K5 | CARRY-2 (C1+C2+C3+C4) vs BC rules | +2.07% [+0.67, +3.50] | 0.038 | fail: Sharpe 4.7 < 5.3 (basis leg adds noise) |
| K6 | hybrid + CARRY-2, inverse-vol split vs hybrid | −23.2% [−45.8, −1.6] | 1.00 | fail: sleeve gets ~89% of capital |
| K7 | hybrid + CARRY-2 on the hybrid's idle capital vs hybrid | +0.36% [−1.34, +2.39] | 1.00 | fail: resize costs eat the carry |

## Sleeves (whole $10,000, net of costs)
| | CAGR | Sharpe | max DD | in trade | round trips | costs (5 yr) | costs ×2: CAGR |
|---|---|---|---|---|---|---|---|
| B0 = BC rules (daily approx.) | 7.2% | 5.3 | −3.1% | 85% | 13 | 14.8% | 4.0% |
| B0 + C1 | 9.0% | 8.5 | −1.3% | 99% | 2 | 7.0% | — |
| CARRY-2 (registered bundle) | 9.4% | 4.7 | −1.5% | 98% | 2 | 6.0% | 8.3% |
| C1+C3+C4 (exploratory: bundle without the failed C2) | 9.7% | 9.6 | −0.8% | 97% | 3 | 3.8% | — |
Per year, B0: 2020 (H2) +4.8, 2021 +23.1, 2022 −2.7, 2023 +4.3, 2024 +7.6, 2025 H1 +0.5%. C1+C3+C4: +7.0, +24.4, +2.4, +5.7,
+8.9, +1.5%. **Carry is shrinking:** 2021 made a third of all the money, and 2025 H1 earned about 3%/yr annualised.

## Exploratory K8 (Amendment 1, not a pass): one book
| | CAGR | Sharpe | max DD | gain over hybrid, 90% CI |
|---|---|---|---|---|
| Hybrid HYBF alone (same window) | 36.5% | 1.31 | −28.0% | — |
| One book with BC rules | 46.3% | 1.57 | −28.8% | +7.0% [+4.1, +10.2] |
| One book with CARRY-2 | 49.5% | 1.68 | −25.6% | +9.0% [+6.5, +12.2] |
| One book with C1+C3+C4 | 49.8% | 1.66 | −25.1% | +9.3% [+6.8, +12.3] |
The hybrid is long only 38% of the time on average and pays 4%/yr in funding on its perp longs. Holding spot BTC and letting the
view set the hedge turns that idle capital into carry without any extra trading or leverage. On 18% of days the hybrid wants
more than 75% exposure; the net perp is then long and pays funding exactly as the hybrid does today.

## AP's four questions
1. **Who pays us?** Leveraged longs on perpetuals and dated futures, who pay for cheap leverage with no expiry. For C3, the
   Treasury. For C1/C4 nobody pays us: we stop paying exchanges and market makers.
2. **Why does it persist?** Arbitrage capital is limited and paid for exchange-default risk, two-wallet margin risk and balance
   sheet. It is being competed away: the sleeve earned 23-24% in 2021 but about 3%/yr (annualised) in 2025 H1, and Kraken's own funding over the last year averaged about 3.6%/yr.
3. **Can MINT capture it?** Yes for funding, costs and cash: a daily decision is fast enough because funding persists for weeks.
   The quarterly basis is capturable but did not pay after costs and noise.
4. **Profitable after realistic costs?** Yes on 2020–25 history, still +8.3%/yr with costs doubled, but at today's funding
   levels the sleeve earns about T-bill rates, and exchange failure (not modelled) would hit both legs at once.

## Limits
Binance funding and prices as a proxy for Kraken; coin-margined quarterlies treated as linear USD contracts and priced against
USDT spot (adds noise to K2); maker fills assumed complete one day late; intraday margin not simulated (BC's stress test covers
it); no exchange default, ADL or tax. CARRY-2 rules have no fitted parameters, so frozen = walk-forward. The in-sample choice of
which components to keep makes every number above optimistic: only a forward shadow can confirm.

## Recommendation (needs AP approval; nothing launched)
A forward paper shadow beside BC (BC unchanged): **CARRY-2b = C1 + C3 + C4** on Kraken data, and the **one-book hybrid** (spot
inventory + perp hedge sized by HYBF) as the candidate unified Bitcoin system for HYB-2. Drop the quarterly basis leg.
