# FG-1 report: crypto order flow, regional gold premiums, cross-venue funding (21 Dec 2026)

Request: AP, 21 Dec 13:46 UTC (ChatGPT's independent findings, sections 1-10). Pre-registration `PREREG_FG1.md`
(commit 14e5278, pushed before any outcome was computed). Code: `fetch_flow.py`, `fetch_funding.py`, `study_btc.py`,
`study_gold.py`, `study_funding.py`. Numbers: `out/fg1_btc_results.json`, `out/fg1_gold_results_lag7.json`
(`_lag14` = sensitivity), `out/fg1_funding_results.json`. **All results are historical** (2020-01..2025-06 for BTC,
2003..2025-06 for gold). Holdout (>= 2025-07-01) not loaded; every loader asserts it. Paper only, free data only.
The WGC premium file is not committed (WGC licence forbids redistribution); AP's download is in project files
`flowgold_raw/`.

Bug fixed before reading any verdict and disclosed: the first BTC run refit each quarter with an offset that skipped the
last month of every quarter (607 instead of 905 evaluation days). Fixed (`pd.DateOffset(months=3)`), rerun; the first run's
verdicts were also all fails.

## Headline
**0 of 12 pre-registered tests pass** (BTC 0/5, gold 0/6, cross-venue funding 0/1). Nothing goes to the hybrid
(Phase D has no input). Two leads, neither strong enough for a forward shadow on its own (see section 6).

## 1. Phase A: ChatGPT's findings reconciled with MINT's record
| ChatGPT finding | Agree? | MINT evidence | Comment |
|---|---|---|---|
| A. Expiry-calendar reversal fails (55.4% hit, -0.18%/trade) | Yes | HYB-2 options 0/4; BRK-1 calendar 0/6 | Closed; not repeated |
| B. Single-market taker flow, 4 h, loses after costs | Yes | HYB-D H2 0/4 (4/8/12 h, daily) | Same answer from a different sample and model. Comparator M1 here again adds nothing |
| C. 77.8% of BTC 4-h windows exceed costs in hindsight | Yes, but uninformative | LAT-1, DIR-1 | Near-mechanical: with 4-h volatility ~1% vs 0.18% costs most windows exceed costs. It shows movement exists, not that any of it is predictable |
| Paper: order flow predicts crypto returns | Partly | **T1 below** | Reproduces in the paper's own years, disappears afterwards |
| WGC premiums may carry physical-demand information | Weakly | **G1-G6 below** | Signs stable but small; vanish with a 14-day publication lag |
| Cross-exchange funding is a different structural opportunity | It was, it is gone | **X1 below** | 2021 spread 14%/yr, 2025 ~0% |
| Numerai "unique information" scoring | Yes, adopted | All FG-1 tests | Every test here scores information beyond the existing base model |
| Tools (FreqAI, Qlib, LEAN, Nautilus, Hummingbot, RavenPack) | Not needed | — | MINT already has chronological walk-forward, layered signal/risk/execution and novelty scoring. Realistic fill simulators matter for intraday trading, which MINT's 9-72 min latency rules out. No tool supplies the missing ingredient (information that leads price) |

## 2. The paper (Anastasopoulos, Gradojevic, Liu, Maynard, Tsiakas, J. Financial Markets 2026)
Read in full (EFMA 2025 working-paper PDF). What matters for MINT:
- **Cross-sectional only.** It ranks 82 coins against each other (quintile sorts). It never forecasts Bitcoin's own
  direction; the BTC-only study it cites (Makarov and Schoar 2020) finds next-day flow predicts a *reversal* and next-week
  flow nothing significant.
- **Survivorship.** The panel keeps coins with market cap > $1m on the *last* day (June 2022) and continuous volume, a
  look-ahead selection that removes coins which died. Weekends and US holidays are dropped from the daily sample.
- **Data.** CryptoCompare signed volume aggregated over 300+ exchanges in 11 currencies (G10 + KRW). We cannot get that
  free. We used Binance (all USDT coins incl. delisted ones, BTC in 25 fiat/stable currencies, the perp) plus Kraken Futures
  signed flow. That is multi-currency on one main venue, not global flow; stated as a limitation.

**T1 reproduction (weekly cross-section, point-in-time top-50 coins incl. delisted, flow orthogonalised to same-week return):**
| Window | Weeks | Mean IC | t | Long-short gross / net per week | Top quintile net per week vs equal weight |
|---|---|---|---|---|---|
| Paper's window 2018-01..2022-06 | 167 | +0.030 | 2.46 | +1.37% / +0.90% | +1.80% vs +1.21% |
| Discovery 2020-2022 | 157 | +0.038 | 2.90 | +1.56% / +1.08% | +2.11% vs +1.33% |
| **Evaluation 2023-01..2025-06** | 129 | **+0.006** | 0.49 (p 0.31, Holm 1.00) | +0.15% / **-0.34%** | -0.13% vs +0.33% |
So the effect is real in the paper's years with our independent data (their weekly long-short was +1.61%/wk; ours +1.37%),
and it is gone after the paper's sample, with costs turning it negative. Consistent with post-publication decay or with a
2018-22 regime (retail-driven alt markets). It is also a coin-picking result, and MINT trades only BTC and gold.

## 3. BTC: does market-wide information improve BTC forecasts beyond trend? (T2-T5)
Walk-forward ridge/boosting, quarterly refit, fit 2020-22, scored 2023-01..2025-06 (905 days), 7-day horizon.
| Model | Information | OOS corr | Gain vs price-only | p (Holm) | Overlay on TSMOM vs price-only overlay | Verdict |
|---|---|---|---|---|---|---|
| M0 price-only | returns, vol, trend | -0.014 | — | — | — | base |
| M1 single market (BTCUSDT flow) | H2 repeat | -0.007 | +0.007 | 0.49 | -5.6 %/yr | fails again |
| M2 world + local-currency BTC flow | new | +0.025 | +0.040 | 0.36 (0.94) | +1.6 %/yr, p 0.41 | FAIL |
| M3 alt-market flow, breadth, dispersion, relative strength | new | +0.013 | +0.027 | 0.22 (0.86) | -5.0 %/yr | FAIL |
| M4 all (ridge) | new | +0.050 | **+0.065** | **0.051 (0.25)** | +2.0 %/yr, p 0.42; drawdown -32% vs -35% | FAIL (lead) |
| M4G all (gradient boosting, the paper's best model type) | new | +0.016 | +0.030 | 0.53 (0.94) | -9.8 %/yr | FAIL |
Reference (same 905 days, net of 0.18% round trip): TSMOM long-flat +58.7%/yr, Sharpe 1.53, max DD -36%; buy and hold
+86.4%/yr, Sharpe 1.78, DD -28% (a bull period). All overlays have hit rates of 52-56% vs an up-share of 56%.
Report-only: 1-day horizon M2 corr +0.06 vs M0 +0.03 (no Makarov-Schoar reversal visible); the single feature with the
largest unique information is **cross-sectional dispersion** (partial IC +0.11, not pre-registered as a single test);
Kraken Futures signed flow adds nothing (partial IC -0.002, n 876). 1-day execution delay does not change the ranking.
Power, stated in advance: about 130 independent 7-day observations detect only a correlation gain of about 0.25 at 80%
power. M4's +0.065 is far below that; a fail means "no large effect", not "no effect".

## 4. Gold: WGC regional premiums (G1-G6)
China premium (SGE vs LBMA, from 2003) and India premium (MCX vs landed price, from 2012; whole history revised Jan 2025,
so India is not as-published). Each value used only 7 days after its date. Base = MA 50/200 regime + 1/3/12-month returns.
Signs fixed on discovery (China 2003-14, India 2012-18), scored on evaluation (China 2015-25H1, India 2019-25H1).
| Test | Unique-information partial corr with next 4 weeks (signed) | p | Holm | With 14-day lag |
|---|---|---|---|---|
| G1 China premium level | +0.052 | 0.24 | 0.82 | -0.086 |
| G2 China 4-week change | +0.030 | 0.26 | 0.82 | -0.009 |
| G3 India premium level (high premium -> lower gold) | +0.079 | 0.15 | 0.82 | -0.009 |
| G4 India 4-week change (rising premium -> lower gold) | +0.097 | 0.14 | 0.82 | +0.009 |
| G5 extreme premiums -> next-month volatility beyond EWMA | +0.005 | 0.48 | 0.82 | -0.016 |
| G6 overlay on MA 50/200 gold (2015-25H1) | +1.9 %/yr (CI90 -1.2, +5.4); Sharpe 0.54 -> 0.64; DD -29% -> -25% | 0.15 | 0.82 | +1.0 %/yr, p 0.26 |
Verdict: no pass. All four signs held out of sample (a weak, consistent pattern), but the effect disappears when the data
is assumed to arrive one week later. That makes it fragile: whatever information the premium carries is used up within
about two weeks, and WGC publishes weekly. Possible reading (not tested): a high or rising Indian premium coincides with strong local
buying *after* price dips and duty changes; the global price does not follow. The premium is a description of local demand,
not a lead on global price.

## 5. Cross-venue funding (X1)
Binance USD-M vs Deribit perpetual, delta-neutral, enter when the 7-day spread > 10%/yr. Evaluation 2023-25H1:
**-0.7%/yr net vs T-bill +4.9%** (p 1.00), in trade 23% of days. Discovery 2020-22: +2.9%/yr. The average spread fell from
14%/yr (2021) to 1.0% (2023), 1.6% (2024) and 0.1% (2025H1): the opportunity has been arbitraged away. Bybit and Kraken
histories are not reachable free (geo-block; Kraken history starts 2025-12). Not modelled, all of which would make it worse:
venue mark-price basis, BTC collateral on Deribit, liquidation and counterparty risk.

## 6. First-principles answers for the candidates
| Candidate | Mechanism | Who pays | Info before? | Persists? | Can MINT capture? | Net of costs? | Different from past failures? |
|---|---|---|---|---|---|---|---|
| Cross-coin order flow (paper) | Informed buying impounds slowly in alts | Late retail in illiquid coins | Yes (signed volume) | Weeks, in 2018-22 only | Not for BTC/gold (needs coin-picking) | No after 2022 | Yes, and it decayed |
| BTC flow in many currencies | Local demand shocks spill to global price | Slow arbitrage across venues | Yes | Hours at most (arbitrage bots) | No | No | Yes; still nothing |
| Market breadth/dispersion | Risk appetite rotates from alts to BTC | — | Yes | Unclear | Possibly | +2%/yr, n.s. | Yes; lead only |
| China/India premiums | Physical demand vs supply limits | Nobody: local frictions (duties, quotas) absorb it | Only with a 1-week lag | Under 2 weeks | No (weekly data) | +1.9%/yr n.s., fragile | Yes; lead only |
| Cross-venue funding | Segmented collateral, leverage demand | Leveraged longs on one venue | Yes | Was months; now gone | Was, until 2022 | No since 2023 | Yes; closed |

## 7. What this adds to MINT and what is next
- **Closed routes (add to DO_NOT_REPEAT):** multi-currency BTC flow, alt-market flow, boosted-tree flow models for BTC
  direction; cross-coin order-flow sorting post-2022; China/India premium direction signals with weekly data; Binance-Deribit
  funding spread.
- **Leads, recorded only:** BTC M4 (+0.065 correlation, +2%/yr, lower drawdown) and dispersion as a risk-appetite input; gold
  premium overlay (+1.9%/yr, lower drawdown). Both are smaller than one year of forward data can confirm (BRK-1 power: BTC
  overlays under ~25%/yr and gold under ~3%/yr are undetectable in a year), so a forward shadow is not recommended unless AP
  wants the gold one for monitoring; it would need a weekly manual WGC download (the file requires a login).
- **Phase D:** nothing to integrate into HYB-1/FWD-HYB. No live test changed.
- **Unchanged conclusion:** the missing link AP named (anticipating buying and selling before it is priced) is not available
  in free public flow data at daily-to-weekly horizons for BTC or gold after 2022. What MINT can still improve measurably:
  calibrated ranges (FWD-RANGE, decidable in ~90-120 days), risk-only learning (P-B), carry (K1/K4, one-book), and the
  power-aware forward monitor (P-A).
