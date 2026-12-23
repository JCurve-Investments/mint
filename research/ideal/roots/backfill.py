"""PREREG_BACKFILL.md. Usage: backfill.py <dir with alfred.json and cleveland_nowcast.json (from claude/project-thread-egg5ej)>"""
import csv, json, math, os, sys, datetime as dt
import numpy as np
from scipy import stats as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "sim"))
import fast as F, sim, pit
END = dt.date(2025, 6, 30); D = dt.date.fromisoformat; day = dt.timedelta(days=1); SRC = sys.argv[1]; ENG = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sim.__file__))))
al = json.load(open(f"{SRC}/alfred.json")); cf = {}
for r in json.load(open(f"{SRC}/cleveland_nowcast.json"))["rows"]: cf.setdefault(r["target"], []).append(r)
def prints(s, diff=False):
    o = []
    for m, r in al[s].items():
        if r["prev_same_vintage"] is not None and D(r["vintage"]) <= END: o.append((D(m), D(r["vintage"]), r["value"] - r["prev_same_vintage"] if diff else 100 * (r["value"] / r["prev_same_vintage"] - 1)))
    o.sort(); seen = {}
    for x in o: seen.setdefault(x[1], []).append(x)
    return [v[0] for v in seen.values() if len(v) == 1]  # one month per release date: drops the 2000 bulk vintage
def nowcast(m, before, f):
    v = [r for r in cf.get(m.strftime("%Y-%m"), []) if r["date"] < before.isoformat() and r[f] is not None]; return max(v, key=lambda r: r["date"])[f] if v else None
def scaled(ev):  # [(date, raw)] -> divided by sd of earlier values
    return {d: x / np.std([y for _, y in ev[:i]]) for i, (d, x) in enumerate(ev) if i >= 6}
cpi, core, nfp = prints("CPIAUCSL"), prints("CPILFESL"), prints("PAYEMS", True); C = {}
for nm, p, f in (("E1", cpi, "cpi"), ("E2", core, "core")): C[nm] = scaled([(v, x - n) for m, v, x in p if (n := nowcast(m, v, f)) is not None])
heat = lambda lead: {v: n - np.mean([x for _, vv, x in cpi if vv < v][-12:]) for m, v, x in cpi if (n := nowcast(m, v - lead * day, "cpi")) is not None and sum(vv < v for _, vv, _ in cpi) >= 12}
C["E4"] = scaled([(v, x - np.mean([y for _, vv, y in nfp if vv < v][-3:])) for m, v, x in nfp if sum(vv < v for _, vv, _ in nfp) >= 3])
y2 = sorted((D(r["t"][:10]), float(r["value"])) for r in pit.series("f_dgs2_lh") if r["value"] not in (None, "")); yd = [d for d, _ in y2]; ny = lambda s: (dt.datetime.fromisoformat(s.replace("Z", "+00:00")) - dt.timedelta(hours=5)).date()
fo = sorted({ny(r["t"]) for r in pit.series("e_fomc_release")}); C["E5"] = scaled([(d, y2[yd.index(d)][1] - y2[yd.index(d) - 1][1]) for d in fo if d in yd and d <= END])
def closes(a):
    q = {D(r["t"][:10]): float(r["close"]) for r in pit.series("y_btc" if a == "btc" else "y_gold_fut_lh") if r["close"] not in (None, "")}
    d = sorted(x for x in q if x <= END); p = np.array([q[x] for x in d]); r = np.r_[np.nan, p[1:] / p[:-1] - 1]; return d, p, r, sim.ewvol(r, 20, 1)
R = []; P2 = {}
for a in ("btc", "gold"):
    d, p, r, v = closes(a); ix = {x: i for i, x in enumerate(d)}; print(a, d[0], d[-1], len(d)); L = 0 if a == "btc" else 1
    E6 = {}
    for row in csv.DictReader(open(f"{ENG}/research/hybrid/latency/out/forecasts_{a}.csv")):
        if row["model"].endswith("_frozen") or row["done_frac"] == "" or row["insample"] == "1": continue
        x = D(row["date"]) - day
        if x in ix and x <= END and ix[x]: E6[x] = (1 - float(row["done_frac"])) * np.sign(r[ix[x]])
    for nm, ev in (list(C.items()) + [("E3", heat(L)), ("E6", E6)]):
        # start = index of the close at which MINT's trade fills. E5 value is published the next business day at 22:00 UTC.
        off = {"E3": -1, "E5": 1 + L}.get(nm, L); z = [(x, ix[k], k) for k, x in ev.items() if k in ix and np.isfinite(x)]
        if nm in ("E1", "E2", "E4", "E5"):
            jo = 1 if nm == "E5" and a == "gold" else 0; q = [(x, r[i + jo] / v[i + jo - 1]) for x, i, _ in z if i > 30 and i + jo < len(p)]; c = st.spearmanr(*zip(*q)); P2[f"{nm} {a}"] = dict(n=len(q), rho=round(c[0], 2), p=float(f"{c[1]:.2g}"))
        for h in (1, 5):
            q = [(x, (p[i + off + h] / p[i + off] - 1) / v[i + off], k) for x, i, k in z if i + off > 30 and i + off + h < len(p)]; c = st.spearmanr([t[0] for t in q], [t[1] for t in q])
            R.append(dict(clue=nm, asset=a, days=h, n=len(q), first=str(min(t[2] for t in q)), rho=round(float(c[0]), 3), p=float(c[1]), smallest_visible=round(3.9 / math.sqrt(len(q)), 2)))
R.sort(key=lambda t: t["p"]); m = 0
for i, t in enumerate(R): m = max(m, min(1, t["p"] * (len(R) - i))); t["holm"] = round(m, 3); t["p"] = round(t["p"], 4)
json.dump(dict(tests=R, release_day_not_tradable=P2), open(f"{HERE}/backfill.json", "w"), indent=1)
for t in R: print(*t.values())
print(json.dumps(P2))
