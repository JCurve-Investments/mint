# HYB-2 options component: dealer positioning and hedging pressure (BTC) — pre-registration

Written 21 Dec 2026 ~12:45 UTC, **before any feature was computed or joined to any return**. Only data downloads have run
(Deribit option trades, Binance spot klines). Follows research/hybrid/PREREG_HYB2.md (route A: signal for the directional
hybrid) and research/v3/DO_NOT_REPEAT.md section G. Paper only. Holdout (>= 2025-07-01) closed. HYB-1, FWD-HYB and the
ChatGPT calendar-only pilot are not modified or re-optimised.

## 0. Why this is not a repeat
Closest failures: the ChatGPT calendar-only expiry fade (net -18 bp, 1,636 days; failed because dates alone carry no
information about whether hedgers must trade, and the effect is smaller than costs), and DIR-1 crowding/DVOL (no
positioning *of option dealers*). Change: condition on an estimate of **dealer gamma**, the quantity that, by mechanism,
decides whether hedging flow amplifies or damps moves. Nothing here tunes the calendar pilot.

## 1. The four questions (answered before results)
1. **Who pays us, and why?** Option dealers who are short gamma must buy after rises and sell after falls to stay
   delta-neutral (and the reverse when long gamma). They pay to hedge because their mandate is to be flat delta, not to
   time the market. A trader who anticipates that forced flow (or the volatility it causes) is paid by it.
2. **Why does it persist?** Hedging is non-discretionary; dealer positions are not published; the dealer side is
   inferred, not observed. Large actors (dealers themselves, prop desks with the order book) already trade it, so any
   residual left for a slow outsider is likely small.
3. **Can MINT capture it?** Daily signal at 00:00 UTC: yes in principle (data is public and free, computed in seconds).
   The expiry effect (07:30-09:00 UTC) needs an intraday scheduler MINT does not have; it is tested for evidence, but
   the hybrid can only use the daily version unless an intraday executor is added. MINT cannot see dealer inventory;
   it uses a proxy (section 2, assumption A1), which may be wrong in sign.
4. **Profitable after costs?** Unknown; the daily direction signal would flip often, and at 18 bp per round trip it needs
   a hit-rate edge of several points. Judged on net numbers (18 bp and 36 bp round trip).

## 2. Data and features (fixed now)
- Deribit BTC option trades from history.deribit.com (free public API; rolling window, earliest trade 2024-11-21
  00:00 UTC). Fields used: timestamp, instrument, direction (taker side), amount, iv, index_price.
  Dev window usable: 2024-11-21 .. 2025-06-30. **28-day warm-up -> scored days 2024-12-19 .. 2025-06-30.**
  Trades after 2025-06-30 are archived unopened (the free window rolls off after ~2 years) and not scored.
- Prices: Binance Vision BTCUSDT spot 1-minute (intraday tests, 5-minute realised variance) and 1-day (range-HAR from 2019).
- **A1 (dealer sign assumption):** the taker is the customer and the maker the dealer. Customer net position in
  instrument i at time T = sum of signed taker amounts over [T-28d, T); dealer position D_i = -that. Public data does not
  reveal dealer inventory; A1 is a proxy and is stated as such in every result.
- Gamma: Black-76 on the index, r = 0, sigma = the instrument's last trade iv before T (if none in the last 24 h, the iv
  of the nearest-strike instrument of the same expiry traded in the last 24 h; else excluded). Spot S = last trade
  index_price before T.
- **GEX(T)** = sum_i D_i x gamma_i x S x 0.01 over instruments alive at T with time to expiry <= 35 days: BTC of delta
  dealers must trade per 1% move. GEX > 0: dealers long gamma (damping); GEX < 0: short gamma (amplifying).
- **GEX_exp(T)**: same, only instruments expiring at 08:00 UTC that day with |K/S - 1| <= 5%, measured at T = 07:00 UTC.
- Primary tests use only the **sign** of GEX (no fitted scale). Window 28 d, horizon 35 d, band 5% are fixed;
  14 d / 56 d windows are a reported sensitivity only, never a gate.

## 3. Tests (BTC only; gold has no free options-positioning history: GVZ only, out of scope). Holm across T1-T4.
| # | Track | Hypothesis | Statistic | Baseline / control |
|---|---|---|---|---|
| T1 | Volatility, daily | Next-day 5-min realised variance (00:00-24:00 UTC) is higher than range-HAR predicts when GEX(00:00) < 0 | Out-of-sample QLIKE of HAR + beta x 1[GEX<0] (beta walk-forward, expanding, first fit after 40 scored days) vs HAR alone; Diebold-Mariano, HAC lag 5, one-sided | range-HAR (Parkinson, daily, Binance 1d from 2019, walk-forward); placebo: GEX sign circularly shifted by 1..k days (k = 50 draws), report rank |
| T2 | Direction, daily | Long gamma -> reversal, short gamma -> continuation: predict sign(r_t) = -sign(GEX) x sign(r_{t-1}) (r = 00:00-00:00 UTC Binance) | Excess hit rate over the same-mix caller (DIR-1 rule); also net mean signed return at 18/36 bp per position change | Unconditional momentum (sign r_{t-1}) and unconditional reversal; up-share |
| T3 | Direction, expiry | Fade the 07:30-08:00 move (08:05 open -> 09:00 open, exactly the calendar pilot windows) only on days with GEX_exp(07:00) < 0 | Gross mean signed return on conditioned days minus same rule on GEX_exp >= 0 days (bootstrap, block 5) | Calendar-only fade on all days (pilot rule); clock-time placebos shifted -3 h and +3 h (05:00/11:00 windows, feature still at 07:00) |
| T4 | Volatility, expiry | 08:00-09:00 UTC realised variance / median of the same hour on the previous 7 days is higher when GEX_exp < 0 | Difference of mean log ratio, GEX_exp<0 vs >=0 (bootstrap) | Same ratio at the 05:00 and 11:00 placebo hours |
Pass: Holm-adjusted p < 0.05 **and** the effect has the mechanism's sign **and** (T3 only) beats both clock placebos and
stays positive net of 18 bp. T1/T2 pass make the component eligible for the hybrid; T3/T4 are evidence only
(MINT cannot trade 08:05 without an intraday executor).

## 4. Power (computed before results)
About 194 scored days (T1, T2) and ~194 daily expiries (T3, T4; daily Deribit expiries), roughly half with negative GEX.
- T2: SE of a hit rate at n = 194 is 3.6 pp; minimum detectable edge (80% power, one-sided 5%) about **9 pp**. Realistic
  edges (2-4 pp) cannot be detected here; a fail means "not detectable", and the idea moves to the forward shadow.
- T3: with hourly BTC sd ~40-50 bp and ~97 conditioned events, SE ~5 bp, MDE ~13 bp gross, below the 18 bp cost: a pass
  would need an effect large enough to be tradable anyway.
- T1: QLIKE tests on log variance are far more powerful; this is the test most likely to be informative.
- **Stop rule:** a failed test is not re-specified on these data (no new windows, bands, thresholds or horizons). The
  holdout is not used for any HYB-2 options test. Configurations counted: 4 gated + 2 sensitivity windows x 4 = 12.

## 5. Delivery to the hybrid (PREREG_HYB2 route A)
`research/hybrid/options/out/forecasts_btc.csv`, models `opt_gex` (walk-forward) and `opt_gex_frozen` (parameters fitted
once on 2024-12-19 .. 2025-02-28, the earliest defensible date; those rows `insample` = 1). Columns: `p_up_1` (logistic
on the T2 signal), `vol_1d` (T1 model, annualised), `gex_btc`, `gex_neg`. Missing before 2024-12-19. The hybrid lead runs the
integration with HYB-1's rule and gate unchanged. Known limit stated now: the frozen HYB-1 stack (fitted 2020-01-01) gives
zero weight to a component that starts in 2024-12, and 6 months is too short for the quarterly refits to learn a weight;
route A is therefore expected to be inconclusive historically, whatever T1-T4 show.

## 6. Forward (no free history for true open interest)
True open interest and greeks per instrument (Deribit get_book_summary_by_currency, mark_iv, open_interest) are only
available live. A forward collector snapshots them at 00:00 and 07:00 UTC daily; a forward shadow (separate prereg,
frozen before its first decision) scores T1-T4 with OI-based GEX, still under assumption A1 for the dealer sign.
