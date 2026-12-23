# MI-1 Track D pre-registration: missing economic premia and information (23 Dec 2026)

Written and pushed before any profit, realised-versus-implied comparison or forecast score of this track was computed. Looked at so
far: row counts, option-trade coverage, and the bid/ask spread on the 2024-11..2025-06 tape. HISTORICAL data only. The holdout
(2025-07-01 on) is never requested: every loader cuts at 2025-06-30. 6 confirmatory tests, one-sided. Holm is applied by the campaign.

## 0. The data fact that makes this new
VOLOPT-1 had seven months of real option trades and only DVOL (an index) before that. **Deribit's public chart endpoint
(`get_tradingview_chart_data`) still returns hourly traded prices and volume for expired options back to 2017, free.** That gives real
traded prices for about seven years, including November 2018, March 2020, May 2021, June and November 2022. (Tardis.dev also offers
free first-of-month quotes with bid and ask; it returned "too many requests, retry in 23 days", so it was not used.)

## 1. What is already known (the prior is not neutral)
- VOLOPT-1: DVOL minus realised +9.3 points a month 2021-25, about 6 since 2023; GVZ minus realised +1.3 points 2019-25; sellers did better
  when MINT was below implied (41 vs 10 windows). D1, D2 and D4 therefore overlap in period with seen index-level results. New: real
  traded strikes, wings, hedging and costs (D1, D2), 2018-03..2021-02 (D1, D2), and 2008-2018 for gold (D4).
- VOLOPT-1 lead: 1-day at-the-money implied vol beat MINT on 218 days from 2024-11-21. D3 is scored only on days BEFORE that.
- Carry, BTC and gold trend results are known. DO_NOT_REPEAT "daily trend breadth" was a direction signal; D5 is a risk sleeve.
- Literature leans against D4 and D5: S&P option-selling alpha has been near zero for 15 years (Dew-Becker and Giglio), time-series
  momentum is weak asset by asset (Huang et al.).

## 2. Tests
**D1. Does covered, delta-hedged selling of one-month Bitcoin volatility pay after costs?** *Mechanism: holders and miners pay for
crash insurance, call buyers pay for leverage; sellers face margin and jump risk, few can warehouse it.*
- Cycles: last Friday 08:00 UTC to the next month's last Friday, 2018-03-30 .. 2025-06-27, non-overlapping. Always sold.
- Entry: hourly traded prices 09:00-24:00 UTC on the entry Friday. Each traded hour is turned into an implied vol (Black-76) at that hour's Binance
  spot; a leg's vol is the volume-weighted median. Legs are priced at the 24:00 spot S0 with the forward from put-call parity at the ATM strike.
- Structure: sell call and put at the strike nearest S0 where both traded (within 5%); buy the call and put wings nearest S0 +/- 2 x straddle
  price that traded, at least 1 x away. No wing traded on a side = nearest traded strike beyond 0.6 x; none = cycle skipped and reported.
- Costs x1: sold ATM vols lowered 0.5 point and bought wing vols raised 1.0 point from 2022; 1.0 and 2.0 before (tape half-spread 2024-25: 0.09 and
  0.13 mean, so this is deliberately harsher). Fee 0.03% of index per leg capped at 12.5% of the leg's price, delivery 0.015% same cap.
  x2 doubles all of it, including hedge costs.
- Hedge: daily 00:00 UTC to Black-76 delta at the entry vols, spot/perp at 0.08% per unit traded, funding as in sim.py. Settlement: Deribit delivery price.
- Statistic: mean net P&L per cycle in % of notional (S0). Tail: worst cycle, worst intracycle mark, unhedged version, ETH replicate (reported, not tested).

**D2. Does MINT's volatility veto add?** Same trades from 2019-06. Skip the cycle when MINT's frozen range-HAR 21-day forecast
(oy4oqu `forecasts_btc.csv`, B2_range_har, dated the entry day) is above the mid ATM vol. Statistic: mean of (vetoed book - always sold) per cycle > 0, which is minus the P&L of vetoed cycles.

**D3. Does the one-day option price improve next-day Bitcoin volatility forecasts?** *Mechanism: option writers price tomorrow's calendar and
events; a price-only model cannot.* Days 2020-06 or later once options cover >= 80% of days, scored **only to 2024-11-20**.
- Implied: hourly trades 18:00-24:00 UTC, first expiry at least 32 h ahead (up to 80 h), 3 nearest strikes, volume-weighted median vol; missing day = drop.
- Target: 5-minute realised variance of the next UTC day. Walk-forward OLS in logs, expanding, refit daily, first forecast after 250 rows, exp back-transform with
  the training mean ratio (realised / fitted) as level correction.
- Base M0: log RV day, 5-day, 22-day; log range-HAR forecast variance; Saturday, Sunday and Monday dummies. M1 = M0 + log implied variance.
- Statistic: mean QLIKE(M0) - QLIKE(M1) > 0. Reported: against range-HAR with the same level correction (current best), the seen window after 2024-11-20,
  and the base trend rule sized with M1 instead of EWMA.

**D4. Is gold's variance premium harvestable?** GVZ at the close against GLD realised variance over the next 21 sessions, non-overlapping, 2008-06..2025-06.
Seller's P&L in vol points = (K^2 - RV^2)/(2K), loss capped at realised = 2.5 K, minus 1.0 point (x2: 2.0) for replicating it with GLD options.
Index level, not a tradeable record. Statistic: mean net vol points > 0.

**D5. Does trend breadth across 24 markets earn a premium as a risk sleeve?** *Mechanism: hedgers pay, investors under-react and herd.*
ETFs (roll costs are inside the prices, unlike Yahoo futures): SPY QQQ IWM EFA EEM EWJ VNQ | TLT IEF LQD HYG TIP | UUP FXE FXY FXB FXA FXC | USO UNG DBE SLV DBA DBB. Gold and Bitcoin excluded.
Signal: mean sign of 21, 63 and 252-session excess return. Weekly (last session of the week), filled at the next close. Weight = signal x equal risk (60-session vol), sleeve scaled to 10% vol by its
own trailing 126-session vol, gross cap 3. Costs 0.05% per unit (x2: 0.10%), shorts pay 1%/yr. Returns in excess of the 13-week bill. 2008-06 .. 2025-06.
Statistic: mean net excess return > 0.

**D6. Do the new premia improve what MINT already has, as one portfolio?** On the D1 cycles from 2020-07. CORE capital weights: BTC base rule 30%, gold base rule 20%, BTC
carry (existing BC rules, `b0_net`) 30%, rest collateral. FULL = CORE + D1 at 15% notional + D4 at 20% notional (0.23% per vol point) + D5 at 30%. Bill yield on idle cash in both. Weights fixed here, no optimisation.
Statistic: Sharpe(FULL) - Sharpe(CORE) > 0. Reported: against the base rules alone, each sleeve removed, worst cycle, drawdown, return at equal volatility.

## 3. Inference and pass rule
Moving-block bootstrap, 5,000 resamples, seed 20261223, one-sided p = share of resampled statistics <= 0; block 3 cycles or windows (D1, D2, D4, D6), 20 days (D3, D5). 90% range from the
same draws. Pass = campaign Holm p < 0.05, positive at costs x2 for money tests, and for D1 and D4 the stated tail loss shown next to it. Everything else is a lead.

## 4. Power before results (80% power, one-sided 5%, assumed spreads of outcomes)
| Test | n | Assumed sd | Smallest detectable effect | Plausible effect |
|---|---|---|---|---|
| D1 | 87 | 3% of notional | 0.8% per cycle | 0.5-1.5% |
| D2 | 73, perhaps 15 vetoed | 1.5% | 0.44% per cycle | 0.1-0.3%: **underpowered** |
| D3 | ~1,350 days | 0.35 | 0.024 QLIKE (more with overlap) | 0.02-0.05 |
| D4 | ~203 | 6 points | 1.05 points | 0.5-1: borderline |
| D5 | 17 years | Sharpe | Sharpe 0.6 | 0.2-0.4: **underpowered** |
| D6 | ~60 | Sharpe difference | about 0.6 | 0.1-0.5: **underpowered** |

## 5. Always reported
Value per year after costs, Sharpe, max drawdown, worst month or cycle, correlation with the BTC base rule, effect of adding to it, costs x1 and x2, year by year.
Any change after this commit is written as a dated amendment with the reason.
