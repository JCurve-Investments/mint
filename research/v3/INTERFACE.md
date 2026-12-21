# MINT R&D Phase 3: how component threads hand results to the unified strategy (written 21 Dec 2026)

The unified-strategy thread (branch `claude/project-thread-evowtm`, folder `research/v3/unified/`) combines whatever the
direction, magnitude, volatility and news-reader threads deliver. To keep the combination mechanical (no picking after
seeing P&L), each component thread delivers **walk-forward forecasts as a file**, plus its own pre-registered verdict.

## 1. Clock and periods (same as research/timemachine/sim.py)
- One decision per **panel day** at 00:00 UTC, using only data with `available_at` ≤ that moment (`pit.panel`, `sim.Data`).
- BTC fills at that 00:00 price; gold fills at the next close (lag 1). Do not change this.
- Development 2020-01-01 .. 2025-06-30 (warm-up before). Holdout 2025-07-01 onward **locked** (`sim.Data` raises).
- If you need a different clock (e.g. intraday), also give the daily-panel version below.

## 2. File format
`research/v3/<track>/out/forecasts_<asset>.csv` (`asset` = btc | gold), one row per panel decision day, columns as available:

| column | meaning |
|---|---|
| `date` | panel day (YYYY-MM-DD), the 00:00 UTC decision moment |
| `model` | short id of the forecasting model (one file may hold several models stacked; keep the baseline too) |
| `vol_1d`, `vol_5d`, `vol_21d` | **Volatility track:** annualised σ forecast for the next 1 / 5 / 21 sessions after the latest known close |
| `p_up_<h>` | **Direction track:** probability the executed return over the next h sessions is > 0 (h ∈ {1, 5, 21}; give those you model) |
| `abstain_<h>` | 1 if the model abstains (no view) for horizon h, else 0 |
| `q05_<h>`, `q25_<h>`, `q50_<h>`, `q75_<h>`, `q95_<h>` | **Magnitude track:** quantiles of the h-session executed return (signed) |
| `absq50_<h>`, `absq90_<h>` | optional: quantiles of the absolute h-session move |
| `done_frac` | optional: estimated share of an event's move already done at decision time |
| `event_id` | optional: event the row refers to (blank on non-event days) |

"Executed return over h sessions" = product of `sim.Data.ret_exec` over the next h decision days from that panel day (the
return a position decided that day would actually earn, before costs).

## 2b. Learning vs frozen
Where your model refits as time passes (walk-forward), also export a **frozen** version: parameters fitted once on data
up to 2019-12-31 and never updated, with `model` = `<id>_frozen`. The Time Machine comparison (learning vs frozen vs
independent benchmarks) needs both.

## 3. What else to send
- Pre-registration path and its commit hash (pushed **before** results).
- Your verdict per asset: PASS / FAIL against your own pre-registered gate, with Holm-adjusted p.
- Which configurations were tried (count), and which single model you nominate per asset (decided by your rule, not by P&L).
- Branch and commit of the forecast files.

## 4. How the unified thread uses them (fixed in research/v3/UNIFIED_PREREG.md)
- A component enters a unified strategy **only if it passed its own pre-registered gate** for that asset.
- If it did not pass, it is still scored in the comparison table (honest numbers) but the strategy uses the baseline.
- The unified thread never re-tunes your model. It uses your nominated model's forecasts as delivered.
