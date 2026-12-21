# HYB-2 options component: results (21 Dec 2026). Prereg e6d801bef, code 4058908b5. HISTORICAL (dev data), BTC only.

**Verdict: FAIL, 0/4 (Holm 1.00 each).** Dealer-gamma positioning, estimated from free Deribit trade flow, adds nothing
to BTC volatility or direction forecasts, daily or around the 08:00 UTC expiry, on 2024-12-19 .. 2025-06-30 (194 days).

| Test | Result (28-day window, gated) | 14 d / 56 d (sensitivity) |
|---|---|---|
| T1 vol, daily: range-HAR + 1[GEX<0] vs range-HAR (QLIKE, n 154) | worse: gain -0.0017, DM z -0.93, p 0.82; placebo rank 0.50 | -0.0028 / -0.0132 |
| T2 direction, daily: -sign(GEX) x sign(r_prev) | hit 50.3% vs up-share 50.8%; excess +0.3 pp, 90% CI [-5.3, +5.5], p 0.48; long/short net -12.7 bp/day at 18 bp | -0.7 / -3.3 pp |
| T3 expiry fade when GEX_exp<0 (08:05-09:00) | +0.9 bp gross on 116 days vs +1.6 bp on the 78 others (diff -0.7, p 0.55); net -17 bp; placebo clocks also ~0 | -0.2 / -1.2 bp |
| T4 08-09h vol ratio when GEX_exp<0 | opposite sign (-0.25 log, p 0.98); the 05h placebo shows the same -0.25, so it is a regime effect, not expiry | -0.25 / -0.20 |

Notes
- Under assumption A1 (taker = customer) dealers look short gamma on 89% of days. If Deribit dealers are in fact mostly
  long gamma (customers selling calls via blocks), the proxy sign is wrong; this cannot be checked from public data.
- Power was low by design (MDE ~9 pp for T2, ~13 bp for T3); T1 was the informative test and it is negative.
- The calendar-only pilot was not re-optimised. The holdout was not touched; 2025-07 .. 2026-12 trades were archived unopened.
- Hybrid route A: out/forecasts_btc.csv (opt_gex, opt_gex_frozen; p_up_1, vol_1d, gex_btc, gex_neg, gex_exp) for the lead.
  Expected inconclusive: the frozen HYB-1 stack (fit 2020-01-01) gives a component starting 2024-12 zero weight.
- Forward: FORWARD_PREREG_OPT.md (true open interest, 06:55 UTC snapshot task trig_01K3vBofcLTEuevDFLijKerc plus the
  existing 00:07 snapshot), verdict 2027-12-21.

## The four questions, after the evidence
1. Who pays: dealers' forced hedging, if their gamma sign is known. 2. Persistence: dealer books are private.
3. Capture: MINT cannot see the sign; the free proxy carries no information it can use, and the expiry window needs
   an intraday executor. 4. Costs: every variant is negative net of 18 bp.
