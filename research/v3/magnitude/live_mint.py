#!/usr/bin/env python3
"""Current MINT's live size ranges, scored direction-free (descriptive). Reuses research/intel/audit.py
(live forecasts from origin/main, prices rebuilt from git snapshots). Writes out/live_mint.json.
The live period (Nov-Dec 2026) was already examined in the audit; no MAG-1 model is fitted or scored on it."""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "intel"))
os.chdir(ROOT)
import audit as A  # noqa: E402


def main(ref="origin/main"):
    events = A.load_events(ref)
    series = {}
    for a, nm in (("Bitcoin", "bitcoin"), ("Gold", "gold")):
        pts, _ = A.load_prices(ref, nm)
        series[a] = A.Series(pts)
    now_ts = min(series[a].t[-1] for a in series)
    rows, _ = A.build_rows(events, series, now_ts)
    out = {"ref": ref, "note": "range = MINT's [low, high] size, read direction-free as a range for |move| at the window end"}
    z50 = (0.3186, 1.1503)   # half-normal 25% / 75% quantiles
    for scope in ("all", "Bitcoin", "Gold"):
        R = [r for r in rows if (scope == "all" or r["asset"] == scope) and r.get("rw") is not None
             and r.get("lo") is not None and r.get("hi") is not None and r.get("sigma")]
        a = np.array([abs(r["rw"]) for r in R]); lo = np.array([min(abs(r["lo"]), abs(r["hi"])) for r in R])
        hi = np.array([max(abs(r["lo"]), abs(r["hi"])) for r in R])
        sw = np.array([r["sigma"] * math.sqrt(r["window"] / 24) for r in R])
        nl, nh = z50[0] * sw, z50[1] * sw
        def iscore(l, h):
            return float(np.mean(((h - l) + 4 * np.maximum(l - a, 0) + 4 * np.maximum(a - h, 0)) / sw))
        out[scope] = dict(n=len(R), inside_mint_range=float(np.mean((a >= lo) & (a <= hi))),
                          above_range=float(np.mean(a > hi)), below_range=float(np.mean(a < lo)),
                          interval_score_mint=iscore(lo, hi),
                          inside_naive_50=float(np.mean((a >= nl) & (a <= nh))), interval_score_naive_50=iscore(nl, nh),
                          median_abs_move=float(np.median(a)), median_mint_mid=float(np.median([abs(r["mid"]) for r in R])))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "live_mint.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
