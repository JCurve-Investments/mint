# FWD-HYB launch record (section 7 of the pre-registration)

```
{
 "launched": "2026-12-21T11:42:44+00:00",
 "first_decision": "2026-12-22",
 "gap_end": "2026-12-21",
 "verdict": "2027-12-21",
 "nominated": {
  "btc": "HYBF",
  "gold": "REGIME"
 },
 "nomination_source": "research/hybrid/engine/out/nomination.json (HYB-1 gate G2)",
 "assets": {
  "btc": {
   "missing_features": [],
   "train_rows": 3932,
   "mode_HYB": "frozen",
   "HYBF": "e59225ffd30bbeaf"
  },
  "gold": {
   "missing_features": [],
   "train_rows": 2881,
   "mode_HYB": "regime",
   "HYBF": "c42308d5c1b35039",
   "HYB": "ee8d7e7bff7b3131"
  }
 },
 "rules_hash": "a9e77620a6338f36",
 "params_dir": "research/hybrid/forward/params"
}
```

## Amendment, 23 Dec 2026
Logging bug fix approved by AP (section 8 of the pre-registration): the already-logged check now includes the asset.
Rules hash `a9e77620a6338f36` (at launch) -> `2a0f88788c7f5e20` (now in launch.json). Rows logged before the fix keep the old hash. The
launch record above is unchanged.

## Second amendment, 23 Dec 2026
Timing fix approved by AP (section 8 of the pre-registration): locked July 2025 outcomes removed from the gate and refits, and the
gold brake waits for the known close. Rules hash `2a0f88788c7f5e20` -> `e48eed5c8a355a3c`. Earlier rows keep their old hash.
