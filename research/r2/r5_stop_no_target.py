"""R5 = the standard stop, but no profit target: exit at the stop or at the window end. Derived from the R2 downside
study (R2's gain came from uncapped winners, while 79-86% of trades that passed the stop never recovered).
Uses the 1-minute paths cached by downside.py. Research only.
    python3 research/r2/r5_stop_no_target.py <journal.json> <cache_dir>"""
import json, os, statistics, sys
sys.path.insert(0, ".")
from paper import gates
COST = gates.ROUND_TRIP_COST_PCT
j = json.load(open(sys.argv[1])); cache = sys.argv[2]
rows = sorted([r for r in j["items"].values() if r.get("trade") and r["trade"].get("stop_pct")], key=lambda r: r["made"])
res = {}
for r in rows:
    f = os.path.join(cache, r["id"] + ".json")
    if not os.path.exists(f):
        continue
    c = json.load(open(f))
    if not c:
        continue
    side, e0, stp = (1 if r["direction"] == "up" else -1), c[0][1], r["trade"]["stop_pct"]
    out = None
    for t, o, h, l, cl in c:
        if side * 100 * ((l if side > 0 else h) / e0 - 1) <= -stp:
            out = -stp; break
    if out is None:
        out = side * 100 * (c[-1][4] / e0 - 1)
    res.setdefault(r["asset"], []).append((r["made"], out - COST, r["trade"]["net_pct"]))
q = lambda xs, p: sorted(xs)[int(p * (len(xs) - 1))]
for a, v in res.items():
    mid = v[len(v) // 2][0]
    for name, sub in (("all", v), ("older", [x for x in v if x[0] < mid]), ("newer", [x for x in v if x[0] >= mid])):
        r5, sd = [x[1] for x in sub], [x[2] for x in sub]
        print(f"{a:8s} {name:6s} n{len(sub):4d}  R5 mean {statistics.mean(r5):+.3f} p5 {q(r5,.05):+.2f} worst {min(r5):+.2f}  | standard mean {statistics.mean(sd):+.3f} p5 {q(sd,.05):+.2f} worst {min(sd):+.2f}")
