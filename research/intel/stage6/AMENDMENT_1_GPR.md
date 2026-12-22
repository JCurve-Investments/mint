# Stage 6 amendment 1: GPR daily index replaces GDELT for the two gold tests (H6 Gold, H7 Gold)

Written 2026-12-22, **before any H6 Gold or H7 Gold outcome was computed**, on AP's instruction (decision card, 22 Dec
10:35 UTC: "Use geopolitical index for gold"). Everything else in PREREG.md is unchanged. The other 16 primary tests have
already been reported and are **not re-run or changed**.

## Why
GDELT's DOC API refused every request from this cloud network (HTTP 429 on the first call at 21 Dec 07:27, 10:42 and 16:43
UTC and 22 Dec 04:44 UTC), so the gold queries (`gold`, `geo`, `cb`, `infl`) could never be fetched and H6 Gold and H7 Gold
were untested. What I had looked at before writing this: GPR coverage and timestamps, and its level on three known
geopolitical dates (data check in research/phase1_data/DATA_NOTES.md). I computed no gold returns, variances or correlations
with GPR.

## Substitute input
- **Series:** Caldara-Iacoviello daily geopolitical risk index GPRD (`g_gpr_1d` in the PIT store). It is peer-reviewed
  (AER 2022) and is a daily count of articles about geopolitical tension in 10 newspapers, normalised. It is the closest free
  match to the pre-registered `geo` query (theme:ARMEDCONFLICT).
- **Abnormal attention:** exactly the PREREG formula with log GPRD in place of log GDELT volume:
  A_gpr(D) = [log GPRD_D − median(log GPRD at D−7, D−14, D−21, D−28)] / sd of that same-weekday deviation over the prior
  90 days (≥ 60 valid values). Days from 2017-01-01, as for GDELT.
- **H6 Gold:** A_gold := A_gpr. The pre-registered gold composite also averaged the `gold`, `cb` and `infl` queries, which no
  free source replaces, so this tests a **narrower** (geopolitical-only) attention measure. HAR + c·A_gpr(D) for the next
  trading day's variance, same mapping, sample, split, QLIKE loss and bootstrap as PREREG (evaluation 2021-04-01 to 2025-06-30).
- **H7 Gold:** signal = A_gpr in place of A(`geo`). Same sign hypothesis (abnormal geopolitical attention → higher gold
  return), same 1-day conservative mapping (trading row i uses day date(i) − 1), same expanding OLS, 5-day primary horizon and MSE test.

## Clock (the one real difference)
Day D of GPRD counts newspapers dated D, which are public on D, so as **information** it is known at 00:00 UTC D+1, the same
clock PREREG used for GDELT day D (whose own caveat was that today's retrieval is not a true vintage). But the **published**
file lags about 7 days, so a trader using the file in real time could not have had it. Therefore:
- Primary tests use the information clock (as GDELT would have).
- **New secondary (realistic clock):** both tests repeated with GPR lagged 7 more days (A_gpr(D−7) for the D+1 decision). The
  existing "lag+1" robustness is also run. If a primary passes but the 7-day-lag version does not, the result is not usable
  in real time and is reported that way.

## Multiple testing
PREREG's family was 18 primary tests. The 16 already run keep their raw p-values (results.json); the 2 new p-values join them
and Holm is recomputed across all 18. PASS = Holm-adjusted one-sided p < 0.05 on the later half, as before. Secondary tests
(lag+1, lag+7, other horizons) are Holm-corrected within the secondary family and are not evidence on their own.

## Not changed
H8 Gold (already reported with no gold GDELT data) is not re-run. BTC tests are unchanged; BTC keyword tone has no free substitute.
Paper research only; development data only (nothing on or after 2025-07-01).
