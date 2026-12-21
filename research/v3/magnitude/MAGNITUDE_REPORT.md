# MINT Phase 3, Track M (magnitude): results of MAG-1 and MAG-1b (21 Dec 2026)

Pre-registration: `MAGNITUDE_PREREG.md` (MAG-1 commit 37e5da50c; addendum MAG-1b commit 410cbd107, both pushed before
the results they cover). Code: `mag.py` (about 5 s), `test_mag.py` (4 leakage/holdout tests, pass), `live_mint.py`.
Outputs: `out/results.json`, `out/forecasts_gold.csv`, `out/forecasts_btc.csv` (INTERFACE.md format), `out/live_mint.json`.
All numbers are **historical** (development 2020-01..2025-06, or the fresh 2003-2013 gold sample for MAG-1b). The holdout
was not touched. Paper only, free data only.

## 1. Verdict in one paragraph
Calibrated ranges are clearly better than **current MINT's** size ranges: the 50% range for the size of the 1-session move
holds the real move about half the time (gold 48%, BTC 50%) against 33% and 29% for MINT's rule, and the loss is 13-18%
lower (Holm p < 0.001). Live MINT forecasts (Nov-Dec 2026, n = 271) confirm the problem: only 37% of moves landed inside
MINT's range, and a plain volatility range does better. Against a **conventional** EWMA-normal baseline the gain is small:
BTC 1-session passes (+1.2% lower pinball loss, Holm 0.004, 90% range covers 91.2%), but BTC 5-session and gold at both
horizons do not. Under the pre-registered rule the nominated model for both assets is therefore the EWMA-normal baseline.
**No event or news feature made ranges more accurate**: event-day multipliers, post-event conditioning, FOMC surprise size,
BTC liquidity and log-DVOL all failed. Gold implied volatility (GVZ) did improve the 5-session gold ranges (+1.3% vs M1,
Holm 0.016), a lead for a forward test. After a scheduled release, essentially all of the move has happened by the
close of the event day (every 90% range includes 100%).

## 2. Tests (family MAG-1, Holm over 13; T14 = MAG-1b, Holm over 14)
Loss = mean pinball loss over q05/q25/q50/q75/q95 of the signed move, divided by the EWMA σ√h (T5/T6: 50% |move| interval
score + median loss). Gain = lower loss of the candidate, in % of the comparator's loss.

| # | Test | Asset | n | Gain | 90% CI of gain (loss units) | p | Holm | 90% cov. | Pass |
|---|---|---|---|---|---|---|---|---|---|
| T1 | M1 vs EWMA-normal, 1 session | gold | 1,380 | +0.4% | [−0.0002, +0.0023] | 0.079 | 0.71 | 87.5% | no |
| T2 | M1 vs EWMA-normal, 1 session | BTC | 2,007 | +1.2% | [+0.0015, +0.0044] | 0.0004 | **0.004** | 91.2% | **yes** |
| T3 | M1 vs EWMA-normal, 5 sessions | gold | 1,376 | +0.9% | [−0.0005, +0.0051] | 0.087 | 0.71 | 87.6% | no |
| T4 | M1 vs EWMA-normal, 5 sessions | BTC | 2,003 | +0.5% | [−0.0033, +0.0060] | 0.34 | 1.00 | 93.1% | no |
| T5 | M1 vs current MINT rule, 1 session | gold | 1,380 | **+13.3%** | [+0.22, +0.36] | <0.001 | **<0.001** | 87.5% | **yes** |
| T6 | M1 vs current MINT rule, 1 session | BTC | 2,007 | **+18.4%** | [+0.37, +0.48] | <0.001 | **<0.001** | 91.2% | **yes** |
| T7 | Event-day multiplier vs M1 (pre-event) | gold | 170 | −0.0% | [−0.0006, +0.0006] | 0.53 | 1.00 | 87.1% | no |
| T8 | Event-day multiplier vs M1 (pre-event) | BTC | 173 | −0.0% | [−0.0033, +0.0035] | 0.50 | 1.00 | 91.3% | no |
| T9 | Post-event distribution vs M1, 5 sessions | gold | 170 | −1.0% | [−0.0049, −0.0003] | 0.97 | 1.00 | 84.7% | no |
| T10 | Post-event distribution vs M1, 5 sessions | BTC | 173 | −0.7% | [−0.0046, +0.0001] | 0.94 | 1.00 | 91.3% | no |
| T11 | + log GVZ vs M1, 5 sessions | gold | 1,376 | **+1.3%** | [+0.0013, +0.0055] | 0.0016 | **0.016** | 88.6% | **yes** |
| T12 | + log DVOL vs M1, 5 sessions (from 2022-08) | BTC | 1,046 | +0.1% | [−0.0009, +0.0013] | 0.37 | 1.00 | 89.8% | no |
| T13 | + volume (liquidity) vs M1, 1 session | BTC | 2,007 | −0.0% | [−0.0004, +0.0003] | 0.57 | 1.00 | 91.5% | no |
| T14 | Event multiplier, corrected gold FOMC date, fresh 2003-2013 | gold | 328 | +0.2% | [−0.0022, +0.0029] | 0.43 | 1.00 | 89.3% | no |

Placebo checks (release dates moved 10 sessions earlier): no placebo reached p < 0.05. Adding T14 changes no MAG-1 verdict
(T2 Holm 0.005, T11 0.018).

**Nominations (rule fixed in prereg §6):** gold: EWMA-normal (M1 failed T1 and T3). BTC: EWMA-normal (M1 passed T2 but
failed T4). The forecast files carry `nominated_B_ewma` rows for both, plus `M1`, `M1_frozen`, `M1_aci` and `B_ewma`.

## 3. Calibration (development 2020-01..2025-06)
| Model | Asset | h | 90% range covers | 50% range covers | 50% \|move\| range covers | Kupiec p (h=1) |
|---|---|---|---|---|---|---|
| Current MINT rule | gold | 1 | — | — | 32.8% | — |
| EWMA-normal | gold | 1 | 89.0% | 57.0% | 49.3% | 0.22 |
| M1 | gold | 1 | 87.5% | 46.2% | 48.3% | 0.003 |
| M1 + conformal (ACI) | gold | 1 | 89.9% | 48.8% | 48.3% | 0.93 |
| Current MINT rule | BTC | 1 | — | — | 29.4% | — |
| EWMA-normal | BTC | 1 | 90.3% | 61.9% | 43.7% | 0.67 |
| M1 | BTC | 1 | 91.2% | 52.4% | 49.8% | 0.06 |
| M1 + conformal (ACI) | BTC | 1 | 90.2% | 50.1% | 49.8% | 0.78 |
| EWMA-normal | BTC | 5 | 88.9% | 57.7% | 45.2% | |
| M1 | BTC | 5 | 93.1% | 56.2% | 51.2% | |
| EWMA-normal | BTC | 21 | 83.0% | 52.8% | 41.7% | |
| M1 | BTC | 21 | 94.1% | 58.3% | 51.0% | |
Reading: the normal baseline gets the 90% range about right but its 50% ranges are too wide (BTC has more quiet days and
more large days than a normal curve); the empirical shape fixes that. Gold M1 is slightly too narrow at 90% (87.5%);
adaptive conformal inference brings every 90% range to 89.9-90.7% (descriptive, not gated).
**Learning vs frozen:** M1 refitted daily and M1 frozen at 2019-12-31 have the same loss to the third decimal (gold 0.2528
vs 0.2532; BTC 0.2418 vs 0.2425 at h = 1). Learning adds nothing measurable.

**Live current MINT** (`live_mint.py`, the audited Nov-Dec 2026 forecasts, n = 271): 36.5% of moves inside MINT's
range (22% above, 41% below), interval score 2.64 vs 2.40 for a plain half-normal volatility range on the same forecasts.
MINT's median predicted size was 1.70% against a median realised 1.02%.

## 4. Events: how big, how fast, how much already happened
- **Event-day size** (realised |move| / M1 σ, median, vs normal days): BTC CPI 1.24×, FOMC 1.24×, payrolls 1.06×.
  Gold payrolls 1.20×, CPI 1.07×; gold FOMC 1.59× (rms 1.70×) once dated correctly (fresh 2003-2013 sample).
  The multiplier is real and fixes coverage on event days (gold 2003-2013: M1 covers 83.8% of event days at 90%, Kupiec
  p 0.0006; with the multiplier 89.3%, p 0.69) but does not lower the pinball loss (T7, T8, T14): wider tails are paid for
  by the wider centre.
- **How much is already done at the event-day close** (slope of the next-5-session move on the event-day move):
  BTC all releases 75% [59%, 114%], CPI 64% [49%, 120%], FOMC 95% [70%, 156%]; gold 2003-2013 all releases 102%
  [87%, 124%], FOMC 84% [72%, 103%]. Every 90% range includes 100%: no reliable continuation or reversal after the
  event day (consistent with DO_NOT_REPEAT D9-D11 and Stage 6).
- **Surprise size** (FOMC, Jarociński-Karadi |2-year futures surprise|): no link to the size of the move (BTC Spearman
  −0.02 on the day, +0.06 next 5 sessions; gold +0.05 next 5 sessions).
- **News reader** (reader thread, V2-R2 P4): headlines the reader marks as new real events did not precede larger 24 h
  moves (median 0.88 vs 0.91 volatility units, p 0.95). History before Nov 2026 cannot be tested (prereg §8 forward rule).

## 5. Data defect found (affects other studies)
Yahoo's GC=F daily close is the **13:30 ET COMEX settlement**, before the 14:00 ET FOMC statement. On FOMC dates
2014-2025 the median |GC=F move| is 0.34% on the FOMC date and 1.06% on the next session, while GLD (16:00 ET close)
moves 0.70% on the FOMC date. Any study that dates the gold FOMC reaction by the New York date with GC=F closes looks at
the pre-announcement session: V2-P1 shock classes for gold FOMC events (gold's own event-day move and the D2 drivers come
from different clocks), the causal-pilot gold tests if they used GC=F, and MAG-1 T7. CPI and payrolls (08:30 ET) are
unaffected. The time machine's gold trades are unaffected (they do not use event dates).

## 6. What to carry forward
1. Use M1 ranges (or EWMA-normal) in place of MINT's current size/target logic: either one is far better calibrated than
   the current rule. For BTC 1-day sizing, M1's q05/q95 is the better choice (T2).
2. MAG-2 (forward only, to pre-register): gold GVZ-HAR ranges vs EWMA-normal; event-day multipliers as a coverage
   fix (not an accuracy claim); M1 + ACI as the calibration layer.
3. Fix the gold FOMC dating (next session for GC=F, or use GLD/PAXG closes) before any further gold event study.
