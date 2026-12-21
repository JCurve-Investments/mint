# Phase 0: fresh Yahoo re-download vs repaired PIT store (21 Dec 2026, 07:30 UTC)

Re-downloaded GC=F and DX-Y.NYB with the fixed `pit.fetch_yahoo` and `data_gold.fetch_yahoo_lh` into a scratch folder
(`refetch.py`; the PIT store was not touched) and compared every common date (`compare.py`).

| file | rows (store / fresh) | weekend bars | differing dates at d3ea04da3 | at 9a106a6d1 | close or available_at diffs (dev period) |
|---|---|---|---|---|---|
| y_gold_fut | 3260 / 3261 | 0 / 0 | 6 + 2025-07-03 missing | 2025-07-03/04 only (holdout) | 0 |
| y_dxy | 3262 / 3262 | 0 / 0 | 7 | 0 | 0 |
| y_gold_fut_lh | 6230 / 6230 | 0 / 0 | 10 | 0 | 0 |
| y_dxy_lh | 6440 / 6440 | 0 / 0 | 11 | 0 | 0 |

**Finding (fixed in 9a106a6d1 by the date-fix thread).** Yahoo stamps the 3 July half-day bar at 09:30 New York time, not
00:00, so the old fetcher had already dated it correctly; `repair_dates` shifted it to 4 July (a US holiday). Effect at d3ea04da3:
3 July missing and a phantom 4 July bar available one day late (conservative, not a leak).

**Residual (holdout only).** Yahoo now has both 3 July 2025 (3342.90) and 4 July 2025 (3346.50) GC=F bars; the old file had
only the 4 July bar under the 3 July label, so the store's 2025-07-03 close is 3346.50. No development-period date differs.

The y_dxy_lh 4 July bars in 2000-2003 and 2005 are present in the fresh Yahoo data too (DXY traded those days).
Raw diffs: `redownload_vs_d3ea04da3.json`, `redownload_vs_9a106a6d1.json`.
