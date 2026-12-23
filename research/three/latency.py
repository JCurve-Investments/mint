"""THREE-1 part 1a: how long each step takes in the live bot (Nov-Dec 2026 records, timing only, no prices). usage: latency.py <folder with seen_events.json, run_log.json>"""
import json, sys
import numpy as np, pandas as pd
D = sys.argv[1]; T = lambda s: pd.to_datetime(s, utc=True, format="ISO8601", errors="coerce")
q = lambda x: dict(n=int(len(x)), median=round(float(np.median(x)), 1), p75=round(float(np.percentile(x, 75)), 1), p90=round(float(np.percentile(x, 90)), 1))
r = pd.DataFrame(json.load(open(f"{D}/run_log.json"))); t = T(r.start); g = t.diff().dt.total_seconds().dropna() / 60; g = g[g > 0]
out = dict(since=str(t.min()), gap_minutes=q(g), run_seconds=q(r.seconds.astype(float)), wait_for_next_scan_min=round(float((g ** 2).sum() / (2 * g.sum())), 1), share_of_time_in_gaps_over_15=round(float(g[g > 15].sum() / g.sum()), 3))
last = t >= t.max() - pd.Timedelta(days=7); g7 = t[last].diff().dt.total_seconds().dropna() / 60; out["gap_last_7_days"] = q(g7)
e = pd.DataFrame(json.load(open(f"{D}/seen_events.json"))["events"]); e["fs"] = T(e.first_seen); e["er"] = T(e.earliest_report); e = e.dropna(subset=["fs", "er"])
e["late"] = (e.fs - e.er).dt.total_seconds() / 60
for a, x in e.groupby("asset"):
    for lab, y in (("since 17 Nov", x[x.fs >= "2026-11-17 12:00+00:00"]), ("since 21 Dec fix", x[x.fs >= "2026-12-21 12:00+00:00"])):
        if len(y): out[f"{a} {lab}"] = {**q(y.late), "within_15_min": round(float((y.late <= 15).mean()), 2)}
json.dump(out, open("out/s1_latency.json", "w"), indent=1); print(json.dumps(out, indent=1))
