#!/usr/bin/env python3
"""Track B: order-dependence of the loss attribution, a no-skill benchmark for it, and what the deleted forecasts were."""
import sys, io, os, json, itertools, contextlib, re, math
import numpy as np
from datetime import datetime
H = os.path.dirname(os.path.abspath(__file__)); src = open(H + "/../pipeline/forensics.py").read(); cutat = src.index("OUT[\"direction_value\"] = {}")
ns = {"__file__": os.path.abspath(H + "/../pipeline/forensics.py"), "__name__": "x"}; sys.argv = ["x"]; exec(compile(src[:cutat], "f", "exec"), ns)   # loads only, writes nothing
D, sim, px, mv = ns["D"], ns["sim"], ns["px"], ns["mv"]; n = len(D); O = {"n": n}
# value of a trade for any subset of MINT's four real features: delay, direction, exits, cost. All replayed on the same price series.
def val(r, S, side=None):
    a, t1 = r["asset"], r["made"] + 3600 * r["win"]; t0 = r["made"] + 60 if "delay" in S else r["pub"]
    m = mv(a, t0, min(t1, ns["PX"][a][0][-1]));
    if m is None: return np.nan
    s = (side or r["side"]) if "dir" in S else (1 if m >= 0 else -1)
    g = sim(a, s, t0, min(t1, ns["PX"][a][0][-1]), r["T"], r["S"]) if "exits" in S else s * m
    if "exits" in S and "dir" not in S: g = max(g, sim(a, -s, t0, min(t1, ns["PX"][a][0][-1]), r["T"], r["S"]))
    return g - (.18 if "cost" in S else 0)
A = ("delay", "dir", "exits", "cost"); usd = np.array([100 * r["not"] for r in D]); V = {}
for k in range(5):
    for S in itertools.combinations(A, k): V[frozenset(S)] = np.array([val(r, S) for r in D])
ok = np.all([np.isfinite(v) for v in V.values()], 0); O["usable"] = int(ok.sum()); W = {S: float((v * usd)[ok].mean()) for S, v in V.items()}; Wp = {S: float(v[ok].mean()) for S, v in V.items()}
for nm, w in (("usd_per_10k", W), ("pct", Wp)):
    ch = {a: [] for a in A}
    for p in itertools.permutations(A):
        s = frozenset()
        for a in p: ch[a].append(w[s | {a}] - w[s]); s = s | {a}
    O[nm] = dict(ceiling=w[frozenset()], net=w[frozenset(A)], **{a: dict(shapley=round(float(np.mean(v)), 3), min=round(min(v), 3), max=round(max(v), 3)) for a, v in ch.items()})
# the same 'direction loss' for a coin flip and for always-down: how much of it is just the hindsight ceiling?
c = {}
for nm, f in (("mint", lambda r: r["side"]), ("always_down", lambda r: -1), ("always_up", lambda r: 1)): c[nm] = np.array([val(r, ("delay", "dir"), f(r)) for r in D])
c["coin"] = 0 * c["mint"]; per = np.array([val(r, ("delay",)) for r in D]); O["direction_step_usd_registered_order"] = {k: round(float(((v - per) * usd)[ok].mean()), 2) for k, v in c.items()}
# deletions
P = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")); R = json.load(open(H + "/../pipeline/inputs/removed_forecasts.json")); d = json.load(open("/home/user/mint/data/seen_events.json")); E = {e["id"]: e for e in d["events"]}; rm = {x["id"]: x for x in d["removed"]}; RD = {x["event"]["id"]: x for x in R}
O["removed_with_live_forecast"] = [len(R), sum(bool(x["forecast"]) and not x["forecast"].get("note") and x["direction"] in ("up", "down") for x in R)]
def info(k):
    if k in RD: return RD[k]["direction"], RD[k]["forecast"], RD[k]["event"]["title"]
    if k in E: p = E[k].get("prediction") or {}; return p.get("direction"), p.get("forecast"), E[k]["title"]
rows = []
for x in R:
    k = re.search(r"same story as (\S+)", x["reason"]).group(1); q = info(k); z = k; h = 0
    while z not in E and z in rm and h < 9: z = re.search(r"same story as (\S+)", rm[z]["reason"]).group(1); h += 1
    f = info(z); mt = P(x["forecast"]["made"])
    rows.append((x["direction"], q and q[0], (mt - P(q[1]["made"])).total_seconds() / 3600 if q and q[1] else np.nan, f and f[0], (mt - P(f[1]["made"])).total_seconds() / 3600 if f and f[1] else np.nan, x["event"]["title"] == (f and f[2]), (P(x["removed_at"]) - mt).total_seconds() / 3600, x["event"]["asset"]))
g1, g2 = np.array([r[2] for r in rows], float), np.array([r[4] for r in rows], float)
O["deleted"] = dict(n=len(rows), direct_parent_known=int(np.isfinite(g1).sum()), direct_same_direction=sum(r[0] == r[1] for r in rows if r[1]), direct_opposite=sum(r[0] != r[1] for r in rows if r[1]), direct_gap_h_median=float(np.nanmedian(g1)), direct_gap_over_6h=int((np.abs(g1) > 6).sum()), direct_gap_over_24h=int((np.abs(g1) > 24).sum()),
    survivor_same_direction=sum(r[0] == r[3] for r in rows), survivor_opposite=sum(r[0] != r[3] for r in rows), survivor_gap_h_median=float(np.nanmedian(g2)), survivor_gap_over_24h=int((np.abs(g2) > 24).sum()), identical_title=sum(r[5] for r in rows), hours_alive_median=float(np.median([r[6] for r in rows])),
    by_asset={a: sum(r[7] == a for r in rows) for a in ("Bitcoin", "Gold")})
json.dump(O, open(H + "/pipe_check.json", "w"), indent=1); print(json.dumps(O, indent=1))
