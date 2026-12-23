# FWD-VOL: does the 1-day option price improve MINT's Bitcoin volatility forecast? Forward pre-registration

Frozen 23 Dec 2026, before the first forecast (24 Dec 2026). AP approved this lead only; the volatility-selling lead is not started.
Paper research: no trades, no positions, no change to live MINT, the hybrid, any other shadow, or the holdout.

## Why
VOLOPT-1 found (unregistered) that option prices ranked next-24h volatility better than MINT. This tests that claim on unseen days.
Closest failure: V3-VOL's log-DVOL. DVOL is a 30-day volatility; this uses the option whose horizon matches the forecast.

## Forecasts, made once a day from the 00:xx UTC snapshot
Target: realised variance of BTC, 5-minute returns, 01:00 UTC on day D to 01:00 UTC on D+1 (Deribit perpetual). The window starts after the
snapshot, so nothing in it is known when the inputs are fixed.
- `mint`: the nominated range-HAR (22 days of highs and lows to 00:00), put on this target's scale by log regression.
- `mint_option` (**challenger**): the same plus the median mark volatility of options expiring 08:00 UTC on D+1, strikes within 1% of the index.
- `mint_weekend`, `option_only`: reported controls. They show whether a simple weekend rule, or the option price alone, does as well.
All coefficients were fitted once on 2024-11-21..2025-06-29 (219 days), are in `params.json`, and never change. The development option
input used executed-trade volatilities and the forward input uses mark volatilities; a small level mismatch counts against the challenger.

## One test, one look
QLIKE (log h + rv/h). Primary: mean QLIKE(mint) - QLIKE(mint_option) over the **first 120 scored days**. **Pass** = block bootstrap
(block 5) one-sided p < 0.05 **and** the mean stays positive without the three best days. No statistic is computed before day 120.
Expected verdict: late April 2027, later by one day for each void day.
Interpretation fixed now: if `mint_weekend` is as good as `mint_option` (mean difference <= 0), recommend the simpler weekend rule instead.
A pass means better volatility forecasts, which can help position sizing. It is **not** evidence of profit; using it in any model
needs its own test and AP's approval.

## Power
On development days (expanding window, 159 days) the gain was 0.136 with a daily sd of 0.40. At 120 days the standard error is about 0.036, so
an effect that size is detected about 98% of the time and half that size about 59%.

## Void days
No 00:xx UTC snapshot, no matching option, or over 2% of price candles missing: void, never back-filled from another time. A day may be logged
late if its snapshot was collected on time, since the snapshot's own commit proves the inputs; `logged_at` shows it.
The rules hash covers `fwdvol.py`, this file and `params.json`; any change halts the log.
