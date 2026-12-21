# REV-1: reverse-engineering profitable opportunities (pre-registration, 21 Dec 2026)

Written and pushed **before any data for this study was loaded**. Branch `claude/project-thread-8jrmvn`.
Brief: AP, 21 Dec 2026 13:21 UTC ("MINT - Reverse-Engineering Profitability"). Paper only, free data only.
Read first: research/v3/DO_NOT_REPEAT.md (evowtm), research/breakthrough/REPORT_BRK1.md (c02dwl).

## 0. Idea in one paragraph
Start from the outcome. For every day and asset, measure what a realistic trade *could* have earned, then ask what was
knowable beforehand. The realistic trade is the simplest one that does not need to call tops or bottoms: enter at the
close (with the project's execution lag and costs) and exit on a trailing stop of `theta` below the best close since
entry. Under a random walk this trade has expected value **zero minus costs** and wins only about **37 %** of the time
(the run beyond entry before a `theta` drawdown is exponential with mean `theta`). Any profit therefore comes from the
*shape* of moves (runs longer than a random walk), not from calling direction. The study measures that shape, which
conditions lengthen or shorten it, how much of it MINT and the quant base capture, and why they miss the rest.

## 1. Data (all cut at 2025-06-30; the holdout >= 2025-07-01 is never loaded; asserted in code)
- BTC: Binance Vision BTCUSDT 1d klines 2017-08 .. 2025-06 (close 00:00 UTC, quote volume). Funding: Binance Vision
  BTCUSDT perpetual monthly fundingRate from 2019-09.
- Gold: Yahoo GC=F daily 2000 .. 2025-06-30 (13:30 ET settlement, volume).
- Macro (Yahoo daily): ^VIX, DX-Y.NYB, ^TNX, ^GSPC. CFTC disaggregated futures (publicreporting.cftc.gov, gold 088691)
  managed-money net, usable from report date + 3 days.
- For gold, every US-market series is lagged one session (settlement 13:30 ET precedes 16:00 ET closes). For BTC, a
  US series dated d is usable at the BTC close that ends at 00:00 UTC after d.
- "Current MINT" positions: published Time Machine learner, docs/timemachine/replay_{btc,gold}.json `days` column 6.

## 2. Segments
Discovery **D = 2020-01-01 .. 2022-12-31**; confirmation **C = 2023-01-01 .. 2025-06-30**. Everything selected,
fitted or chosen is chosen on D only and frozen before C is scored (code computes D results, writes
`out/frozen_D.json`, then scores C from that file). Data before 2020 is only warm-up for rolling inputs.

## 3. Definitions
- Daily log return r_t; sigma_t = EWMA(span 20) of r^2 known at t (sqrt).
- Execution: decision at close t; BTC executes at close t (lag 0), gold at close t+1 (lag 1) (research/timemachine/sim.py).
- Cost per unit traded: BTC 0.0005 + 0.0003 + 0.02 sigma; gold 0.0005 + 0.0007 + 0.02 sigma (sim.py). Round trip = 2x.
- **Opportunity label** (primary k = 5): theta_t = k sigma_t (BTC ~17 %, gold ~5 % typical). L_t = net log return of a
  long entered at the execution close and exited at the first close <= running max - theta_t (log), max 250 sessions,
  minus round-trip cost, divided by theta_t. S_t is the same for a short. k = 3 and 8 reported as sensitivity only.
- **Oracle swings** (diagnostic only): directional-change zigzag on log close with the same theta (fixed at the value
  at the previous extreme). Amplitude A; the part knowable from price alone starts at confirmation (A >= theta) and a
  follower gives back theta at the end, so price-only capture = A - 2 theta - costs.
- **Quant base** (= conventional base C of research/v3/unified/u3.py, re-implemented): BTC long when 30-day log return
  > 0, gold long when SMA50 > SMA200; size = min(1, target / (sigma sqrt 365)) with target 40 % BTC, 12 % gold;
  rebalance band 0.1; flat earns 0 (no T-bill, same for all variants).

## 4. Descriptive analyses (no p-values counted; labelled diagnostic)
A1 Oracle opportunity inventory by segment, direction and scale: swing counts, amplitude distribution, share capturable
   after confirmation and costs; perfect-foresight benchmark vs buy-and-hold vs quant base vs current MINT.
A2 Trade-level profitability decomposition of the quant base and current MINT: hit rate, payoff ratio, share of profit
   from the best 5 trades, and value of perfect information per lever: perfect entry (at the swing extreme inside the
   trade's window), perfect exit (best close during the trade), perfect direction (skip losers), unit sizing vs vol
   sizing, zero cost, one-day extra delay. Random-walk null for the same rule from 500 iid-shuffled return paths.
A3 Hit rate vs net profit across a lookback grid (5..250 days) to show how loosely they are linked.
A4 Missed opportunities: each oracle swing with A >= 2 theta (k = 5) is classified for current MINT and the quant base:
   captured / late entry (execution or signal delay) / early exit (decision rule) / undersized / wrong side /
   short side excluded by design / not identifiable (reversed before confirmation). Ranked by missed theta-units.
A5 Conditions at confirmation of the 10 largest swings per asset (all features in section 5), with the matched set of
   confirmations that failed (A < 2 theta).

## 5. Confirmatory tests (one Holm family over everything below; at most 12 tests)
Features, computed at close t from data known at t (sign as written; the selection step fixes the sign used on C):
f1 30-day momentum z; f2 log(P/SMA200); f3 log(P/max 365d); f4 log(sigma20/365-day median sigma20); f5 log(sigma10/sigma60);
f6 log(volume 5d / 60d); f7 VIX z (252d); f8 S&P 60-day return; f9 dollar 60-day return; f10 10y yield 60-day change;
f11 crowding (BTC 7-day mean funding; gold managed-money net / open interest, z over 156 weeks); f12 log(P/P 365 days ago).

**T (does the trend state carry the edge out of sample?)** one per asset: on C, mean L on base-long days minus mean L on
base-flat days > 0. Block bootstrap (block 20 sessions, 5000 reps), one-sided.

**F (which conditions separate profitable from unprofitable trend trades?)** On D, base-long days only: Spearman IC of
each feature with L; a feature is selected if |IC| >= 0.05 and two-sided block-bootstrap p < 0.10; at most 3 per asset,
largest |IC| first; sign frozen. On C: one-sided test of IC in the frozen sign, same bootstrap.

**U (does a discovery change the decision rule?)** per asset, each vs the quant base on C, daily net return difference,
one-sided block bootstrap:
- U1 expected-net sizing: OLS of L on the selected features (D, base-long days) gives E_hat[L]; z = (E_hat - mean_D) / sd_D;
  size = min(1, base size x clip(1 + 0.5 z, 0.25, 1.5)). Skipped if no feature is selected for that asset.
- U2 trailing-stop exit: base entry; exit when close <= running max since entry - k* sigma_entry, k* in {3, 5, 8} chosen
  on D by net Sharpe; re-enter when the base signal turns off and on again or the close exceeds the pre-stop high.

Pass = Holm-adjusted p < 0.05 **and** same sign on D. A passing U-rule becomes a forward-shadow candidate only; the
holdout stays locked and nothing live changes. Power: C is 2.5 years; the minimum detectable P&L difference is reported
next to every U result (BRK-1 found ~25 %/yr for BTC in one year).

## 6. What would change our mind
If T fails on both assets, the trend premium itself is not robust out of sample and every downstream rule is built on
noise. If T passes but no F feature confirms, the edge is the plain shape of returns and intelligence should only
manage risk and costs (consistent with BRK-1 "learn risk, freeze alpha").

## 7. Not repeated (DO_NOT_REPEAT)
No direction classifiers, news-direction rules, shock classes, calendar effects, demand-flow overlays as exposure cuts,
or threshold tuning. Features f7-f11 were tested before for **direction**; here they are tested only as modifiers of the
**run length of trend trades**, the named methodological change.
