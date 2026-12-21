# HYB-2 carry challenger "CARRY-2" — pre-registration (21 Dec 2026, written before any strategy return was computed)

Parent rules: `research/hybrid/PREREG_HYB2.md` (path B, market-neutral sleeve). Paper only. Free data only. Development period
only (decisions 2020-07-01 .. 2025-06-30; nothing on or after 2025-07-01 is downloaded or read). The live Bitcoin Carry
portfolio (BC, `paper/FORWARD_BTC_PREREG.md`, rules hash `35fb0e0b429748bb`), the forward portfolios, HYB-1 and FWD-HYB are
not touched: CARRY-2 is a challenger built beside them in `research/hybrid/carry/`.

Data seen before writing this file: coverage and row counts of the files below only (no returns, no funding averages).

## 0. Data (all free)
| use | series | source |
|---|---|---|
| funding | `b_btc_funding_8h_v` (Binance USDT-margined BTCUSDT perpetual, 8h settlements, 2020-01..) | Binance Vision, already in `research/timemachine/data/store` |
| spot | Binance BTCUSDT spot daily klines | Binance Vision, `research/hybrid/carry/data/basis_daily.csv` (fetch_basis.py) |
| perp price | Binance BTCUSDT perpetual daily klines | same |
| dated futures | Binance coin-margined quarterly BTCUSD_YYMMDD daily klines (200925 .. 250926) | same |
| cash rate | Yahoo ^IRX (`y_irx`, 13-week T-bill), point in time | store |
Kline stamped day D closes at D+1 00:00 UTC and is known at that decision. Funding earned while holding over day D = the
settlements at 08:00 D, 16:00 D and 00:00 D+1. Binance is a proxy venue for Kraken (MINT's paper venue); costs are Kraken's.

## 1. The four questions (AP, 21 Dec)
**Funding collection.** *Who pays:* leveraged longs on perpetuals pay shorts a premium for cheap, no-expiry, capital-light
leverage. *Why it persists:* demand for leverage is pro-cyclical and retail-heavy, while arbitrage capital is limited (two legs,
two wallets, exchange-default risk, balance-sheet cost); the premium is the price of that risk, not a free lunch. *Capture:*
yes, a daily 00:00 UTC decision is fast enough because funding is persistent over weeks. *After costs:* the open question;
BC's taker costs (spot 0.40% + 0.05% slippage per leg) make each round trip cost ≈1.1% of notional, so whipsaw switching
is the main leak. **Improvement tested: a cost-aware forecast rule instead of the fixed 5% / 0% trigger (C1).**

**Futures basis.** *Who pays:* the same leveraged-long demand, expressed in dated futures; plus hedgers who prefer a fixed
date. *Why it persists:* the same limits to arbitrage; the dated basis locks a fixed rate to expiry instead of a floating one,
so it is worth more than funding when funding is expected to fall. *Capture:* yes with daily data; the dated leg is less liquid
(higher cost) and must be rolled. **Improvement tested: hold the short in the nearest quarterly when its annualised basis beats
the funding forecast by more than the switch cost (C2).**

**Transaction costs.** *Who pays:* nobody pays us; we stop paying the spread. A daily, non-urgent signal can rest passive
(post-only) orders. *Cost of that:* fills arrive later (modelled as one day late) and may miss a day of funding.
**Improvement tested: maker execution (C4).**

**Capital efficiency.** *Who pays:* the US Treasury pays T-bill interest on cash the carry leaves idle when it is out of the
trade (BC earns 0 on it). *Persistence:* structural. *Capture:* tokenised or brokerage T-bill holdings, moved 1 day before
use. **Improvement tested: idle cash earns the T-bill rate less 0.25%/yr (C3).** Leverage changes (less collateral) are NOT
tested: the daily simulation cannot reproduce BC's 5-minute margin checks, so they would look safer than they are.

## 2. Benchmark B0 = BC rules, daily approximation, same data
Enter when the 7-day mean funding (annualised ×365) > 5%/yr, stay while > 0. Notional N = 75% of equity (spot long q, perp short
q), resized to 75% when more than 10% off (resize cost on the change). Out of the trade capital earns 0. Costs per unit notional
traded: spot 0.45% (0.40% taker + 0.05% slippage), perp 0.09% (0.05% taker + 3 bp + 1 bp book walk), dated future 0.13%
(perp cost + 4 bp for thinner books). Daily P&L = q·[(S_t − S_{t−1}) − (H_t − H_{t−1})] + q·H_{t−1}·funding (perp only),
where H is the short leg's price. Intraday margin and liquidation are not simulated (BC's own stress test covers them).

## 3. Challenger components (constants fixed here, nothing fitted)
- Funding forecast f̂ = EWMA (half-life 7 days) of daily funding, annualised. Carry yield y = f̂ (perp) or, for C2,
  max(f̂, b) where b = (F/S − 1)·365/days-to-expiry of the nearest quarterly with 21–200 days left.
- **C1 cost-aware switching:** RT = 2·(spot cost + short-leg cost). Enter when y·60/365 > RT; exit when y·30/365 < −RT/2.
- **C2 basis selection:** while in the trade, hold the dated short when (b − f̂)·days_left/365 > switch cost (close one short +
  open the other) and the perp otherwise, same test in reverse; roll or switch 7 days before expiry. Entry/exit as C1 on y.
- **C3 idle cash:** cash outside the trade earns max(0, ^IRX − 0.25%)/365 per day; no yield on entry and exit days.
- **C4 maker execution:** spot 0.25%, perp/dated 0.02%, no slippage; every trade fills one day after the decision.
- **CX = CARRY-2:** C1+C2+C3+C4 together. Each single component is also run alone on top of B0 (B0+C1, B0+C2 (C2 uses C1's
  entry/exit because B0 has no yield definition for b), B0+C3, B0+C4).

## 4. Tests (Bitcoin family, Holm across all of them; one-sided p from the 90% CI rule below)
Daily net returns on the whole $10,000. Statistic: annualised mean daily difference, stationary bootstrap (block 21, 2,000
resamples, seed 20261221), 90% CI. Pass = lower bound > 0 and Holm-adjusted p < 0.05.
| id | test |
|---|---|
| K1 | B0+C1 vs B0 |
| K2 | B0+C1+C2 vs B0+C1 (value of the basis leg on top of C1) |
| K3 | B0+C3 vs B0 |
| K4 | B0+C4 vs B0 |
| K5 | CX vs B0 (also Sharpe higher and drawdown no worse) |
| K6 | Hybrid ⊕ CX vs hybrid alone, split rule from PREREG_HYB2 (inverse vol, trailing 365 d, refit quarterly); pass also needs Sharpe higher |
| K7 | Hybrid + CX on idle capital vs hybrid alone: CX runs on the share of equity the hybrid does not hold (1 − |w_hybrid|), so no extra leverage; Sharpe higher also needed |
Hybrid = HYB-1 nominated BTC model (HYBF) net daily returns from `research/hybrid/engine/hybrid.py`, unchanged. K6 is the
lead's registered rule; K7 is added here before any result because an inverse-volatility split hands a near-riskless sleeve
almost all the capital and so mostly measures the hybrid's lost return, not the sleeve's value.

Reported, never used to pass: costs ×2, funding-only and basis-only P&L, number of round trips, time in trade, cost share,
per-year returns, top-5-episode share, B0 vs the TM study's carry figure.

## 5. Known limits
Binance proxy for Kraken; coin-margined quarterlies treated as linear USD contracts; no exchange default, ADL or tax; one-day
fill model for maker orders is an assumption; T-bill access off-exchange is assumed costless beyond the 0.25%/yr haircut.
Forward: any pass goes to a paper forward shadow beside BC (needs AP approval), never to replace BC.

## Amendment 1 (21 Dec 2026, written AFTER K1-K7 results; exploratory, outside the Holm family, cannot pass anything)
K7 lost most of the carry to resize costs: every change in the hybrid's exposure forced spot trades in the sleeve. A single
book avoids that: hold spot BTC worth 75% of equity and a perp short of (75% − w_hybrid). The hybrid's view only resizes the
perp hedge (perp trades are already costed inside the hybrid), and the carry keeps its full notional. Return = hybrid + sleeve.
Reported as `exploratory_K8_one_book` for CX, for CX without C2 (`X_C1C3C4`) and for B0. Any use needs a forward shadow.
